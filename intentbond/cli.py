import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

from . import __version__, alloy, change_guard, chc, smt, worklist
from .check_output import follow_test_log, render_check
from .common import CheckError
from .config import DEFAULT_SCOPE_PATH, LEGACY_SCOPE_PATH
from .evidence import EXIT_CODES
from .explain import explain, explain_many, render_context, render_explanation
from .impact import impact, render_impact
from .issue_recovery import prepare_issue
from .oft import default_jar, install_jar
from .peers import analyze_peers, render_peers
from .recovery import active_recovery, check_recovery, prepare
from .runner import check, verify
from .snapshot import git, resolve_commit


# [impl->req~ib-baseline-selection~1]
def default_base(repo):
    if git(repo, "rev-parse", "--abbrev-ref", "HEAD").strip() == b"HEAD":
        return resolve_commit(repo, "HEAD")
    refs = dict(
        line.split(" ", 1)
        for line in git(
            repo,
            "for-each-ref",
            "--format=%(refname) %(symref)",
            "refs/heads",
            "refs/remotes/origin/HEAD",
        )
        .decode()
        .splitlines()
    )
    remote_default = refs.get("refs/remotes/origin/HEAD")
    if remote_default:
        local = "refs/heads/" + remote_default.removeprefix("refs/remotes/origin/")
        target = local if local in refs else remote_default
    elif "refs/heads/main" in refs:
        target = "refs/heads/main"
    elif "refs/heads/master" in refs:
        target = "refs/heads/master"
    else:
        raise CheckError(
            "Cannot identify the default branch; supply --base with the starting commit"
        )
    try:
        bases = git(repo, "merge-base", "--all", "HEAD", target).decode().splitlines()
    except CheckError as exc:
        raise CheckError(
            f"Cannot find a common ancestor with {target}; supply --base with the starting commit"
        ) from exc
    if len(bases) != 1:
        raise CheckError("No unique branch baseline; supply --base with the starting commit")
    return bases[0]


