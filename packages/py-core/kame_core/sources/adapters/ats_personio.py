"""Personio public careers XML feed.

Terms and endpoint: https://developer.personio.de/v1.0/reference/get_xml. Personio documents
the public company career-site feed for embedding open positions on external websites. Reviewed
2026-11-20. Candidate applications open on the employer's Personio career page. No login scraping.
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Mapping
from pathlib import Path
from typing import Any
from urllib.parse import urlparse
from xml.etree import ElementTree

from kame_core.sources.adapters._common import require_slug
from kame_core.sources.base import AdapterMeta, RawJob, SourceHealth
from kame_core.sources.http import fetch_json
from kame_core.sources.registry import register_adapter
from kame_core.sources.textutil import html_to_text, name_from_slug, parse_iso_dt


def _safe_xml_root(value: str) -> ElementTree.Element:
    if len(value) > 10_000_000:
        raise ValueError("XML feed is too large")
    lowered = value.lower()
    if "<!doctype" in lowered or "<!entity" in lowered:
        raise ValueError("unsafe XML declaration")
    return ElementTree.fromstring(value)  # noqa: S314 - DTD/entity declarations rejected above


def _child_text(node: ElementTree.Element, name: str) -> str:
    child = node.find(name)
    return "" if child is None else "".join(child.itertext()).strip()


def parse_personio_xml(xml: str, *, slug: str, base_url: str) -> list[RawJob]:
    root = _safe_xml_root(xml)
    jobs: list[RawJob] = []
    for position in root.findall(".//position"):
        job_id = _child_text(position, "id")
        title = _child_text(position, "name")
        if not job_id or not title:
            continue
        description_parts: list[str] = []
        for block in position.findall("./jobDescriptions/jobDescription"):
            label = _child_text(block, "name")
            value = _child_text(block, "value")
            if value:
                description_parts.append(f"<h3>{label}</h3>{value}" if label else value)
        description_html = "\n".join(description_parts)
        office = _child_text(position, "office")
        subcompany = _child_text(position, "subcompany")
        employment = " ".join(
            part
            for part in (
                _child_text(position, "employmentType"),
                _child_text(position, "schedule"),
            )
            if part
        )
        job_url = f"{base_url.rstrip('/')}/job/{job_id}"
        jobs.append(
            RawJob(
                external_id=job_id,
                source_key="personio",
                title=title,
                company_name=subcompany or name_from_slug(slug),
                url=job_url,
                apply_url=job_url,
                description_html=description_html,
                description_text=html_to_text(description_html),
                location_text=office,
                remote=True if "remote" in office.lower() else None,
                employment_type=employment,
                ats="personio",
                board_slug=slug,
                posted_at=parse_iso_dt(_child_text(position, "createdAt")),
                raw={"department": _child_text(position, "department")},
            )
        )
    return jobs


@register_adapter
class PersonioAdapter:
    meta = AdapterMeta(
        key="personio",
        name="Personio",
        layer="ats",
        terms_note="Documented public company careers XML feed. Reviewed 2026-11-20.",
        rate_limit_per_minute=10,
        terms_verified=True,
        terms_url="https://developer.personio.de/v1.0/reference/get_xml",
        candidate_access="free_account",
        application_route="direct",
        commercial_use="approved",
        reviewed_at="2026-11-20",
        evidence_url="https://developer.personio.de/v1.0/reference/get_xml",
    )

    def __init__(self, *, fixture_dir: Path | None = None):
        self._fixture_dir = fixture_dir

    async def discover(self, params: Mapping[str, Any]) -> AsyncIterator[RawJob]:
        slug = require_slug(params)
        supplied_url = str(params.get("url") or "").strip()
        parsed = urlparse(supplied_url)
        base_url = (
            f"{parsed.scheme or 'https'}://{parsed.netloc}"
            if parsed.netloc and "jobs.personio." in parsed.netloc.lower()
            else f"https://{slug}.jobs.personio.com"
        )
        if self._fixture_dir:
            xml = (self._fixture_dir / "jobs.xml").read_text(encoding="utf-8")
        else:
            data, _, _ = await fetch_json(
                f"{base_url}/xml?language=en", headers={"Accept": "application/xml"}
            )
            xml = data if isinstance(data, str) else ""
        for job in parse_personio_xml(xml, slug=slug, base_url=base_url):
            yield job

    async def fetch_detail(self, ref: Mapping[str, Any]) -> RawJob | None:
        return None

    async def health(self) -> SourceHealth:
        return SourceHealth(ok=True, latency_ms=1.0, items=1)
