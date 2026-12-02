"""Company directory writes: add careers page, stats."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import func, select

from app.companies.ats_detect import detect_ats_url, detect_career_page
from app.companies.models import Company, CompanyBoard
from app.core.errors import AppError
from app.core.security import WorkspaceContext
from app.core.ssrf import assert_public_http_url
from app.sources.models import Source
from kame_core.sources.registry import get_adapter


async def add_careers_url(ctx: WorkspaceContext, url: str) -> CompanyBoard:
    url = assert_public_http_url(url.strip())
    detected = detect_ats_url(url) or detect_career_page(url)
    if detected is None:
        raise AppError("ats_not_detected", "Could not detect an ATS from that URL", 422)
    existing = (
        await ctx.session.execute(
            select(CompanyBoard).where(
                CompanyBoard.ats == detected.ats, CompanyBoard.slug == detected.slug
            )
        )
    ).scalar_one_or_none()
    if existing:
        try:
            active = get_adapter(detected.ats).meta.auto_enabled
        except KeyError:
            active = False
        if active:
            existing.status = "active"
            existing.poll_tier = "warm"
            existing.validated_at = datetime.now(UTC)
            existing.validation_method = "user_supported"
            existing.url = detected.url
            await ctx.session.flush()
            from app.audit import service as audit

            await audit.record(
                ctx,
                action="company_board.promoted",
                target_type="company_board",
                target_id=str(existing.id),
                after={"ats": existing.ats, "slug": existing.slug, "status": existing.status},
            )
        return existing
    company = Company(
        name=detected.slug.replace("-", " ").title(),
        normalized_name=detected.slug.replace("-", " ").lower(),
        meta={"added_by_workspace": str(ctx.workspace_id)},
    )
    ctx.session.add(company)
    await ctx.session.flush()
    try:
        active = get_adapter(detected.ats).meta.auto_enabled
    except KeyError:
        active = False
    board = CompanyBoard(
        company_id=company.id,
        ats=detected.ats,
        slug=detected.slug,
        url=detected.url,
        status="active" if active else "candidate",
        poll_tier="warm" if active else "cold",
        validated_at=datetime.now(UTC) if active else None,
        validation_method="user_supported" if active else "user_unverified",
    )
    ctx.session.add(board)
    await ctx.session.flush()
    from app.audit import service as audit

    await audit.record(
        ctx,
        action="company_board.added",
        target_type="company_board",
        target_id=str(board.id),
        after={"ats": board.ats, "slug": board.slug, "status": board.status},
    )
    return board


async def directory_stats(session) -> dict[str, int]:
    boards = (
        await session.execute(
            select(func.count()).select_from(CompanyBoard).where(CompanyBoard.status == "active")
        )
    ).scalar_one()
    candidates = (
        await session.execute(
            select(func.count()).select_from(CompanyBoard).where(CompanyBoard.status == "candidate")
        )
    ).scalar_one()
    companies = (await session.execute(select(func.count()).select_from(Company))).scalar_one()
    sources = (await session.execute(select(func.count()).select_from(Source))).scalar_one()
    return {
        "boards_active": int(boards),
        "boards_candidate": int(candidates),
        "companies": int(companies),
        "sources": int(sources),
    }
