"""Phase 5: adapters, normalize, dedupe, discovery, directory, RLS."""

from __future__ import annotations

import asyncio
import json
import uuid
from pathlib import Path
from types import SimpleNamespace

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.companies.ats_detect import detect_ats_url, detect_career_page
from app.companies.seed import seed_directory
from app.core.config import Settings
from app.jobs.dedupe import same_job
from app.jobs.normalize import normalize_raw, parse_remote_eligibility
from app.main import create_app
from app.sources.discover import board_params
from kame_core.sources import get_adapter, list_adapters
from kame_core.sources.base import RawJob
from tests.conftest import TEST_DB_URL, TEST_OWNER_URL
from tests.test_workspaces import signup

FIXTURES = Path(__file__).parent / "fixtures" / "sources"


@pytest.fixture
async def env_disc():
    settings = Settings(
        database_url=TEST_DB_URL, environment="test", log_json=False, auth_rate_limit_enabled=False
    )
    app = create_app(settings)
    async with app.router.lifespan_context(app):
        async with AsyncClient(
            transport=ASGITransport(app=app, raise_app_exceptions=False), base_url="http://t"
        ) as c:
            yield c, app


def test_at_least_ten_adapters_registered():
    keys = list_adapters()
    assert len(keys) >= 10
    for required in (
        "greenhouse",
        "lever",
        "ashby",
        "workable",
        "remotive",
        "remoteok",
        "himalayas",
        "arbeitnow",
        "jobicy",
        "muse",
        "career_jsonld",
    ):
        assert required in keys


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "key",
    [
        "greenhouse",
        "lever",
        "ashby",
        "workable",
        "remotive",
        "remoteok",
        "himalayas",
        "arbeitnow",
        "jobicy",
        "muse",
        "smartrecruiters",
        "recruitee",
        "career_jsonld",
    ],
)
async def test_adapter_fixtures_yield_jobs(key: str):
    adapter = get_adapter(key, fixture_dir=FIXTURES / key)
    params: dict = {}
    if key not in {
        "remotive",
        "remoteok",
        "himalayas",
        "arbeitnow",
        "jobicy",
        "muse",
        "career_jsonld",
    }:
        params = {"slug": "acme"}
    jobs = [j async for j in adapter.discover(params)]
    assert jobs
    assert all(isinstance(j, RawJob) for j in jobs)
    assert all(j.title and j.external_id for j in jobs)


def test_ats_detect_patterns():
    d = detect_ats_url("https://boards.greenhouse.io/stripe")
    assert d and d.ats == "greenhouse" and d.slug == "stripe"
    d = detect_ats_url("https://jobs.lever.co/spotify")
    assert d and d.ats == "lever"
    d = detect_ats_url("https://jobs.ashbyhq.com/linear")
    assert d and d.ats == "ashby"
    assert detect_ats_url("https://example.com/careers") is None


def test_generic_career_page_falls_back_to_jsonld():
    d = detect_career_page("https://www.example.com/careers")
    assert d and d.ats == "career_jsonld" and d.slug == "example.com"
    assert d.url == "https://www.example.com/careers"
    assert detect_career_page("") is None
    assert detect_career_page("not-a-host") is None


def test_board_params_carry_the_career_page_url():
    """The JSON-LD adapter reads the board URL; ATS adapters only need the slug."""
    board = SimpleNamespace(slug="acme", url="https://acme.example/careers")
    assert board_params(board) == {"slug": "acme", "url": "https://acme.example/careers"}


def test_remote_eligibility_patterns():
    mode, elig = parse_remote_eligibility(location="Remote - US only", remote_flag=True, text="")
    assert mode == "remote"
    assert elig.get("countries") == ["US"]
    mode, elig = parse_remote_eligibility(
        location="Remote (Anywhere)", remote_flag=True, text="worldwide"
    )
    assert elig.get("anywhere") is True
    mode, _ = parse_remote_eligibility(location="Berlin, Germany", remote_flag=False, text="")
    assert mode == "on_site"


