"""Manage private Job Scout configuration."""

import argparse
import os
import sqlite3

from .storage import private_data_dir


def main() -> int:
    parser = argparse.ArgumentParser(prog="python -m job_scout")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check-data-dir", help="validate private storage location")
    init = commands.add_parser("init-profiles", help="create private search preferences")
    init.add_argument("--candidate-facts", help="absolute path to verified candidate facts YAML")
    validate = commands.add_parser("check-profiles", help="validate private search preferences")
    collect = commands.add_parser("collect-jobs", help="fetch configured public job sources")
    rank = commands.add_parser("rank-jobs", help="rank collected postings against private evidence")
    rank.add_argument("--candidate-facts", help="absolute path to verified candidate facts YAML")
    check_tailor = commands.add_parser("check-tailor", help="check the private résumé workflow")
    select = commands.add_parser("select-job", help="recheck and hand off one selected job")
    select.add_argument("job_id", type=int)
    select.add_argument("--research-verification", help="fresh private verification for a public-page posting")
    link = commands.add_parser("job-link", help="print only the public URL for a selected ranking ID")
    link.add_argument("job_id", type=int)
    search = commands.add_parser("search", help="collect, optionally import public research, and rank new jobs")
    search.add_argument("--candidate-facts", help="absolute path to verified candidate facts YAML")
    search.add_argument("--research", help="absolute path to a private public-research bundle")
    research = commands.add_parser("research", help="rank verified, recently published public jobs")
    research.add_argument("--candidate-facts", help="absolute path to verified candidate facts YAML")
    research.add_argument("--research", required=True, help="absolute path to verified public research")
    stage = commands.add_parser("tailor-stage", help="run an existing local résumé quality gate")
    stage.add_argument("stage", choices=("snapshot", "compile", "validate"))
    stage.add_argument("application_dir")
    for command in (check, init, validate, collect, rank, check_tailor, select, stage, search, research, link):
        command.add_argument("--data-dir", default=os.environ.get("JOB_SCOUT_DATA_DIR"))
    args = parser.parse_args()

    try:
        if args.command == "check-data-dir":
            private_data_dir(args.data_dir)
            print("Private data directory is outside the checkout.")
        elif args.command in ("search", "research"):
            from .search import search as run_search

            summary = run_search(args.candidate_facts, args.data_dir, research_file=args.research,
                                 public_only=args.command != "search")
            print(f"Reviewed {summary['reviewed']} jobs; {summary['new_postings']} new postings; "
                  f"{summary['new_matches']} new shortlist matches.")
            failed = sum(check["status"] != "ok" for check in summary["coverage"])
            print(f"Sources checked: {len(summary['coverage'])}; partial or failed: {failed}.")
            if summary["skipped_research"]:
                print(f"Public research sources skipped: {len(summary['skipped_research'])}.")
            print("Saved the shortlist and coverage report in private storage.")
            if "recent_top" in summary:
                print(f"Saved {len(summary['recent_top'])} dated jobs in the private Top 30 report.")
            return 1 if failed else 0
        elif args.command == "job-link":
            from .tailoring import _report_choice
            from .sources import canonical_url

            url = canonical_url(_report_choice(args.job_id, args.data_dir).get("url"))
            if not url:
                raise ValueError("This posting has no verified public URL.")
            print(url)
        elif args.command in ("check-tailor", "select-job", "tailor-stage"):
            from .tailoring import load_engine, run_stage, select_job

            if args.command == "check-tailor":
                load_engine(args.data_dir)
                print("The existing private Writer, Reviewer Panel, and résumé scripts are available.")
            elif args.command == "select-job":
                folder = select_job(args.job_id, args.data_dir, verification=args.research_verification)
                print(f"Selected job rechecked. Open {folder / 'START_HERE.md'} to start the private workflow.")
            else:
                run_stage(args.stage, args.application_dir, args.data_dir)
                print("Prepared and tracked locally." if args.stage == "validate" else f"Local {args.stage} passed.")
        elif args.command == "rank-jobs":
            from .ranking import rank_jobs

            reviewed, shortlisted = rank_jobs(args.candidate_facts, args.data_dir)
            print(f"Reviewed {reviewed} jobs and shortlisted {shortlisted}.")
            print("Saved ranked_jobs.html and ranked_jobs.json in private storage.")
        elif args.command == "collect-jobs":
            from .jobs import collect_jobs
            from .sources import load_sources

            checks = collect_jobs(load_sources(args.data_dir), args.data_dir)
            for check in checks:
                detail = f" ({check.detail})" if check.detail else ""
                print(f"{check.source}: {check.status}, {check.seen} saved or refreshed, "
                      f"{check.added} new, {check.rejected} rejected{detail}")
            return 0 if all(check.status == "ok" for check in checks) else 1
        else:
            from .preferences import initialize_preferences, load_preferences

            if args.command == "init-profiles":
                initialize_preferences(args.data_dir, args.candidate_facts)
                print("Created private search_preferences.yaml.")
            else:
                profiles = load_preferences(args.data_dir)
                print(f"Validated {len(profiles)} search profiles.")
    except ModuleNotFoundError as error:
        if error.name != "yaml":
            raise
        parser.error("Install dependencies with python -m pip install -r requirements.txt.")
    except sqlite3.Error:
        parser.error("Could not update the private jobs database.")
    except (OSError, ValueError) as error:
        parser.error(str(error) if isinstance(error, ValueError) else "Could not access private storage.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