def parser():
    root = argparse.ArgumentParser(
        prog="ib",
        description="Check requirement links and tests, compare Git versions, and save results",
    )
    root.add_argument("--version", action="version", version=__version__)
    commands = root.add_subparsers(dest="action", required=True)
    skills = commands.add_parser(
        "install-skill", help="Enable conversational requirements discovery in your coding agents"
    )
    skills.add_argument("--agent", choices=("codex", "claude", "both"), default="both")
    discovering = commands.add_parser(
        "discover", help="Record requirement decisions and propose reviewable specification updates"
    )
    from .discovery import OPERATIONS

    discovering.add_argument("operation", choices=(*OPERATIONS, "list", "serve"))
    discovering.add_argument("--repo", type=Path, default=Path.cwd())
    discovering.add_argument(
        "--state", type=Path, help="External session directory (default: per-checkout user state)"
    )
    discovering.add_argument("--input", type=Path, help="Operation JSON; stdin when omitted")
    comparing = commands.add_parser(
        "compare-python", help="Compare explicitly preserved Python behavior with a pinned baseline"
    )
    comparing.add_argument("--repo", type=Path, default=Path.cwd())
    comparing.add_argument("--candidate", default="worktree")
    comparing.add_argument("--policy", type=Path, required=True)
    comparing.add_argument("--policy-sha256", required=True)
    comparing.add_argument("--out", type=Path, required=True)
    comparing.add_argument("--replay", type=Path)
    comparing.add_argument("--replay-sha256")
    repairing = commands.add_parser(
        "repair", help="Run an opt-in caller-adapted repair in a new copy"
    )
    repair_actions = repairing.add_subparsers(dest="repair_action", required=True)
    repair_run = repair_actions.add_parser(
        "run", help="Check, constrain and retain bounded repairs"
    )
    repair_run.add_argument("--repo", type=Path, default=Path.cwd())
    repair_run.add_argument("--scope", type=Path)
    repair_run.add_argument("--plan", type=Path, required=True)
    repair_run.add_argument("--plan-sha256", required=True)
    repair_run.add_argument("--policy", type=Path, required=True)
    repair_run.add_argument("--policy-sha256", required=True)
    repair_run.add_argument("--out", type=Path, required=True)
    repair_run.add_argument("--oft-jar", type=Path, default=default_jar())
    repair_run.add_argument("--java", default="java")
    assessing = commands.add_parser(
        "assess", help="Assess existing evidence and review without rerunning tests"
    )
    assessing.add_argument("--repo", type=Path, default=Path.cwd())
    assessing.add_argument("--change", type=Path, required=True)
    assessing.add_argument(
        "--policy", type=Path, required=True, help="Caller-trusted assurance policy"
    )
    assessing.add_argument("--out", type=Path, required=True)
    assessing.add_argument("--evidence", type=Path)
    assessing.add_argument("--review", type=Path)
    assessing.add_argument("--decisions", type=Path)
    assessing.add_argument("--scope", type=Path, help="Same trusted scope used for the check")
    alloy_install = commands.add_parser(
        "install-alloy", help="Download and checksum-verify optional Alloy 6.2.0"
    )
    alloy_install.add_argument("--destination", type=Path, default=alloy.default_jar().parent)
    modeling = commands.add_parser(
        "alloy-check", help="Run bounded Alloy checks and retain native evidence/JUnit"
    )
    modeling.add_argument("--root", type=Path, default=Path.cwd())
    modeling.add_argument("--manifest", required=True, help="Manifest path relative to root")
    modeling.add_argument("--out", type=Path, required=True, help="New or empty evidence directory")
    modeling.add_argument("--alloy-jar", type=Path, default=alloy.default_jar())
    modeling.add_argument("--java", default="java")
    solving = commands.add_parser(
        "smt-check", help="Check native Z3Py obligations and retain SMT-LIB evidence/JUnit"
    )
    solving.add_argument("--root", type=Path, default=Path.cwd())
    solving.add_argument("--manifest", required=True, help="Manifest path relative to root")
    solving.add_argument("--out", type=Path, required=True, help="New or empty evidence directory")
    reachability = commands.add_parser(
        "chc-check", help="Check unbounded reachability with Z3 Spacer"
    )
    reachability.add_argument("--root", type=Path, default=Path.cwd())
    reachability.add_argument("--manifest", required=True, help="Manifest path relative to root")
    reachability.add_argument(
        "--out", type=Path, required=True, help="New or empty evidence directory"
    )
    impacting = commands.add_parser(
        "impact", help="Compare saved OFT declarations, edges and source-change categories"
    )
    impacting.add_argument("--evidence", type=Path, required=True)
    impacting.add_argument("--format", choices=("text", "json"), default="text")
    impacting.add_argument(
        "--compact",
        action="store_true",
        help="Show counts and bounded gap examples in text; JSON remains complete",
    )
    impacting.add_argument("--oft-jar", type=Path, default=default_jar())
    impacting.add_argument("--java", default="java")
    # [impl->req~ib-python-peer-inspection~1]
    peering = commands.add_parser(
        "peers",
        help="Inspect Python AST structural peers and sibling asymmetries without modifying source",
    )
    peering.add_argument(
        "paths",
        nargs="*",
        help="Repository-relative Python files or directories to inspect (default: .)",
    )
    peering.add_argument("--repo", type=Path, default=Path.cwd())
    peering.add_argument(
        "--focus",
        action="append",
        dest="focus",
        help="Symbol name (method, class, Class.method, or path:Class.method); repeat for multiple",
    )
    peering.add_argument(
        "--max-groups",
        type=int,
        default=14,
        help="Maximum number of peer groups to report (default: 14)",
    )
    peering.add_argument("--format", choices=("text", "json"), default="text")
    peering.add_argument(
        "--compact",
        action="store_true",
        help="Show bounded peer and asymmetry excerpts in text; JSON remains complete",
    )
    guarding = commands.add_parser("guard", help="Check declared requirement and edit preservation")
    guard_commands = guarding.add_subparsers(dest="guard_action", required=True)
    for verb in ("prepare", "check"):
        command = guard_commands.add_parser(verb)
        command.add_argument("--repo", type=Path, default=Path.cwd())
        command.add_argument("--scope", type=Path, help="Original caller-trusted checking scope")
        command.add_argument("--evidence", type=Path, required=True)
        command.add_argument("--oft-jar", type=Path, default=default_jar())
        command.add_argument("--java", default="java")
        command.add_argument("--format", choices=("text", "json"), default="text")
        if verb == "prepare":
            command.add_argument("--base", required=True, help="Caller-selected starting commit")
            command.add_argument("--declaration", type=Path, required=True)
            command.add_argument(
                "--out", type=Path, required=True, help="New directory outside source/evidence"
            )
        else:
            command.add_argument("--plan", type=Path, required=True)
            command.add_argument(
                "--plan-sha256", required=True, help="Digest retained by the caller at prepare time"
            )
            command.add_argument("--candidate", default="worktree")
    explaining = commands.add_parser("explain", help="Explain OFT items using saved check evidence")
    explaining.add_argument(
        "identifiers", nargs="+", help="Complete OFT item IDs, including revisions"
    )
    explaining.add_argument(
        "--compact",
        action="store_true",
        help="Share metadata and deduplicate linked locations (automatic for multiple IDs)",
    )
    explaining.add_argument("--evidence", type=Path, required=True, help="Path to evidence.json")
    explaining.add_argument("--snapshot", choices=("base", "candidate"), default="candidate")
    explaining.add_argument("--format", choices=("text", "json"), default="text")
    explaining.add_argument("--oft-jar", type=Path, default=default_jar())
    explaining.add_argument("--java", default="java")
    reviewing = commands.add_parser(
        "review", help="Resume source-bound review progress; never grants approval"
    )
    review_commands = reviewing.add_subparsers(dest="review_action", required=True)
    starting = review_commands.add_parser(
        "start", help="Freeze changed files and immediate graph neighbors"
    )
    starting.add_argument("--evidence", type=Path, required=True)
    starting.add_argument(
        "--out", type=Path, required=True, help="New worklist directory outside repository/evidence"
    )
    starting.add_argument("--repo", type=Path, default=Path.cwd())
    starting.add_argument(
        "--scope", type=Path, help="Original caller-trusted scope, when supplied to check"
    )
    starting.add_argument("--oft-jar", type=Path, default=default_jar())
    starting.add_argument("--java", default="java")
    starting.add_argument("--format", choices=("text", "json"), default="text")
    for verb in ("next", "status", "record"):
        command = review_commands.add_parser(verb)
        command.add_argument("--worklist", type=Path, required=True)
        command.add_argument(
            "--evidence", type=Path, help="Override location of the same evidence bundle"
        )
        command.add_argument(
            "--repo", type=Path, help="Override checkout location; contents must match"
        )
        command.add_argument("--scope", type=Path, help="Original caller-trusted scope")
        command.add_argument("--format", choices=("text", "json"), default="text")
        if verb == "record":
            command.add_argument("identifier", help="Exact frozen task ID from next/status")
            command.add_argument("--state", choices=sorted(worklist.STATES), required=True)
            command.add_argument(
                "-m", "--message", default="", help="Review note; required for reviewed/deferred"
            )
    install = commands.add_parser("install-oft", help="Download and checksum-verify OFT 4.9.0")
    install.add_argument("--destination", type=Path, default=default_jar().parent)
    recovery = commands.add_parser(
        "recover",
        help="Prepare to document an existing project's requirements and links",
        description=(
            "Save the original source and prepare citation records for documenting existing "
            "requirements and code/test links. A human or agent writes the proposal. "
            "Starts from a clean checkout at HEAD unless --isolated is used."
        ),
    )
    recovery.add_argument(
        "--isolated",
        action="store_true",
        help="Draft separately, leaving the original checkout unchanged",
    )
    recovery.add_argument(
        "--repo", type=Path, help="Source repository (default: current repository)"
    )
    recovery.add_argument(
        "--candidate",
        default="HEAD",
        help="Source version (default: HEAD); other versions require --isolated",
    )
    recovery.add_argument(
        "--input",
        action="append",
        dest="inputs",
        help="Repository-relative path to inspect; repeat for multiple paths (default: .)",
    )
    recovery.add_argument(
        "--out",
        type=Path,
        help="New directory for originals and records (default: tool-managed Git metadata)",
    )
    issue = commands.add_parser(
        "recover-issue", help="Prepare and check a scoped Python proposal in an isolated draft"
    )
    issue.add_argument("--repo", type=Path, default=Path.cwd(), help="Use the committed HEAD")
    issue.add_argument("--out", type=Path, required=True, help="New recovery bundle directory")
    issue.add_argument("--name", required=True, help="Short lowercase requirement name")
    issue.add_argument("--claim", required=True, help="Existing behavior inferred from the sources")
    issue.add_argument("--implementation", required=True, metavar="PATH:LINE")
    issue.add_argument("--test", required=True, metavar="PATH:LINE")
    issue.add_argument("--oft-jar", type=Path, default=default_jar())
    issue.add_argument("--java", default="java")
    issue.add_argument("--run-tests", required=True, nargs=argparse.REMAINDER, metavar="ARG")
    recovering = commands.add_parser(
        "recover-check",
        help="Check proposed requirements, citations, links, and existing tests",
        description=(
            "Check a documentation proposal prepared with recover. Passing checks leave "
            "review pending (exit 4); --preflight skips tests and returns exit 5 when "
            "the other checks pass."
        ),
    )
    target = recovering.add_mutually_exclusive_group()
    target.add_argument(
        "--recovery",
        type=Path,
        help="Directory produced by ib recover (required for a separate draft)",
    )
    target.add_argument(
        "--repo",
        type=Path,
        help="Checkout containing the documentation proposal (default: current repository)",
    )
    recovering.add_argument(
        "--scope",
        type=Path,
        help=f"Proposed scope (workspace default: {DEFAULT_SCOPE_PATH}, then legacy {LEGACY_SCOPE_PATH})",
    )
    recovering.add_argument(
        "--out", type=Path, help="New result directory (default: tool-managed storage)"
    )
    recovering.add_argument("--oft-jar", type=Path, default=default_jar())
    recovering.add_argument("--java", default="java")
    recovering.add_argument(
        "--preflight",
        action="store_true",
        help="Check edits, source citations, and links without tests (exit 5 if these checks pass)",
    )
    checking = commands.add_parser("check", help="Check changes against a Git baseline")
    verifying = commands.add_parser(
        "verify", help="Match saved check results to source contents without rerunning tests"
    )
    for command in (checking, verifying):
        command.add_argument(
            "--repo", type=Path, help="Repository root (default: current repository)"
        )
        command.add_argument(
            "--scope",
            type=Path,
            help=f"Trusted scope JSON (baseline commit default: {DEFAULT_SCOPE_PATH}, then legacy {LEGACY_SCOPE_PATH})",
        )
        command.add_argument(
            "--scope-sha256",
            help="Require the canonical scope digest retained by the caller at acceptance",
        )
        command.add_argument(
            "--base", help="Baseline commit/ref (default: merge base with the default branch)"
        )
        command.add_argument(
            "--candidate", default="worktree", help="Git commit/ref or worktree (default: worktree)"
        )
    checking.add_argument(
        "--out",
        type=Path,
        help="New evidence directory outside target repo (default: fresh temporary directory)",
    )
    checking.add_argument("--oft-jar", type=Path, default=default_jar())
    checking.add_argument("--java", default="java")
    checking.add_argument(
        "--progress",
        action="store_true",
        help="Follow retained test output on stderr while checking",
    )
    verifying.add_argument(
        "--allow-pending-review",
        action="store_true",
        help="Match automated evidence before external review; does not authorize changes",
    )
    verifying.add_argument("--evidence", type=Path, required=True, help="Path to evidence.json")
    return root


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.action == "install-skill":
            from .discovery_client import install_skill

            for path in install_skill(args.agent):
                print(path)
            return 0
        if args.action == "discover":
            from .common import parse_json, read_json
            from .discovery import execute
            from .discovery_client import default_state, list_sessions
            from .discovery_mcp import serve

            args.state = args.state or default_state(args.repo)
            if args.operation in ("list", "serve") and args.input:
                raise CheckError(f"{args.operation} does not accept --input")
            if args.operation == "serve":
                serve(args.repo, args.state)
            elif args.operation == "list":
                print(json.dumps(list_sessions(args.repo, args.state), indent=2))
            else:
                data = read_json(args.input) if args.input else parse_json(sys.stdin.read())
                print(json.dumps(execute(args.repo, args.state, args.operation, data), indent=2))
            return 0
        if args.action == "compare-python":
            from .python_compare import EXIT_CODES as comparison_codes
            from .python_compare import compare_python

            result = compare_python(
                args.repo,
                args.policy,
                args.policy_sha256,
                args.out,
                args.candidate,
                args.replay,
                args.replay_sha256,
            )
            print(json.dumps(result, indent=2))
            return comparison_codes[result["status"]]
        if args.action == "repair":
            from .repair import repair

            result = repair(
                args.repo,
                args.scope,
                args.plan,
                args.plan_sha256,
                args.policy,
                args.policy_sha256,
                args.out,
                args.oft_jar,
                args.java,
            )
            print(json.dumps(result, indent=2))
            return {"passed": 0, "review_required": 4, "rejected": 1, "unresolved": 5}[
                result["status"]
            ]
        if args.action == "assess":
            from .assurance import EXIT_CODES as assessment_codes
            from .assurance import assess_files

            result = assess_files(
                args.repo,
                args.change,
                args.policy,
                args.out,
                evidence_path=args.evidence,
                review_path=args.review,
                decisions_path=args.decisions,
                scope_path=args.scope,
            )
            print(f"{result['status']}: {args.out.resolve() / 'assessment.json'}")
            return assessment_codes[result["status"]]
        if args.action == "guard":
            if args.guard_action == "prepare":
                result = change_guard.prepare(
                    args.evidence,
                    args.declaration,
                    args.out,
                    args.repo,
                    args.base,
                    args.oft_jar,
                    args.java,
                    args.scope,
                )
            else:
                result = change_guard.check(
                    args.evidence,
                    args.plan,
                    args.plan_sha256,
                    args.repo,
                    args.oft_jar,
                    args.java,
                    args.scope,
                    args.candidate,
                )
            print(
                json.dumps(result, indent=2)
                if args.format == "json"
                else change_guard.render(result)
            )
            return 0 if args.guard_action == "prepare" else EXIT_CODES[result["status"]]
        if args.action == "impact":
            result = impact(args.evidence, args.oft_jar, args.java)
            print(
                json.dumps(result, indent=2)
                if args.format == "json"
                else render_impact(result, compact=args.compact)
            )
            return 0
        if args.action == "peers":
            result = analyze_peers(
                args.repo,
                args.paths or None,
                focus=args.focus,
                max_groups=args.max_groups,
            )
            print(
                json.dumps(result, indent=2)
                if args.format == "json"
                else render_peers(result, compact=args.compact)
            )
            return 0
        if args.action == "review":
            if args.review_action == "start":
                result = worklist.start(
                    args.evidence, args.out, args.repo, args.oft_jar, args.java, args.scope
                )
            else:
                options = {
                    "evidence_path": args.evidence,
                    "repo": args.repo,
                    "scope_path": args.scope,
                }
                result = (
                    worklist.record(
                        args.worklist, args.identifier, args.state, args.message, **options
                    )
                    if args.review_action == "record"
                    else worklist.status(args.worklist, **options)
                )
            print(
                json.dumps(result, indent=2)
                if args.format == "json"
                else worklist.render(result, current_only=args.review_action == "next")
            )
            return (
                4
                if args.review_action in {"status", "next"} and result["status"] == "incomplete"
                else 0
            )
        if args.action == "explain":
            compact = args.compact or len(args.identifiers) > 1
            result = (
                explain_many(
                    args.identifiers, args.evidence, args.oft_jar, args.snapshot, args.java
                )
                if compact
                else explain(
                    args.identifiers[0], args.evidence, args.oft_jar, args.snapshot, args.java
                )
            )
            print(
                json.dumps(result, indent=2)
                if args.format == "json"
                else render_context(result)
                if compact
                else render_explanation(result)
            )
            return 0
        if args.action == "install-oft":
            print(install_jar(args.destination))
            return 0
        if args.action == "install-alloy":
            print(alloy.install_jar(args.destination))
            return 0
        if args.action in {"smt-check", "chc-check"}:
            backend = chc if args.action == "chc-check" else smt
            result = backend.check_models(args.root, args.manifest, args.out)
            print(f"{result['status']}: {args.out.resolve() / 'result.json'}")
            for command in result["commands"]:
                print(f"- {command['name']}: {command['outcome']}")
            return {"passed": 0, "failed": 1, "error": 2}[result["status"]]
        if args.action == "alloy-check":
            result = alloy.check_models(
                args.root, args.manifest, args.out, args.alloy_jar, args.java
            )
            print(f"{result['status']}: {args.out.resolve() / 'result.json'}")
            for command in result["commands"]:
                print(f"- {command['name']}: {command['outcome']}")
            return {"passed": 0, "failed": 1, "error": 2}[result["status"]]
        if args.action == "recover-issue":
            result = prepare_issue(
                args.repo,
                args.out.resolve(),
                args.name,
                args.claim,
                args.implementation,
                args.test,
                args.run_tests,
                args.oft_jar,
                args.java,
            )
            print(f"{result['status']}: {result['review']}")
            if "checkpoint" in result:
                print(f"Draft: {result['draft']} (comparison checkpoint {result['checkpoint']})")
            for message in result["diagnostics"][:3]:
                print(f"- {message}")
            return EXIT_CODES[result["status"]]
        if args.action == "recover-check":
            if args.recovery is None:
                repo = args.repo or Path(
                    os.fsdecode(git(Path.cwd(), "rev-parse", "--show-toplevel")).strip()
                )
                args.recovery = active_recovery(repo)
            result = check_recovery(
                args.recovery,
                args.scope,
                args.out,
                args.oft_jar,
                args.java,
                preflight=args.preflight,
            )
            print(f"{result['status']}: {Path(result['output']) / 'recovery-result.json'}")
            print(f"Review summary: {Path(result['output']) / result['summary']}")
            for message in result["diagnostics"]:
                print(f"- {message}")
            for message in result["warnings"]:
                print(f"- {message}")
            if result["status"] == "review_required":
                print(
                    f"Review the {'working-tree changes' if result['mode'] == 'in_place' else 'proposal.patch'}, claims, scope and open issues before accepting the baseline."
                )
            return EXIT_CODES[result["status"]]
        if args.repo is None:
            args.repo = Path(os.fsdecode(git(Path.cwd(), "rev-parse", "--show-toplevel")).strip())
        if args.action == "recover":
            result = prepare(
                args.repo, args.candidate, args.inputs or ["."], args.out, isolated=args.isolated
            )
            bundle = Path(result["bundle"])
            print(f"prepared: {bundle / 'recovery.json'} ({result['mode']})")
            print(f"source: {result['source']['commit']} ({result['source']['sha256']})")
            print(f"Read {bundle / 'instructions.md'}; work in {result['workspace']}")
            if not args.isolated:
                print(
                    f"Record citations in {Path(result['workspace']) / result['claims_path']}; review changes in Git before acceptance."
                )
            return 0
        if args.base is None:
            args.base = default_base(args.repo)
        if args.action == "verify":
            result = verify(
                args.repo,
                args.scope,
                args.base,
                args.candidate,
                args.evidence,
                args.allow_pending_review,
                scope_sha256=args.scope_sha256,
            )
            print(json.dumps(result, indent=2))
            return 0
        if args.out is None:
            if Path(tempfile.gettempdir()).resolve().is_relative_to(args.repo.resolve()):
                raise CheckError(
                    "Temporary directory is inside the repository; supply --out outside it"
                )
            args.out = Path(tempfile.mkdtemp(prefix="ib-evidence-")) / "check"
        with follow_test_log(args.out, sys.stderr if args.progress else None):
            result = check(
                args.repo,
                args.scope,
                args.base,
                args.candidate,
                args.out,
                args.oft_jar,
                args.java,
                scope_sha256=args.scope_sha256,
            )
        print(render_check(result, args.out))
        return EXIT_CODES[result["status"]]
    except (CheckError, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
