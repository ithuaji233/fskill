# Anti-Patterns Catalogue

This is fkill's master list of symptoms, distilled from a read-only survey of real AI-assisted development workspaces. It covers all common folder hygiene problems. When any symptom appears, apply the matching rule.

Severity: **[H]** high (security / size / irreversible risk), **[M]** medium (maintainability), **[L]** low (polish / conventions).

---

## 1. Root directory as a dumping ground [M]

**Symptoms**
- One-off scripts piled at the root: `check_missing.js`, `clean_finance.js`, `remove_unused.py`, `replace_importer.py`, `restart_server.sh`, `start_all.sh`, `sync_handler2.sh`, `update_cors.exp`, `verify_files.sh`
- Orphan manifest: root `package.json` + `package-lock.json` declaring two dependencies, no name/version, no matching source code
- Stray images and data at the root: `error_screenshot.png`, `tmp_sport_work_phone.png`, `test1.csv`, `example-sheet1.csv`, `data.sqlite`, `vite.svg`, `index.html`
- Dozens of markdown/text files scattered at the root: `sql.md`, `sql2.md`, `bin.md`, `qstash.md`, `github.md`, `DEPLOY_GUIDE.md`, `payload_contract.md`, `readme.md`, a 600 KB `New Text Document.txt`
- The same problem inside project roots: `check_consistency.js`, `check_schema.js`, `check_wallets.js`, `get_token.js`, `get_admin_token.js`, `init_test_wallet.js`, `readfile.js`, `example.csv`, `test1.csv`, `university-upload-sheet1.csv` left in a server root

**Impact**: entry points and real configs get buried; newcomers and fresh agent sessions cannot tell which files are alive; junk only grows.

**Prevention**: R1 root allowlist + R2 decide placement first + R9 consolidate docs.

---

## 2. Leftover scratch / baseline directories [H]

**Symptoms**
- Sibling temp directories at repo root: `.tmp_xxx_parity_baseline/`, `.tmp_xxx_status_baseline/`, `.tmp_xxx_baseline/`, `.tmp_xxx_build/` (containing `xxx.tar`), `.tmp_xxx_clean/` (a full project-tree copy, 10k+ files, ~100 MB), `.tmp_slider_baseline/`, `.tmp_ssh/` (1,400+ top-level entries, 4,000+ files, 100+ MB of one-off deploy/verify scripts and remote snapshots)
- Backup copies: `dist_backup_before_ui_build/`, `*_backup*`, `*_before_*`, `*_clean/`
- Extracted reference dirs: `_xxx_extract/`, `_xxx_demo_ref/`, `*_extract/`, `__MACOSX/`
- `.gitignore` contains `.tmp_*/` / `.dbg/`, yet those files were **already tracked**, so the rules have no effect

**Impact**: repo size explodes; `git status` noise; copies get edited by mistake thinking they are source; slow clones.

**Prevention**: R3 scratch only in `.tmp/`, deleted after use; use `git stash` / `git worktree` / temp branch / `git diff` for baselines instead of tree copies; untrack already-tracked junk with `git rm -r --cached` (see R11).

---

## 3. Debug artifacts and logs left behind [H]

**Symptoms**
- Dozens of paired run logs in project roots: `run_ios_20261129_033229.err.log` / `.out.log`, `build314.log`, `build314_new.log`, `run_local.out.txt`, `printer_agent.log`, `dyj_console_restart.err.txt`
- `.dbg/` containing `.env` snippets (`*.env`) and `.ndjson` debug logs — tracked by git
- Runtime data at project root: `printer_agent.sqlite3`, `data.sqlite`, `.runtime/`, token files like `.xxx_socket_token`
- A `debug/` drawer mixing dozens of `test_*.js`, `test_*.sh`, screenshots `codelabel_*.png`, `dist_backup_before_ui_build/` and `debug-*.md`

**Impact**: logs often contain sensitive data (paths, keys, phone numbers); repo bloat; `debug/` becomes a second junk drawer.

**Prevention**: R4 logs in gitignored `logs/`, debug evidence in gitignored `.dbg/`; write conclusions as `docs/debug/` documents instead of hoarding raw junk.

---

## 4. Redirect accidents and junk file names [H]

**Symptoms**
- Zero-byte junk files scattered at root: `8888`, `=`, `{`, plus extension-less files named after commands or business terms (`agent-admin-server`, `applyPluginStationRefund`, `ORDER_REFUND`, `certificate`, `returned`)
- A file named after a command error message (with spaces / newlines), committed once and later deleted in the working tree, leaving a dangling deletion state
- Names with broken spacing or double dots: `New Text Document.txt`, `plan..md`

**Impact**: pollutes root; may shadow real directories/files; hides operation accidents; looks unprofessional.

**Prevention**: R8; double-check redirect targets before running shell commands; delete stray files immediately after failed commands; inspect `git status` at wrap-up; report historical accident files instead of keeping them.

