<div align="center">

# fskill

**Project folder hygiene guard for AI coding agents.**

Non-negotiable placement rules, a delivery gate, a safe takeover protocol for messy repos,
and a read-only auditor — so an AI-assisted project stops turning into a junk drawer.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)](#)
[![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen)](#)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-8A2BE2)](SKILL.md)
[![Audit mode: read-only](https://img.shields.io/badge/audit-read--only-2E8B57)](#)
[![Hard rules: 14](https://img.shields.io/badge/hard%20rules-14-orange)](SKILL.md)
[![Anti-patterns: 29](https://img.shields.io/badge/anti--patterns-29-red)](references/anti-patterns.md)
[![Finding categories: 32](https://img.shields.io/badge/finding%20categories-32-yellowgreen)](#)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-informational)](#)
[![Last commit](https://img.shields.io/github/last-commit/ithuaji233/fskill)](https://github.com/ithuaji233/fskill/commits/main)
[![Repo size](https://img.shields.io/github/repo-size/ithuaji233/fskill)](https://github.com/ithuaji233/fskill)
[![Stars](https://img.shields.io/github/stars/ithuaji233/fskill)](https://github.com/ithuaji233/fskill/stargazers)

**English** | [简体中文](README.zh-CN.md)

</div>

---

## The problem

AI agents write code fast — and leave a trail behind.

```
your-project/                      your-project/
├── app.py                         ├── README.md
├── check_thing.py                 ├── HANDOFF.md
├── check_thing2.py                ├── .gitignore
├── check_thing_final.py           ├── .env.example
├── test_real.py                   ├── src/
├── New Text Document.txt          │   └── generated/
├── 8888                           ├── tests/
├── error_screenshot.png           ├── scripts/
├── server-passwords.md            ├── docs/
├── .env.production                │   └── debug/
├── .probe.ps1                     ├── infra/
├── build/  build1/  build2/       └── dist/          (gitignored, one canonical dir)
├── dist_legacy/  dist_legacy_tk/
├── node_modules/   (committed)    BEFORE  ->  23 findings, 5 of them HIGH
├── .tmp_parity_baseline/          AFTER   ->  0 findings, --fail-on high exits 0
├── 项目 - 副本/
├── logs/run.err.log  nohup.out
└── README.md  readme.md  Readme.md
```

Every one of those lines is a real pattern found in read-only surveys of AI-assisted
workspaces: a multi-service repo with ~50 top-level directories, 19,000 tracked files,
a 1 GB `.git`, tens of GB of residue, and 212 files that were *ignored but still tracked*.

## What fskill does

| | |
|---|---|
| **14 hard rules (R1-R14)** | Root allowlist, placement-first, scratch isolation, debug/log zones, test placement, nothing generated or heavy in git, naming, doc consolidation, zero secrets, git boundaries, modularization, *never destroy without consent*, *leave no trace of the process* |
| **Placement decision table** | Every artifact type — source, generated code, tests, test output, scripts, infra, docs, agent rules, datasets, notebooks, scratch, debug evidence, logs, build output, archive, quarantine — mapped to its proper home |
| **5-phase workflow** | Survey → plan placement → execute → **delivery gate** → handoff. The gate is a checklist the agent must pass before calling a task done |
| **Takeover protocol** | Read-only audit → frozen baseline → categorized report with a do-not-touch list → risk-classified plan → user-approved cleanup in a safe order, one category per commit. Never deletes or moves blindly |
| **Read-only auditor** | 32 finding categories across 3 severities, sub-directory scoping, `.fskillignore` exceptions, `--json`, `--fail-on` for CI. Never writes, moves or deletes a byte |
| **Knows when to yield** | Explicit user instructions, existing conventions, ecosystem layouts, deployed paths, third-party / generated / decompiled trees, multi-service repos, localized doc names, runtime data, read-only environments, CI, parallel agents and leaked secrets all have written exceptions |
| **Language-aware** | Catches localized junk and credential names (`副本`, `新建文件夹`, `服务器密码`, `凭证`) and hidden dotfile scratch (`.probe.ps1`), while a public `cert.pem` is *not* mistaken for a private key |

## Quick start

**Install as an agent skill** — the repository root *is* the skill folder:

```bash
git clone https://github.com/ithuaji233/fskill ~/.qoder/skills/fskill     # Qoder, personal
git clone https://github.com/ithuaji233/fskill <project>/.qoder/skills/fskill  # Qoder, per-project
git clone https://github.com/ithuaji233/fskill ~/.claude/skills/fskill     # Claude Code
```

```powershell
git clone https://github.com/ithuaji233/fskill "$HOME\.qoder\skills\fskill"
```

Once installed it triggers automatically whenever an agent creates, moves, renames or
deletes files — or invoke it explicitly: *"Use fskill to scaffold a new order service"*,
*"Audit this repo with fskill before I take it over"*, *"Wrap up: check these changes
against the fskill delivery gate."*

**Run the auditor** (Python 3.8+, `git` on `PATH`, no third-party packages):

```bash
python <skill-dir>/scripts/fskill_audit.py <path>                 # human-readable report
python <skill-dir>/scripts/fskill_audit.py <path> --json          # machine-readable
python <skill-dir>/scripts/fskill_audit.py <path> --max-examples 5
python <skill-dir>/scripts/fskill_audit.py <path> --fail-on high  # CI / delivery gate: exit 1 on HIGH
```

```powershell
python "$HOME\.qoder\skills\fskill\scripts\fskill_audit.py" D:\proj --fail-on high
```

The script lives in the **skill** directory, not in the project being audited — pass both
paths. Keep the `scripts/` folder intact: the entry point imports its three sibling modules
from its own directory, which is why it runs from any working directory.

### Sample output

```text
fskill audit v1.5.0 - /srv/legacy-workspace
Scanned 1,204 directories, 19,318 files (dependencies / generated / scratch dirs skipped).
Git repo detected (.git = 1.1GB).
Ignored/generated directories on disk: 15.4GB.
Findings: 14 categories (HIGH 5 | MEDIUM 6 | LOW 3)

[HIGH] Secret-like files tracked by git (25)
  Credentials must never live in git. Report paths, rotate keys, purge history.
  - .env.production
  - docs/server-passwords.md
  ... and 23 more

[HIGH] Files tracked by git despite being ignored (212)
  .gitignore does not apply to tracked files. Use: git rm -r --cached <path>
  - .dbg/session-01.ndjson
  ... and 210 more

[MEDIUM] Multiple parallel build / output directories (4)
  Keep one canonical gitignored output directory; use flags instead of copies.
  - ./{build, build1, build2, dist_legacy}

[MEDIUM] Generated / cached / scratch / data directories eating large disk space (9)
  Ignored is not free: prune build output, caches, logs, scratch and local model copies.
  - .tmp_parity_baseline/ = 104.2MB  (scratch / backup)
  ... and 8 more
```

Findings by severity:

- **HIGH** — secrets tracked in git, credential literals in tracked text, secret-like files (any language), ignored-but-tracked files, accident/junk names in the working tree *or* the index, missing `.gitignore`
- **MEDIUM** — scratch/backup/debug drawers, root clutter (repo **and** sub-project roots), temp/log/crash files, one-off scripts, scattered tests, build sprawl, heavy ignored dirs, binaries outside data zones, large tracked files, embedded repos, tracked junk, huge `.git`
- **LOW** — zero-byte leftovers, doc sprawl and near-duplicates, oversized entry docs, stale doc references (git or no git), directory naming, lockfile conflicts, orphan manifests, OS junk, escaping symlinks, incomplete `.gitignore`, case collisions, multi-project workspace, project roots missing README/HANDOFF, dirty tree, `no_vcs`

## The 14 hard rules

| # | Rule | In one line |
|---|---|---|
| R1 | Root allowlist | The root holds entry docs, manifests and build configs — nothing else |
| R2 | Placement first | Decide which directory owns a file *before* writing it |
| R3 | Isolate scratch | Experiments and baselines go in gitignored `.tmp/`; use git, not tree copies |
| R4 | Debug & log zones | Evidence in `.dbg/`, logs in `logs/`, conclusions written as docs/debug records |
| R5 | Tests go home | Real tests in `tests/`; one-off verification scripts are deleted or promoted |
| R6 | Nothing generated in git | Dependencies, build output, binaries, weights and vendored trees stay out |
| R7 | Naming | Names describe content; no `final2`, `_v9`, `copy`, `副本`, no scratch disguised as a dotfile |
| R8 | Zero accident files | Zero-byte and junk-named leftovers die immediately — in the tree *and* the index |
| R9 | Consolidate docs | One README, one HANDOFF, topic docs in `docs/`; no near-duplicates, no wiki-sized entry doc |
| R10 | Zero secrets | No passwords, keys, tokens, `.env`, production data or real-user screenshots — in any language |
| R11 | Git boundaries | One repo = one project; `.gitignore` before junk exists; no rule so wide it swallows source |
| R12 | Modularize | Split oversized files; group by responsibility; never drop a module at the root |
| R13 | Never destroy without consent | No `git clean -fdx`, no `reset --hard`, no silent deletes — quarantine and ask |
| R14 | Leave no trace | Stop the servers, delete the temp files, report what you cannot remove, update HANDOFF |

Full text in [SKILL.md](SKILL.md).

## Anti-patterns covered

<details>
<summary><b>29 categories, distilled from real AI-assisted workspaces</b></summary>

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

Each with symptoms, impact and prevention: [references/anti-patterns.md](references/anti-patterns.md)

</details>

## Project-declared exceptions: `.fskillignore`

Legitimate local conventions are declared, not argued about:

```gitignore
# ops still deploys from this legacy guide
@allow-root DEPLOY_GUIDE.md
# retained upstream reference tree, handled as a whole
vendor-ref/
```

`@allow-root <glob>` extends the root allowlist; plain patterns exclude paths; `!pattern`
re-includes (last match wins); `dir/` is directory-only. Every entry gets a comment saying
why it exists — never use it to hide scratch, logs, build output, secrets or accident files.

## Repository layout

```
fskill/
├── SKILL.md                          # The skill itself: frontmatter + R1-R14 + workflow
├── README.md                         # This file (English)
├── README.zh-CN.md                   # 简体中文
├── HANDOFF.md                        # Handoff / maintenance notes
├── LICENSE                           # MIT
├── .gitignore
├── references/
│   ├── anti-patterns.md              # Complete catalogue (29 categories)
│   ├── layout-and-naming.md          # Allowlist policy, .fskillignore, layout templates per
│   │                                 # ecosystem, .gitignore baseline, naming, doc templates,
│   │                                 # rename protocol, platform notes, audit reference
│   └── workflow-and-exceptions.md    # Detailed workflow, delivery gate, takeover protocol,
│                                     # risk levels, cleanup order, report template,
│                                     # exception matrix, boundary Q&A
└── scripts/
    ├── fskill_audit.py               # CLI entry point (read-only auditor) — run this
    ├── fskill_rules.py               # Pattern tables, category metadata, .fskillignore
    ├── fskill_scan.py                # Filesystem scanner
    └── fskill_gitchecks.py           # Git index / repository checks
```

## Where to read next

| When you need… | Read |
|---|---|
| Hard rules, decision table, workflow, delivery gate | [SKILL.md](SKILL.md) |
| All known anti-patterns with symptoms and fixes | [references/anti-patterns.md](references/anti-patterns.md) |
| Allowlist policy, `.fskillignore`, layout templates, `.gitignore` baseline, naming, doc templates, platform notes | [references/layout-and-naming.md](references/layout-and-naming.md) |
| Takeover protocol, safe cleanup order, risk levels, report template, exception matrix, Q&A | [references/workflow-and-exceptions.md](references/workflow-and-exceptions.md) |
| Handoff, maintenance guide, verification status, known boundaries | [HANDOFF.md](HANDOFF.md) |

Core workflow for every task: **Survey** (project root vs repo root, HANDOFF / README /
`git status` / conventions) → **Plan placement** → **Implement** (no destructive shortcuts)
→ **Delivery gate** → **Update HANDOFF**.

## Design principles

- **The root is a living room, not a warehouse** — only entry-level files belong there, in every project root.
- **Decide placement before creating a file** — no "dump it at root and tidy later".
- **Scratch is disposable** — one gitignored `.tmp/`, cleaned after use; use git (not tree copies) for baselines.
- **Ignored is not free** — build output, caches, logs and scratch still cost disk, sync and backup; prune them.
- **An over-broad ignore rule is worse than a missing one** — a missing rule makes noise, a wide one silently loses source.
- **Never destroy without consent** — audits are read-only, cleanup is planned and quarantined, destructive git commands are off-limits.
- **Old code may stay messy; new code must be clean** — gradual convergence beats big-bang rewrites.
- **Read before you touch** — check the handoff doc first and verify its paths and commands still hold.
- **Report, don't hide** — every finding is a review list, and every exception is declared in writing.

## Contributing

Issues and pull requests are welcome. When proposing a new rule or anti-pattern, keep it
generic (not tied to one project, no real project names or credentials) and add it to
[SKILL.md](SKILL.md) as a short rule plus the relevant file under `references/` for details;
add a detection rule to `scripts/fskill_rules.py` and the scanner when it is automatable.
Keep `SKILL.md` under 500 lines, reference links one level deep, and the skill content in
English (the README is bilingual).

## License

MIT — see [LICENSE](LICENSE).
