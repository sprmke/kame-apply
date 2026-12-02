"""Seed reviewed candidate-access metadata and new public sources.

Revision ID: 0044
Revises: 0043
Create Date: 2026-11-20
"""

from __future__ import annotations

import json

import sqlalchemy as sa
from alembic import op

revision = "0044"
down_revision = "0043"
branch_labels = None
depends_on = None


_NEW_SOURCES = (
    {
        "key": "personio",
        "name": "Personio",
        "kind": "ats",
        "terms_note": "Documented public XML feed for a company's public career site.",
        "meta": {
            "countries": [],
            "terms_verified": True,
            "terms_url": "https://developer.personio.de/v1.0/reference/get_xml",
            "candidate_access": "free_account",
            "application_route": "direct",
            "commercial_use": "approved",
            "reviewed_at": "2026-11-20",
            "evidence_url": "https://developer.personio.de/v1.0/reference/get_xml",
        },
    },
    {
        "key": "weworkremotely",
        "name": "We Work Remotely",
        "kind": "board",
        "terms_note": "Public RSS feed used with source attribution and links.",
        "meta": {
            "countries": ["REMOTE"],
            "terms_verified": True,
            "terms_url": "https://weworkremotely.com/remote-job-rss-feed",
            "candidate_access": "free",
            "application_route": "aggregator_redirect",
            "commercial_use": "approved",
            "reviewed_at": "2026-11-20",
            "evidence_url": "https://weworkremotely.com/remote-job-rss-feed",
        },
    },
)

_REVIEWED_EXISTING = {
    "arbeitnow": (
        "free",
        "aggregator_redirect",
        "approved",
        "https://www.arbeitnow.com/api/job-board-api",
    ),
    "ashby": (
        "free_account",
        "direct",
        "approved",
        "https://developers.ashbyhq.com/docs/public-job-posting-api",
    ),
    "career_jsonld": ("free_account", "direct", "approved", "https://schema.org/JobPosting"),
    "greenhouse": (
        "free_account",
        "direct",
        "approved",
        "https://developers.greenhouse.io/job-board.html",
    ),
    "himalayas": ("free", "aggregator_redirect", "approved", "https://himalayas.app/jobs/api"),
    "jobicy": ("free", "aggregator_redirect", "approved", "https://jobicy.com/jobs-rss-feed"),
    "lever": ("free_account", "direct", "approved", "https://github.com/lever/postings-api"),
    "muse": (
        "free",
        "aggregator_redirect",
        "approved",
        "https://www.themuse.com/developers/api/v2",
    ),
    "recruitee": (
        "free_account",
        "direct",
        "approved",
        "https://support.recruitee.com/en/articles/1066279-api-documentation",
    ),
    "remoteok": ("free", "aggregator_redirect", "approved", "https://remoteok.com/api"),
    "remotive": ("free", "aggregator_redirect", "approved", "https://remotive.com/api/remote-jobs"),
    "search_adzuna": (
        "free",
        "aggregator_redirect",
        "evaluation",
        "https://developer.adzuna.com/docs/terms_of_service",
    ),
    "search_jooble": (
        "free",
        "aggregator_redirect",
        "approved",
        "https://help.jooble.org/en/support/solutions/articles/60001448238-rest-api-documentation",
    ),
    "smartrecruiters": (
        "free_account",
        "direct",
        "approved",
        "https://dev.smartrecruiters.com/customer-api/posting-api/",
    ),
    "workable": (
        "free_account",
        "direct",
        "approved",
        "https://help.workable.com/hc/en-us/articles/115013356548-Using-the-Workable-widget",
    ),
}


def upgrade() -> None:
    bind = op.get_bind()
    for key, (access, route, commercial, evidence_url) in _REVIEWED_EXISTING.items():
        patch = json.dumps(
            {
                "candidate_access": access,
                "application_route": route,
                "commercial_use": commercial,
                "reviewed_at": "2026-11-20",
                "evidence_url": evidence_url,
            }
        )
        bind.execute(
            sa.text(
                """
                UPDATE sources
                SET meta = COALESCE(meta, '{}'::jsonb) || CAST(:patch AS jsonb),
                    enabled_global = :enabled
                WHERE key = :key
                """
            ),
            {"key": key, "patch": patch, "enabled": commercial == "approved"},
        )
    for source in _NEW_SOURCES:
        bind.execute(
            sa.text(
                """
                INSERT INTO sources
                    (key, name, kind, adapter, terms_note, enabled_global, meta)
                VALUES
                    (:key, :name, :kind, :key, :terms_note, true, CAST(:meta AS jsonb))
                ON CONFLICT (key) DO UPDATE SET
                    name = EXCLUDED.name,
                    kind = EXCLUDED.kind,
                    adapter = EXCLUDED.adapter,
                    terms_note = EXCLUDED.terms_note,
                    enabled_global = true,
                    meta = EXCLUDED.meta
                """
            ),
            {**source, "meta": json.dumps(source["meta"])},
        )
    op.execute(
        """
        INSERT INTO country_source_registry (country, source_key, coverage, note)
        SELECT 'REMOTE', 'weworkremotely', 'strong', 'Remote worldwide'
        WHERE NOT EXISTS (
            SELECT 1 FROM country_source_registry
            WHERE country = 'REMOTE' AND source_key = 'weworkremotely'
        )
        """
    )
    op.execute(
        """
        UPDATE sources
        SET enabled_global = false,
            meta = meta || '{"commercial_use":"evaluation"}'::jsonb
        WHERE key = 'search_adzuna'
        """
    )


def downgrade() -> None:
    op.execute(
        "DELETE FROM country_source_registry WHERE country = 'REMOTE' AND source_key = 'weworkremotely'"
    )
    # Preserve historical job_sources and track settings on rollback.
    op.execute(
        "UPDATE sources SET enabled_global = false WHERE key IN ('personio', 'weworkremotely')"
    )
