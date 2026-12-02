"""HTTP: source health, track sources, discovery runs, careers add, track jobs."""

from __future__ import annotations

import asyncio
import json
import uuid

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import StreamingResponse

from app.companies import service as company_service
from app.core.config import get_settings
from app.core.security import WorkspaceContext, require_action
from app.sources import coverage as coverage_service
from app.sources import schemas as s
from app.sources import service

router = APIRouter(tags=["sources"])
Read = Depends(require_action("data.read"))
Write = Depends(require_action("data.write"))
AdminRead = Depends(require_action("activity.read"))


@router.get("/sources/health", response_model=list[s.SourceHealthRead])
async def source_health(ctx: WorkspaceContext = AdminRead):
    return await service.list_source_health(ctx.session)


@router.get("/sources/directory/stats", response_model=s.DirectoryStatsRead)
async def directory_stats(ctx: WorkspaceContext = Read):
    return await company_service.directory_stats(ctx.session)


@router.get("/sources/coverage", response_model=s.CoverageRead)
async def source_coverage(
    industry: str = Query(min_length=1, max_length=48),
    country: str = Query(min_length=2, max_length=8),
    ctx: WorkspaceContext = Read,
):
    return await coverage_service.coverage_for(ctx.session, industry=industry, country=country)


@router.get("/tracks/{track_id}/where", response_model=s.WhereLookRead)
async def where_we_look(track_id: uuid.UUID, ctx: WorkspaceContext = Read):
    return await coverage_service.where_for_track(ctx, track_id, get_settings())


@router.get("/sources/advice", response_model=s.SourceAdviceRead)
async def source_advice(
    industry: str = Query(default="general", max_length=48),
    country: str = Query(default="", max_length=8),
    ctx: WorkspaceContext = Read,
):
    return await coverage_service.source_advice(ctx.session, industry=industry, country=country)


@router.get("/sources/alerts/guide", response_model=list[s.AlertGuideRead])
async def alert_guide(
    industry: str = Query(default="general", max_length=48),
    country: str = Query(default="", max_length=8),
    q: str = Query(default="", max_length=200),
    location: str = Query(default="", max_length=200),
    ctx: WorkspaceContext = Read,
):
    return coverage_service.alerts_guide(
        industry=industry, country=country, keywords=q, location=location
    )


@router.post("/sources/careers", response_model=s.CompanyBoardRead, status_code=201)
async def add_careers(body: s.AddCareersIn, ctx: WorkspaceContext = Write):
    return await company_service.add_careers_url(ctx, body.url)


@router.get("/tracks/{track_id}/sources", response_model=list[s.TrackSourceRead])
async def track_sources(track_id: uuid.UUID, ctx: WorkspaceContext = Read):
    return await service.list_track_sources(ctx, track_id)


@router.patch("/tracks/{track_id}/sources/{source_id}", response_model=s.TrackSourceRead)
async def patch_track_source(
    track_id: uuid.UUID,
    source_id: uuid.UUID,
    body: s.TrackSourceUpdate,
    ctx: WorkspaceContext = Write,
):
    return await service.update_track_source(
        ctx, track_id, source_id, enabled=body.enabled, params=body.params
    )


@router.post("/tracks/{track_id}/discover", response_model=s.DiscoveryRunRead, status_code=201)
async def discover_now(track_id: uuid.UUID, request: Request, ctx: WorkspaceContext = Write):
    settings = request.app.state.settings
    return await service.start_discovery(
        ctx,
        track_id,
        background=settings.environment in {"dev", "prod"},
        session_factory=request.app.state.session_factory,
    )


@router.get("/discovery-runs/{run_id}", response_model=s.DiscoveryRunRead)
async def get_discovery_run(run_id: uuid.UUID, ctx: WorkspaceContext = Read):
    return await service.get_run(ctx, run_id)


@router.post("/discovery-runs/{run_id}/cancel", response_model=s.DiscoveryRunRead)
async def cancel_discovery_run(run_id: uuid.UUID, ctx: WorkspaceContext = Write):
    return await service.cancel_discovery(ctx, run_id)


@router.get("/tracks/{track_id}/jobs", response_model=list[s.TrackJobRead])
async def track_jobs(track_id: uuid.UUID, ctx: WorkspaceContext = Read):
    return await service.list_track_jobs(ctx, track_id)


@router.get("/discovery-runs/{run_id}/events")
async def discovery_events(run_id: uuid.UUID, ctx: WorkspaceContext = Read):
    """SSE progress stream for Run now."""

    async def gen():
        for _ in range(60):
            run = await service.get_run(ctx, run_id)
            payload = {
                "status": run.status,
                "progress": run.progress,
                "error": run.error,
            }
            yield f"data: {json.dumps(payload)}\n\n"
            if run.status in ("succeeded", "failed", "cancelled"):
                break
            await asyncio.sleep(0.5)
            await ctx.session.refresh(run)

    return StreamingResponse(gen(), media_type="text/event-stream")