---

## 5. Throwaway scripts everywhere [M]

**Symptoms**
- Root series `_xxx_diff9a_deploy_run.py` ... `_xxx_diff9f_finalize_run.py` plus `_diff_xxx.txt`
- Hundreds of `_deploy_*_run.py`, `_fix_*`, `_check_*`, `verify_*`, `_probe_*`, `_remote_*` snapshots inside scratch dirs
- Project root scripts like `get_token.js`, `get_admin_token.js`, `init_test_wallet.js`, `check_wallets.js`, `_xxx_diff.py`
- Script names stacked with random / numbered / emotional suffixes: `final2`, `v2`, `fix2`, `_new`, `_again`

**Impact**: real entry points become indistinguishable; scripts often hardcode accounts, passwords or tokens; successors are afraid to delete them.

**Prevention**: R2 / R5 / R7; throwaway scripts go to `.tmp/` and are deleted after use; if kept, move to `scripts/` with verb-object names and a header documenting purpose, usage and owner; never let `_`-prefixed temp names into formal directories.

---

## 6. Scattered tests and committed test artifacts [M]

**Symptoms**
- A repo-root `tests/` drawer mixing `benchmark_rpc.js`, `stress_test_debug.js`, `load_test_performance.js`, `test_*.js`, `plugin_station_test_utils.js` with no owning project
- Committed test leftovers: `selenium-profile-*/` (multiple profile dirs), `artifacts/`, `login.png`, reports and downloads
- Pseudo tests scattered around: `.tmp_ssh/test_*.py`, `debug/test_*.sh`, project-root `check_*.js`, `verify_*.py`
- A standalone root `tests/package.json` unrelated to any application

**Impact**: tests cannot run reliably or be attributed; profile dirs with tens of thousands of files enter git; tests blur into one-off verification.

**Prevention**: R5; real tests live in their project's `tests/`; delete one-off verification scripts; write test artifacts to gitignored output (`tests/artifacts/` ignored, or a global `test-results/`); CI only runs canonical test directories.

---

## 7. Parallel build outputs and committed binaries [H]

**Symptoms**
- Multiple parallel build outputs for one project: `build/ build1/ build2/ build3/`, `build314/ build314_tk/`, `dist/ dist314/ dist314_tk/`, `release/ exe/`
- Variant directories instead of build flags: `exe1/ exe1-locked/ exe1-unlocked/`, `dist_integrated_xxx/ dist_run_2026xxxx_root/ dist_test_track/`
- Compile intermediates at the root: `*.obj`, `*.dll`, `*.zip`, `*.bin`, generated csv, `temp_test.gga`, `build2.zip`, `__MACOSX/`
- `.git` bloated to GB scale (years of binary history)
- Huge SDK / installer directories dropped inside the project: `Windows SDK 2.3.1/`, `build-env/`, leftover `*.zip` at project root

**Impact**: disk and git explosion; nobody knows which output is valid; slow CI/clones; unmergeable binary conflicts.

**Prevention**: R6; keep one canonical gitignored output directory; switch build targets via flags/env vars instead of copying directories; distribute large files via Releases or object storage; clean intermediates promptly.

---

## 8. Vendored third-party sources and reverse-engineering dumps [H]

**Symptoms**
- Whole third-party source trees committed into a project: `rclone/` (thousands of files, including testdata `*.key`), `adb_kit-main/`, `FloatingX/`, `fcitx5-android-0.1.2/`, `yidan-vue/`
- Reverse-engineered / decompiled output committed wholesale: an analysis directory with 8,000+ decompiled `.java` files and resources
- Old version full-package copies: `other/old/...`, `tools/old/`
- Dumping-ground dirs: `tools/` mixing `chaxnodejs/ gui/ nodejs/ yidan-vue/ old/ mainserver_backup.py`

**Impact**: the repo drowns in non-owned code; licensing and security risk; upgrades become painful; search results are noise.

**Prevention**: R6; dependencies via package managers; reference sources outside the repo or in gitignored `vendor-ref/`; if vendoring is unavoidable, pin a version and document origin and upgrade method in a `vendor/README`; never commit decompiled output.

---

## 9. Naming chaos, typos and broken categorization [M]

