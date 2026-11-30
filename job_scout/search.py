"""Run a manual search and report source coverage."""

from datetime import UTC, datetime
import json

from .jobs import collect_jobs
from .preferences import load_preferences
from .ranking import _atomic_write, rank_jobs, write_recent_top
from .research import COVERAGE_PROVIDERS, DEFAULT_RESEARCH_DAYS, load_research
from .sources import load_sources
from .storage import private_data_file


def _candidate_path(candidate_facts, data_dir):
    if candidate_facts is not None:
        return candidate_facts
    default = private_data_file("candidate_facts.yaml", data_dir)
    if default.is_file():
        return default
    if private_data_file("tailor_engine.yaml", data_dir).is_file():
        from .tailoring import load_engine

        return load_engine(data_dir).facts
    raise ValueError("Supply --candidate-facts or configure a private candidate facts file.")


def search(candidate_facts=None, data_dir=None, *, research_file=None, public_only=False):
    """Run one collection and ranking pass. No model or scheduler starts here."""
    start = datetime.now(UTC).astimezone()
    facts = _candidate_path(candidate_facts, data_dir)
    profiles = load_preferences(data_dir)
    from .matching import load_candidate

    load_candidate(facts)
    if public_only and research_file is None:
        raise ValueError("Supply the private bundle of verified public research.")
    publication_days = max(p.max_age_days or DEFAULT_RESEARCH_DAYS for p in profiles.values()) if public_only else None
    research = (load_research(research_file, now=start, publication_days=publication_days)
                if research_file is not None else None)
    has_watchlist = private_data_file("job_sources.yaml", data_dir).is_file()
    if not has_watchlist and research is None:
        raise ValueError("Create a private job_sources.yaml or supply verified public research.")
    checks = collect_jobs(load_sources(data_dir), data_dir) if has_watchlist and not public_only else []
    if research:
        checks += collect_jobs(research.sources, data_dir, fetch=research.fetch)

    coverage = [
        {"source": check.source, "status": check.status, "seen": check.seen,
         "added": check.added, "rejected": check.rejected}
        for check in checks
    ]
    skipped = sorted(COVERAGE_PROVIDERS - (set(research.coverage) if research else set()))
    reviewed, new_matches = rank_jobs(
        facts, data_dir, now=start, new_since=start, coverage=coverage, skipped_research=skipped,
    )
    summary = {
        "started_at": start.isoformat(), "reviewed": reviewed,
        "new_postings": sum(check.added for check in checks), "new_matches": new_matches,
        "target_minimum": 30, "display_limit": 50,
        "coverage": coverage, "skipped_research": skipped,
    }
    if public_only:
        summary["recent_top"] = write_recent_top(profiles, start, data_dir)
    _atomic_write(private_data_file("search_run.json", data_dir),
                  json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    return summary
