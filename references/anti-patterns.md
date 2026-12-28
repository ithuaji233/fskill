# Anti-Patterns Catalogue

This is fskill's master list of symptoms (29 categories), distilled from read-only surveys of real AI-assisted development workspaces: a multi-service repo with ~50 top-level directories, 19,000 tracked files, a 1 GB `.git` and tens of GB of residue; reverse-engineering / mobile-analysis folders with bundled JDK/Ghidra/Python toolchains; and ordinary single-project folders — **many of which were not git repositories at all**. All example names below are generic illustrations, not real project paths.

Rough grouping: **1-8** where things are put, **9-14** naming / docs / repo boundaries / process, **15-24** what shows up only in the git index, on disk, in agent workflows or inside file content, **25-29** gaps found in localized, non-git and RE workspaces, plus ignore rules that silently drop source.

Severity: **[H]** high (security / size / irreversible risk), **[M]** medium (maintainability), **[L]** low (polish / conventions).

---

## 1. Root directory as a dumping ground [M]

**Symptoms**
- One-off scripts piled at the root: `check_missing.js`, `clean_billing.js`, `remove_unused.py`, `replace_importer.py`, `restart_server.sh`, `start_all.sh`, `sync_handler2.sh`, `update_cors.exp`, `verify_files.sh`
- Orphan manifest: a root `package.json` + `package-lock.json` declaring two dependencies, no `name`/`version`, no matching source code
- Stray images and data at the root: `error_screenshot.png`, `tmp_device_screen.png`, `test1.csv`, `example-sheet1.csv`, `data.sqlite`, `vite.svg`, a stray `index.html`
- Dozens of markdown/text files scattered at the root: `sql.md`, `sql2.md`, `bin.md`, `queue-notes.md`, `github.md`, `DEPLOY_GUIDE.md`, `payload_contract.md`, `readme.md`, a 600 KB `New Text Document.txt`
- The same pattern inside sub-project roots: `check_consistency.js`, `get_token.js`, `init_test_account.js`, `readfile.js`, `example.csv`, `test1.csv`, upload samples left in a service root

**Impact**: entry points and real configs get buried; newcomers and fresh agent sessions cannot tell which files are alive; junk only grows.

**Prevention**: R1 root allowlist + R2 decide placement first + R9 consolidate docs.

---

## 2. Leftover scratch / baseline directories [H]

**Symptoms**
- Sibling temp directories at the repo root: `.tmp_parity_baseline/`, `.tmp_status_baseline/`, `.tmp_build/` (containing a `.tar`), `.tmp_clean/` (a full project-tree copy, 10k+ files, ~100 MB), `.tmp_ssh/` (1,400+ top-level entries of one-off deploy/verify scripts and remote snapshots)
- Backup copies: `dist_backup_before_ui_build/`, `*_backup*`, `*_before_*`, `*_clean/`, `*_old/`
- Extracted reference dirs: `_demo_extract/`, `*_ref/`, `*_extract/`, `__MACOSX/`
- `.gitignore` contains `.tmp_*/` / `.dbg/`, yet those files were **already tracked**, so the rules have no effect

**Impact**: repo size explodes; `git status` noise; copies get edited by mistake thinking they are the source; slow clones.

**Prevention**: R3 scratch only in `.tmp/`, deleted after use; use `git stash` / `git worktree` / a temp branch / `git diff` for baselines instead of tree copies; untrack already-tracked junk with `git rm -r --cached` (R11).

---

## 3. Debug artifacts and logs left behind [H]

**Symptoms**
- Paired run logs in project roots: `run_ios_20261129_033229.err.log` / `.out.log`, `build_legacy.log`, `build_legacy_new.log`, `run_local.out.txt`, `worker_agent.log`, `console_restart.err.txt`
- `.dbg/` holding `.env` snippets and `.ndjson` session dumps — tracked by git
- Runtime data at the project root: `agent.sqlite3`, `data.sqlite`, `.runtime/`, token files like `.service_token`
- A `debug/` drawer mixing dozens of `test_*.js`, `test_*.sh`, screenshots (`label_*.png`), a `dist_backup_before_ui_build/` folder and `debug-*.md` notes

