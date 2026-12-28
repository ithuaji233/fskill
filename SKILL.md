---
name: fskill
description: Project folder hygiene guard that keeps repository directories clean and well-structured. Use whenever creating, moving, renaming, or deleting files in any code project — scaffolding a new project, implementing features, writing tests/scripts/docs, debugging, refactoring, building or packaging, taking over an existing or messy repository, or wrapping up before commit/delivery. Also applies when the user asks to tidy up or clean a project, audit folder structure, review git status noise, take over a repo, or complains about scattered files, stray test files, temp folders and messy directories.
---

# fskill — Project Folder Hygiene Guard

Goal: every file has a clear name and a clear home. The project root is a living room, not a warehouse. Scratch is disposable. Survey before touching anything, and never destroy what you did not create.

## When This Applies

Whenever a task involves **creating, moving, renaming, or deleting files** in a project, these rules stay in effect for the whole task:

- Scaffolding a new project or adding a module to an existing one
- Adding features, fixing bugs, writing scripts, docs, tests, migrations or configs
- Debugging, verification runs, builds, packaging, deployment, data imports and other one-off operations
- Taking over an unfamiliar or messy project, cleaning legacy mess, pre-commit / pre-delivery wrap-up

## Hard Rules (Non-Negotiable)

- **R1 Root allowlist**: A project root holds only entry-level files: `README*`, `HANDOFF.md`, `LICENSE*`, `CHANGELOG*`, `CONTRIBUTING*`, dot-configs (`.gitignore`, `.gitattributes`, `.editorconfig`, `.env.example`, `.fskillignore`, agent entry files such as `AGENTS.md` / `CLAUDE.md`), dependency manifests and lockfiles, build/tool configs (`tsconfig.json`, `vite.config.*`, `Makefile`, `Dockerfile`, `pyproject.toml`, `go.mod`, `pubspec.yaml`, …), and entry files the framework requires at root. Everything else lives in a subdirectory. If a legitimate project-specific file must stay at root, declare it in `.fskillignore` (`@allow-root <name>`) instead of leaving it unexplained.
- **R2 Decide placement before creating a file**: Answer "what role does this play -> which directory owns it" using the Placement Decision Table before writing. If no directory fits, say which one you will create. Never "drop it at root and tidy later".
- **R3 Isolate scratch**: Experiments, baselines, comparisons, extracted archives, one-off scripts, probes and temporary screenshots go only into the repo-root `.tmp/` (gitignored). Never create sibling scratch dirs (`.tmp_xxx/`, `xxx_baseline/`, `xxx_clean/`, `xxx_backup/`), and never copy a project tree to compare — use `git stash`, `git worktree`, a temp branch, a tag or `git diff`. Delete scratch when the task ends; keep only what the user asked to keep.
- **R4 Debug evidence and logs stay in their zones**: Debug evidence (env snippets, captures, repro scripts, screenshots, ndjson dumps) goes only into gitignored `.dbg/`; runtime logs only into gitignored `logs/` (or the project's existing log dir). Crash and tool dumps (`nohup.out`, `core`, `hs_err_pid*.log`, `*.dmp`, `npm-debug.log*`), OS junk (`Thumbs.db`, `desktop.ini`, `.DS_Store`, `~$*`) and cloud-sync conflict copies never stay in the repo. Valuable conclusions become a document in `docs/debug/`, not a pile of raw junk.
- **R5 Tests and verification scripts go home**: Real tests live only in `tests/` (or the ecosystem convention: `__tests__/`, `test/`, `*_test.go`, `*.spec.ts`). One-off verification scripts (`check_*.py`, `verify_*.js`, `test_*.sh`, `_run.py`) are not tests — delete them after use, or move them to `scripts/` with a header comment stating purpose, usage and dependencies. Test artifacts (browser profiles, screenshots, videos, reports, downloads, coverage) are written to gitignored output dirs and never committed.
- **R6 Dependencies, build output and heavy assets never enter git**: `node_modules/`, virtualenvs, `build/`, `dist/`, `out/`, `release/`, `target/`, `exe/`, coverage, caches, packaged files (zip/tar/exe/dll/so/obj/class/apk/ipa/whl…), model weights, databases, videos and logs must be gitignored. Keep exactly one canonical output dir — never parallel copies (`build1/ build2/`, `exe1-locked/ exe1-unlocked/`, `dist314/`). One lockfile per package manager. Third-party source trees, extracted archives (`*-main/`, `*_extract/`), decompiled / reverse-engineered dumps and cloned reference repos stay out of the repo (or in a gitignored `vendor-ref/`); if vendoring is unavoidable, pin the version and document origin + upgrade path.
- **R7 Naming**: Names describe content. Banned: `New Text Document.txt`, `untitled`, bare numbers or symbols (`8888`, `=`, `{`), trailing dots/spaces, `xxx (1).ext`, `xxx copy.ext`, `plan..md`, and version stacking (`_v2`, `_final`, `_new`, `_fix2`, `_again`, `foo_v5.spec`). This applies to **localized junk too** — the OS writes these names in the user's language, so ban their equivalents as well (`副本`, `拷贝`, `新建文件夹`, `新建文本文档`, `未命名`, `无标题`, `其它`, `杂项`; a leading `- 副本` from Windows copy/paste). **A leading dot does not make scratch legitimate**: `.probe.ps1`, `.deep2.py`, `.analysis_out.txt` are hidden scratch, not configs — only real tool-config dotfiles (`.gitignore`, `.eslintrc`, `.env`, …) belong at root (R1); put hidden scratch in `.tmp/`. Code directories use lowercase English in one consistent style (ecosystem convention wins); content/data directories may use the team's language but must be consistent within a level. No typos in new directory names; no purely numeric or catch-all category dirs (`29/`, `other/`, `misc/`, `stuff/`).
- **R8 Zero tolerance for accident files**: Zero-byte or junk-named files left by failed redirects or failed commands must be deleted immediately — in the working tree **and** in the git index (`git rm` for tracked ones, including names containing newlines or control characters). Verify redirect targets before running a command, and re-check `git status` after any command that writes files. Report historical accident files; never copy or preserve them.
- **R9 Consolidate documentation**: Exactly one `README.md` entry point and one `HANDOFF.md` per project (or per sub-project in a workspace). Topic docs go to `docs/`; troubleshooting records to `docs/debug/YYYY-MM-DD-topic.md`; plans and one-shot reports to `docs/plans/` (merge or archive them once superseded). One document per topic — merge near-duplicates instead of adding `sql2.md` / `plan-v2.md`. Keep the entry doc small: a README/HANDOFF that has grown past roughly a screen (several hundred KB) is a wiki in disguise — split topic sections into `docs/` and link them. Keep references inside README/HANDOFF valid; fix stale paths when you notice them.
- **R10 Zero secrets and zero sensitive data in the repo**: Passwords, keys, tokens, private keys, certificates, connection strings and `.env` files never appear in code, docs, tests, script constants, logs, screenshots or commit history — only `.env.example` with placeholders. This includes **credential-named files in any language** (`服务器密码.md`, `凭证`, `口令`, `密钥`, `.env`, `credentials.private.json`, `id_rsa`, `*.key`, `*.p12`, `*.jks`) — a doc or an extension-less file whose *name* says password/credential is still a leak. A public certificate (`*.crt`, `cert.pem`, `ca.pem`) is not a secret; a private key (`*.key`, `*_private.pem`, `privkey.pem`) always is. Production data (real user records, phone numbers, order data, customer files) and production screenshots stay out too; use synthetic fixtures. When a leak is found: report the **path and risk only**, never read out or repeat the value, and do not settle for deleting the file — tell the user to rotate the secret and purge git history.
- **R11 Git boundaries and hygiene**: One repo = one project, or an explicit workspace/monorepo (workspace manifest + root README project index + per-project README/HANDOFF). Never use one repo as an attic for unrelated projects, and never nest a cloned repo inside another without declaring it as a submodule. A folder that only *wraps* several unrelated sub-projects with no manifest, no root README index and no shared build is an attic — give it a workspace layout or split it. `.gitignore` must exist **before** junk is produced; remember `.gitignore` only affects untracked files — already-tracked junk needs `git rm -r --cached <path>`. An **over-broad rule is worse than a missing one**: a missing rule only adds `git status` noise, an over-broad one silently drops real source. Never write a prefix glob (`build*/` also matches a source dir named `builder/`) and never leave a generic directory name unanchored (`data/` matches `src/data/`, `models/` matches a Django `app/models/` package, `env/` matches a Python `env` package) — anchor it (`/data/`) or spell the variants out (`build[0-9]*/`), then verify with `git check-ignore -v <path>`. Before wrap-up, `git status` must be clean and explainable: no accident files, no untracked build/log output, no forgotten deletions. **If the folder is not a git repository at all**, every other rule still applies (a messy non-git folder is still messy); recommend `git init` so history, rollback and the delivery gate become available, and note that the auditor can only run filesystem checks there.
- **R12 Modularize and categorize**: Split oversized files into modules; group files by responsibility (components, services, utils, config, migrations, docs each in their own directory). Never drop a new module into the root or into another module's folder. Keep generated code in its own clearly marked directory (`src/generated/`, `__generated__/`) and never hand-edit it.
- **R13 Never destroy without consent**: No `git clean -fdx`, `git reset --hard`, `git checkout -- .`, recursive deletes, history rewrites, credential rotation or branch deletion unless the user explicitly asks. Uncommitted work is the user's, not yours: commit/stash/branch first or ask. Deletions of anything you did not create in this task are proposed, quarantined to gitignored `.trash/` (or the OS recycle bin), and executed only after approval. Backups go **outside** the repo, never into a sibling `*_backup/` folder.
- **R14 Leave no trace of the process**: Stop the dev servers, watchers, tunnels and background processes you started; remove the temp files, test databases, downloaded binaries and profiler output you produced; report anything you cannot delete (locked, read-only, referenced elsewhere). Then update `HANDOFF.md`.

## Placement Decision Table

| Artifact | Destination |
|---|---|
| Application source code | `src/` (or language convention: `lib/`, `app/`, `pkg/`, `cmd/`, `internal/`, `server/`) |
| Generated code | `src/generated/` or `__generated__/` (marked, never hand-edited) |
| Tests | `tests/` (or ecosystem convention); fixtures in `tests/fixtures/` |
| Test output (profiles, screenshots, reports, coverage) | gitignored `test-results/`, `playwright-report/`, `coverage/` — never committed |
| Reusable / ops scripts | `scripts/`; developer tooling in `tools/` |
| Infra & deploy configs (nginx, docker, pm2, systemd, k8s, CI) | `infra/`, `deploy/`, `.github/workflows/` |
| Project entry files and tool configs | Root allowlist (R1) |
| Documentation | `README.md`, `HANDOFF.md`, `docs/`, `docs/debug/`, `docs/plans/` |
| Agent / AI rules meant to be shared | Root `AGENTS.md` / `CLAUDE.md`, or the tool's project rules dir (`.qoder/rules/`, `.cursor/rules/`) committed on purpose |
| Agent / IDE local state, session and memory caches | gitignored (`.qoder/`, `.claude/`, `.trae/`, `.aider*`, `.history/`) |
| Static assets | `assets/`, `static/`, `public/` |
| DB migrations / schema | `migrations/`, `db/` |
| Runtime data (sqlite, uploads, caches) | `data/` or `.runtime/`, gitignored, never deleted blindly |
| Datasets / model weights / large media | Outside git: Releases, object storage or Git LFS; local copies in gitignored `data/` / `models/` |
| Notebooks / experiments | `notebooks/`, `experiments/` with gitignored run output (`wandb/`, `mlruns/`, `outputs/`) |
| Scratch / experiments / baselines / extracts | `.tmp/` (gitignored, deleted after use) |
| Debug evidence | `.dbg/` (gitignored); conclusions written to `docs/debug/` |
| Logs | `logs/` (gitignored) |
| Build output | `dist/` or `build/` (gitignored, exactly one canonical dir) |
| Deprecated old code | `archive/` (single, documented, excluded from builds, never written to by new code) |
| Items pending deletion (quarantine) | `.trash/` (gitignored, emptied after user confirmation) |

## Workflow

### Phase 0 Survey (before touching anything)

1. Identify the **project root** and the **git repo root** (they differ in monorepos and when auditing a subdirectory).
2. Read `HANDOFF.md` -> `README.md` -> dependency manifests -> `.gitignore` -> `.fskillignore` (if present). Verify documented paths and commands still hold; fix stale docs you rely on.
3. Check the live state: `git status`, `git log --oneline -5`, top-level layout, existing conventions, what is deployed and from where.
4. Existing conventions win over these defaults; apply fskill where no convention exists.

### Phase 1 Plan Placement

- List every file to be created / moved / deleted with its destination (decision table).
- Ensure `.gitignore` covers `.tmp/`, `.dbg/`, `.trash/`, `logs/`, build output, dependency dirs, test output, runtime data and `.env`; add missing rules **first**.
- If the project has legitimate exceptions (localized handoff doc, framework file at root, retained legacy dir), record them in `.fskillignore` with a comment — never use it to hide real junk.

### Phase 2 Execute

- Write only to planned paths; scratch goes to `.tmp/`; use git (not tree copies) for baselines and comparisons.
- Verify redirect targets and command quoting before running shell commands; after any command that writes files, re-check `git status`.
- Do not opportunistically refactor, reformat or move unrelated files; never move deployed or externally referenced paths without approval.
- No destructive git commands (R13). Stop or clean up anything you started when the step finishes.

### Phase 3 Delivery Gate (mandatory before finishing)

- [ ] Every entry in `git status` is explainable; no accident files, screenshots, logs or temp scripts
- [ ] No new files at the root outside the allowlist (in the project root **and** in every sub-project root you touched)
- [ ] No leftover `.tmp_*` / `*_baseline` / `*_backup` dirs; `.tmp/` cleaned
- [ ] No `*.log`, crash dumps, `nohup.out`, OS junk or test artifacts in source dirs
- [ ] One-off verification scripts deleted or moved to `scripts/` with a header comment
- [ ] Tests live in the right place; test output gitignored and untracked
- [ ] Nothing generated, vendored, huge (>5MB) or secret-like is tracked; one lockfile per package manager
- [ ] No embedded `.git` clones; submodules/worktrees declared
- [ ] Names comply (no `2` / `final` / `v2` / `copy` / `(1)` / junk / typos, and no localized junk like `副本` / `新建文件夹` / `未命名`); no scratch disguised as a dotfile (`.probe.ps1`); modules placed by responsibility
- [ ] No password, key, `.env`, token, production data or real-user screenshot written anywhere (any language: `服务器密码`, `凭证`); public certs vs private keys distinguished
- [ ] `.gitignore` up to date; already-tracked junk untracked with `git rm --cached`; no over-broad rule silently swallows source (spot-check with `git check-ignore -v`)
- [ ] `HANDOFF.md` updated (layout, commands, conventions, do-not-touch list); README synced if usage changed
- [ ] Background processes stopped; nothing left running or locked
- [ ] Optional but recommended: `python <skill-dir>/scripts/fskill_audit.py . --fail-on high` reports no HIGH findings (see Reference Resources for `<skill-dir>`)

### Phase 4 Handoff

- Update `HANDOFF.md`: directory changes, run/deploy commands, ports and process manager, new conventions, open items, and what was intentionally left untouched.
- When handing over across agents or people: read the handoff doc first and verify its paths and commands before acting.

## Taking Over a Messy Project (Takeover)

For an already chaotic project, **never** start a big-bang cleanup or a rewrite. Full flow in [references/workflow-and-exceptions.md](references/workflow-and-exceptions.md):

1. **Read-only audit**: `python <skill-dir>/scripts/fskill_audit.py <path>` (add `--json` for tooling). `<skill-dir>` is this skill's install directory, **not** the audited project. For a sub-project, run it on that directory — git checks are scoped automatically. Without Python, use the manual git commands listed in the takeover protocol.
2. **Freeze a baseline**: ask the user to commit or stash; note file counts and `git status`; create a branch/tag for the cleanup. Never discard existing uncommitted work.
3. **Categorized report**: secrets -> tracked junk -> scratch/backup dirs -> root clutter -> scattered tests/scripts -> docs sprawl -> naming -> heavy artifacts -> missing basics, plus an explicit **do-not-touch list** (deployed paths, third-party trees, runtime data).
4. **Plan, confirm, then clean in the safe order**: `.gitignore` rules -> `git rm --cached` -> generated output -> scratch/backup dirs (quarantine to `.trash/` first) -> one-off scripts -> docs consolidation -> only then moves/renames (search every reference first) -> fill in README/HANDOFF -> verify and commit per category.
5. **Converge gradually**: legacy code may stay where it is; all **new** work follows this spec; each cleanup category is verified and committed separately, and results are recorded in `HANDOFF.md`.

## Exceptions & Boundaries (Take Precedence Over Default Rules)

- **Explicit user instructions win**: follow the requested path or name, record it in `HANDOFF.md`, stop arguing.
- **Existing project conventions win**: do not reshuffle directories during unrelated tasks.
- **Ecosystem / framework conventions win**: Go (`cmd/ pkg/ internal/`), Rust (`src/ tests/ benches/`), Flutter, Android/iOS, Django, Rails, Laravel, Next.js, Unity, LaTeX, etc. follow their own layout.
- **Deployed paths must not be moved blindly**: anything referenced by nginx, pm2, systemd, Docker, cron, CI, external links, absolute paths, symlinks or desktop shortcuts needs a global reference search, config updates and doc updates first; if unsure, only report.
- **Third-party, generated and decompiled code is not reorganized**: handle it as a whole (ignore it, move it out, or vendor it with provenance); never tidy its internals.
- **Reverse-engineering / mobile-analysis workspaces** (apktool/jadx/Ghidra trees, extracted APKs, bundled JDK/Python/NDK toolchains, firmware dumps) are legitimately heavy and full of foreign code. Keep the **toolchain and every third-party tree out of git as a unit** (`vendor-ref/`, an ignore rule, or outside the repo) — the auditor treats them as foreign and suppresses per-file noise there, reporting them once as a heavy/embedded dir instead. The analyst's **own** output still follows the rules: probes and scratch to `.tmp/`, captured evidence to `.dbg/`, write-ups to `docs/debug/`. A real private key, credential or extracted secret you dropped there is a **true** HIGH finding, not vendor noise.
- **`archive/`, `legacy/`, `old/`**: allowed when consolidated into one place, documented, excluded from builds, and never written to by new code.
- **Existing multi-service / multi-project repos**: do not force a split mid-task; govern them (workspace README index, per-project docs, `.fskillignore` for accepted exceptions) and propose splitting as a separate task.
- **Localized or legacy document names**: keep them, link them from `README.md`, declare them with `@allow-root` in `.fskillignore`; migrate to `HANDOFF.md` / `docs/` only with approval.
- **Debug evidence that must be kept**: `.dbg/`, gitignored, with purpose and retention period stated in the delivery notes.
- **Runtime data and heavy artifacts**: gitignored but **not** deletable without approval (databases, uploads, caches, model weights, local build output needed by a running service).
- **Environments where deletion is impossible or risky**: read-only mounts, CI, files locked by a running process or a sync client — never force it; quarantine to `.trash/` or just report.
- **Small scripts / throwaway projects**: minimal structure is enough (README + `.gitignore` + a script dir); do not over-engineer in the name of standards.
- **Secrets already leaked**: report paths and risk, advise rotation and history purge, never rewrite history or change credentials yourself.
- **Multiple agents / developers working in parallel**: touch only your scope, do not move or revert others' files, coordinate shared paths, and log your changes in `HANDOFF.md`.

## Reference Resources

- Full anti-pattern catalogue with symptoms, impact and prevention: [references/anti-patterns.md](references/anti-patterns.md)
- Root allowlist policy, layout templates per ecosystem, `.gitignore` baseline, `.fskillignore`, naming rules, document templates, rename protocol: [references/layout-and-naming.md](references/layout-and-naming.md)
- Detailed workflow, delivery gate, takeover protocol, cleanup order, risk levels, audit report template, exception matrix, boundary Q&A: [references/workflow-and-exceptions.md](references/workflow-and-exceptions.md)
- Read-only auditor: `python <skill-dir>/scripts/fskill_audit.py <project-path> [--json] [--max-examples N] [--fail-on high|medium|low|never]` (modules: `fskill_rules.py`, `fskill_scan.py`, `fskill_gitchecks.py`). `<skill-dir>` is where **this skill** is installed (e.g. `~/.qoder/skills/fskill`) — the script is *not* inside the audited project, so an absolute path is required whenever the working directory is the project. Needs Python 3.8+ and `git`; no third-party packages. If Python is unavailable, the auditor is optional: run the manual git commands in [references/workflow-and-exceptions.md](references/workflow-and-exceptions.md) and walk the checklists above — the rules are the requirement, the script is a convenience.
