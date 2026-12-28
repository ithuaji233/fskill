# fkill

**Project folder hygiene guard for AI coding agents.**

AI agents write code fast — and leave a trail behind: temp and baseline folders, one-off scripts, debug logs, crash dumps, screenshots, stray tests, duplicated build outputs, mystery files at the repository root, nested clones, orphan manifests, version-stacked files (`final2`, `_v9`), stale handoff docs and, worst of all, secrets committed to git. After enough sessions a clean project turns into a junk drawer.

**fkill** stops this at the source: non-negotiable hygiene rules, a placement decision table, a delivery gate for every task, a safe takeover protocol for messy repositories, project-declarable exceptions, and a read-only audit script.

## What fkill does

- **Enforces hard rules (R1-R14)** — root allowlist, placement-first, scratch isolation (`.tmp/`), debug and log zones (`.dbg/`, `logs/`), test placement, no dependencies / build output / heavy assets in git, naming rules, documentation consolidation, zero secrets and zero production data, git boundaries, modularization, *never destroy without consent*, and *leave no trace of the process*.
- **Routes every new file** — a decision table maps each artifact type (source, generated code, tests, test output, scripts, infra, docs, agent rules, data, datasets/models, notebooks, scratch, debug evidence, logs, build output, archive, quarantine) to its proper home.
- **Runs a delivery gate** — a checklist the agent must pass before calling a task done: explainable `git status`, clean roots (repo **and** sub-projects), no leftovers, naming, secrets, lockfiles, nested repos, docs updated, background processes stopped, audit clean.
- **Handles messy takeovers** — read-only audit → frozen baseline → categorized report with a do-not-touch list → risk-classified plan → user-approved cleanup in a safe order, one category per commit. Never deletes or moves blindly.
- **Knows when to yield** — explicit user instructions, existing conventions, ecosystem layouts, deployed paths, third-party / generated / decompiled trees, existing multi-service repos, localized doc names, runtime data, read-only environments, CI, parallel agents and leaked secrets all have explicit exception rules.
- **Lets projects declare their own exceptions** — a committed `.fkillignore` adds root allowlist entries and path exclusions, so a legitimate local convention never turns into permanent audit noise (and real junk can't hide behind it).
- **Ships a read-only auditor** — `scripts/fkill_audit.py` scans any project (or a single sub-project) and reports 32 finding categories by severity without touching a file.

## Anti-patterns covered

The full catalogue (29 categories, with symptoms, impact and prevention) lives in [references/anti-patterns.md](references/anti-patterns.md):

1. Root directory as a dumping ground
2. Leftover scratch / baseline / backup directories
3. Debug artifacts and logs left behind
4. Redirect accidents and junk file names
5. Throwaway scripts everywhere
6. Scattered tests and committed test artifacts
7. Parallel build outputs and committed binaries
8. Vendored third-party sources and reverse-engineering dumps
9. Naming chaos, typos and broken categorization
10. Secrets committed to the repo
11. Missing basics and empty shells
12. Many unrelated projects sharing one git repo
13. Agent behavior anti-patterns (including destructive git shortcuts)
14. No delivery gate
15. Accident names inside the git index (control characters, dangling deletions)
16. Embedded repositories and stray reference clones
17. Orphan manifests and conflicting lockfiles
18. Version-stacked files instead of git history
19. Heavy generated / log / scratch artifacts left on disk
20. Agent and IDE local state mixed into the repo
21. Stale documentation and drifted references
22. Incomplete `.gitignore` producing permanent untracked noise
23. Sub-project roots used as second dumping grounds
24. Credentials and production data inside file content
25. Localized junk names and credential docs (`副本`, `新建文件夹`, `服务器密码`)
26. Scratch hidden behind a leading dot (`.probe.ps1`, `.analysis_out.txt`)
27. A working folder with no git, or a loose wrapper of unrelated projects
28. Oversized entry document acting as a wiki (a 400 KB+ README)
29. Over-broad `.gitignore` rules silently dropping source (`build*/` also matching `builder`, an unanchored `data/` also matching a nested source folder)

## Repository layout

```
fkill/
├── SKILL.md                          # The skill itself (frontmatter + R1-R14 + workflow)
├── README.md                         # This file
├── HANDOFF.md                        # Handoff / maintenance notes
├── LICENSE                           # MIT
├── .gitignore
├── references/
│   ├── anti-patterns.md              # Complete anti-pattern catalogue (29 categories)
│   ├── layout-and-naming.md          # Allowlist policy, .fkillignore, layout templates per
│   │                                 # ecosystem, .gitignore baseline, naming, doc templates,
│   │                                 # rename protocol, platform notes, audit reference
│   └── workflow-and-exceptions.md    # Detailed workflow, delivery gate, takeover protocol,
│                                     # risk levels, cleanup order, report template,
│                                     # exception matrix, boundary Q&A
└── scripts/
    ├── fkill_audit.py                # CLI entry point (read-only auditor)
    ├── fkill_rules.py                # Pattern tables, category metadata, .fkillignore handling
    ├── fkill_scan.py                 # Filesystem scanner
    └── fkill_gitchecks.py            # Git index / repository checks
```

## Installation

`fkill` follows the standard Agent Skill format (`SKILL.md` with `name` / `description` frontmatter), so it works with Qoder and other Agent Skills–compatible tools.

**Qoder — personal skill** (available in every project):

```bash
git clone https://github.com/ithuaji233/fskill ~/.qoder/skills/fkill
```

Windows PowerShell:

```powershell
git clone https://github.com/ithuaji233/fskill "$HOME\.qoder\skills\fkill"
```

**Qoder — project skill** (shared with everyone using the repo):

```bash
git clone https://github.com/ithuaji233/fskill <project>/.qoder/skills/fkill
```

**Claude Code**: clone into `~/.claude/skills/fkill`.

> The repository root *is* the skill folder — `SKILL.md` sits at the top level, so clone/copy it directly into the `skills/` directory.

> **Repo name vs skill name**: the GitHub repository is `fskill`, the skill itself is `fkill` (`name: fkill` in the frontmatter). Clone it into a directory called `fkill` as shown above — agents resolve the skill by its frontmatter name and by the folder name, not by the repository name.

## Usage

Once installed, the skill triggers automatically whenever an agent creates, moves, renames or deletes files in a project. You can also invoke it explicitly:

- `Use fkill to scaffold a new project for an order service.`
- `Use fkill rules to add a refund endpoint to this project.`
- `Audit this repo with fkill before I take it over, and give me a report.`
- `Audit only the payments sub-project with fkill.`
- `Wrap up: check these changes against the fkill delivery gate.`

### Audit script

Requires **Python 3.8+** and `git` on `PATH`; no third-party packages.

```bash
# from inside the skill directory (or this repo)
python scripts/fkill_audit.py <path>

# from anywhere else - the script lives in the SKILL directory, not in the
# project you are auditing, so pass both paths
python ~/.qoder/skills/fkill/scripts/fkill_audit.py /path/to/project
```

```powershell
python "$HOME\.qoder\skills\fkill\scripts\fkill_audit.py" D:\proj --json
python "$HOME\.qoder\skills\fkill\scripts\fkill_audit.py" D:\proj --max-examples 5
python "$HOME\.qoder\skills\fkill\scripts\fkill_audit.py" D:\proj --fail-on high   # CI / delivery gate (exit 1 on HIGH)
```

The script is **read-only** (filesystem + git metadata only: `ls-files`, `status`, `count-objects`, `rev-parse`). It can audit a repo root or a single sub-directory (git checks are scoped automatically), and it never writes, moves or deletes anything. Keep the `scripts/` folder intact — the entry point imports its three sibling modules from its own directory, which is why it runs correctly from any working directory.

Findings by severity:

- **HIGH** — secrets tracked in git, credential literals in tracked text files, secret-like files (in any language, e.g. `服务器密码` / `凭证`; public certs excluded), ignored-but-tracked files, accident/junk names (working tree *or* index, including localized `副本` / `新建文件夹`), missing `.gitignore`
- **MEDIUM** — scratch/backup/debug drawers, root clutter (repo and sub-project roots), temp/log/crash files (including hidden dotfile scratch like `.probe.ps1`), one-off scripts, scattered tests, build sprawl, heavy ignored dirs (caches, build state, virtualenvs, local model copies), binaries/archives/databases outside data zones, large tracked files, embedded repos, tracked junk, huge `.git`
- **LOW** — zero-byte leftovers, doc sprawl and near-duplicates (including oversized entry docs), stale doc references (git or no git), directory naming, lockfile conflicts, orphan manifests, OS junk, escaping symlinks, incomplete `.gitignore`, case collisions, multi-project workspace, project roots missing README/HANDOFF, dirty tree, no-git folder (`no_vcs`, filesystem checks only)

### Project exceptions: `.fkillignore`

Legitimate local conventions are declared, not argued about:

```gitignore
# ops still deploys from this legacy guide
@allow-root DEPLOY_GUIDE.md
# retained upstream reference tree, handled as a whole
vendor-ref/
```

Never use it to hide scratch, logs, build output, secrets or accident files — every entry gets a comment explaining why it exists.

## How it works

`SKILL.md` stays short and is loaded on demand; deeper material is one hop away:

| When you need… | Read |
|---|---|
| Hard rules, decision table, workflow, delivery gate | [SKILL.md](SKILL.md) |
| All known anti-patterns with symptoms and fixes | [references/anti-patterns.md](references/anti-patterns.md) |
| Allowlist policy, `.fkillignore`, layout templates, `.gitignore` baseline, naming, templates, platform notes | [references/layout-and-naming.md](references/layout-and-naming.md) |
| Takeover protocol, safe cleanup order, risk levels, report template, exception matrix, Q&A | [references/workflow-and-exceptions.md](references/workflow-and-exceptions.md) |
| Automated read-only audit | `python <skill-dir>/scripts/fkill_audit.py <path>` (`<skill-dir>` = where fkill is installed) |

Core workflow for every task: **Survey (project root vs repo root, HANDOFF / README / git status / conventions) → Plan placement → Implement (no destructive shortcuts) → Delivery gate → Update HANDOFF**.

## Exceptions & boundaries

fkill is strict by default and sensible in practice. Default rules are overridden by:

- explicit user instructions
- existing conventions of the project being maintained
- ecosystem / framework layouts (Go, Rust, Flutter, Android, iOS, Django, Rails, Laravel, Next.js, Unity, LaTeX, …)
- deployed runtime paths — never moved without updating nginx / pm2 / systemd / docker / cron / CI references, symlinks and docs
- third-party, generated or decompiled code — handled as a whole, never reorganized internally
- existing multi-service repos — governed (workspace index, per-project docs), not force-split mid-task
- localized or legacy document names — kept, linked from README, declared in `.fkillignore`
- consolidated `archive/` directories, retained `.dbg/` evidence, runtime data and heavy local artifacts
- read-only environments, locked files, CI, tiny script projects, docs-only repos and explicit monorepos
- leaked secrets — report paths and risk only; rotate first, purge history with approval

See the full matrix in [references/workflow-and-exceptions.md](references/workflow-and-exceptions.md).

## Design principles

- **Root is a living room, not a warehouse** — only entry-level files belong there, in every project root.
- **Decide placement before creating a file** — no "dump it at root and tidy later".
- **Scratch is disposable** — one gitignored `.tmp/`, cleaned after use; use git (not tree copies) for baselines.
- **Ignored is not free** — build output, logs and scratch still cost disk, sync and backup; prune them.
- **Never destroy without consent** — audits are read-only, cleanup is planned and quarantined, risky steps need approval, and destructive git commands are off-limits.
- **Old code may stay messy; new code must be clean** — gradual convergence beats big-bang rewrites.
- **Read before you touch** — check the handoff doc first and verify its paths and commands still hold.
- **Report, don't hide** — every finding is a review list, and every exception is declared in writing.

## Contributing

Issues and pull requests are welcome. When proposing a new rule or anti-pattern, keep it generic (not tied to one project, no real project names or credentials) and add it to `SKILL.md` (short rule) plus the relevant `references/` file (details); add a detection rule to `scripts/fkill_rules.py` + the scanner when it is automatable. Keep `SKILL.md` under 500 lines, all reference links one level deep, and the skill content in English.

## License

MIT — see [LICENSE](LICENSE).