**Impact**: logs often contain sensitive data (paths, keys, phone numbers, tokens); repo bloat; `debug/` becomes a second junk drawer.

**Prevention**: R4 logs in gitignored `logs/`, debug evidence in gitignored `.dbg/`; write conclusions as `docs/debug/` documents instead of hoarding raw junk.

---

## 4. Redirect accidents and junk file names [H]

**Symptoms**
- Zero-byte junk files at the root: `8888`, `=`, `{`, plus extension-less files named after commands or business terms (`admin-server`, `applyRefund`, `ORDER_REFUND`, `certificate`, `returned`)
- A file named after a command error message (with spaces and newlines), committed once and later deleted in the working tree, leaving a dangling deletion state
- Names with broken spacing or double dots: `New Text Document.txt`, `plan..md`

**Impact**: pollutes the root; may shadow real directories/files; hides operation accidents; breaks tools that parse file lists.

**Prevention**: R8; verify redirect targets and quoting before running shell commands; delete stray files immediately after a failed command; inspect `git status --porcelain -z` at wrap-up; report historical accident files instead of keeping them.

---

## 5. Throwaway scripts everywhere [M]

**Symptoms**
- Root series `_diff9a_deploy_run.py` … `_diff9f_finalize_run.py` plus `_diff_notes.txt`
- Hundreds of `_deploy_*_run.py`, `_fix_*`, `_check_*`, `verify_*`, `_probe_*`, `_remote_*` snapshots inside scratch dirs
- Project-root scripts like `get_token.js`, `get_admin_token.js`, `init_test_account.js`, `check_balances.js`
- Script names stacked with random / numbered / emotional suffixes: `final2`, `v2`, `fix2`, `_new`, `_again`
- Remote automation one-offs (`.exp`, `.sh`) committed with hardcoded hosts and credentials

**Impact**: real entry points become indistinguishable; scripts often hardcode accounts, passwords or tokens; successors are afraid to delete them.

**Prevention**: R2 / R5 / R7; throwaway scripts go to `.tmp/` and are deleted after use; if kept, move to `scripts/` with verb-object names and a header documenting purpose, usage and owner; never let `_`-prefixed temp names into formal directories.

---

## 6. Scattered tests and committed test artifacts [M]

**Symptoms**
- A repo-root `tests/` drawer mixing `benchmark_rpc.js`, `stress_test_debug.js`, `load_test_performance.js`, `test_*.js` and shared helpers, owned by no project
- Committed test leftovers: `selenium-profile-*/` (several profiles, tens of thousands of files), `artifacts/` full of screenshots, `login.png`, HTML reports, downloaded files
- Pseudo tests scattered around: `.tmp_ssh/test_*.py`, `debug/test_*.sh`, project-root `check_*.js`, `verify_*.py`
- A standalone root `tests/package.json` unrelated to any application

**Impact**: tests cannot run reliably or be attributed; browser profiles enter git; real tests blur into one-off verification.

**Prevention**: R5; real tests live in their project's `tests/`; delete one-off verification scripts; write test artifacts to gitignored output (`test-results/`, `playwright-report/`, `tests/artifacts/` ignored); CI runs only canonical test directories.

---

## 7. Parallel build outputs and committed binaries [H]

**Symptoms**
- Multiple parallel outputs for one project: `build/ build1/ build2/ build3/`, `dist/ dist_legacy/ dist_legacy_tk/`, `release/ exe/`
- Variant directories instead of build flags: `exe1/ exe1-locked/ exe1-unlocked/`, `dist_integrated_map/ dist_run_20260807_root/ dist_test_track/`
- Compile intermediates at the root: `*.obj`, `*.dll`, `*.zip`, `*.bin`, generated csv, `temp_test.dat`, `build2.zip`, `__MACOSX/`
- `.git` bloated to GB scale (years of binary history)
- Huge SDK / installer directories dropped inside the project: `Windows SDK 2.3.1/`, `build-env/`, bundled browser binaries, leftover `*.zip` files

**Impact**: disk and git explosion; nobody knows which output is valid; slow CI/clones; unmergeable binary conflicts.

**Prevention**: R6; one canonical gitignored output directory; switch targets via flags/env vars instead of copying directories; distribute large files via Releases or object storage; clean intermediates promptly.

---