**Symptoms**
- Typo directories: `runnnerctrlvue` (three n's), `onedirverapi` (driver misspelled), `r2mange` (manage missing a letter)
- Inconsistent styles: `AgentUploadApp` (PascalCase), `agent-admin-web` (kebab-case), `chaxnodejsserverpy` (run-together lowercase), `wxminiappchaxun`, `photoshowctrlapp`
- Broken categorization: purely numeric directory `29/` (8 sub-projects hidden inside), a non-ASCII directory used as a category, `other/` (1,924 tracked files of everything), `tools/` (a camp of unrelated projects)
- Document names: `sql.md` + `sql2.md`; two near-duplicate planning docs (`feature-full-report-and-plan.md` vs `feature-plan.md`); `plan..md`; `New Text Document.txt`; `update_server_again.exp`
- The same project mixing `README.md` / `readme.md` / `Readme.md` casing
- `old/` existing in two places (`tools/old`, `other/old`) with no explanation

**Impact**: cross-platform path case issues; hard to search or reference; no authority version; folder semantics collapse.

**Prevention**: R7; spell-check new directory names; one naming style per repo; semantic English directory names only; merge near-duplicate docs; one central `archive/`; search all references before renaming (see layout-and-naming.md).

---

## 10. Secrets committed to the repo [H]

**Symptoms**
- Plaintext credential docs at root: `server-passwords.md`, `r2-storage-keys.md`
- Tracked environment and key files: `.env.local`, `.env.production`, `.dbg/*.env`, `private_key.pem`, `cert.pem`, `.xxx_socket_token`, `public_key.pem`
- Third-party testdata key samples committed along with vendored code (`client-ca.key`, `client.key`, ...)
- `.gitignore` later gained `.dbg/` and `.tmp_*/`, but files were already tracked so the rules do not apply
- Server passwords, DB credentials hardcoded in scripts / docs

**Impact**: public credential leak; expensive rotation; compliance incident; permanently retained in `.git` history.

**Prevention**: R10 / R11; `.gitignore` before files exist; `.env.example` placeholders; periodically run `git ls-files -ci --exclude-standard` to detect ignored-but-tracked files; on leak = rotate secrets + purge git history (`git filter-repo` / BFG) + audit access logs; deleting the file alone is useless.

---

## 11. Missing basics and empty shells [M]

**Symptoms**
- Most of dozens of top-level projects have no README, no `.gitignore`, no handoff doc; only a rare one has `handoff.md` / `project-handoff.md`
- Empty shells mixed with live projects: directories with only 3-5 files (`runnerserver/`, `camphotouploadserver/`, `ordershowserver/`, `DownloadCenter/` with a single file)
- Misplaced responsibilities: an `Android/` directory, `public/`, `backupdatabase/`, `exports/` inside a backend server directory
- Handoff info scattered across multiple unrelated root docs (`server-handoff-manual.md`, `server-deployment-status.md`, `DEPLOY_GUIDE.md`, `readme.md`)

**Impact**: very high takeover cost; nobody knows what runs and what can be deleted; project boundaries blurred.

**Prevention**: R9 + handoff template; scaffold new projects with `README.md` + `HANDOFF.md` + `.gitignore`; move abandoned/empty projects into `archive/` with status noted; keep deployment info in one authoritative handoff doc.

---

## 12. Many unrelated projects sharing one git repo [H]

**Symptoms**
- One root `.git` managing 50+ top-level directories, ~20k tracked files, hundreds of uncommitted changes, `.git` over 1 GB
- Orphan root `package.json`; root-level `tests/` and `tools/` pretending to serve every project
- No workspace manifest; one commit mixes unrelated projects; build scripts may touch other projects accidentally
- Sensitive projects sharing repo permissions with ordinary ones

**Impact**: huge diff noise; no independent versioning / CI / permissions; frequent conflicts; one leak compromises everything.

**Prevention**: R11; prefer one repo per project; if a monorepo is required, use an explicit layout (`apps/ services/ packages/ tools/ docs/`) + root README project index + per-project README / HANDOFF / `.gitignore`; the workspace root is an orchestration layer only.

---

## 13. Agent behavior anti-patterns [M]

**Symptoms**
- Defaulting new files to the project root / current directory instead of creating a proper subdirectory
- "Let me write a quick temp script" -> creates `xxx_check.py` at the root and never deletes it
- Copying whole project trees into `xxx_baseline/`, `xxx_backup/`, `xxx_clean/` to compare results
- Naming scripts with `_`, `final`, `v2`, `fix2`, `again` and stacking them endlessly
- Leaving verification logs, screenshots and build logs at the repo root
- Moving or deleting existing files without user approval; deleting a tracked file without fixing the index
- Copying passwords from config into markdown docs, command echoes or test scripts
- Starting a fresh structure without reading the handoff document when taking over

**Prevention**: strictly follow fkill Phases 0-4; confirm before any deletion/move; scratch only in `.tmp/`; run the delivery gate and audit script at wrap-up.

---

## 14. No delivery gate [M]

**Symptoms**
- After delivery, `git status` shows hundreds of mixed changes including accident files, temp dirs, logs and unignored artifacts
- Handoff docs not updated; successors cannot find entry points, commands or deployment locations
- Tracked junk and `.gitignore` stay inconsistent for months

**Prevention**: Phase 3 delivery gate + `python scripts/fkill_audit.py .` + update `HANDOFF.md`.
