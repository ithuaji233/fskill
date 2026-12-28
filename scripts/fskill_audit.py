#!/usr/bin/env python3
"""fskill_audit.py - read-only project folder hygiene auditor for the fskill skill.

Usage:
    python scripts/fskill_audit.py [path] [--json] [--max-examples N] [--fail-on LEVEL]

The script only reads the filesystem and git metadata. It never modifies,
moves or deletes anything. Exit code is 0 unless --fail-on is triggered
(2 when the target path is not a directory).

Optional project config: a `.fskillignore` file in the audited root.

    # comment                       -> ignored line
    docs/legacy/**                  -> exclude this path from all findings
    !docs/legacy/keep.md            -> re-include (last match wins)
    @allow-root DEPLOY.md           -> extra file name allowed in a project root

Modules:
    fskill_rules.py      pattern tables, category metadata, helpers, .fskillignore
    fskill_scan.py       filesystem scanner (Auditor)
    fskill_gitchecks.py  git index / repository checks (mixin used by Auditor)
"""

from __future__ import annotations

import argparse
import json
import os
import sys

from fskill_rules import FAIL_RANK, SEV_RANK, VERSION, human_size
from fskill_scan import Auditor


def render_text(root: str, stats: dict, findings: list) -> str:
    summary = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
    for f in findings:
        summary[f["severity"]] = summary.get(f["severity"], 0) + 1

    lines = [
        f"fskill audit v{VERSION} - {root}",
        f"Scanned {stats.get('dirs', 0)} directories, {stats.get('files', 0)} files "
        f"(dependencies / generated / scratch dirs skipped).",
    ]
    if stats.get("scoped"):
        lines.append(f"Note: target is a subdirectory of the git repo at {stats.get('repo_root')} "
                     f"(git checks scoped to the target).")
    if stats.get("git_size") is not None:
        lines.append(f"Git repo detected (.git = {human_size(stats['git_size'])}).")
    if stats.get("heavy_bytes"):
        lines.append(f"Ignored/generated directories on disk: {human_size(stats['heavy_bytes'])}.")
    if stats.get("monorepo"):
        lines.append("Explicit workspace/monorepo manifest detected.")
    lines.append(
        f"Findings: {len(findings)} categories "
        f"(HIGH {summary['HIGH']} | MEDIUM {summary['MEDIUM']} | LOW {summary['LOW']})"
    )
    lines.append("")

    if not findings:
        lines.append("No hygiene issues detected.")
        return "\n".join(lines)

    for f in findings:
        lines.append(f"[{f['severity']}] {f['title']} ({f['count']})")
        if f["detail"]:
            lines.append(f"  {f['detail']}")
        for ex in f["examples"]:
            lines.append(f"  - {ex}")
        if f["count"] > len(f["examples"]):
            lines.append(f"  ... and {f['count'] - len(f['examples'])} more")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def run_audit(root: str, max_examples: int) -> Auditor:
    auditor = Auditor(root, max_examples)
    auditor.load_config()
    auditor.detect_repo()
    auditor.git_prepare()
    auditor.walk()
    auditor.check_docs()
    auditor.check_structure()
    auditor.check_git()
    return auditor


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="fskill audit - read-only project folder hygiene auditor.")
    parser.add_argument("path", nargs="?", default=".", help="project directory to audit (default: .)")
    parser.add_argument("--json", action="store_true", help="output machine-readable JSON")
    parser.add_argument("--max-examples", type=int, default=8, help="max examples per finding (default: 8)")
    parser.add_argument("--fail-on", choices=["never", "high", "medium", "low"], default="never",
                        help="exit 1 when findings at this severity or worse exist (default: never)")
    args = parser.parse_args(argv)

    root = os.path.abspath(args.path)
    if not os.path.isdir(root):
        print(f"fskill audit: not a directory: {root}", file=sys.stderr)
        return 2

    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(errors="replace")
        except Exception:
            pass

    auditor = run_audit(root, max(1, args.max_examples))
    findings = auditor.findings()

    if args.json:
        payload = {
            "tool": "fskill_audit",
            "version": VERSION,
            "root": root,
            "stats": auditor.stats,
            "config": {"loaded": auditor.config.loaded,
                       "ignore_rules": auditor.config.counts[0],
                       "root_allowlist_extra": auditor.config.counts[1]},
            "findings": findings,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        if auditor.config.loaded:
            rules, extra = auditor.config.counts
            print(f"# .fskillignore loaded ({rules} ignore rules, {extra} root allowlist entries)")
        print(render_text(root, auditor.stats, findings), end="")

    if args.fail_on != "never":
        threshold = FAIL_RANK[args.fail_on]
        if any(SEV_RANK.get(f["severity"], 9) <= threshold for f in findings):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