## 8. Vendored third-party sources and reverse-engineering dumps [H]

**Symptoms**
- Whole third-party source trees committed into a project (thousands of files, including upstream testdata with sample keys)
- Reverse-engineered / decompiled output committed wholesale: a directory with 8,000+ decompiled `.java` files plus resources, in numbered sub-folders
- Old version full-package copies: `other/old/...`, `tools/old/`
- Dumping-ground dirs: a `tools/` mixing five unrelated projects plus `mainserver_backup.py`

**Impact**: the repo drowns in code nobody owns; licensing and security risk; upgrades are painful; every search returns noise.

**Prevention**: R6; dependencies via package managers; reference sources outside the repo or in a gitignored `vendor-ref/`; if vendoring is unavoidable, pin a version and document origin and upgrade method in a `vendor/README`; never commit decompiled output.

---

## 9. Naming chaos, typos and broken categorization [M]

**Symptoms**
- Typo directories: `runnner-svc` (three n's), `drvier-api` (transposed), `r2manger` (missing letter)
- Inconsistent styles in one workspace: `OrderUploadApp` (PascalCase), `order-admin-web` (kebab-case), `orderservicepythonsrv` (run-together lowercase)
- Broken categorization: a purely numeric directory (`42/`) hiding eight sub-projects, a non-ASCII directory used as a category, `other/` (1,900+ tracked files of everything), `tools/` (a camp of unrelated projects)
- Document names: `sql.md` + `sql2.md`; two near-duplicate planning docs (`feature-full-report-and-plan.md` vs `feature-plan.md`); `plan..md`; `New Text Document.txt`; `update_server_again.exp`
- The same project mixing `README.md` / `readme.md` / `Readme.md`, and `Update.MD` with an uppercase extension
- `old/` existing in two places (`tools/old`, `other/old`) with no explanation

**Impact**: cross-platform path and case issues; hard to search or reference; no authoritative version; folder semantics collapse.

**Prevention**: R7; spell-check new directory names; one naming style per level; semantic directory names; merge near-duplicate docs; one central `archive/`; search all references before renaming (see layout-and-naming.md).

---

## 10. Secrets committed to the repo [H]

**Symptoms**
- Plaintext credential docs at the root: `server-passwords.md`, `storage-keys.md`
- Tracked environment and key files: `.env.local`, `.env.production`, `.dbg/*.env`, `private_key.pem`, `cert.pem`, `.service_token`, release keystores (`*-release.jks`)
- Third-party testdata key samples committed along with vendored code (`client-ca.key`, `client.key`)
- `.gitignore` later gained `.dbg/` and `.tmp_*/`, but the files were already tracked, so the rules do not apply
- Server passwords and DB credentials hardcoded in scripts and docs

**Impact**: public credential leak; expensive rotation; compliance incident; retained forever in `.git` history.

**Prevention**: R10 / R11; `.gitignore` before files exist; `.env.example` placeholders; run `git ls-files -ci --exclude-standard` periodically; on leak = rotate first, then purge history (`git filter-repo` / BFG) with approval, then audit access logs. Deleting the file alone is useless.

---

## 11. Missing basics and empty shells [M]

**Symptoms**
- Most of dozens of top-level projects have no README, no `.gitignore`, no handoff doc; only a rare one has `handoff.md`
- Empty shells mixed with live projects: directories with 1-5 files and no manifest, placeholder dirs next to production services
- Misplaced responsibilities: an `Android/` directory, `public/`, `backupdatabase/`, `exports/` inside a backend service
- Handoff info scattered across several unrelated root docs (an operations manual, a deployment status file, a deploy guide, a lowercase `readme.md`)

**Impact**: very high takeover cost; nobody knows what runs and what can be deleted; project boundaries blur.

**Prevention**: R9 + the handoff template; scaffold new projects with `README.md` + `HANDOFF.md` + `.gitignore`; move abandoned/empty projects into `archive/` with a status note; keep deployment info in one authoritative handoff doc.

---

## 12. Many unrelated projects sharing one git repo [H]

**Symptoms**
- One root `.git` managing 50+ top-level directories, ~20k tracked files, hundreds of uncommitted changes, `.git` over 1 GB
- Orphan root `package.json`; root-level `tests/` and `tools/` pretending to serve every project
- No workspace manifest and no project index; one commit mixes unrelated projects; build scripts can touch other projects accidentally
- Sensitive projects sharing repo permissions with ordinary ones

**Impact**: huge diff noise; no independent versioning / CI / permissions; frequent conflicts; one leak compromises everything.

**Prevention**: R11; prefer one repo per project; if a monorepo is required, use an explicit layout (`apps/ services/ packages/ tools/ docs/`) with a workspace manifest, a root README project index and per-project README / HANDOFF; the workspace root is an orchestration layer only. Splitting an existing attic repo is its own task (see workflow-and-exceptions.md).

---

## 13. Agent behavior anti-patterns [M]

**Symptoms**
- Defaulting new files to the project root / current directory instead of creating the proper subdirectory
- "Let me write a quick temp script" -> creates `check_xxx.py` at the root and never deletes it
- Copying whole project trees into `xxx_baseline/`, `xxx_backup/`, `xxx_clean/` to compare results
- Cloning a reference repository **into** the working tree, leaving a nested `.git`
- Naming scripts with `_`, `final`, `v2`, `fix2`, `again` and stacking them endlessly
- Leaving verification logs, screenshots, build logs and started dev servers running at the end of the task
- Moving or deleting existing files without approval; deleting a tracked file without fixing the index
- Copying passwords from config into markdown docs, command echoes or test scripts
- Using `git clean -fdx`, `git reset --hard` or `git checkout -- .` to "tidy up", destroying the user's uncommitted work
- Starting a fresh structure without reading the handoff document when taking over

**Prevention**: follow fskill Phases 0-4; confirm before any deletion/move; scratch only in `.tmp/`; no destructive git commands (R13); stop what you started (R14); run the delivery gate and the audit script at wrap-up.

---

## 14. No delivery gate [M]

**Symptoms**
- After delivery, `git status` shows hundreds of mixed changes including accident files, temp dirs, logs and unignored artifacts
- Handoff docs not updated; successors cannot find entry points, commands or deployment locations
- Tracked junk and `.gitignore` stay inconsistent for months

**Prevention**: Phase 3 delivery gate + `python <skill-dir>/scripts/fskill_audit.py .` + update `HANDOFF.md`.

---

## 15. Accident names inside the git index [H]

**Symptoms**
- A tracked file whose name contains a newline or other control characters (a shell error message that became a filename), still present in the index although deleted from the working tree, so `git status` shows a permanent dangling deletion
- Tracked zero-byte redirect targets (`8888`, `=`, `{`), business-term filenames with no extension, `foo..md`, `xxx (1).csv`
- Plain `git status` output becomes unparsable because filenames contain newlines or quoting

**Impact**: the index can never become clean; tools and scripts that parse `git status` break; the accident stays invisible in file browsers.

**Prevention**: R8; inspect the index too (`git ls-files`, `git status --porcelain -z`), remove such entries with `git rm --cached`, and quote/verify redirect targets before running commands.

---

## 16. Embedded repositories and stray reference clones [M]

**Symptoms**
- A directory cloned for reference keeps its own `.git` inside the project (demo repos, upstream sources, a downloaded tool)
- Untracked, un-ignored nested repos showing up as permanent `??` entries; sometimes added as accidental gitlinks (mode 160000) without `.gitmodules`
- Extracted archives of upstream projects (`xxx-main/`, `xxx-0.1.2/`) committed whole

**Impact**: history and file counts explode; `git add -A` behaves unpredictably; nobody knows whether the nested tree is source or reference; upgrades are manual and silent.

**Prevention**: R6/R11; keep reference clones **outside** the repo (or in a gitignored `vendor-ref/` with the `.git` removed); if a nested project must be tracked, declare it as a submodule; document provenance and version.

---

## 17. Orphan manifests and conflicting lockfiles [M]

**Symptoms**
- A root `package.json` containing only two dependencies, no `name`/`version`/`scripts`, created by a one-off `npm install <pkg>` in the wrong directory, plus a committed `package-lock.json`
- `package-lock.json` + `yarn.lock` + `pnpm-lock.yaml` in the same directory; `requirements.txt` + `Pipfile` + `pyproject.toml` all drifting apart
- A standalone `tests/package.json` unrelated to any application
- Manifests with no matching source code next to them

**Impact**: the wrong dependency set gets installed; CI and local builds diverge; the root looks like a project when it is a workspace.

**Prevention**: R6/R11; install dependencies inside the owning sub-project; keep exactly one lockfile per package manager and delete the others; remove manifests that have no code.

---

## 18. Version-stacked files instead of git history [M]

**Symptoms**
- Packaging specs accumulated per release: `app_v2.spec`, `app_v3.spec` … `app_v9.spec`, `app_v9_fix.spec`
- `handler.js` + `handler2.js`, `sql.md` + `sql2.md`, `plan.md` + `plan-final.md` + `plan-final-v2.md`
- `foo_new.py`, `foo_fixed.py`, `foo_old.bak`, `xxx copy.js`, `xxx (1).csv`
- Near-duplicate documents where one supersedes the other (`feature-plan.md` vs `feature-full-report-and-plan.md`)

**Impact**: nobody knows which copy is live; fixes land in the wrong file; searches return three variants; the repo grows without gaining history.

**Prevention**: R7/R9; use git branches/tags/commits for versions; keep one live file per responsibility; when a doc supersedes another, merge and delete the old one (or move it to `archive/` with a note).

---

## 19. Heavy generated, log and scratch artifacts left on disk [H]

**Symptoms**
- A single runtime log grown to gigabytes inside a build/release output directory
- Installer packages, portable zips, bundled browser binaries and packaged executables left in `release/`, `exe/`, `setup/`, `dist_prot/`
- Baseline/scratch directories holding full project copies (hundreds of MB, tens of thousands of files)
- `.git` bloated to GB scale because binaries were committed for years
- Everything is "ignored", so nobody notices the disk, backup and sync cost

**Impact**: clones, backups, IDE indexing, antivirus and cloud sync crawl; the disk fills up; the real source is a few MB inside tens of GB of residue.

**Prevention**: R3/R4/R6; one canonical gitignored output dir; rotate and cap logs (`logs/` with size limits); delete scratch at task end; distribute big artifacts via Releases / object storage / Git LFS; prune ignored output regularly (the audit reports `heavy_dirs` with sizes).

---

## 20. Agent and IDE local state mixed into the repo [M]

**Symptoms**
- Per-user IDE and agent directories committed (`.idea/`, `.vscode/` with personal settings, `.history/`, and the local state dirs of AI tools), or the opposite: project-wide agent rules kept only in a gitignored local dir so teammates and other agents never see them
- Session dumps, memory files, prompt logs and generated plan/todo/report files (`IMPLEMENTATION_PLAN.md`, `ANALYSIS.md`, `SUMMARY.md`) left at the root
- Several agents' rule files coexisting with contradictory instructions and no owner

**Impact**: personal state leaks between machines; shared rules are invisible to the team; the root fills with one-shot agent output.

**Prevention**: R1/R9/R11; commit only intentional shared rules (`AGENTS.md`, `CLAUDE.md`, the tool's project rules dir); gitignore local state and caches; agent-generated plans and reports go to `docs/plans/` and are merged or deleted once superseded.

---

## 21. Stale documentation and drifted references [L]

**Symptoms**
- README describes directories that no longer exist (a `temp/` or IDE-rules section for something deleted long ago)
- Handoff/deployment docs point at database files, entry points or ports that moved
- Several overlapping "authoritative" docs (an operations manual, a deployment status file, a deploy guide, a pile of debug notes) with no single source of truth
- Duplicated instructions living both in the repo and on the server, with only one copy updated

**Impact**: the first thing a successor reads is wrong; time is wasted re-discovering the truth; agents act on outdated paths.

**Prevention**: R9; one README + one HANDOFF per project, topic docs under `docs/`; verify referenced paths at takeover (the audit reports `docs_stale_refs`); record "verified at <date>" in HANDOFF; keep server-side operation notes in the server's root directory and link to them from HANDOFF instead of copying.

---

## 22. Incomplete `.gitignore` producing permanent untracked noise [M]

**Symptoms**
- `.gitignore` covers `build/` and `dist/` but not the project's real output names (`build314/`, `dist_prot/`, `exe/`, `release/`, `package/`, `data/`, `.runtime/`)
- No `.env` rule while `.env.local` / `.env.production` sit in the tree (and some are already tracked)
- Hundreds of `??` entries in `git status`, so real changes cannot be reviewed
- Rules added **after** the files were committed, so they silently do nothing

**Impact**: `git status` stops working as a delivery gate; junk keeps getting committed by `git add -A`; secrets sneak in.

**Prevention**: R11; write the baseline `.gitignore` at scaffold time (layout-and-naming.md); after adding rules run `git ls-files -ci --exclude-standard` and `git rm -r --cached` for what is already tracked; keep the ignore list aligned with the project's actual output names. Beware the opposite failure too — rules so wide that they swallow real source (#29), which is far more expensive than this noise.

---

## 23. Sub-project roots used as second dumping grounds [M]

**Symptoms**
- Inside a service directory: `check_*.js`, `get_token.js`, `init_test_account.js`, `readfile.js`, `example.csv`, `test1.csv`, `data.sqlite`, `public_key.pem`, `Update.MD`, `Readme.md`, `vite.svg`, a stray `index.html`, ad-hoc `.sh` / `.exp` deploy scripts
- Responsibility leaks: `Android/`, `backupdatabase/`, `exports/`, `public/`, `dev/` inside a backend service; runtime data next to source
- No README/HANDOFF in the sub-project, or three differently cased readmes

**Impact**: the same mess repeats N times in a workspace; each sub-project must be decoded separately; runtime data gets committed or deleted by accident.

**Prevention**: R1/R2/R5/R12 applied **per project root**, not only at the repo root; each sub-project gets README + HANDOFF + `.gitignore` coverage; scripts to `scripts/`, data to gitignored `data/`, docs to `docs/`. The audit checks every discovered project root, not just the top level.

---

## 24. Credentials and production data inside file content [H]

**Symptoms**
- Hardcoded passwords, API keys, tokens and connection strings in source, deploy scripts, config files and one-off scripts (`_deploy_*_run.py` writing `.env` content inline)
- Markdown notes containing server passwords, storage keys, database/cache connection strings, IPs, ports and account names
- Debug evidence (`.dbg/*.env`), captured sessions and ndjson dumps committed with real credentials
- Production screenshots, exported CSVs, real user photos and database files used as test fixtures

**Impact**: instant leak on any repo share or push; rotation and incident-response cost; privacy/compliance exposure; history keeps the secret forever.

**Prevention**: R10; only placeholders in the repo (`.env.example`), secrets injected from the environment or a secret manager; fixtures are synthetic; debug evidence stays gitignored and is deleted after use; on discovery report **paths only**, rotate first, then purge history (`git filter-repo` / BFG) with explicit approval.

---

## 25. Localized junk names and credential docs [M]

**Symptoms**
- The OS/Explorer copy word is in the user's language, so English-only checks miss it: `系统 - 副本`, `rebuild - 副本.7z`, `拷贝(1)`, `複本` (Traditional)
- Default folder/doc names in the local language: `新建文件夹`, `新建文本文档.txt`, `未命名`, `无标题`
- Credential notes whose *name* is the leak, written locally: `服务器密码.md`, `服务器凭证`, `口令.txt`, `密钥` (an extension-less file is still a secret)
- Catch-all directories named in the local language: `其它`, `杂项`, `资料`, `备份`
- Non-ASCII content directories being wrongly flagged as bad naming, when the real issue is only inconsistency within a level (see R7)

**Impact**: the same accidents as #4 / #9 / #10 but invisible to an English-only eye; plaintext credentials survive because nobody thought a Chinese filename counted.

**Prevention**: R7 / R10; treat localized copy/junk/untitled names and localized credential keywords exactly like their English counterparts; a public certificate (`cert.pem`, `ca.pem`, `*.crt`) is *not* a secret — distinguish it from a private key (`*.key`, `*_private.pem`) so the report stays trustworthy; content/data dirs may keep the team language but stay consistent.

---

## 26. Scratch hidden behind a leading dot [M]

**Symptoms**
- Probe / analysis leftovers written as dotfiles at the root: `.probe.ps1`, `.deep2.py`, `.adbdeep.py`, `.analysis_out.txt`, `.offline.txt`, `.windows_out2.txt`
- They slip past "config dotfiles are allowed at root" because a leading dot used to imply a tool config
- Near-duplicate pairs of them (`.abc.txt` / `.offline_abc.txt`) accumulating like #18

**Impact**: the root quietly fills with disposable hidden files that `ls` and many file browsers hide, so they never get cleaned; they read as configs to a fresh agent session.

**Prevention**: R1 / R3 / R7; a leading dot is not a licence to be scratch — only real tool-config dotfiles (`.gitignore`, `.eslintrc`, `.env`, …) belong at root; hidden scratch goes to `.tmp/` (gitignored) and is deleted at task end.

---

## 27. A working folder with no git, or a loose wrapper of unrelated projects [M]

**Symptoms**
- An entire project directory has **no `.git`** at all — hygiene is even worse because nothing was ever ignored, and history / tracked-junk / ignored-but-tracked cannot be assessed
- A top-level folder that is just a *wrapper* around several unrelated sub-projects, with no workspace manifest, no root README index and no shared build (an "attic" directory, git or not)
- Bundled toolchains (`python310/`, `jdk-21/`, `ghidra_*/`, `android-ndk/`) and extracted APKs committed or left loose inside such a folder

**Impact**: no rollback, no delivery gate, no blame; the successor cannot tell which sub-folder is which project; foreign code inflates every search and every disk measurement.

**Prevention**: R11 / R6; recommend `git init` (the auditor still runs all filesystem rules and flags `no_vcs`); give a wrapper folder either a real workspace layout (manifest + README project index + per-project docs) or split it; keep toolchains and every third-party tree out of the project as a unit.

---

## 28. Oversized entry document acting as a wiki [L]

**Symptoms**
- `README.md` or `HANDOFF.md` grown to hundreds of KB (a 400 KB+ entry doc) holding every topic, deployment note and debug log inline
- Deployment/operations detail living only inside a giant README rather than `docs/` or a server-side operation note

**Impact**: the entry point is unreadable, diffs are huge, and the information a successor actually needs (layout, commands, ports, do-not-touch) is buried under history.

**Prevention**: R9; keep the entry doc a table of contents, split topic sections into `docs/` (and, for server operations, into the server root `.md` linked from `HANDOFF.md`); the auditor flags root `.md`/`.txt` entry docs past a size threshold as `docs_sprawl`.

---

## 29. Over-broad ignore rules silently dropping source [H]

**Symptoms**
- A prefix glob meant for build output: `build*/` — which also matches a source directory named `builder/`, `buildsystem/` or `buildtools/`; likewise `dist*/` matching `distortion/`, `out*/` matching `outbox/`
- Generic directory names left unanchored, so they match at **every** level: `data/` swallowing `src/data/`, `models/` swallowing a Django `app/models/` package, `env/` swallowing a Python package named `env`, `bin/` swallowing a project's own `bin/` scripts, `release/` swallowing a `release/` folder of release notes and scripts
- Blanket extension rules that also cover files the project needs: `*.pem` ignoring a public CA bundle the container build depends on, `*.jar` ignoring the Gradle/Maven wrapper jar, `*.log` ignoring a committed changelog named `*.log`
- The result is invisible: `git add -A` reports nothing, `git status` stays clean, and the file simply never exists in the repository

**Impact**: real source code, configs and required assets are silently never committed. The project builds on the author's machine and fails on every fresh clone; the loss is discovered weeks later, and the missing file may be unrecoverable. Far worse than the noise an incomplete ignore list causes.

**Prevention**: R11; anchor generic names with a leading `/` (`/data/`, `/models/`, `/bin/`), spell out build variants instead of globbing (`build[0-9]*/`, `build[-_]*/`), and re-include required files explicitly (`!cert.pem`, `!gradle/wrapper/gradle-wrapper.jar`). Anchoring only fixes the **nested** case: `/env/` still ignores a root-level `env` package, so negate it (`!env/`) or rename the package when the project genuinely has one. After writing or editing any rule, prove it only hits what you meant: `git check-ignore -v src/data/helper.py builder/x.js app/models/user.py` — **any** output means the rule is too wide. Review the full effect with `git status --ignored`, and confirm a fresh clone builds (`git clone <repo> /tmp/verify && build`) before delivery.
