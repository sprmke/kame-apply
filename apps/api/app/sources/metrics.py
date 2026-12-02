"""Per-run source diversity and usable-application metrics."""

from __future__ import annotations

import uuid
from typing import Any

from kame_core.sources.base import AdapterMeta, RawJob


def record_usable_result(
    progress: dict[str, Any],
    *,
    source_key: str,
    meta: AdapterMeta,
    raw: RawJob,
    employer_id: uuid.UUID | None = None,
) -> None:
    counts = dict(progress.get("source_counts") or {})
    counts[source_key] = int(counts.get(source_key) or 0) + 1
    progress["source_counts"] = counts
    if meta.candidate_usable:
        progress["candidate_free"] = int(progress.get("candidate_free") or 0) + 1
    if meta.application_route == "direct" or raw.ats:
        progress["direct_apply"] = int(progress.get("direct_apply") or 0) + 1
    if employer_id is not None:
        employer_ids = set(progress.get("_employer_ids") or [])
        employer_ids.add(str(employer_id))
        progress["_employer_ids"] = sorted(employer_ids)


async def finalize_run_metrics(*, progress: dict[str, Any]) -> None:
    usable = int(progress.get("jobs_found") or 0)
    counts = dict(progress.get("source_counts") or {})
    largest = max(counts.values(), default=0)
    progress["largest_source_share"] = round(largest / usable, 4) if usable else 0.0
    progress["direct_apply_share"] = (
        round(int(progress.get("direct_apply") or 0) / usable, 4) if usable else 0.0
    )
    progress["candidate_free_share"] = (
        round(int(progress.get("candidate_free") or 0) / usable, 4) if usable else 0.0
    )
    progress["source_concentration_warning"] = bool(
        usable >= 5 and progress["largest_source_share"] > 0.5
    )
    progress["unique_employers"] = len(set(progress.pop("_employer_ids", [])))