def test_normalize_and_dedupe_pair():
    raw = RawJob(
        external_id="1",
        source_key="greenhouse",
        title="Senior Software Engineer",
        company_name="Acme",
        url="https://example.com/1",
        apply_url="https://boards.greenhouse.io/acme/jobs/1",
        description_text="Python FastAPI remote",
        location_text="Remote",
        remote=True,
        ats="greenhouse",
    )
    a = normalize_raw(raw)
    b = normalize_raw(
        RawJob(
            external_id="2",
            source_key="himalayas",
            title="Senior Software Engineer",
            company_name="Acme",
            url="https://himalayas.app/2",
            apply_url="https://himalayas.app/2",
            description_text="Python FastAPI remote worldwide",
            location_text="Remote",
            remote=True,
        )
    )
    assert same_job(
        company_a=a["company_name"],
        title_a=a["title"],
        simhash_a=a["simhash"],
        company_b=b["company_name"],
        title_b=b["title"],
        simhash_b=b["simhash"],
    )


def test_dedupe_precision_recall_on_labeled_pairs():
    labeled = Path(__file__).parent / "evals" / "fixtures" / "dedupe" / "pairs.jsonl"
    rows = [json.loads(line) for line in labeled.read_text().splitlines() if line.strip()]
    assert len(rows) >= 300
    tp = fp = fn = 0
    for row in rows:
        pred = same_job(
            company_a=row["a"]["company"],
            title_a=row["a"]["title"],
            simhash_a=row["a"]["simhash"],
            company_b=row["b"]["company"],
            title_b=row["b"]["title"],
            simhash_b=row["b"]["simhash"],
        )
        label = bool(row["same"])
        if pred and label:
            tp += 1
        elif pred and not label:
            fp += 1
        elif (not pred) and label:
            fn += 1
    precision = tp / (tp + fp) if (tp + fp) else 1.0
    recall = tp / (tp + fn) if (tp + fn) else 1.0
    assert precision >= 0.98
    assert recall >= 0.90


async def _profile(c, me):
    h = me.h(me.personal)
    rows = (await c.get("/api/v1/profiles", headers=h)).json()
    if rows:
        return rows[0]
    r = await c.post("/api/v1/profiles", json={"display_name": "Me"}, headers=h)
    assert r.status_code == 201
    return r.json()


