# Workflow, Takeover & Exceptions

This file expands SKILL.md: detailed standard workflow, delivery gate, full takeover protocol for messy projects, safe cleanup order, audit report template, and the exception handling matrix.

---

## 1. Standard Workflow in Detail

### Phase 0 Survey

```bash
pwd && ls -la                 # top-level layout and hidden files
git status --short            # uncommitted changes (skip if not a git repo)
git log --oneline -5          # recent commits for context
```

Read order: `HANDOFF.md` -> `README.md` -> dependency manifests (`package.json` / `pyproject.toml` / `go.mod` / `pubspec.yaml`) -> `.gitignore`.

Determine:
- Project type and ecosystem -> pick the layout template (see layout-and-naming.md)
- Existing conventions (directory names, naming style, script locations) -> record and follow them
- Whether `.tmp/`, `.dbg/`, `logs/` and their ignore rules already exist

### Phase 1 Plan Placement

Before writing code, list each new file and its destination:

```
Add:
  src/orders/refund.js          business logic
  tests/orders/refund.test.js   unit tests
  scripts/backfill-refund.js    one-off backfill (kept)
  .tmp/probe.sql                temporary probe (delete after use)
Docs:
  HANDOFF.md change log +1
```

Confirm `.gitignore` covers `.tmp/`, `.dbg/`, `logs/`, build output, dependencies and `.env`; add missing entries first.

### Phase 2 Execute

- Write files strictly to planned paths.
- For experiments / comparisons: write to `.tmp/`; for tree-level comparison use `git stash`, `git worktree add .tmp/worktree HEAD`, temp branches or `git diff` — **never copy the project tree**.
- Verify redirect targets before running commands (`>` target is not a directory, variables not empty so nothing lands in a junk file).
- Do not touch unrelated files or reformat unrelated code.

### Phase 3 Delivery Gate

Check every item; the task is not done until all pass:

- [ ] Every change / addition / deletion in `git status` is explainable
- [ ] No accident files (zero-byte junk names, command-fragment filenames) and no temporary screenshots
- [ ] No new files at the root outside the allowlist
- [ ] `.tmp/` is cleaned up (or only user-approved content remains, gitignored)
- [ ] No leftover `.tmp_*/`, `*_baseline/`, `*_clean/`, `*_backup*` directories
- [ ] No `*.log`, `*.err.txt`, `*.out.txt` left in source / root directories
- [ ] One-off verification scripts deleted or moved into `scripts/` (with purpose comment)
- [ ] Tests live in `tests/` (or ecosystem convention); test artifacts not committed
- [ ] New file names comply; no `2` / `final` / `v2` / `copy` / `(1)` / junk names
- [ ] No passwords / keys / `.env` / private keys written into any file or commit
- [ ] Dependency dirs, build output, binaries, large files not committed
- [ ] `HANDOFF.md` updated; README synced if usage changed
- [ ] Run `python scripts/fkill_audit.py .`: no new HIGH findings

### Phase 4 Handoff

- Update `HANDOFF.md`: directory changes, new commands, new conventions, open items.
- In delivery notes list: locations and retention periods of kept debug material, known unresolved issues.

---

## 2. Taking Over a Messy Project (Takeover Protocol)

**Principles**: read-only first, then report, then act; no deletion, move or rename without confirmation; slow is fine, chaos is not; the old structure may stay messy for now, new code must be clean.

### Step 1 Read-Only Survey

```bash
git status --short | wc -l         # PowerShell: (git status --short).Count
git ls-files | wc -l
du -sh .git                        # PowerShell: measure the .git directory
python scripts/fkill_audit.py .
```

Also read every handoff / deployment / readme doc at the root to learn which paths are live (pm2 / nginx / systemd / docker / cron / external links).

### Step 2 Produce the Audit Report

Output the following to the user, **do not start cleaning directly**:

