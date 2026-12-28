# Handoff — fkill

> Last updated: 2026-12-28

## 1. Overview

`fkill` is a general-purpose Agent Skill (works with Qoder and other Agent Skills-compatible tools) that fights the "AI turns project folders into a junk drawer" problem. `SKILL.md` is the entry point holding the rules and workflow; it is backed by 3 references loaded on demand, 1 read-only audit script, and a bilingual README. The repository root is the skill directory itself and can be cloned to `~/.qoder/skills/fkill` or pushed straight to GitHub.

Design basis: a read-only survey of a real messy multi-project workspace (~50 top-level directories, 19,000+ tracked files, 1GB+ `.git`) distilled into 14 generic anti-pattern categories in `references/anti-patterns.md`. No private project names, server addresses, credentials or other sensitive data from that survey appear in this repo.

All skill content (`SKILL.md`, `references/*.md`) and this handoff doc are written in English; the audit script is ASCII-only. `README.zh-CN.md` is the only Chinese file (the repo ships a bilingual README).

## 2. Directory Layout & Responsibilities

```
fkill/
├── SKILL.md                          # Skill entry: frontmatter + 12 hard rules (R1-R12) + placement table + 5-phase workflow + takeover + exceptions summary
├── README.md                         # English README (GitHub landing page)
├── README.zh-CN.md                   # Chinese README
├── HANDOFF.md                        # This file: handoff & maintenance notes
├── LICENSE                           # MIT License (from GitHub repo initialization)
├── .gitignore                        # Ignores __pycache__, .tmp, .dbg, etc.
├── references/
│   ├── anti-patterns.md              # 14 anti-pattern categories (symptoms / impact / prevention)
│   ├── layout-and-naming.md          # Root allowlist, per-type layout templates, .gitignore baseline, naming rules, README/HANDOFF/debug templates, rename protocol
│   └── workflow-and-exceptions.md    # Detailed workflow, delivery gate, takeover protocol, audit report template, risk levels, safe cleanup order, exception matrix, boundary Q&A
└── scripts/
    └── fkill_audit.py                # Read-only auditor (Python 3 stdlib only, no third-party dependencies)
```

## 3. Design Plan (Implemented)

1. **Survey**: read-only scan of the messy workspace — directory/file/size stats, git tracking and dirty state — extracting every problem type.
2. **Abstract**: turned concrete findings into 14 anti-pattern categories (see anti-patterns.md): root clutter, scratch/baseline dirs, debug logs, redirect accidents, one-off scripts, scattered tests, build sprawl and binaries, third-party/reverse-engineering dumps, naming chaos, committed secrets, missing basics, multi-project single repo, agent behavior anti-patterns, missing delivery gate.
3. **Rule-ify**: distilled 12 hard rules (R1-R12) in SKILL.md, each with executable criteria.
4. **Process-ify**: Phase 0-4 standard workflow + delivery gate checklist + Takeover protocol (read-only audit -> report -> confirmation -> safe-order cleanup -> gradual convergence).
5. **Exception-ify**: dedicated exception matrix (user instructions, existing conventions, ecosystem layouts, deployed paths, third-party code, archive, read-only env, small projects, monorepo, secret leaks, multi-agent collaboration, post-takeover situations, etc.).
6. **Tool-ify**: `scripts/fkill_audit.py` read-only scan with HIGH/MEDIUM/LOW severity report and `--json` output.
7. **Document**: bilingual README; SKILL.md kept short (<500 lines) with one-level-deep references following progressive disclosure.

## 4. Install & Usage

- Install: clone to `~/.qoder/skills/fkill` (personal) or `<project>/.qoder/skills/fkill` (project); Claude Code uses `~/.claude/skills/fkill`. The repo root is the skill directory.
- Trigger: any task creating / moving / renaming / deleting files in a project triggers it automatically; the user can also name fkill explicitly in a prompt.
- Audit script:

```bash
python scripts/fkill_audit.py <path>
python scripts/fkill_audit.py <path> --json --max-examples 5
```

- Verified: Python 3.11 run against this repo (0 findings) and against the real messy workspace (19 categories, including 4 HIGH); the script is strictly read-only.

## 5. Development Conventions & Maintenance Guide

- **Rule changes**: short rules go in `SKILL.md` (R1-R12 / placement table / workflow / exceptions summary); detailed explanations go in the matching `references/*.md`. Avoid duplicating long text; keep "SKILL.md gives criteria, references give details".
- **Adding an anti-pattern**: append a numbered section to `references/anti-patterns.md` (symptoms / impact / prevention); if detectable, add a rule to `scripts/fkill_audit.py` and register it in `CATEGORY_META`.
- **Adding an audit rule**: call `self.note(category, example)` at the right check point in `Auditor` and register severity/title/detail in `CATEGORY_META`. The script must never write to disk.
- **After editing the script**: run it read-only on this repo and on a git-backed test directory, and verify `--json` emits valid JSON.
- **Language policy**: skill content (`SKILL.md`, `references/*.md`) and `HANDOFF.md` must stay in English; `scripts/fkill_audit.py` stays ASCII-only (use `\uXXXX` escapes for non-ASCII regexes). `README.zh-CN.md` is the only Chinese file, kept for the bilingual README.
- **Keep SKILL.md < 500 lines**, all reference links one level deep (direct to files under `references/`).
- **Never write real project names, server addresses, passwords or keys** here: the repo is public.
- Update the change log below after every modification.

## 6. Known Boundaries & Future Work

- The audit script uses heuristic name/path matching and has minor false positives (e.g. third-party docs mentioning password, legitimate `debug/` directories); its report is a review list, not a delete order.
- The script performs no auto-fix / move / delete (by design: cleanup requires user confirmation and the Takeover flow).
- Verification and cleanup rely on manual confirmation; no CI configuration is provided yet.
- Repository: https://github.com/ithuaji233/fskill, MIT license (added during repo initialization).

## 7. Change Log

- 2026-12-28: Initial version v1.0.0 — SKILL.md, 3 references, read-only audit script, bilingual README, handoff doc.
- 2026-12-28: Pushed to https://github.com/ithuaji233/fskill (README install URLs replaced with the real repo URL; kept MIT LICENSE from repo initialization).
- 2026-12-28: Rewrote skill content (`SKILL.md`, all `references/*.md`) fully in English, switched `HANDOFF.md` to English, made the audit script ASCII-only, and removed Chinese examples from the English README.
