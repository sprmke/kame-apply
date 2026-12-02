"""Job dedupe: exact external id, then fuzzy company+title+simhash."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlparse

from app.jobs.normalize import hamming64, normalize_title

# Tuned for precision-first (target ≥98% precision on labeled pairs).
TITLE_EQUAL = True
SIMHASH_MAX_DISTANCE = 8


@dataclass(frozen=True, slots=True)
class DedupeKey:
    company_norm: str
    title_norm: str
    simhash: int


def company_norm(name: str) -> str:
    return " ".join((name or "").lower().split())


def _location_keys(locations: list[Any] | tuple[Any, ...] | None) -> set[str]:
    out: set[str] = set()
    for loc in locations or []:
        if isinstance(loc, dict):
            text = " ".join(str(v) for v in loc.values() if v)
        else:
            text = str(loc)
        for part in re.split(r"[,;/|]", text.lower()):
            part = part.strip()
            if part:
                out.add(part)
    return out


def same_job(
    *,
    company_a: str,
    title_a: str,
    simhash_a: int,
    company_b: str,
    title_b: str,
    simhash_b: int,
    locations_a: list[Any] | tuple[Any, ...] | None = None,
    locations_b: list[Any] | tuple[Any, ...] | None = None,
) -> bool:
    if company_norm(company_a) != company_norm(company_b):
        return False
    if normalize_title(title_a) != normalize_title(title_b):
        return False
    # Two requisitions for the same title at the same company in different cities are different
    # jobs; near-identical boilerplate would otherwise collapse them.
    loc_a, loc_b = _location_keys(locations_a), _location_keys(locations_b)
    if loc_a and loc_b and loc_a.isdisjoint(loc_b):
        return False
    return hamming64(simhash_a or 0, simhash_b or 0) <= SIMHASH_MAX_DISTANCE


_ATS_RANK = {
    "greenhouse": 100,
    "lever": 95,
    "ashby": 95,
    "workable": 90,
    "smartrecruiters": 85,
    "recruitee": 85,
    "personio": 80,
    "workday": 80,
    "bamboohr": 70,
    "breezy": 70,
    "career_jsonld": 60,
    "remotive": 40,
    "remoteok": 40,
    "himalayas": 40,
    "arbeitnow": 40,
    "jobicy": 40,
    "muse": 40,
    "weworkremotely": 40,
}

_DIRECT_ATS_HOSTS = (
    "boards.greenhouse.io",
    "job-boards.greenhouse.io",
    "jobs.lever.co",
    "jobs.ashbyhq.com",
    "apply.workable.com",
    "jobs.smartrecruiters.com",
    "recruitee.com",
    "jobs.personio.com",
    "jobs.personio.de",
    "myworkdayjobs.com",
    "bamboohr.com",
    "breezy.hr",
)


def _apply_rank(source_key: str, url: str) -> int:
    try:
        host = (urlparse(url).hostname or "").lower()
    except ValueError:
        host = ""
    if any(host == suffix or host.endswith(f".{suffix}") for suffix in _DIRECT_ATS_HOSTS):
        return 110
    return _ATS_RANK.get(source_key, 10)


def prefer_apply_url(candidates: list[tuple[str, str]]) -> str:
    """candidates: list of (source_key, url). Prefer company ATS."""
    if not candidates:
        return ""
    ranked = sorted(candidates, key=lambda c: _apply_rank(c[0], c[1]), reverse=True)
    return ranked[0][1]
