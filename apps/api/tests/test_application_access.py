"""Candidate-cost gate and direct application preference."""

import uuid

import httpx
import pytest

from app.jobs.application_access import (
    CandidatePaywallError,
    assess_candidate_url,
    resolve_application_url,
)
from app.jobs.dedupe import prefer_apply_url
from app.jobs.ingest import upsert_raw_job
from app.sources.metrics import finalize_run_metrics, record_usable_result
from kame_core.sources.base import AdapterMeta, RawJob


def test_paid_candidate_sites_are_rejected():
    flexjobs = assess_candidate_url("https://www.flexjobs.com/remote-jobs/software")
    jobleads = assess_candidate_url("https://www.jobleads.com/jobs/example")
    assert not flexjobs.usable
    assert not jobleads.usable
    assert flexjobs.access == "paid"
    assert flexjobs.evidence_url


async def test_paid_only_job_is_rejected_before_persistence():
    raw = RawJob(
        external_id="paid-1",
        source_key="email_alert",
        title="Engineer",
        company_name="Acme",
        url="https://www.flexjobs.com/remote-jobs/software/engineer",
        apply_url="https://www.flexjobs.com/remote-jobs/software/engineer",
    )
    with pytest.raises(CandidatePaywallError):
        await upsert_raw_job(None, raw)  # type: ignore[arg-type]


def test_free_account_source_is_usable_but_unknown_is_disabled():
    free_account = AdapterMeta(
        key="x",
        name="X",
        layer="board",
        terms_note="reviewed",
        candidate_access="free_account",
        commercial_use="approved",
    )
    unknown = AdapterMeta(key="y", name="Y", layer="board", terms_note="not reviewed")
    assert free_account.candidate_usable
    assert free_account.auto_enabled
    assert not unknown.candidate_usable
    assert not unknown.auto_enabled


def test_direct_company_application_beats_aggregator_url():
    preferred = prefer_apply_url(
        [
            ("search_jooble", "https://ph.jooble.org/jdp/123"),
            ("email_alert", "https://boards.greenhouse.io/acme/jobs/456"),
        ]
    )
    assert preferred == "https://boards.greenhouse.io/acme/jobs/456"


async def test_redirect_resolution_stops_before_private_network(monkeypatch):
    from app.core.errors import AppError
    from app.core.ssrf import PublicHttpUrl

    def resolve(url: str, *, allow_private: bool = False) -> PublicHttpUrl:
        if "127.0.0.1" in url:
            raise AppError("ssrf_blocked", "That address is not allowed", 422)
        host = httpx.URL(url).host or ""
        return PublicHttpUrl(url=url, request_url=url, host=host, addresses=())

    monkeypatch.setattr("app.jobs.application_access.resolve_public_http_url", resolve)

    async def redirect(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            302, headers={"location": "http://127.0.0.1/private"}, request=request
        )

    original = "https://example.com/out"
    async with httpx.AsyncClient(transport=httpx.MockTransport(redirect)) as client:
        resolved = await resolve_application_url(original, client=client)
    assert resolved == original


async def test_application_url_pins_dns_before_connect(monkeypatch):
    from app.core.ssrf import PublicHttpUrl

    seen: list[str] = []

    def resolve(url: str, *, allow_private: bool = False) -> PublicHttpUrl:
        return PublicHttpUrl(
            url=url,
            request_url="https://93.184.216.34/out",
            host="example.com",
            addresses=("93.184.216.34",),
        )

    async def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        assert request.headers.get("host") == "example.com"
        return httpx.Response(200, request=request)

    monkeypatch.setattr("app.jobs.application_access.resolve_public_http_url", resolve)
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        resolved = await resolve_application_url("https://example.com/out", client=client)
    assert resolved == "https://example.com/out"
    assert seen == ["https://93.184.216.34/out"]


async def test_run_metrics_report_source_concentration_and_direct_share():
    meta = AdapterMeta(
        key="direct",
        name="Direct",
        layer="ats",
        terms_note="reviewed",
        candidate_access="free",
        application_route="direct",
        commercial_use="approved",
    )
    progress: dict = {"jobs_found": 5}
    raw = RawJob(
        external_id="metric",
        source_key="direct",
        title="Engineer",
        company_name="Acme",
        url="https://example.com/job",
        apply_url="https://example.com/job",
    )
    for _ in range(4):
        record_usable_result(
            progress,
            source_key="direct",
            meta=meta,
            raw=raw,
            employer_id=uuid.uuid4(),
        )
    record_usable_result(
        progress,
        source_key="other",
        meta=meta,
        raw=raw,
        employer_id=uuid.uuid4(),
    )
    await finalize_run_metrics(progress=progress)
    assert progress["largest_source_share"] == 0.8
    assert progress["direct_apply_share"] == 1.0
    assert progress["candidate_free_share"] == 1.0
    assert progress["unique_employers"] == 5
    assert progress["source_concentration_warning"] is True
    assert "_employer_ids" not in progress
