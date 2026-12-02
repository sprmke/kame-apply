"""robots.txt is respected for career-page crawling (PRD P5)."""

from unittest.mock import patch

import httpx
import pytest

from kame_core.sources import http
from kame_core.sources.http import SafeUrl, robots_allows_text

ROBOTS = """
User-agent: *
Disallow: /careers/private
Allow: /careers

User-agent: KameApplyBot
Disallow: /careers/blocked
"""


def _passthrough_safe_url(url: str) -> SafeUrl:
    host = httpx.URL(url).host or ""
    return SafeUrl(url=url, request_url=url, host=host, addresses=())


def test_robots_allows_public_career_pages():
    assert robots_allows_text(ROBOTS, "https://example.com/careers/engineer") is True
    assert robots_allows_text(ROBOTS, "https://example.com/jobs/1") is True


def test_robots_blocks_disallowed_paths():
    # A specific user-agent group overrides the generic `*` group entirely.
    assert robots_allows_text(ROBOTS, "https://example.com/careers/blocked/1") is False
    assert robots_allows_text(ROBOTS, "https://example.com/careers/private/1") is True
    # Other crawlers follow the `*` group.
    assert (
        robots_allows_text(ROBOTS, "https://example.com/careers/private/1", user_agent="OtherBot")
        is False
    )


def test_missing_robots_allows():
    assert robots_allows_text("", "https://example.com/careers/1") is True


def test_source_url_guard_rejects_private_and_credential_urls():
    with pytest.raises(http.UnsafeSourceUrlError):
        http.assert_safe_public_url("http://127.0.0.1/private")
    with pytest.raises(http.UnsafeSourceUrlError):
        http.assert_safe_public_url("https://example.com@127.0.0.1/private")


def test_resolve_safe_url_pins_validated_address():
    with patch(
        "kame_core.sources.http.socket.getaddrinfo",
        return_value=[(0, 0, 0, "", ("93.184.216.34", 443))],
    ):
        safe = http.resolve_safe_url("https://example.com/jobs")
    assert safe.host == "example.com"
    assert safe.request_url == "https://93.184.216.34/jobs"
    assert safe.addresses == ("93.184.216.34",)


class _FakeResponse:
    def __init__(self, status_code: int, text: str):
        self.status_code = status_code
        self.text = text
        self.is_redirect = False


class _FakeClient:
    calls = 0
    status = 200
    body = "User-agent: *\nDisallow: /private\n"

    def __init__(self, *args, **kwargs):
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    async def request(self, method, url, headers=None, extensions=None, **kwargs):
        type(self).calls += 1
        return _FakeResponse(type(self).status, type(self).body)


@pytest.mark.asyncio
async def test_robots_allowed_fetches_once_and_caches(monkeypatch):
    _FakeClient.calls = 0
    _FakeClient.status = 200
    monkeypatch.setattr(http.httpx, "AsyncClient", _FakeClient)
    monkeypatch.setattr(http, "resolve_safe_url", _passthrough_safe_url)
    http.reset_politeness_state()

    assert await http.robots_allowed("https://example.com/public") is True
    assert await http.robots_allowed("https://example.com/private/1") is False
    assert _FakeClient.calls == 1  # second call hit the host cache


@pytest.mark.asyncio
async def test_robots_allowed_treats_missing_file_as_allow(monkeypatch):
    _FakeClient.calls = 0
    _FakeClient.status = 404
    monkeypatch.setattr(http.httpx, "AsyncClient", _FakeClient)
    monkeypatch.setattr(http, "resolve_safe_url", _passthrough_safe_url)
    http.reset_politeness_state()

    assert await http.robots_allowed("https://missing.example/careers") is True


@pytest.mark.asyncio
async def test_source_fetch_never_follows_redirect(monkeypatch):
    calls: list[str] = []

    async def handler(request: httpx.Request) -> httpx.Response:
        calls.append(str(request.url))
        return httpx.Response(
            302,
            headers={"location": "http://127.0.0.1/private"},
            request=request,
        )

    monkeypatch.setattr(http, "resolve_safe_url", _passthrough_safe_url)
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(handler), follow_redirects=True
    ) as client:
        with pytest.raises(http.UnsafeSourceUrlError):
            await http.fetch_json("https://public.example/jobs", client=client)
    assert calls == ["https://public.example/jobs"]


@pytest.mark.asyncio
async def test_robots_fetch_never_follows_redirect(monkeypatch):
    class RedirectClient(_FakeClient):
        async def request(self, method, url, headers=None, extensions=None, **kwargs):
            type(self).calls += 1
            response = _FakeResponse(302, "")
            response.is_redirect = True
            return response

    RedirectClient.calls = 0
    monkeypatch.setattr(http.httpx, "AsyncClient", RedirectClient)
    monkeypatch.setattr(http, "resolve_safe_url", _passthrough_safe_url)
    http.reset_politeness_state()
    assert await http.robots_allowed("https://public.example/jobs") is False
    assert RedirectClient.calls == 1


@pytest.mark.asyncio
async def test_robots_fetch_error_denies_access(monkeypatch):
    class ErrorClient(_FakeClient):
        async def request(self, method, url, headers=None, extensions=None, **kwargs):
            type(self).calls += 1
            raise httpx.ConnectError("boom")

    ErrorClient.calls = 0
    monkeypatch.setattr(http.httpx, "AsyncClient", ErrorClient)
    monkeypatch.setattr(http, "resolve_safe_url", _passthrough_safe_url)
    http.reset_politeness_state()
    assert await http.robots_allowed("https://error.example/jobs") is False
    assert ErrorClient.calls == 1


@pytest.mark.asyncio
async def test_block_signal_opens_circuit_before_another_request(monkeypatch):
    calls = 0

    async def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(403, text="Access denied", request=request)

    monkeypatch.setattr(http, "resolve_safe_url", _passthrough_safe_url)
    http.reset_politeness_state()
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(http.BlockSignalError):
            await http.fetch_json("https://blocked.example/jobs", client=client)
        with pytest.raises(http.BlockSignalError, match="circuit_open"):
            await http.fetch_json("https://blocked.example/jobs", client=client)
    assert calls == 1
