"""Upsert RawJob into global jobs + job_sources with dedupe."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.companies.ats_detect import detect_ats_url
from app.companies.models import Company, CompanyBoard
from app.core.ssrf import is_public_http_url_literal
from app.jobs.application_access import CandidatePaywallError, assess_candidate_url
from app.jobs.classify import classify_job
from app.jobs.dedupe import company_norm, prefer_apply_url, same_job
from app.jobs.models import Job, JobSource
from app.jobs.normalize import normalize_raw
from app.sources.models import Source
from kame_core.sources.base import RawJob
from kame_core.sources.registry import get_adapter


async def _get_source(session: AsyncSession, key: str) -> Source | None:
    return (await session.execute(select(Source).where(Source.key == key))).scalar_one_or_none()


async def _resolve_company(session: AsyncSession, name: str, domain: str | None) -> Company:
    nn = company_norm(name) or "unknown"
    q = select(Company).where(Company.normalized_name == nn)
    if domain:
        q = select(Company).where((Company.domain == domain) | (Company.normalized_name == nn))
    row = (await session.execute(q.limit(1))).scalar_one_or_none()
    if row:
        return row
    row = Company(name=name or "Unknown", normalized_name=nn, domain=domain)
    session.add(row)
    await session.flush()
    return row


async def _learn_company_board(
    session: AsyncSession,
    *,
    company: Company,
    raw: RawJob,
    industries: list[str],
) -> None:
    """Remember a public company board observed in a job link.

    Only adapters that satisfy the automatic-source contract become active. Detected platforms
    without a documented adapter remain candidates and are never polled.
    """
    detected = detect_ats_url(raw.apply_url or raw.url)
    if detected is None:
        return
    existing = (
        await session.execute(
            select(CompanyBoard).where(
                CompanyBoard.ats == detected.ats,
                CompanyBoard.slug == detected.slug,
            )
        )
    ).scalar_one_or_none()
    if existing is not None:
        existing.industries = sorted(set(existing.industries or []) | set(industries))
        try:
            active = get_adapter(detected.ats).meta.auto_enabled
        except KeyError:
            active = False
        if active:
            existing.status = "active"
            existing.poll_tier = "warm"
            existing.validated_at = datetime.now(UTC)
            if existing.validation_method not in {"seed_curated", "user_supported"}:
                existing.validation_method = "observed_job_link"
            existing.url = detected.url
        return
    try:
        meta = get_adapter(detected.ats).meta
        active = meta.auto_enabled
    except KeyError:
        active = False
    session.add(
        CompanyBoard(
            company_id=company.id,
            ats=detected.ats,
            slug=detected.slug,
            url=detected.url,
            status="active" if active else "candidate",
            poll_tier="warm" if active else "cold",
            industries=industries,
            validated_at=datetime.now(UTC) if active else None,
            validation_method="observed_job_link" if active else "observed_unverified",
        )
    )


async def learn_company_board_from_url(
    session: AsyncSession,
    *,
    company_name: str,
    url: str,
    industries: list[str] | None = None,
) -> Company:
    """Learn an ATS board observed outside a source adapter, such as an extension clip."""
    detected = detect_ats_url(url)
    resolved_name = company_name or (
        detected.slug.replace("-", " ").title() if detected else "Unknown"
    )
    company = await _resolve_company(session, resolved_name, None)
    observed = RawJob(
        external_id="observed-link",
        source_key="observed_link",
        title="Observed job",
        company_name=resolved_name,
        url=url,
        apply_url=url,
    )
    await _learn_company_board(
        session,
        company=company,
        raw=observed,
        industries=industries or [],
    )
    return company


async def upsert_raw_job(
    session: AsyncSession,
    raw: RawJob,
    *,
    board_id: uuid.UUID | None = None,
) -> tuple[Job, bool]:
    """Returns (job, created_new_job)."""
    # Untrusted feed data: never persist a URL that points at the API host or an internal address.
    for candidate in (raw.url, raw.apply_url):
        if candidate and not is_public_http_url_literal(candidate):
            raise ValueError(f"unsafe url from source {raw.source_key}")
    access = assess_candidate_url(raw.apply_url or raw.url)
    if not access.usable:
        raise CandidatePaywallError(access.reason)
    norm = normalize_raw(raw)
    source = await _get_source(session, raw.source_key)
    if source is None:
        raise ValueError(f"unknown source {raw.source_key}")
    classification = classify_job(norm["title"], norm["description_text"])

    # Exact external id match
    existing_js = (
        await session.execute(
            select(JobSource).where(
                JobSource.source_id == source.id,
                JobSource.external_id == raw.external_id,
            )
        )
    ).scalar_one_or_none()
    now = datetime.now(UTC)
    if existing_js:
        job = await session.get(Job, existing_js.job_id)
        assert job is not None
        existing_js.last_seen_at = now
        existing_js.url = raw.url or existing_js.url
        preferred = prefer_apply_url(
            [(raw.source_key, job.apply_url), (raw.source_key, raw.apply_url)]
        )
        if preferred:
            job.apply_url = preferred
            if raw.ats:
                job.canonical_url = preferred
        job.last_seen_at = now
        job.miss_streak = 0
        if not job.industry_hints and classification.industry_hints:
            job.industry_hints = classification.industry_hints
        if not job.facets and classification.facets:
            job.facets = classification.facets
        if not job.occupation_code and classification.occupation_code:
            job.occupation_code = classification.occupation_code
        if job.status == "closed":
            job.status = "open"
            job.closed_at = None
        # A feed that only starts sending text later still fills an empty body.
        if not job.description_text and norm["description_text"]:
            job.description_text = norm["description_text"]
            job.description_html = norm["description_html"] or job.description_html
            job.content_hash = norm["content_hash"]
        company = await session.get(Company, job.company_id)
        if company is not None:
            await _learn_company_board(
                session,
                company=company,
                raw=raw,
                industries=classification.industry_hints,
            )
        await session.flush()
        return job, False

    company = await _resolve_company(session, norm["company_name"], raw.company_domain)
    if classification.industry_hints:
        merged = set(company.industries or []) | set(classification.industry_hints)
        company.industries = sorted(merged)
    await _learn_company_board(
        session,
        company=company,
        raw=raw,
        industries=classification.industry_hints,
    )

    # Fuzzy: same company + title + simhash
    candidates = (
        (
            await session.execute(
                select(Job)
                .where(
                    Job.company_id == company.id,
                    Job.normalized_title == norm["normalized_title"],
                    Job.status == "open",
                )
                .limit(20)
            )
        )
        .scalars()
        .all()
    )
    match: Job | None = None
    for cand in candidates:
        if same_job(
            company_a=company.normalized_name,
            title_a=cand.title,
            simhash_a=cand.simhash or 0,
            company_b=company.normalized_name,
            title_b=norm["title"],
            simhash_b=norm["simhash"] or 0,
            locations_a=norm["locations"],
            locations_b=cand.locations or [],
        ):
            match = cand
            break

    created = False
    if match is None:
        created = True
        match = Job(
            company_id=company.id,
            title=norm["title"],
            normalized_title=norm["normalized_title"],
            industry_hints=classification.industry_hints,
            occupation_code=classification.occupation_code,
            facets=classification.facets,
            seniority=norm["seniority"],
            employment_type=norm["employment_type"],
            work_mode=norm["work_mode"],
            locations=norm["locations"],
            remote_eligibility=norm["remote_eligibility"],
            salary=norm["salary"],
            description_html=norm["description_html"],
            description_text=norm["description_text"],
            content_hash=norm["content_hash"],
            simhash=norm["simhash"],
            canonical_url=norm["canonical_url"],
            apply_url=norm["apply_url"],
            posted_at=norm["posted_at"],
            expires_at=norm["expires_at"],
            last_seen_at=now,
            first_seen_at=now,
        )
        session.add(match)
        await session.flush()
    else:
        match.last_seen_at = now
        match.miss_streak = 0

    session.add(
        JobSource(
            job_id=match.id,
            source_id=source.id,
            external_id=raw.external_id,
            url=raw.url or raw.apply_url,
            board_id=board_id,
            first_seen_at=now,
            last_seen_at=now,
            raw={"title": raw.title},
        )
    )
    # Prefer ATS apply URL
    links = (
        await session.execute(
            select(JobSource, Source).join(Source).where(JobSource.job_id == match.id)
        )
    ).all()
    preferred = prefer_apply_url(
        [(s.key, js.url) for js, s in links] + [(raw.source_key, raw.apply_url)]
    )
    if preferred:
        match.apply_url = preferred
        # Canonical prefers ATS host when possible
        if raw.ats:
            match.canonical_url = preferred
    await session.flush()
    source.jobs_ingested = (source.jobs_ingested or 0) + 1
    return match, created


async def mark_missed_jobs(
    session: AsyncSession,
    *,
    source_id: uuid.UUID,
    board_id: uuid.UUID | None,
    seen_external_ids: set[str],
) -> int:
    """Bump miss_streak for jobs on this board/source not seen; close after 2 misses."""
    q = select(JobSource).where(JobSource.source_id == source_id)
    if board_id:
        q = q.where(JobSource.board_id == board_id)
    rows = (await session.execute(q)).scalars().all()
    closed = 0
    now = datetime.now(UTC)
    for js in rows:
        if js.external_id in seen_external_ids:
            continue
        job = await session.get(Job, js.job_id)
        if job is None or job.status != "open":
            continue
        job.miss_streak = (job.miss_streak or 0) + 1
        if job.miss_streak >= 2:
            job.status = "closed"
            job.closed_at = now
            closed += 1
    await session.flush()
    return closed
