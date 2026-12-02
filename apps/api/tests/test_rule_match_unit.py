"""Interim Track linking stays permissive when must-skills lists are long."""

from app.jobs.link import rule_match
from app.jobs.models import Job
from app.sources.discover import POLLABLE_BOARD_METHODS


def test_pollable_boards_include_user_and_observed_methods():
    assert "user_supported" in POLLABLE_BOARD_METHODS
    assert "observed_job_link" in POLLABLE_BOARD_METHODS
    assert "seed_unverified" not in POLLABLE_BOARD_METHODS
    assert "user_unverified" not in POLLABLE_BOARD_METHODS


def _job(**kwargs) -> Job:
    return Job(
        title=kwargs.get("title", "Frontend Developer"),
        normalized_title=kwargs.get("normalized_title", "frontend developer"),
        description_text=kwargs.get("description_text", "We use React and TypeScript daily."),
        work_mode=kwargs.get("work_mode"),
        meta={},
    )


def test_rule_match_needs_only_one_must_skill():
    structured = {
        "titles": [{"title": "Frontend Developer", "exclude": False, "synonyms": []}],
        "skills": {
            "must": ["React", "PostgreSQL", "Kubernetes", "Playwright"],
            "nice": [],
            "exclude": [],
        },
    }
    assert rule_match(_job(), structured) is True


def test_rule_match_rejects_when_no_must_skill_hits():
    structured = {
        "titles": [{"title": "Frontend Developer", "exclude": False, "synonyms": []}],
        "skills": {"must": ["COBOL", "Fortran"], "nice": [], "exclude": []},
    }
    assert rule_match(_job(), structured) is False