@pytest.mark.asyncio
async def test_directory_seed_and_discover_with_fixtures(env_disc):
    c, _app = env_disc
    # Seed directory as owner role
    engine = create_async_engine(TEST_OWNER_URL)
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as session:
        stats = await seed_directory(session, target_boards=5000)
        await session.commit()
        assert stats["boards"] >= 5000
    await engine.dispose()

    me = await signup(c)
    h = me.h(me.personal)
    p = await _profile(c, me)
    tr = await c.post(
        "/api/v1/tracks",
        json={
            "profile_id": p["id"],
            "name": "Software Engineer",
            "nl_text": "software engineer remote python",
            "criteria": {
                "schema_version": 1,
                "titles": [{"title": "Software Engineer", "synonyms": [], "exclude": False}],
                "skills": {"must": ["Python"], "nice": [], "exclude": []},
                "work_modes": ["remote"],
            },
        },
        headers=h,
    )
    assert tr.status_code == 201, tr.text
    track_id = tr.json()["id"]

    from app.sources import service as src_service

    orig = src_service.start_discovery

    async def wrapped(ctx, track_id, **kwargs):
        return await orig(ctx, track_id, fixture_root=FIXTURES, **kwargs)

    src_service.start_discovery = wrapped
    try:
        r = await c.post(f"/api/v1/tracks/{track_id}/discover", headers=h)
        assert r.status_code == 201, r.text
        body = r.json()
        assert body["status"] == "succeeded"
        assert body["progress"]["boards_checked"] >= 1
        jobs = await c.get(f"/api/v1/tracks/{track_id}/jobs", headers=h)
        assert jobs.status_code == 200
        health = await c.get("/api/v1/sources/health", headers=h)
        assert health.status_code == 200
        assert len(health.json()) >= 10
        assert all("paywall_rejections" in source for source in health.json())
        stats = await c.get("/api/v1/sources/directory/stats", headers=h)
        assert stats.status_code == 200
        # Only curated boards are validated and polled; generated slugs are candidates.
        assert stats.json()["boards_active"] >= 30
        assert stats.json()["boards_active"] + stats.json()["boards_candidate"] >= 5000
        # User confirmation promotes an existing candidate and gives it priority over cold seed
        # boards, so learned sources are not starved by the per-run board limit.
        company_id = uuid.uuid4()
        engine = create_async_engine(TEST_OWNER_URL)
        async with engine.begin() as conn:
            await conn.execute(
                text(
                    "INSERT INTO companies (id, name, normalized_name) "
                    "VALUES (:id, 'Newco Phase5', 'newco phase5')"
                ),
                {"id": company_id},
            )
            await conn.execute(
                text(
                    "INSERT INTO company_boards "
                    "(company_id, ats, slug, url, status, poll_tier, validation_method) "
                    "VALUES (:company_id, 'greenhouse', 'newco-phase5', "
                    "'https://boards.greenhouse.io/newco-phase5', "
                    "'candidate', 'cold', 'seed_unverified')"
                ),
                {"company_id": company_id},
            )
        await engine.dispose()
        add = await c.post(
            "/api/v1/sources/careers",
            json={"url": "https://boards.greenhouse.io/newco-phase5"},
            headers=h,
        )
        assert add.status_code == 201
        assert add.json()["ats"] == "greenhouse"
        assert add.json()["status"] == "active"
        assert add.json()["validation_method"] == "user_supported"
        engine = create_async_engine(TEST_OWNER_URL)
        factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        async with factory() as session:
            from app.sources.discover import _boards_for_run

            selected = await _boards_for_run(session, limit=1)
            assert selected[0].slug == "newco-phase5"
        await engine.dispose()
        career = await c.post(
            "/api/v1/sources/careers",
            json={"url": "https://www.example.com/careers"},
            headers=h,
        )
        assert career.status_code == 201, career.text
        assert career.json()["ats"] == "career_jsonld"
        unsupported = await c.post(
            "/api/v1/sources/careers",
            json={"url": "https://acme.wd5.myworkdayjobs.com/en-US/careers"},
            headers=h,
        )
        assert unsupported.status_code == 201, unsupported.text
        assert unsupported.json()["ats"] == "workday"
        assert unsupported.json()["status"] == "candidate"
        private = await c.post(
            "/api/v1/sources/careers",
            json={"url": "http://127.0.0.1/careers"},
            headers=h,
        )
        assert private.status_code == 422
        disguised_private = await c.post(
            "/api/v1/sources/careers",
            json={"url": "https://boards.greenhouse.io@127.0.0.1/acme"},
            headers=h,
        )
        assert disguised_private.status_code == 422
        sources = await c.get(f"/api/v1/tracks/{track_id}/sources", headers=h)
        assert sources.status_code == 200
        assert len(sources.json()) >= 1
    finally:
        src_service.start_discovery = orig


@pytest.mark.asyncio
async def test_track_jobs_cross_tenant_404(env_disc):
    c, _ = env_disc
    a = await signup(c)
    ha = a.h(a.personal)
    p = await _profile(c, a)
    tr = await c.post(
        "/api/v1/tracks",
        json={
            "profile_id": p["id"],
            "name": "X",
            "criteria": {
                "schema_version": 1,
                "titles": [{"title": "Engineer", "synonyms": [], "exclude": False}],
            },
        },
        headers=ha,
    )
    track_id = tr.json()["id"]
    b = await signup(c)
    hb = b.h(b.personal)
    r = await c.get(f"/api/v1/tracks/{track_id}/jobs", headers=hb)
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_run_now_can_return_before_discovery_finishes(env_disc, monkeypatch):
    """Deployed environments queue the run and return immediately; the worker commits progress."""
    c, app = env_disc
    me = await signup(c)
    h = me.h(me.personal)
    p = await _profile(c, me)
    track = await c.post(
        "/api/v1/tracks",
        json={
            "profile_id": p["id"],
            "name": "Background",
            "nl_text": "engineer",
            "criteria": {
                "schema_version": 1,
                "titles": [{"title": "Engineer", "synonyms": [], "exclude": False}],
            },
        },
        headers=h,
    )
    assert track.status_code == 201, track.text

    called: list[tuple] = []

    async def fake_bg(*args, **kwargs):
        called.append((args, kwargs))

    from app.sources import service as src_service

    monkeypatch.setattr(src_service, "_run_discovery_background", fake_bg)
    app.state.settings.environment = "dev"
    try:
        started = await c.post(f"/api/v1/tracks/{track.json()['id']}/discover", headers=h)
    finally:
        app.state.settings.environment = "test"
    assert started.status_code == 201, started.text
    assert started.json()["status"] == "queued"
    await asyncio.sleep(0.05)
    assert called