```markdown
# Project Hygiene Audit — <project / directory> (<date>)

## Overview
- Top-level dirs: N | Tracked files: N | Uncommitted changes: N
- .git size: N MB | README: yes/no | HANDOFF: yes/no | .gitignore: yes/no
- Sub-projects in repo: N (monorepo: yes/no)

## Findings (by severity)

### HIGH (secrets / size / data risk)
1. [Secret file] path -- tracked by git (recommend: rotate + purge history)
2. [Ignored but tracked] path list -- .gitignore rules ineffective
3. [Committed generated / dependency / binary files] paths and sizes
4. [Leftover scratch dirs] paths, file counts, sizes

### MEDIUM (structural mess)
1. [Root clutter] N files, mainly: ...
2. [Scattered / duplicate docs] list and merge suggestions
3. [Scattered tests / one-off scripts] counts and distribution
4. [Naming issues] typo dirs, numeric / non-ASCII category dirs

### LOW (convention improvements)
1. Sub-projects missing README / HANDOFF
2. Empty shells / probably abandoned dirs

## Do-not-touch (and why)
- e.g. path xxx is referenced by nginx / pm2; yyy is third-party source, leave internals alone

## Cleanup Plan (pending user confirmation)
| Phase | Action | Risk | Needs confirmation |
|---|---|---|---|
| 1 | Add .gitignore rules | none | no |
| 2 | git rm --cached to untrack junk | low (local files kept) | yes |
| 3 | Delete generated / scratch copies | medium (irreversible, back up first) | yes |
| 4 | Archive / delete one-off scripts | medium | yes |
| 5 | Merge docs into docs/ | low | yes |
| 6 | Move / rename paths (search references first) | high | yes |
```

### Step 3 Risk Classification

| Level | Operations | Handling |
|---|---|---|
| Automatic | Read-only audit, adding `.gitignore` rules, writing report / plan | Do directly |
| Needs confirmation | `git rm -r --cached`, move / rename, merge / delete docs, archive scripts | Do only after explicit user approval |
| Never touch unasked | Deleting application code or data, changing deployed paths, modifying / rotating secrets, rewriting git history, deleting `.git` or branches | Report and advise only; user decides and executes |

### Step 4 Safe Cleanup Order (after confirmation)

1. **Freeze the baseline**: suggest the user commit or stash existing changes first; snapshot `git status` and file counts for comparison.
2. **Add `.gitignore`**: cover `.tmp/`, `.dbg/`, `logs/`, build output, dependencies, runtime data, `.env`, key extensions.
3. **Untrack already-tracked junk**: `git rm -r --cached <ignored-but-tracked paths>` (local files kept); verify with `git ls-files -ci --exclude-standard`.
4. **Delete generated files and scratch copies**: parallel `build*/ dist*/ exe*/`, `.tmp_*/`, `*_baseline/`, `*_backup*/`, archives, intermediates. Confirm or recycle before irreversible deletes.
5. **Handle one-off scripts**: worthless -> delete; valuable -> move to `scripts/`, rename semantically, add header comment (purpose, usage, dependencies, last-used date).
6. **Handle scattered docs**: topic docs into `docs/`; merge duplicates; troubleshooting records -> `docs/debug/YYYY-MM-DD-topic.md`; delete accident files and meaningless large text files; delete secret docs and remind rotation.
7. **Only then move / rename code paths**: `rg` all references -> update configs / scripts / docs / deploy configs -> `git mv` -> build / test -> record mapping in `HANDOFF.md`.
8. **Fill in the basics**: root `README.md` + `HANDOFF.md`; add minimal README to sub-projects missing one; move empty / abandoned projects to `archive/` and mark status in README.
9. **Verify**: rerun `python scripts/fkill_audit.py .`, ensure build / tests pass and `git status` is clean, commit per topic in multiple commits (sensitive history cleanup is separate).
10. **Hand off**: record cleanup results, untouched items and residual risks in `HANDOFF.md`.

### Step 5 Long-Term Discipline After Takeover

