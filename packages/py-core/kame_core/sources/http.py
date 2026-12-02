"""Polite HTTP client for source adapters (no evasion)."""

from __future__ import annotations

import asyncio
import ipaddress
import random
import socket
import time
from dataclasses import dataclass, field
from typing import Any

import httpx

DEFAULT_UA = "KameApplyBot/0.1 (+https://kame.apply/bot; polite job discovery)"
_ALLOWED_PORTS = frozenset({80, 443})


class UnsafeSourceUrlError(ValueError):
    """A source URL or redirect could reach a non-public network address."""


@dataclass(frozen=True, slots=True)
class SafeUrl:
    """A public URL with DNS resolved once so the connect target cannot rebind."""

    url: str
    request_url: str
    host: str
    addresses: tuple[str, ...]


def _normalize_ip(raw: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address:
    ip = ipaddress.ip_address(raw)
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
        return ip.ipv4_mapped
    return ip


def _public_addresses(host: str, port: int) -> tuple[str, ...]:
    try:
        infos = socket.getaddrinfo(host, port, proto=socket.IPPROTO_TCP)
    except socket.gaierror as exc:
        raise UnsafeSourceUrlError("source host could not be resolved") from exc
    addresses: list[str] = []
    for info in infos:
        ip = _normalize_ip(str(info[4][0]))
        if not ip.is_global:
            raise UnsafeSourceUrlError("source address is not public")
        text = str(ip)
        if text not in addresses:
            addresses.append(text)
    if not addresses:
        raise UnsafeSourceUrlError("source host could not be resolved")
    return tuple(addresses)


def resolve_safe_url(url: str) -> SafeUrl:
    """Resolve and validate a public URL, pinning the first public address for connect."""
    parsed = httpx.URL(url)
    if parsed.scheme not in {"http", "https"} or not parsed.host:
        raise UnsafeSourceUrlError("source URL must be public http(s)")
    if parsed.username or parsed.password:
        raise UnsafeSourceUrlError("source URL credentials are not allowed")
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    if port not in _ALLOWED_PORTS:
        raise UnsafeSourceUrlError("source URL port is not allowed")
    host = parsed.host
    try:
        # Literal IP hosts skip DNS; still require a public address.
        literal = _normalize_ip(host)
    except ValueError:
        addresses = _public_addresses(host, port)
        pinned = addresses[0]
        return SafeUrl(
            url=url,
            request_url=str(parsed.copy_with(host=pinned)),
            host=host,
            addresses=addresses,
        )
    if not literal.is_global:
        raise UnsafeSourceUrlError("source address is not public")
    return SafeUrl(url=url, request_url=url, host=host, addresses=(str(literal),))


def assert_safe_public_url(url: str) -> str:
    """Validate source URLs independently of the API package before any network request."""
    return resolve_safe_url(url).url


async def request_safe(
    client: httpx.AsyncClient,
    method: str,
    url: str,
    *,
    headers: dict[str, str] | None = None,
    **kwargs: Any,
) -> httpx.Response:
    """GET/HEAD/etc. against the pinned address while preserving Host and TLS SNI."""
    safe = resolve_safe_url(url)
    hdrs = dict(headers or {})
    hdrs["Host"] = safe.host
    extensions = dict(kwargs.pop("extensions", {}) or {})
    extensions["sni_hostname"] = safe.host
    return await client.request(
        method,
        safe.request_url,
        headers=hdrs,
        extensions=extensions,
        **kwargs,
    )


class BlockSignalError(Exception):
    """Source returned a block/challenge; caller must disable and alert, never retry via evasion."""

    def __init__(self, status: int, host: str, detail: str = ""):
        self.status = status
        self.host = host
        self.detail = detail
        super().__init__(f"block_signal status={status} host={host} {detail}".strip())


@dataclass
class CircuitBreaker:
    failure_threshold: int = 5
    cooldown_seconds: float = 300.0
    failures: int = 0
    opened_at: float | None = None

    def allow(self) -> bool:
        if self.opened_at is None:
            return True
        if time.monotonic() - self.opened_at >= self.cooldown_seconds:
            self.opened_at = None
            self.failures = 0
            return True
        return False

    def record_success(self) -> None:
        self.failures = 0
        self.opened_at = None

    def record_failure(self, *, block: bool = False) -> None:
        self.failures += 1
        if block or self.failures >= self.failure_threshold:
            self.opened_at = time.monotonic()


@dataclass
class HostLimiter:
    """In-process per-host concurrency + rate limit (DBOS queue mirrors this in production)."""

    concurrency: int = 1
    per_minute: int = 30
    _sems: dict[str, asyncio.Semaphore] = field(default_factory=dict)
    _hits: dict[str, list[float]] = field(default_factory=dict)
    _lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    def _sem(self, host: str) -> asyncio.Semaphore:
        if host not in self._sems:
            self._sems[host] = asyncio.Semaphore(self.concurrency)
        return self._sems[host]

    async def acquire(self, host: str) -> None:
        await self._sem(host).acquire()
        async with self._lock:
            now = time.monotonic()
            window = self._hits.setdefault(host, [])
            cutoff = now - 60.0
            self._hits[host] = [t for t in window if t > cutoff]
            if len(self._hits[host]) >= self.per_minute:
                sleep_for = 60.0 - (now - self._hits[host][0]) + 0.05
                await asyncio.sleep(max(sleep_for, 0.05))
            self._hits.setdefault(host, []).append(time.monotonic())

    def release(self, host: str) -> None:
        self._sem(host).release()


_global_limiter = HostLimiter()
_breakers: dict[str, CircuitBreaker] = {}


def breaker_for(host: str) -> CircuitBreaker:
    if host not in _breakers:
        _breakers[host] = CircuitBreaker()
    return _breakers[host]


def reset_politeness_state() -> None:
    """Test helper."""
    _breakers.clear()
    _global_limiter._hits.clear()
    _robots_cache.clear()


# robots.txt cache: host -> (robots_text, fetched_at). Rules are path-specific, so cache the
# document, never a single allow/deny decision.
_ROBOTS_TTL = 3600.0
_robots_cache: dict[str, tuple[str, float]] = {}
_ROBOTS_UA = "KameApplyBot"


def robots_allows_text(text: str, url: str, *, user_agent: str = _ROBOTS_UA) -> bool:
    """Parse robots.txt and decide whether `url` may be fetched.

    The most specific matching user-agent group wins, then the longest path prefix, with Allow
    winning ties. Python's RobotFileParser takes the first matching group, which would let a
    generic `*` block hide a specific allow.
    """
    from urllib.parse import urlparse

    groups: list[tuple[list[str], list[tuple[str, str]]]] = []
    agents: list[str] = []
    rules: list[tuple[str, str]] = []
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, _, value = line.partition(":")
        key = key.strip().lower()
        value = value.strip()
        if key == "user-agent":
            if rules:
                groups.append((agents, rules))
                agents, rules = [], []
            agents.append(value.lower())
        elif key in {"allow", "disallow"} and agents:
            rules.append((key, value))
    if rules:
        groups.append((agents, rules))
    if not groups:
        return True

    ua = user_agent.lower()
    selected: list[tuple[str, str]] | None = None
    best_len = -1
    for group_agents, group_rules in groups:
        for agent in group_agents:
            if agent == "*":
                continue
            if agent and agent in ua and len(agent) > best_len:
                selected, best_len = group_rules, len(agent)
    if selected is None:
        for group_agents, group_rules in groups:
            if "*" in group_agents:
                selected = group_rules
                break
    if selected is None:
        return True

    path = urlparse(url).path or "/"
    allowed = True
    best_match = -1
    for kind, prefix in selected:
        if not prefix or not path.startswith(prefix):
            continue
        if len(prefix) > best_match or (len(prefix) == best_match and kind == "allow"):
            best_match = len(prefix)
            allowed = kind == "allow"
    return allowed


async def robots_allowed(url: str, *, request_timeout: float = 10.0) -> bool:
    """Fetch and cache robots.txt for the URL's host.

    A missing robots.txt (404) allows crawling. Redirects, network errors, and SSRF failures
    deny access so we never crawl without an honored policy.
    """
    parsed = httpx.URL(url)
    host = parsed.host or ""
    if not host:
        return False
    cached = _robots_cache.get(host)
    if cached and time.monotonic() - cached[1] < _ROBOTS_TTL:
        return robots_allows_text(cached[0], url)
    scheme = parsed.scheme or "https"
    robots_url = f"{scheme}://{host}/robots.txt"
    try:
        async with httpx.AsyncClient(follow_redirects=False, timeout=request_timeout) as client:
            resp = await request_safe(
                client,
                "GET",
                robots_url,
                headers={"User-Agent": DEFAULT_UA},
                follow_redirects=False,
            )
        if resp.is_redirect:
            return False
        if _is_block(resp.status_code, resp.text):
            breaker_for(host).record_failure(block=True)
            raise BlockSignalError(resp.status_code, host, resp.text[:200])
        if resp.status_code == 404:
            text = ""
        elif resp.status_code == 200:
            text = resp.text
        else:
            return False
    except BlockSignalError:
        raise
    except (httpx.HTTPError, UnsafeSourceUrlError, ValueError):
        return False
    _robots_cache[host] = (text, time.monotonic())
    return robots_allows_text(text, url)


def _is_block(status: int, body: str) -> bool:
    if status in (429, 403, 999):
        return True
    low = body[:2000].lower()
    markers = ("captcha", "cf-challenge", "attention required", "access denied", "bot detection")
    return status == 503 and any(m in low for m in markers)


async def fetch_json(
    url: str,
    *,
    method: str = "GET",
    headers: dict[str, str] | None = None,
    json_body: Any = None,
    etag: str | None = None,
    last_modified: str | None = None,
    request_timeout: float = 45.0,
    client: httpx.AsyncClient | None = None,
    user_agent: str = DEFAULT_UA,
    max_retries: int = 3,
) -> tuple[Any | None, dict[str, str], int]:
    """Return (parsed_json_or_None_if_304, response_headers, status)."""
    host = httpx.URL(url).host or "unknown"
    br = breaker_for(host)
    if not br.allow():
        raise BlockSignalError(0, host, "circuit_open")

    hdrs = {"User-Agent": user_agent, "Accept": "application/json, text/xml, */*"}
    if headers:
        hdrs.update(headers)
    if etag:
        hdrs["If-None-Match"] = etag
    if last_modified:
        hdrs["If-Modified-Since"] = last_modified

    owns = client is None
    client = client or httpx.AsyncClient(follow_redirects=False, timeout=request_timeout)
    try:
        last_exc: Exception | None = None
        for attempt in range(max_retries):
            await _global_limiter.acquire(host)
            try:
                resp = await request_safe(
                    client,
                    method,
                    url,
                    headers=hdrs,
                    json=json_body,
                    follow_redirects=False,
                )
                text = resp.text
                if resp.is_redirect:
                    raise UnsafeSourceUrlError("source redirects are not followed")
                if _is_block(resp.status_code, text):
                    br.record_failure(block=True)
                    raise BlockSignalError(resp.status_code, host, text[:200])
                if resp.status_code == 304:
                    br.record_success()
                    return None, dict(resp.headers), 304
                if resp.status_code >= 500:
                    br.record_failure()
                    last_exc = httpx.HTTPStatusError(
                        f"server {resp.status_code}", request=resp.request, response=resp
                    )
                    # Jitter for polite backoff (not crypto).
                    await asyncio.sleep((2**attempt) + random.random())  # noqa: S311
                    continue
                if resp.status_code >= 400:
                    br.record_failure()
                    resp.raise_for_status()
                br.record_success()
                if not text.strip():
                    return None, dict(resp.headers), resp.status_code
                ctype = resp.headers.get("content-type", "")
                if "json" in ctype or text.lstrip().startswith(("{", "[")):
                    return resp.json(), dict(resp.headers), resp.status_code
                return text, dict(resp.headers), resp.status_code
            except BlockSignalError:
                raise
            except UnsafeSourceUrlError:
                raise
            except Exception as exc:
                last_exc = exc
                br.record_failure()
                await asyncio.sleep((2**attempt) + random.random())  # noqa: S311
            finally:
                _global_limiter.release(host)
        assert last_exc is not None
        raise last_exc
    finally:
        if owns:
            await client.aclose()