@pytest.mark.asyncio
async def test_background_discovery_commits_and_finishes(env_disc):
    """The deployed worker path: run in a separate session, commit progress, finish the run."""
    from app.companies.seed import seed_sources
    from app.core.rls import set_request_context
    from app.core.security import WorkspaceContext
    from app.sources import service as src_service

    c, app = env_disc
    me = await signup(c)
    h = me.h(me.personal)
    p = await _profile(c, me)
    engine = create_async_engine(TEST_OWNER_URL)
    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as session:
        await seed_sources(session)
        await session.commit()
    await engine.dispose()

    track = await c.post(
        "/api/v1/tracks",
        json={
            "profile_id": p["id"],
            "name": "Background worker",
            "nl_text": "engineer",
            "criteria": {
                "schema_version": 1,
                "titles": [{"title": "Engineer", "synonyms": [], "exclude": False}],
            },
        },
        headers=h,
    )
    assert track.status_code == 201, track.text
    track_id = uuid.UUID(track.json()["id"])

    async with app.state.session_factory() as session:
        await set_request_context(session, user_id=str(me.id), workspace_id=str(me.personal))
        ctx = WorkspaceContext(
            session=session,
            user_id=uuid.UUID(me.id),
            workspace_id=uuid.UUID(me.personal),
            role="owner",
            request_id=None,
        )
        run = await src_service.start_discovery(
            ctx,
            track_id,
            fixture_root=FIXTURES,
            background=True,
            session_factory=app.state.session_factory,
        )
        run_id = run.id
        assert run.status == "queued"

    body = {}
    for _ in range(80):
        await asyncio.sleep(0.25)
        response = await c.get(f"/api/v1/discovery-runs/{run_id}", headers=h)
        assert response.status_code == 200, response.text
        body = response.json()
        if body["status"] not in {"queued", "running"}:
            break
    assert body.get("status") == "succeeded", body
    assert body["progress"]["boards_checked"] >= 1


@pytest.mark.asyncio
async def test_stale_queued_discovery_runs_fail(env_disc):
    from app.sources.service import reap_stale_discovery_runs

    c, app = env_disc
    me = await signup(c)
    h = me.h(me.personal)
    p = await _profile(c, me)
    track = await c.post(
        "/api/v1/tracks",
        json={
            "profile_id": p["id"],
            "name": "Stale",
            "nl_text": "engineer",
            "criteria": {
                "schema_version": 1,
                "titles": [{"title": "Engineer", "synonyms": [], "exclude": False}],
            },
        },
        headers=h,
    )
    engine = create_async_engine(TEST_OWNER_URL)
    async with engine.begin() as conn:
        run_id = (
            await conn.execute(
                text(
                    "INSERT INTO discovery_runs (workspace_id, track_id, status, trigger, "
                    "progress, created_at) VALUES (CAST(:w AS uuid), CAST(:t AS uuid), 'queued', "
                    "'run_now', '{}', now() - interval '20 minutes') RETURNING id"
                ),
                {"w": me.personal, "t": track.json()["id"]},
            )
        ).scalar_one()
    await engine.dispose()

    assert await reap_stale_discovery_runs(app.state.session_factory) >= 1
    got = await c.get(f"/api/v1/discovery-runs/{run_id}", headers=h)
    assert got.json()["status"] == "failed"
    assert got.json()["error"] == "worker_lost"
