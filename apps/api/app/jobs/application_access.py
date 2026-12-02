"""Candidate application access checks and safe redirect resolution."""

from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlparse

import httpx

from app.core.errors import AppError
from app.core.ssrf import resolve_public_http_url


class CandidatePaywallError(ValueError):
    """The only known application route requires candidate payment."""


@dataclass(frozen=True, slots=True)
class CandidateAccessAssessment:
    usable: bool
    access: str
    reason: str = ""
    evidence_url: str = ""


_PAID_HOSTS = {
    "flexjobs.com": "https://www.flexjobs.com/faq",
    "jobleads.com": (
        "https://support.jobleads.com/hc/en-us/articles/11174466180114-"
        "JobLeads-Membership-Guide-Basic-vs-Premium"
    ),
}
_BOT_UA = "KameApplyBot/0.1 (+https://kame.apply/bot)"


def _host_matches(host: str, expected: str) -> bool:
    host = host.lower().rstrip(".")
    return host == expected or host.endswith(f".{expected}")


def assess_candidate_url(url: str) -> CandidateAccessAssessment:
    try:
        host = (urlparse(url).hostname or "").lower()
    except ValueError:
        host = ""
    for paid_host, evidence_url in _PAID_HOSTS.items():
        if _host_matches(host, paid_host):
            return CandidateAccessAssessment(
                usable=False,
                access="paid",
                reason="candidate_subscription_required",
                evidence_url=evidence_url,
            )
    return CandidateAccessAssessment(usable=True, access="free_or_unknown")


async def _pinned_request(
    client: httpx.AsyncClient, method: str, url: str, *, headers: dict[str, str]
) -> httpx.Response:
    safe = resolve_public_http_url(url)
    hdrs = dict(headers)
    hdrs["Host"] = safe.host
    return await client.request(
        method,
        safe.request_url,
        headers=hdrs,
        extensions={"sni_hostname": safe.host},
        follow_redirects=False,
    )


async def resolve_application_url(
    url: str, *, max_hops: int = 5, client: httpx.AsyncClient | None = None
) -> str:
    """Resolve HTTP redirects with an SSRF check on every hop.

    Each hop resolves DNS once and connects to that pinned address so a rebinding host cannot
    slip a private IP past the guard. A failed or blocked resolution keeps the original URL.
    It never retries through another identity and never renders JavaScript.
    """
    if not url:
        return url
    try:
        resolve_public_http_url(url)
    except AppError:
        return url
    current = url
    owns_client = client is None
    client = client or httpx.AsyncClient(timeout=5.0, follow_redirects=False)
    try:
        try:
            for _ in range(max_hops):
                try:
                    response = await _pinned_request(
                        client, "HEAD", current, headers={"User-Agent": _BOT_UA}
                    )
                except AppError:
                    return url
                if response.status_code == 405:
                    response = await _pinned_request(
                        client,
                        "GET",
                        current,
                        headers={"User-Agent": _BOT_UA, "Range": "bytes=0-0"},
                    )
                if not response.is_redirect:
                    # response.url may be the pinned IP form; keep the logical host URL.
                    return current
                location = response.headers.get("location")
                if not location:
                    return current
                current = str(httpx.URL(current).join(location))
        except (httpx.HTTPError, ValueError, AppError):
            return url
    finally:
        if owns_client:
            await client.aclose()
    return current
