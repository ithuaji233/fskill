---
name: fkill
description: Project folder hygiene guard that keeps repository directories clean and well-structured. Use whenever creating, moving, renaming, or deleting files in any code project — scaffolding a new project, implementing features, writing tests/scripts/docs, debugging, refactoring, taking over an existing or messy repository, or wrapping up before commit/delivery. Also applies when the user asks to tidy up or clean a project, audit folder structure, take over a repo, or complains about scattered files and messy directories.
---

# fkill — Project Folder Hygiene Guard

Goal: every file in a project has a clear name and a clear home. The project root is a living room, not a warehouse; scratch artifacts are disposable; survey before touching anything.

## When This Applies

Whenever a task involves **creating, moving, renaming, or deleting files** in a project, these rules are in effect for the entire task:

- Scaffolding a new project
- Adding features, fixing bugs, writing scripts, docs or tests
- Debugging, verification, deployment, data imports and other one-off operations
- Taking over an unfamiliar project, cleaning up legacy mess, pre-commit / pre-delivery wrap-up

## Hard Rules (Non-Negotiable)

- **R1 Root allowlist**: The project root may only contain entry-level files — `README.*`, `HANDOFF.md` (or a localized handoff document name), `LICENSE`, `CHANGELOG`, `.gitignore` / `.gitattributes` / `.editorconfig`, dependency manifests and lockfiles, build tool configs (`tsconfig.json`, `vite.config.*`, `Makefile`, `Dockerfile`, etc.), and entry files required at root by the framework. Everything else must live in a subdirectory. Before putting any new file at the root, verify it belongs to the allowlist or was explicitly requested by the user.
- **R2 Decide placement before creating a file**: Before creating any file, answer "what role is it -> which directory does it belong in" using the Placement Decision Table below. If no directory fits, state which directory you will create; never "dump it at root and tidy up later".
- **R3 Isolate scratch artifacts**: All experiments, baselines, comparisons, extracted archives, one-off scripts and temporary screenshots may only be written to the repo-root `.tmp/` directory (and must be gitignored). Never create sibling directories at the repo root such as `.tmp_xxx/`, `xxx_baseline/`, `xxx_clean/`; never copy a whole project tree just to compare baselines — use `git stash`, `git worktree`, a temporary branch or `git diff` instead. Remove leftover scratch when the task ends; keep only what the user asked to keep.
- **R4 Debug evidence and logs stay in their zones**: Debug evidence (`.env` snippets, packet captures, repro scripts, screenshots, ndjson logs) goes only into gitignored `.dbg/`; runtime logs go only into gitignored `logs/` or an existing log directory. Never leave `*.log`, `*.err.txt`, `*.out.txt`, `run_*.log`, `tmp_*.png`, `error_screenshot.png` in the project root or source directories. Valuable troubleshooting conclusions belong in a document under `docs/debug/`, not as raw junk left behind.
- **R5 Tests and verification scripts go home**: Real tests live only in `tests/` (or the ecosystem convention: `__tests__/`, `*_test.go`, `*.spec.ts`, etc.). One-off verification scripts (`check_*.py`, `verify_*.js`, `test_*.sh`, `_run.py`) are not tests — delete them after use; if they must be kept, put them in `scripts/` with a header comment describing their purpose. Test artifacts (profiles, screenshots, reports, downloads) must be written to gitignored output directories and never committed.
- **R6 Dependencies and build output never enter git**: `node_modules/`, virtualenvs, `build/`, `dist/`, `release/`, `out/`, `target/`, `exe/`, packaged files (zip/tar/exe/dll/so/obj/class/apk, etc.), database files and logs must all be gitignored. Keep exactly one canonical build output directory; never keep parallel copies like `build1/ build2/ exe1-locked/ exe1-unlocked/` or `build314/ build314_tk/`. Third-party source trees, extracted archives and decompiled / reverse-engineered output must not be committed to the main repo (put references outside the repo or in a gitignored `vendor-ref/`).
- **R7 Naming**: File names must describe their content. Banned junk names: `New Text Document.txt`, `untitled`, pure numbers or symbols (`8888`, `=`, `{`), trailing dots or spaces, `xxx (1).ext`, `xxx copy.ext`, `plan..md`, `xxx_final_v2`. Directory names use readable lowercase English (ecosystem conventions win); new directories must not contain typos (e.g. `runnnerxxx`), and must not use purely numeric or non-ASCII names as categories. Use git for versioning instead of piling up files like `sql2.md`, `handler2.js`, `_v2`.
- **R8 Zero tolerance for accident files**: Zero-byte or junk-named files left by failed shell redirects or failed commands (`=`, `{`, `8888`, a filename made of a command error) must be deleted on the spot. After running any command that produces output, check whether it created unexpected files (`git status` / list directory). When historical accident files are found, report them to the user; never copy or preserve them.
- **R9 Consolidate documentation**: Every project has exactly one `README.md` as the entry point and one `HANDOFF.md` (handoff doc). Topic docs (SQL, API contracts, deployment, design plans, troubleshooting) go into `docs/`; troubleshooting records go into `docs/debug/`. Keep one document per topic; merge and delete near-duplicates. Never scatter `sql.md`, `sql2.md`, `debug-*.md`, `DEPLOY_GUIDE.md`, `qstash.md`, `github.md` etc. across the root; never keep large text files with meaningless names.
- **R10 Zero secrets in the repo**: Passwords, keys, tokens, private keys, certificates and `.env` files must never appear in repo files, documents, tests, script constants or commit history. The repo only carries `.env.example` with placeholder values. When a leaked secret is found: report only the file path and risk, never read or repeat the content, and do not settle for "just delete the file" — tell the user to rotate the secret immediately and purge Git history.
- **R11 Git boundaries and hygiene**: One repo maps to one project or to an explicit workspace-structured monorepo; never use a single Git repo as an attic for dozens of unrelated projects. `.gitignore` must be in place before junk is produced; **`.gitignore` only affects untracked files** — already-tracked junk must be untracked with `git rm -r --cached <path>` to actually take effect. Before wrap-up, `git status` must be clean and explainable: no unexpected additions, no `.tmp/.dbg/logs/dist`, no temporary scripts, no forgotten deletion entries.
- **R12 Modularize and categorize**: Split oversized files into modules; place files by responsibility (components, services, utils, config, docs each in their own directory). Never drop new modules into the root or into another module's folder.

