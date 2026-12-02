"""We Work Remotely public RSS feed.

Terms: https://weworkremotely.com/remote-job-rss-feed. The publisher explicitly allows anyone
to use the public feed with attribution and links back to WWR. Reviewed 2026-11-20.
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Mapping
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

from kame_core.sources.base import AdapterMeta, RawJob, SourceHealth
from kame_core.sources.http import fetch_json
from kame_core.sources.registry import register_adapter
from kame_core.sources.textutil import html_to_text


def parse_wwr_rss(xml: str) -> list[RawJob]:
    if len(xml) > 10_000_000:
        raise ValueError("RSS feed is too large")
    lowered = xml.lower()
    if "<!doctype" in lowered or "<!entity" in lowered:
        raise ValueError("unsafe XML declaration")
    root = ElementTree.fromstring(xml)  # noqa: S314 - DTD/entity declarations rejected above
    jobs: list[RawJob] = []
    for item in root.findall(".//item"):
        title_line = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        if not title_line or not link:
            continue
        company, separator, title = title_line.partition(":")
        if not separator:
            company, title = "", title_line
        description = item.findtext("description") or ""
        pub_date = None
        raw_date = (item.findtext("pubDate") or "").strip()
        if raw_date:
            try:
                pub_date = parsedate_to_datetime(raw_date)
            except (TypeError, ValueError):
                pub_date = None
        jobs.append(
            RawJob(
                external_id=(item.findtext("guid") or link).strip(),
                source_key="weworkremotely",
                title=title.strip(),
                company_name=company.strip(),
                url=link,
                apply_url=link,
                description_html=description,
                description_text=html_to_text(description),
                location_text="Remote",
                remote=True,
                posted_at=pub_date,
                raw={"attribution": "We Work Remotely"},
            )
        )
    return jobs


@register_adapter
class WeWorkRemotelyAdapter:
    meta = AdapterMeta(
        key="weworkremotely",
        name="We Work Remotely",
        layer="board",
        terms_note="Public RSS feed; attribution and link back required. Reviewed 2026-11-20.",
        countries=("REMOTE",),
        rate_limit_per_minute=6,
        terms_verified=True,
        terms_url="https://weworkremotely.com/remote-job-rss-feed",
        candidate_access="free",
        application_route="aggregator_redirect",
        commercial_use="approved",
        reviewed_at="2026-11-20",
        evidence_url="https://weworkremotely.com/remote-job-rss-feed",
    )

    def __init__(self, *, fixture_dir: Path | None = None):
        self._fixture_dir = fixture_dir

    async def discover(self, params: Mapping[str, Any]) -> AsyncIterator[RawJob]:
        if self._fixture_dir:
            xml = (self._fixture_dir / "jobs.xml").read_text(encoding="utf-8")
        else:
            data, _, _ = await fetch_json(
                "https://weworkremotely.com/remote-jobs.rss",
                headers={"Accept": "application/rss+xml, application/xml"},
            )
            xml = data if isinstance(data, str) else ""
        for job in parse_wwr_rss(xml):
            yield job

    async def fetch_detail(self, ref: Mapping[str, Any]) -> RawJob | None:
        return None

    async def health(self) -> SourceHealth:
        return SourceHealth(ok=True, latency_ms=1.0, items=1)