- **All new code after takeover** follows fkill placement; never continue the mess because "the old project was already messy".
- Each task cleans only what is related to it; unrelated historical mess belongs to a dedicated cleanup task.
- Report any newly discovered "ignored but tracked" file or new leak immediately.

---

## 3. Exception & Boundary Handling Matrix

| Scenario | Override | Handling |
|---|---|---|
| User explicitly specifies path / name | User instruction wins | Follow it and record in HANDOFF; stop debating |
| Existing stable project structure | Existing convention wins | Keep current dirs and naming; do not reshuffle on personal preference |
| Strong ecosystem / framework conventions (Go, Flutter, Django, Next.js, ...) | Ecosystem convention wins | Use official layout instead of generic template |
| Path referenced by nginx / pm2 / systemd / docker / cron / external links | Do not move blindly | `rg` references first, update configs and handoff docs, then move; if unsure, only report |
| Third-party source / generated files / decompiled output | Do not reorganize internals | Ignore or move out as a whole; reference material goes outside repo or gitignored `vendor-ref/` |
| Legacy `archive/` `legacy/` `old/` | Allowed to exist | Consolidate into one `archive/`, note in README, exclude from builds, gitignore or explicitly keep; new code must not write there |
| Debug evidence that must be kept | Allowed exception | Put in `.dbg/` and gitignored; delivery notes state purpose and retention |
| Read-only environment / no delete permission | Do not force delete | Add to audit report or `.trash/` for the user |
| Small script / throwaway project | Minimal structure | README + `.gitignore` + script dir only; no over-engineering |
| Monorepo | Multi-project single repo allowed | Must have workspace layout (`apps/ services/ packages/ tools/ docs/`) + root README index + per-project README / HANDOFF / `.gitignore` |
| Secrets leaked into repo (including history) | Report only | List leaked paths and risk level, **never read or repeat contents**; advise immediate rotation + `git filter-repo` / BFG purge + access log audit; do not change passwords yourself |
| Multiple agents / developers in parallel | Do not reshuffle others' dirs | Each task updates HANDOFF change log at wrap-up; discuss shared paths first; touch only your scope |
| Cross-agent / cross-person takeover | Read before acting | Read HANDOFF / README first, verify paths and commands still hold, then act; fix stale docs first if found |
| CI environment / no interaction | Read-only report | No delete / move; emit audit report as an artifact |
| Temporarily need a whole branch for comparison | Allowed, but not at root | `git worktree add .tmp/wt <branch>` (`.tmp/` gitignored) or clone outside the repo |
| Dependencies / artifacts must be shared | Not via git | GitHub Releases, object storage or artifact registry; README documents how to obtain them |

---

## 4. Boundary Q&A

**Q: The legacy project root is already messy, and this task only adds a small feature. Should I clean everything up along the way?**
A: No. This task only guarantees that new / modified parts comply; cleaning old structure gets its own cleanup task following the Takeover flow.

**Q: A temp script may be useful later — keep it?**
A: Keeping is fine, but never at the root. Reusable ones go to `scripts/` (renamed + header comment); one-off ones go to `.tmp/` and are deleted by default at task end; keep only if the user explicitly asks.

**Q: Need a baseline copy of the project for comparison / rollback?**
A: Not needed. Use git (stash / branch / worktree / tag); for non-git directory comparison, `diff -ru` into `.tmp/`.

**Q: Can legacy bucket directories `old/`, `other/`, `tools/` keep being used?**
A: Never add new content there. Existing content gets consolidated into `archive/` or per-project locations in a dedicated cleanup task; new files follow the placement table.

**Q: A log / debug file accidentally landed in the root?**
A: Delete immediately or move to `.dbg/` / `logs/`; check `.gitignore` for missing rules and add them.

**Q: `.gitignore` lists `.dbg/`, why does `git status` still show it?**
A: Because the files are already tracked. Run `git rm -r --cached .dbg` (local files kept); if secrets were already committed, rotate keys and purge history as well.