## Placement Decision Table

| Artifact | Destination |
|---|---|
| Application source code | `src/` (or language convention: `lib/`, `app/`, `pkg/`, `cmd/`, `server/`) |
| Tests | `tests/` (or ecosystem convention); test data in `tests/fixtures/` |
| Reusable / ops scripts | `scripts/`; developer tools in `tools/` |
| Project entry files and config | Root allowlist (see R1) |
| Documentation | `README.md`, `HANDOFF.md`, `docs/`, `docs/debug/` |
| Static assets | `assets/`, `static/`, `public/` |
| Database migrations / schema | `migrations/`, `db/` |
| Runtime data (sqlite, uploads, caches) | `data/` or `.runtime/`, gitignored |
| Scratch / experiments / baselines / extracts / comparisons | `.tmp/` (gitignored, deleted after use) |
| Debug evidence | `.dbg/` (gitignored) |
| Logs | `logs/` (gitignored) |
| Build output | `dist/`, `build/` (gitignored, one canonical directory) |
| Deprecated old code | `archive/` (explicitly marked, excluded from builds; delete when possible) |

## Workflow

### Phase 0 Survey (30 seconds before touching anything)

1. Inspect the root: is there a `HANDOFF.md` (or handoff document) / `README.md`? Read them first.
2. Inspect the current state: top-level layout, `git status`, existing `.gitignore`, dependency manifests; determine project type and established conventions.
3. Existing conventions take precedence over this skill's defaults; apply this document only where no convention exists.

### Phase 1 Plan Placement

- List every file to be added / moved / deleted in this task and its destination (per the decision table).
- Confirm `.gitignore` already covers `.tmp/`, `.dbg/`, `logs/`, build output, dependency directories and `.env`; add missing rules first.

### Phase 2 Execute

