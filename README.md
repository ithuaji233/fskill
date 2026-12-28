# fkill

**Project folder hygiene guard for AI coding agents.**

English | [简体中文](README.zh-CN.md)

AI agents write code fast — and leave a trail behind: temp folders, one-off scripts, debug logs, screenshots, stray tests, duplicated build outputs, mystery files at the repository root and, worst of all, secrets committed to git. After enough sessions a clean project turns into a junk drawer.

**fkill** is an Agent Skill that stops this at the source: non-negotiable directory hygiene rules, a placement decision table, a delivery gate for every task, a safe takeover protocol for messy repositories, and a read-only audit script.

## What fkill does

- **Enforces hard rules** — root-directory allowlist, scratch isolation (`.tmp/` / `.dbg/`), logs location, test placement, no build artifacts or dependencies in git, no secrets in repo, naming rules, git boundaries.
- **Routes every new file** — a decision table maps each artifact type (source, test, script, doc, config, data, scratch, debug evidence, output) to its proper directory.
- **Runs a delivery gate** — a checklist the agent must pass before calling any task done (git status, root cleanliness, stray files, naming, secrets, docs update).
- **Handles messy takeovers** — read-only audit → categorized report → risk-classified cleanup plan → user-approved cleanup in a safe order. Never deletes or moves blindly.
- **Knows when to yield** — existing project conventions, deployed paths (nginx / pm2 / systemd / docker), ecosystem layouts, vendored code, user instructions, leaked secrets and read-only environments are all covered by explicit exceptions.
- **Ships a read-only auditor** — `scripts/fkill_audit.py` scans any project and reports problems by severity without touching a single file.

## Anti-patterns covered

The full catalogue lives in [references/anti-patterns.md](references/anti-patterns.md). Summary:

1. Root directory used as a dumping ground (one-off scripts, orphan manifests, screenshots, sample data, scattered docs)
2. Scratch / baseline / backup directories left behind (`.tmp_xxx/`, `*_baseline/`, `*_clean/`, full-tree copies)
3. Debug artifacts and logs left in the repo (`.dbg/*.env`, `run_*.log`, `.sqlite`, ndjson dumps)
4. Redirect accidents and junk file names (`8888`, `=`, `{`, `New Text Document.txt`, `foo..md`)
5. Throwaway scripts everywhere (`_xxx_diff9a_run.py`, `check_*.js`, `get_token.js`)
6. Scattered tests and committed test artifacts (selenium profiles, screenshots, orphan `tests/` drawer)
7. Parallel build outputs and committed binaries (`build1/ build2/`, `exe1-locked/`, `*.obj`, `*.zip`)
8. Vendored third-party sources and reverse-engineering dumps inside the repo
9. Naming chaos (typos like `runnnerctrlvue`, mixed casing, numeric / CJK / catch-all directories, `sql.md` + `sql2.md`)
10. Secrets committed to the repo (`passwords.md`, tracked `.env*`, `*.pem`, token files, ignored-but-tracked files)
11. Missing basics and empty shells (no README / `.gitignore` / handoff, placeholder dirs mixed with live projects)
12. Many unrelated projects sharing one git repo with no workspace structure
13. Agent behavior anti-patterns (defaulting to root, copying trees for baselines, `final2` naming, unapproved moves)
14. No delivery gate (hundreds of unexplained dirty changes, stale handoff docs)

## Repository layout

```
fkill/
├── SKILL.md                          # The skill itself (frontmatter + rules + workflow)
├── README.md                         # English README
├── README.zh-CN.md                   # Chinese README
├── HANDOFF.md                        # Handoff / maintenance notes (English)
├── references/
│   ├── anti-patterns.md              # Complete anti-pattern catalogue
│   ├── layout-and-naming.md          # Layout templates, naming rules, .gitignore baseline, doc templates
│   └── workflow-and-exceptions.md    # Takeover protocol, cleanup order, audit report template, exception matrix
└── scripts/
    └── fkill_audit.py                # Read-only hygiene auditor (Python 3, stdlib only)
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

## Usage

Once installed, the skill triggers automatically whenever an agent creates, moves, renames or deletes files in a project. You can also invoke it explicitly:

- `Use fkill to scaffold a new project for an order service.`
- `Use fkill rules to add a refund endpoint to this project.`
- `Audit this repo with fkill before I take it over, and give me a report.`
- `Wrap up: check these changes against the fkill delivery gate.`

### Audit script

```bash
python scripts/fkill_audit.py <path>
python scripts/fkill_audit.py <path> --json
python scripts/fkill_audit.py <path> --max-examples 5
```

The script is **read-only** (filesystem + git metadata only). It reports findings grouped by severity:

- **HIGH** — secrets tracked in git, ignored-but-tracked files, secret-like files, accident names, missing `.gitignore`
- **MEDIUM** — junk dirs, root clutter, temp/log files, one-off scripts, scattered tests, build sprawl, binaries, tracked junk, huge `.git`
- **LOW** — zero-byte leftovers, doc sprawl / near-duplicates, directory naming, multi-project workspace without per-project docs, dirty tree

## How it works

`SKILL.md` stays short and loaded on demand; deeper material is one hop away:

| When you need… | Read |
|---|---|
| Hard rules, decision table, workflow, delivery gate | [SKILL.md](SKILL.md) |
| All known anti-patterns with symptoms and fixes | [references/anti-patterns.md](references/anti-patterns.md) |
| Layout templates, `.gitignore` baseline, naming, README / HANDOFF templates | [references/layout-and-naming.md](references/layout-and-naming.md) |
| Takeover protocol, safe cleanup order, report template, exception matrix | [references/workflow-and-exceptions.md](references/workflow-and-exceptions.md) |
| Automated read-only audit | `python scripts/fkill_audit.py <path>` |

Core workflow for every task: **Survey (read HANDOFF / README / git status) → Plan placement → Implement → Delivery gate → Update HANDOFF**.

## Exceptions & boundaries

fkill is designed to be strict by default and sensible in practice. Default rules are overridden by:

- explicit user instructions
- existing conventions of the project being maintained
- ecosystem / framework layouts (Go, Flutter, Android, Django, Next.js, …)
- deployed runtime paths — never move without updating nginx / pm2 / systemd / docker / cron references and docs
- third-party, generated or decompiled code — handled as a whole, never reorganized internally
- consolidated `archive/` / `legacy/` directories, retained `.dbg/` evidence, read-only environments, tiny script projects and explicit monorepos

See the full matrix in [references/workflow-and-exceptions.md](references/workflow-and-exceptions.md).

## Design principles

- **Root is a living room, not a warehouse** — only entry-level files belong there.
- **Decide placement before creating a file** — no "dump it at root and tidy later".
- **Scratch is disposable** — one gitignored `.tmp/`, cleaned after use; use git (not tree copies) for baselines.
- **Never destroy without consent** — audits are read-only, cleanup is planned, risky steps need approval.
- **Old code may stay messy; new code must be clean** — gradual convergence beats big-bang rewrites.
- **Read before you touch** — check the handoff doc first and verify its paths still hold.

## Contributing

Issues and pull requests are welcome. When proposing a new rule or anti-pattern, keep it generic (not tied to one project) and add it to `SKILL.md` (short rule) plus the relevant `references/` file (details). Keep `SKILL.md` under 500 lines and all reference links one level deep.
