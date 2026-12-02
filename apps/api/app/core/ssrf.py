"""SSRF guards for any outbound URL the server fetches (link resolver, crawlers, AI base URLs)."""

from __future__ import annotations

import ipaddress
import socket
from dataclasses import dataclass
from urllib.parse import urlparse

import httpx

from app.core.errors import AppError

ALLOWED_PORTS = frozenset({80, 443, 8080, 11434})


def _blocked(ip: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
        ip = ip.ipv4_mapped
    # not is_global covers CGNAT, link-local, loopback, private, reserved, multicast
    return not ip.is_global


def _normalize_ip(raw: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address:
    ip = ipaddress.ip_address(raw)
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
        return ip.ipv4_mapped
    return ip


@dataclass(frozen=True, slots=True)
class PublicHttpUrl:
    """Validated public URL with a pinned connect address to block DNS rebinding."""

    url: str
    request_url: str
    host: str
    addresses: tuple[str, ...]


def resolve_public_http_url(url: str, *, allow_private: bool = False) -> PublicHttpUrl:
    """Refuse non-http(s), odd ports, and non-global addresses; pin the first safe IP."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise AppError("ssrf_blocked", "Enter a full http(s) URL", 422)
    if parsed.username is not None or parsed.password is not None:
        raise AppError("ssrf_blocked", "URLs with credentials are not allowed", 422)
    host = parsed.hostname
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    if allow_private:
        return PublicHttpUrl(url=url, request_url=url, host=host, addresses=())
    if port not in ALLOWED_PORTS:
        raise AppError("ssrf_blocked", "That port is not allowed", 422)
    try:
        literal = _normalize_ip(host)
    except ValueError:
        try:
            infos = socket.getaddrinfo(host, port, proto=socket.IPPROTO_TCP)
        except socket.gaierror as exc:
            raise AppError("ssrf_blocked", "Host could not be resolved", 422) from exc
        addresses: list[str] = []
        for info in infos:
            ip = _normalize_ip(str(info[4][0]))
            if _blocked(ip):
                raise AppError("ssrf_blocked", "That address is not allowed", 422) from None
            text = str(ip)
            if text not in addresses:
                addresses.append(text)
        if not addresses:
            raise AppError("ssrf_blocked", "Host could not be resolved", 422) from None
        pinned = addresses[0]
        request_url = str(httpx.URL(url).copy_with(host=pinned))
        return PublicHttpUrl(
            url=url, request_url=request_url, host=host, addresses=tuple(addresses)
        )
    if _blocked(literal):
        raise AppError("ssrf_blocked", "That address is not allowed", 422)
    return PublicHttpUrl(url=url, request_url=url, host=host, addresses=(str(literal),))


def assert_public_http_url(url: str, *, allow_private: bool = False) -> str:
    """Refuse non-http(s), odd ports, and hosts that resolve to non-global addresses."""
    return resolve_public_http_url(url, allow_private=allow_private).url


def is_public_http_url_literal(url: str) -> bool:
    """Cheap check for stored URLs: http(s), no localhost, no literal private/link-local IP.

    Hostnames are not resolved here (that happens at fetch time through the full guard), so this
    is safe to call per record without blocking the event loop.
    """
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return False
    if parsed.username is not None or parsed.password is not None:
        return False
    host = parsed.hostname.lower().rstrip(".")
    if host in {"localhost", "metadata.google.internal"} or host.endswith(".localhost"):
        return False
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return True
    return not _blocked(ip)


def is_safe_outbound_url(url: str, *, allow_private: bool = False) -> bool:
    try:
        assert_public_http_url(url, allow_private=allow_private)
        return True
    except AppError:
        return False