- Write files only to the planned paths; put temporary content in `.tmp/`; use git instead of copying trees for comparisons.
- Do not opportunistically refactor unrelated files; do not move deployed or referenced paths without approval.

### Phase 3 Delivery Gate (mandatory before finishing)

- [ ] Every change / addition in `git status` is explainable; no unexpected files (accident files, logs, screenshots, temp scripts)
- [ ] No new files at the root outside the allowlist
- [ ] No leftover `.tmp_*` directories, one-off verification scripts or runtime logs
- [ ] Tests are in the right place and test artifacts are not committed
- [ ] New file names comply with naming rules; no `2/final/v2` suffixes, no junk names
- [ ] No password / key / env was written into any file
- [ ] Dependencies / build output are not committed and `.gitignore` is up to date
- [ ] `HANDOFF.md` is updated (new directories, commands, conventions); README updated if usage changed
- [ ] Optional: run `python scripts/fkill_audit.py .` and confirm no new HIGH findings

### Phase 4 Handoff

- Update `HANDOFF.md`: directory layout, run instructions, change log.
- When handing over across agents or people: read the handoff document first and verify its paths and commands still hold before acting.

## Taking Over a Messy Project (Takeover)

For an already chaotic project, **never** start a big cleanup or rewrite from scratch. Full flow in [references/workflow-and-exceptions.md](references/workflow-and-exceptions.md):

1. **Read-only audit**: run `python scripts/fkill_audit.py <path>` to produce a severity-ranked issue list.
2. **Categorized report**: scratch leftovers / accident files / root clutter / scattered tests / duplicate docs / artifacts and dependencies / naming / secrets / git hygiene.
3. **Plan and confirm**: deletions, moves and renames require user approval; for leaked secrets, report and recommend rotation.
4. **Safe cleanup order**: add `.gitignore` rules -> `git rm --cached` to untrack junk -> delete generated output -> archive/delete scratch dirs -> move one-off scripts into `scripts/` or delete -> consolidate docs -> only then rename/move paths (search references first, update configs and docs).
5. **Converge gradually**: leave old code where it is; all new code follows this spec; verify and commit each category of cleanup separately.

## Exceptions & Boundaries (Take Precedence Over Default Rules)

- **Explicit user instructions win**: if the user specifies a path or name, follow it without arguing.
- **Existing project conventions win**: when maintaining an existing project, keep its current structure; do not reshuffle directories in unrelated tasks.
- **Ecosystem / framework conventions win**: Go's `cmd/ pkg/ internal/`, Flutter, Android, Django, Next.js, etc. follow their own conventions rather than a generic template.
- **Deployed paths must not be moved blindly**: paths referenced by nginx, pm2, systemd, Docker, cron or external links require a global reference search before moving, with configs and handoff docs updated in sync.
- **Third-party / generated code is not reorganized**: `vendor/`, `node_modules/`, generated files and decompiled sources are handled as a whole (ignored or moved out of the repo); never tidy their internals.
- **`archive/`, `legacy/`, `old/`**: allowed when consolidated, documented, excluded from builds, and never written to by new code.
- **Debug evidence that must be kept**: place in `.dbg/`, keep gitignored, and state purpose and retention period in the delivery notes.
- **Environments where deletion is impossible**: never force-delete; list the items in the audit report or move them to `.trash/` for the user.
- **Small scripts / throwaway projects**: minimal structure is enough (README + `.gitignore` + script directory); do not over-engineer in the name of "standards".
- **Secrets already leaked**: do not change credentials yourself and do not write contents into reports; provide the list of leaked files and rotation advice.
- **Read-only filesystems, non-interactive CI, etc.**: produce a report only; perform no destructive actions.

## Reference Resources

- Full anti-pattern catalogue and symptoms: [references/anti-patterns.md](references/anti-patterns.md)
- Layout templates, naming rules, document templates, .gitignore baseline: [references/layout-and-naming.md](references/layout-and-naming.md)
- Takeover flow, cleanup order, audit report template, boundary handling: [references/workflow-and-exceptions.md](references/workflow-and-exceptions.md)
- Read-only audit script: `scripts/fkill_audit.py` (usage: `python scripts/fkill_audit.py <path> [--json]`)
