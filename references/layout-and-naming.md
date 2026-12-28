# Layout, Naming & Templates

This file holds the operational details behind fskill: the root allowlist policy and `.fskillignore`, standard layout templates per ecosystem, the `.gitignore` baseline, naming rules, README / HANDOFF / workspace-index / debug-record templates, the rename protocol, platform notes and the audit tool reference.

---

## 1. Root Directory Allowlist

The rule is a **policy, not a fixed file list**: a project root may contain only files that are (a) entry documents, (b) dependency manifests / lockfiles, (c) build, tool, CI or platform configs, (d) framework-required entry files, or (e) dotfiles. Anything else belongs in a subdirectory.

| Category | Allowed examples |
|---|---|
| Entry docs | `README.md`, `README.<lang>.md`, `HANDOFF.md`, `LICENSE*`, `COPYING`, `NOTICE`, `CHANGELOG.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `CODEOWNERS`, `CITATION.cff`, `llms.txt` |
| Agent entry files (shared, intentional) | `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `QODER.md`, `CURSOR.md`, `WINDSURF.md`, `COPILOT.md`, `SKILL.md`, `.cursorrules`, `.fskillignore` |
| Git / editor / tool dotfiles | `.gitignore`, `.gitattributes`, `.gitmodules`, `.editorconfig`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, `.ruby-version`, `.env.example`, `.env.sample`, `.prettierrc*`, `.eslintrc*`, `.dockerignore`, `.npmrc`, `.yarnrc*`, `.golangci.yml`, `.pre-commit-config.yaml`, `.coveragerc`, `.flake8`, `.pylintrc`, `.ruff.toml` |
| Dependency manifests & locks | `package.json`, `package-lock.json`, `pnpm-lock.yaml`, `pnpm-workspace.yaml`, `yarn.lock`, `bun.lockb`, `deno.json`, `requirements*.txt`, `pyproject.toml`, `setup.py`, `setup.cfg`, `Pipfile`, `poetry.lock`, `uv.lock`, `environment.yml`, `go.mod`, `go.sum`, `go.work`, `Cargo.toml`, `Cargo.lock`, `build.rs`, `pubspec.yaml`, `composer.json`, `Gemfile`, `pom.xml`, `build.gradle(.kts)`, `settings.gradle(.kts)`, `build.sbt`, `deps.edn`, `mix.exs`, `Package.swift`, `Podfile`, `*.csproj`, `*.sln`, `global.json`, `nuget.config` |
| Build / tool / CI / platform configs | `tsconfig*.json`, `jsconfig.json`, `*.config.{js,cjs,mjs,ts,json,yaml}` (vite, webpack, rollup, next, nuxt, astro, svelte, tailwind, postcss, eslint, prettier, jest, vitest, playwright, cypress, storybook, babel, electron, prisma, drizzle, commitlint, lint-staged…), `Makefile`, `justfile`, `Taskfile.yml`, `Rakefile`, `CMakeLists.txt`, `CMakePresets.json`, `meson.build`, `conanfile.*`, `vcpkg.json`, `configure.ac`, `Dockerfile*`, `Containerfile`, `docker-compose*.yml`, `compose.yml`, `docker-bake.hcl`, `Procfile`, `Jenkinsfile`, `azure-pipelines.yml`, `appveyor.yml`, `.travis.yml`, `vercel.json`, `netlify.toml`, `fly.toml`, `render.yaml`, `railway.json`, `serverless.yml`, `skaffold.yaml`, `Chart.yaml`, `values.yaml`, `kustomization.yaml`, `pulumi.yaml`, `nx.json`, `turbo.json`, `lerna.json`, `angular.json`, `biome.json`, `melos.yaml`, `analysis_options.yaml`, `<tool>-config.js` (gatsby, rollup, …), `*.properties` (`local.properties`, `system.properties`, `sonar-project.properties`), `web.config`, `appsettings*.json`, `conftest.py`, `mkdocs.yml`, `_config.yml`, `firebase.json`, `wrangler.toml`, `book.toml`, `runtime.txt` |
| Framework-required entry files | `index.html`, `manage.py`, `app.py`, `main.py`, `server.js`, `index.js`, `main.go`, `Main.cs`, `Program.cs`, `Startup.cs`, `lambda_function.py`, `gradlew`, `config.ru`, `wsgi.py`, `asgi.py` |

Root **directories** are not restricted by name (source layout is up to the ecosystem), but scratch/backup/debug drawers (`tmp/`, `*_baseline/`, `debug/`, `other/`) and build output are still findings wherever they appear.

Everything else — scripts, topic docs, data, images, logs, temp files, tests, binaries, ad-hoc SQL, one-off shell/expect scripts — goes into subdirectories.

### 1.1 Project-specific exceptions: `.fskillignore`

Real projects have legitimate local exceptions (a localized handoff doc, a legacy deploy guide the ops team relies on, a retained reference tree). Declare them instead of arguing with the audit. `.fskillignore` lives in the audited root, is committed, and is read by `scripts/fskill_audit.py`:

```gitignore
# comments start with '#'
@allow-root DEPLOY_GUIDE.md          # extra file name allowed in the project root
@allow-root *handover*.md            # glob form, case-insensitive
docs/legacy/**                       # exclude a path from every finding
vendor-ref/                          # directory form: ignore the dir and its contents
!docs/legacy/keep.md                 # re-include (last match wins)
```

Rules for using it:

- It documents **accepted exceptions**; it is not a mute button. Never add `.tmp/`, `.dbg/`, `logs/`, build output, secret files or accident files to it.
- Every entry gets a comment saying why it exists.
- Prefer moving the file to its proper home; use `@allow-root` only when the location is required by tooling, ops or an existing convention.
- The same file is honored for sub-directory audits (patterns are relative to the audited root).

---

## 2. Universal Standard Layout

```
project/
├── README.md            # Single entry document
├── HANDOFF.md           # Handoff doc (status, layout, run, conventions, change log)
├── .gitignore
├── .fskillignore         # Optional: declared audit exceptions (see 1.1)
├── <dependency manifests / build configs>
├── src/                 # Source code (or language convention directory)
│   └── generated/       # Generated code, marked, never hand-edited
├── tests/               # Tests (+ fixtures/); output dirs are gitignored
├── scripts/             # Reusable scripts (ops, data processing, codegen)
├── docs/                # Topic docs
│   ├── debug/           # Troubleshooting records (YYYY-MM-DD-topic.md)
│   └── plans/           # Plans / reports (merged or archived once superseded)
├── infra/               # nginx / docker / pm2 / systemd / k8s / deploy scripts
├── config/              # Config templates (no real secrets)
├── assets/ or public/   # Static assets
├── migrations/ or db/   # DB migrations / schema
├── data/                # Runtime data (gitignored by default)
├── .tmp/                # Scratch experiments (gitignored, delete after use)
├── .dbg/                # Debug evidence (gitignored)
├── .trash/              # Quarantine before irreversible deletion (gitignored)
├── logs/                # Runtime logs (gitignored)
├── dist/ or build/      # Build output (gitignored, one canonical dir)
└── archive/             # Deprecated old code (consolidated, documented, excluded from builds)
```

Small projects may trim this down, but `README.md`, `.gitignore`, and a source/script directory are mandatory.

---

## 3. Layout Templates by Project Type

### Node / TS frontend or full-stack
```
package.json  vite.config.js  tsconfig.json  .gitignore  README.md  HANDOFF.md
src/            # components/ pages/ routes/ lib/ hooks/ stores/ (layered by responsibility)
public/         # assets copied as-is
tests/          # vitest/jest/playwright specs and fixtures
scripts/        # build, release, data scripts
docs/
```
Forbidden: committing `dist/`, `node_modules/`; components scattered at root; stray pages like `share.html` at root (belongs in `public/` or `src/pages/`).

### Python service
```
pyproject.toml  requirements.txt  .gitignore  README.md  HANDOFF.md
app/ or src/<pkg>/   # modular package; entry app/main.py or src/<pkg>/__main__.py
tests/               # pytest
scripts/             # ops / reusable data scripts (not throwaway)
migrations/
.env.example         # placeholders only
```
Forbidden in git: `.venv/`, `__pycache__/`, `*.log`, `*.sqlite`, `build*/`, `dist*/`, `exe/`; piling entry scripts like `get_token.py`, `init_test_wallet.py`, `check_*.py` at root.

### Go service
```
go.mod  go.sum  Makefile  .gitignore  README.md  HANDOFF.md
cmd/<app>/main.go
internal/        # private packages
pkg/             # reusable packages
api/  migrations/  scripts/  docs/
```
Forbidden: dropping whole third-party source trees (an upstream CLI repo, an SDK) into the project; committing binaries.

### Flutter / mobile
```
pubspec.yaml  analysis_options.yaml  .gitignore  README.md  HANDOFF.md
lib/  test/  assets/  android/  ios/  <platform>/
tool/ or scripts/    # build/package scripts
```
Forbidden in git: `.dart_tool/`, `build/`, `*.apk`, `*.ipa`, extracted SDK dirs (`build-env/`, `*_extract/`), `*.zip`.

### Multi-project workspace / Monorepo
```
workspace/
├── README.md            # Project index: one line per sub-project + entry links
├── HANDOFF.md           # Workspace-level handoff: ports, deploy locations, startup order
├── .gitignore           # Covers all sub-projects
├── apps/                # Deployable apps (frontend/backend/mobile)
├── services/            # Backend services (may split by language)
├── packages/            # Shared libraries
├── tools/               # Developer tooling
├── docs/                # Cross-project docs (adr/, debug/, deploy/)
├── infra/               # nginx / docker / pm2 / deploy scripts
└── archive/             # Abandoned projects (consolidated and marked)
```
Each sub-project still needs its own `README.md`, `.gitignore`, `HANDOFF.md`. Never hide projects inside a numeric directory (`42/`), `other/`, `tools/old/`, or a non-ASCII category directory.

### Other ecosystems (quick reference)

| Ecosystem | Canonical layout | Must stay out of git |
|---|---|---|
| Rust | `Cargo.toml`, `src/`, `tests/`, `benches/`, `examples/`, `src/bin/` | `target/`, `**/*.rs.bk`, `Cargo.lock` only for libraries |
| Java / Kotlin (Gradle, Maven) | `src/main/{java,resources}`, `src/test/java`, `build.gradle(.kts)`, `settings.gradle`, `gradle/`, or `pom.xml` + same `src` tree | `build/`, `target/`, `.gradle/`, `out/`, `*.class`, `*.jar` (except committed wrappers) |
| .NET / C# | `src/<Proj>/`, `tests/<Proj>.Tests/`, `*.sln`, `Directory.Build.props`, `global.json` | `bin/`, `obj/`, `*.user`, `.vs/`, `packages/`, `TestResults/` |
| PHP / Laravel | `app/`, `routes/`, `config/`, `resources/`, `database/migrations/`, `public/`, `composer.json` | `vendor/`, `.env`, `storage/logs/*`, `storage/framework/cache/*`, `bootstrap/cache/*` |
| Ruby / Rails | `app/{models,controllers,views,jobs}`, `config/`, `db/migrate/`, `spec/` or `test/`, `Gemfile` | `log/`, `tmp/`, `coverage/`, `vendor/bundle/`, `.env`, `storage/` (Active Storage) |
| C / C++ (CMake) | `CMakeLists.txt`, `src/`, `include/`, `tests/`, `third_party/` (documented) | `build*/`, `*.o`, `*.obj`, `*.a`, `*.so`, `*.exe`, `compile_commands.json` (optional) |
| Data science / ML | `notebooks/`, `src/`, `data/raw|processed|external` (gitignored), `models/` (gitignored), `experiments/`, `reports/`, `requirements.txt`/`pyproject.toml` | `.ipynb_checkpoints/`, `wandb/`, `mlruns/`, `lightning_logs/`, `outputs/`, `*.ckpt`, `*.pt`, `*.onnx`, `*.safetensors`, parquet/CSV dumps |
| Docs site / knowledge base | `docs/`, `mkdocs.yml` or `.vitepress/` / `docusaurus.config.js`, `assets/` | `.vitepress/cache/`, `.docusaurus/`, `build/`, `_site/`, `site/` |
| Game dev (Unity / Godot) | `Assets/{Scripts,Prefabs,Scenes}`, `Packages/`, `ProjectSettings/`; Godot: `scenes/`, `scripts/`, `project.godot` | `Library/`, `Temp/`, `Obj/`, `Build/`, `Logs/`, `.godot/`, `*.apk`, `*.unitypackage` |
| Browser extension | `manifest.json`, `src/`, `assets/`, `_locales/`, `dist/` (built) | `dist/`, `*.zip`, `*.pem` (signing key!), `.webstore/` |
| Skill / plugin repo (like fskill) | `SKILL.md` at root, `references/`, `scripts/`, `assets/`, `README.md`, `HANDOFF.md` | caches, `node_modules/`, test scratch |
| Non-code repos (design, notes, LaTeX) | `assets/` or `figures/`, `src/` or per-topic dirs, `README.md`; LaTeX: `main.tex`, `sections/`, `figures/` | LaTeX `*.aux/*.log/*.out/*.bbl/*.synctex.gz`, editor state, huge PSD/video masters |

Rules that apply to every row: one canonical build output dir, dependencies via the package manager, secrets in `.env`/secret manager, generated code marked and separated, and a README + HANDOFF at each project root.

### Lightweight script collection
```
README.md  .gitignore
scripts/      # each script starts with purpose, usage, dependencies
```
Do not build a `build/dist/src` scaffold for a handful of scripts.

### Reverse-engineering / mobile-analysis workspace
```
re-workspace/
├── README.md / HANDOFF.md   # target, tools, findings; where keys live (never the values)
├── targets/                 # input binaries (apk/ipa/bin/firmware) — gitignored or outside the repo
├── toolchain/               # bundled jdk / ghidra / python / ndk — gitignored AS A UNIT, not audited per file
├── work/                    # apktool / jadx / ghidra project output — gitignored
├── scripts/                 # reusable analysis scripts (verb-object, header documented)
├── docs/                    # write-ups; raw captures go to .dbg/ (gitignored)
└── keys/                    # extracted private keys / dumps — OUTSIDE git, or quarantined + rotated
```
The toolchain and every decompiled / third-party tree are reported once as a heavy / embedded dir, not file by file. The analyst's **own** output still follows normal rules: probes to `.tmp/`, captures to `.dbg/`, write-ups to `docs/`. An extracted real private key or credential (`.env`, `*_private.pem`, `id_rsa`) is a **true HIGH finding** even here — report the path, advise rotation, never echo the value.

---

## 4. `.gitignore` Baseline

Write this **before** the first build, test run or debug session, and keep it aligned with the project's real output names (`build314/` style variants are a smell — fix the build instead).

```gitignore
# --- OS / editors / sync clients ---
.DS_Store
._*
Thumbs.db
desktop.ini
ehthumbs.db
~$*
*conflicted copy*
.idea/
.vscode/*
!.vscode/settings.json.example
.history/

# --- agent / AI tooling local state (commit shared rules instead) ---
.qoder/
.claude/
.trae/
.cursor/
.aider*
.continue/
.copilot/

# --- dependencies / environments ---
node_modules/
bower_components/
.venv/
.venv*/
venv/
# `/env/` is the virtualenv convention. Anchoring protects `src/env/`, but a
# real root-level `env` package would still be ignored - negate it (`!env/`) or
# rename the package if the project genuinely has one.
/env/
__pycache__/
*.pyc
.pytest_cache/
.mypy_cache/
.ruff_cache/
.hypothesis/
.ipynb_checkpoints/
.tox/
.nox/
.coverage
htmlcov/
.dart_tool/
.gradle/
.cxx/
.externalNativeBuild/
Pods/
Carthage/
DerivedData/
.pub-cache/
.terraform/
vendor/            # only if third-party deps are explicitly not committed

# --- scratch / debug / quarantine / logs ---
.tmp/
.dbg/
.trash/
logs/
*.log
*.log.*
nohup.out
core
core.*
hs_err_pid*.log
*.stackdump
*.dmp
npm-debug.log*
yarn-error.log*
pnpm-debug.log*
*.err.txt
*.out.txt
*.bak
*.old
*.orig
*.rej
*.swp
*.tmp
*~

# --- build output / packaging ---
# Never write `build*/`: that glob also matches a source directory named
# `builder/` or `buildsystem/`, which silently keeps real code out of git.
# Spell the variants out instead.
dist/
build/
build[0-9]*/
build[-_]*/
out/
release/
target/
exe/
coverage/
*.tsbuildinfo
.eslintcache
.stylelintcache
*.exe
*.dll
*.so
*.dylib
*.obj
*.o
*.a
*.class
*.jar
*.war
*.apk
*.aab
*.ipa
*.whl
*.pyz
*.dmg
*.pkg
*.deb
*.rpm
*.msi
*.zip
*.tar
*.tar.gz
*.tgz
*.7z
*.rar

# --- test / e2e artifacts ---
test-results/
playwright-report/
cypress/screenshots/
cypress/videos/
selenium-profile-*/
.puppeteer_profile*/
.lighthouseci/
tests/artifacts/

# --- ML / experiment output ---
wandb/
mlruns/
lightning_logs/
*.ckpt
*.pt
*.pth
*.onnx
*.safetensors
*.gguf

# --- runtime data ---
# Root-anchored on purpose: an unanchored `data/` also matches `src/data/`, and
# an unanchored `models/` also matches a Django `app/models/` package - both of
# them real source. Un-anchor (drop the leading `/`) only in a monorepo where
# every sub-project owns its own copy, and re-check with `git check-ignore -v`.
*.sqlite
*.sqlite3
*.db
*.db-*
/data/
/.runtime/
/uploads/
/models/
/datasets/
/outputs/

# --- secrets ---
.env
.env.*
!.env.example
!.env.sample
!.env.template
*.pem
*.key
*.p12
*.pfx
*.jks
*.keystore
*.ppk
# Re-include *public* certificates only (R10: a public cert is not a secret, a
# private key always is). Never negate a private-key name.
!cert.pem
!ca.pem
!cacert.pem
!chain.pem
!fullchain.pem

# --- optional: uncomment only what this project really produces ---
# A blanket rule that can also match source is worse than no rule at all: it
# hides files from git silently. Verify with `git check-ignore -v <path>`.
# .NET / C#:      bin/  obj/  .vs/  *.user  TestResults/
# Java / Gradle:  .gradle/  *.class
#                 (never blanket-ignore *.jar - the Gradle/Maven wrapper jar and
#                  committed fixtures must stay tracked)
# Android:        local.properties  *.keystore  *-release.jks
# C / C++:        *.o  *.obj  *.a  *.so  compile_commands.json
# Python:         *.egg-info/  .eggs/  pip-wheel-metadata/
# Node:           .pnpm-store/  .yarn/
```

**Important**: `.gitignore` only affects **untracked** files. Already committed junk must be untracked explicitly:

```bash
git rm -r --cached <path>            # removes from index, keeps local files
git ls-files -ci --exclude-standard  # list ignored-but-tracked files
git status --porcelain -z            # machine-safe status (handles weird names)
```

Further rules of thumb:

- **An over-broad rule is worse than a missing one.** A missing rule shows up as noise in `git status`; an over-broad rule silently drops real source and nobody notices until the file is lost. Avoid prefix globs (`build*/` matches `builder/`, `dist*/` matches `distortion/`) and avoid leaving a generic directory name unanchored (`data/`, `models/`, `env/`, `bin/`, `out/`, `release/`, `outputs/`) when that name could also be a source directory — anchor it (`/data/`) or spell out the real path. After writing or editing rules, prove they hit only what you meant: `git check-ignore -v src/data/helper.py builder/x.js app/models/user.py` — any output means the rule is too wide. Review the whole effect with `git status --ignored`.
- Negation cannot re-include a file whose **parent directory** is ignored: ignore `dir/*` and then `!dir/keep.txt`, not `dir/` + `!dir/keep.txt`.
- Personal-only ignores (editor state, local scratch, one-off tools) belong in `.git/info/exclude`, not in the shared `.gitignore`.
- Never use `git clean -fdx` to "tidy up": it deletes ignored runtime data (databases, `.env`, uploads) without asking. Preview with `git clean -ndx` and delete selectively, or quarantine to `.trash/`.
- Large binaries that must be versioned go through Git LFS (`.gitattributes` with `filter=lfs`) or, better, Releases / object storage; the audit skips LFS pointers when reporting large tracked files.
- Secrets already in history require `git filter-repo` or BFG **and** rotation first — the secret is compromised the moment it is pushed, deleting the file changes nothing. History rewrites are destructive: get explicit approval, warn every collaborator, and never do it silently.
- After changing `.gitignore`, re-run the audit: it reports both `git_ignored_tracked` (rules with no effect) and `gitignore_incomplete` (missing baseline groups).

---

## 5. Naming Rules

### Directories
- Use lowercase for code directories: prefer `kebab-case` (`order-service`) or the language ecosystem convention (Python packages `snake_case`, Go packages short lowercase words).
- One naming style per level: do not mix `OrderUploadApp/`, `order-admin-web/` and `orderservicepythonsrv/` in the same workspace.
- Forbidden: spaces, purely numeric names (`42/`), meaningless catch-alls (`other/`, `misc/`, `stuff/`, `temp/`, `junk/`), and typos (`runnner-svc`, `drvier-api`, `r2manger`) — spell-check new directory names before creating them.
- Non-ASCII category directories are avoided for **code**; content trees (docs, design assets, research material) may use the team's language, but then be consistent within that level and never mix two languages for the same kind of thing.
- Data / media directories (`assets/`, `uploads/`, `data/`, `photos/`) are exempt: numeric or dated folder names there are legitimate (`uploads/2026-12-28/`).
- Paired roles use consistent suffixes: `xxx-web` / `xxx-server`, `xxx-app` / `xxx-admin`.
- One archive directory only: `archive/` (or `legacy/`), at most one per repo, documented and excluded from builds.

### Files
- File name = content summary: `deploy-release.sh`, `sync-orders.py`, `order-service.js`.
- Forbidden: `New Text Document.txt`, `untitled*`, pure numbers/symbols (`8888`, `=`, `{`), trailing spaces or dots, control characters or newlines in names, `foo (1).ext`, `foo copy.ext`, `foo..md` — **and their localized equivalents**, since the OS writes junk in the user's language: `副本` / `拷贝` / `複本`, `新建文件夹`, `新建文本文档.txt`, `未命名`, `无标题`, a bare `&` or other stray redirect target.
- **A leading dot is not a config licence**: only real tool-config dotfiles (`.gitignore`, `.eslintrc`, `.env`, `.editorconfig`, …) may sit at root; scratch disguised as a dotfile (`.probe.ps1`, `.deep2.py`, `.analysis_out.txt`) is a temp file and belongs in `.tmp/`.
- No version stacking: `_v2`, `_v9`, `_final`, `_new`, `_fix2`, `_again`, `_old`, `.bak`, `handler2.js`, `app_v5.spec` — use git branches/tags/commits and keep one live file.
- Dates in ISO format: `2026-12-28-topic.md`.
- Script names use verb-object (`backfill-orders.py`, `check-schema.js`); never let `_xxx_run.py` or `_diff_xxx.txt` into a formal directory.
- Casing: one canonical spelling per file (`README.md`, not `Readme.md` / `readme.md` mixed) — case-insensitive filesystems (Windows, macOS) hide duplicates that break on Linux.

### Documentation
- Entry fixed as `README.md`; handoff fixed as `HANDOFF.md` (localized/legacy equivalents are tolerated when they already exist — link them from `README.md` and declare them in `.fskillignore`).
- Topic docs: `docs/architecture.md`, `docs/api-contract.md`, `docs/deploy.md`, `docs/sql-schema.md`.
- Troubleshooting records: `docs/debug/YYYY-MM-DD-<topic>.md`; plans and one-shot reports: `docs/plans/`.
- Keep one doc per topic; when a new doc supersedes an old one, merge and delete (or move the old one to `archive/` with a note) — never keep both.
- Agent-generated plans/summaries are drafts: promote the useful part into README/HANDOFF/docs and delete the draft.

### Rename / Move Protocol
1. **Global reference search** across code, configs, CI, scripts, docs, SQL and infra: `rg -n "old-path|old-name"` (PowerShell: `Get-ChildItem -Recurse | Select-String "old-name"`).
2. Include the places grep on the repo misses: nginx / pm2 / systemd / docker / cron on servers, environment variables, absolute paths in `.env`, symlinks and junctions, desktop shortcuts, CI variables, external links and bookmarks, database rows that store paths, container volume mounts, backup jobs.
3. Update every reference; for deployed paths sync the server config **first**, and update the server-side operation notes (the md kept in the server's root directory) in the same change.
4. Move with `git mv old new` (preserves history). Case-only renames on case-insensitive filesystems take two steps: `git mv Foo tmp && git mv tmp foo`.
5. Quarantine instead of hard-deleting when unsure: move to gitignored `.trash/` (or the OS recycle bin), verify the build/tests/service, then delete after approval. Backups go outside the repo.
6. Run build / tests / a smoke check of the affected service; verify the moved path resolves on the target platform (Linux is case-sensitive, Windows is not, path length limits differ).
7. Record the old -> new mapping in the `HANDOFF.md` change log, plus anything intentionally left behind.

---

## 6. Document Templates

### README.md (minimal)
```markdown
# <Project Name>

One sentence describing what this is.

## Quick Start
<install, run, build commands>

## Directory Layout
<table of key directories>

## Documentation Index
- Handoff and status: [HANDOFF.md](HANDOFF.md)
- Topic docs: docs/
```

### HANDOFF.md
```markdown
# Handoff — <Project Name>

> Last updated: YYYY-MM-DD  |  Verified against the working tree on: YYYY-MM-DD

## 1. Overview
What this is, who it serves, current status (in development / live / frozen / deprecated).

## 2. Directory Layout
Key directories and file responsibilities, including entry points and the paths that must not be moved casually.

## 3. Run & Deploy
- Local start / build / test commands (copy-pasteable, per platform if they differ)
- Production / server locations, process manager (pm2 / systemd / docker / cron), ports, domains
- Where the server-side operation notes live (e.g. an md in the server's root directory) and who maintains them
- Dependent services (database, cache, queue, object storage, third parties)

## 4. Configuration & Secrets
Only state "where config files live and which variable names exist"; **never real values**; say who holds keys and how to request them.

## 5. Development Conventions
Naming, directory rules, script usage, test commands, branch/commit conventions, declared `.fskillignore` exceptions.

## 6. Do Not Touch
Deployed paths, third-party / vendored trees, runtime data (databases, uploads), legacy modules still in use, and why.

## 7. Known Issues, Legacy Debt & Cleanup Backlog
What a successor must know first: pending cleanup items with risk level, abandoned directories, missing tests, tech debt, and what was intentionally left messy.

## 8. Change Log
- YYYY-MM-DD: summary of change (include old -> new paths for any move/rename)
```

### Workspace README index (multi-project repos)
```markdown
# <Workspace Name>

One line: what this workspace contains and how the projects relate.

| Project | Path | Role | Entry point | Port / URL | Status | Docs |
|---|---|---|---|---|---|---|
| Admin web | `apps/admin-web/` | Operations UI | `npm run dev` | 5173 | live | [README](apps/admin-web/README.md) |
| Order API | `services/order-api/` | Core backend | `node server.js` | 6666 (pm2 `order-api`) | live | [README](services/order-api/README.md) |
| Legacy importer | `archive/importer/` | Replaced 2026-06 | - | - | archived | [README](archive/importer/README.md) |

## Shared
- `scripts/` cross-project tooling, `infra/` deploy configs, `docs/` cross-project docs (`docs/debug/`, `docs/plans/`)

## Conventions
See [HANDOFF.md](HANDOFF.md). New projects go under `apps/` / `services/` / `packages/` with their own README + HANDOFF.
```

### docs/debug/YYYY-MM-DD-topic.md
```markdown
# <Symptom Title>

- Date / environment / impact scope
- Symptom and reproduction steps
- Root cause
- Fix (which files changed)
- Verification
- Remaining issues
```

---

## 7. Placement Cheat Sheet (by File Lifecycle)

| File situation | Action |
|---|---|
| New application code | The matching module directory under `src/` |
| New one-off verification script | Write to `.tmp/`, delete after use |
| Script with long-term value | Clean up, move to `scripts/`, add a purpose header |
| New topic doc | `docs/`; troubleshooting records under `docs/debug/` |
| Plan / analysis / one-shot report | `docs/plans/`; merge into docs and delete once superseded |
| New test | The owning project's `tests/` |
| Test output (profiles, screenshots, videos, coverage) | Gitignored output dir (`test-results/`, `playwright-report/`, `coverage/`) |
| Debug material to keep | `.dbg/` (gitignored), with purpose and retention noted at delivery |
| Log output | `logs/` (gitignored) with rotation; never the project root |
| Generated code | `src/generated/` or `__generated__/`, marked, never hand-edited |
| Deploy / infra config (nginx, docker, pm2, systemd, k8s, CI) | `infra/`, `deploy/`, `.github/workflows/` |
| Shared agent / AI rules | Root `AGENTS.md` / `CLAUDE.md` or the tool's project rules dir, committed on purpose |
| Agent / IDE local state, session and memory files | Gitignored, never committed |
| Dataset / model weights / large media | Outside git (Releases, object storage, LFS); local copies in gitignored `data/` or `models/` |
| Notebook / experiment | `notebooks/` or `experiments/` with gitignored run output |
| Extracted archive / reference clone | Outside the repo, or gitignored `vendor-ref/` with its `.git` removed |
| Old unused code | Delete; if retention is required -> `archive/` with a note |
| Something you may need to delete but are unsure about | Quarantine in `.trash/` (gitignored), confirm, then delete |
| Large file / binary / data | Never commit; distribute via Releases / object storage |

---

## 8. Platform Notes

### Windows / PowerShell
- Use `;` as the statement separator (not `&&`); prefer `Get-ChildItem -Force -Recurse`, `Select-String`, `Remove-Item -LiteralPath`.
- Paths with non-ASCII, spaces or trailing dots need `-LiteralPath`; a filename containing a newline breaks most pipelines — use `git status --porcelain -z`.
- Case-insensitive filesystem: `Foo.md` and `foo.md` collide; case-only renames need the two-step `git mv`.
- Long paths (>260 chars) fail silently in some tools: keep directory names short, enable long-path support or `git config core.longpaths true` when a deep tree is unavoidable.
- Reserved names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`…) cannot be created; never name a file after a command.
- Files locked by a running node/python process, a browser profile, Docker or a sync client (OneDrive, Dropbox) cannot be deleted: stop the process first, never force it. Sync clients also produce `*conflicted copy*` and `desktop.ini` junk — keep the repo out of synced folders when possible.
- Deleting `node_modules` is slow; prefer `Remove-Item -Recurse -Force` after stopping watchers, or let the user do it.
- Symlinks need developer mode / admin rights; junctions look like directories but point elsewhere — the audit skips them and reports links that escape the project.

### macOS
- `.DS_Store`, `._*` (AppleDouble) and `__MACOSX/` from archives are junk: delete and gitignore them.
- Case-insensitive by default (APFS), so the same case-collision risk as Windows applies.

### Linux / servers
- Case-sensitive: verify paths after any rename; `dist/` and `Dist/` are different directories.
- Check ownership/permissions before deleting; deployed paths are referenced by nginx / pm2 / systemd / docker / cron — search and update those first, and keep the server-side operation notes (an md in the server's root directory) in sync.
- Never delete runtime data (databases, uploads, sockets, pid files) as part of a "cleanup".

---

## 9. Audit Tool Reference

`python scripts/fskill_audit.py <path> [--json] [--max-examples N] [--fail-on never|high|medium|low]`

- **Requires Python 3.8+ and `git` on `PATH`; no third-party packages.** `python3` / `py -3` work the same way. If Python is unavailable, the tool is optional — fall back to the manual commands in the takeover protocol (`git status --porcelain -z`, `git ls-files`, `git ls-files -ci --exclude-standard`, `git count-objects -vH`) plus the checklists in this file.
- **The script lives in the skill directory, not in the project being audited.** Pass the project as the `path` argument and reference the script by its installed location, e.g. `python ~/.qoder/skills/fskill/scripts/fskill_audit.py /path/to/project` (PowerShell: `python "$HOME\.qoder\skills\fskill\scripts\fskill_audit.py" D:\proj`). The `scripts/` folder must stay intact — the entry point imports its three siblings from its own directory.
- Read-only: filesystem + git metadata (`ls-files`, `status`, `count-objects`, `rev-parse`). It never writes, moves or deletes.
- Works on a repo root or on a sub-directory of a repo (git checks are scoped to the target; the report says so).
- Honors `.fskillignore` (see 1.1); prints a line when a config file was loaded.
- `--fail-on high` is the recommended delivery-gate / CI setting (exit 1 on any HIGH finding); the default `never` keeps it advisory.
- Modules: `fskill_rules.py` (patterns + category metadata + `.fskillignore`), `fskill_scan.py` (filesystem scanner), `fskill_gitchecks.py` (git index checks), `fskill_audit.py` (CLI + rendering).

Finding categories by severity:

| Severity | Categories |
|---|---|
| HIGH | `git_secrets`, `secrets_content`, `secrets`, `git_ignored_tracked`, `weird_names`, `git_missing_ignore` |
| MEDIUM | `junk_dirs`, `root_clutter`, `temp_files`, `oneoff_scripts`, `scattered_tests`, `build_sprawl`, `heavy_dirs`, `large_binaries`, `tracked_large`, `nested_repos`, `git_tracked_junk`, `git_huge` |
| LOW | `zero_byte`, `docs_sprawl`, `docs_stale_refs`, `naming_dirs`, `lockfile_conflict`, `orphan_manifest`, `os_junk`, `links`, `gitignore_incomplete`, `case_collisions`, `multi_project`, `project_docs`, `git_dirty`, `no_vcs` |

Two behaviors worth knowing so the report reads correctly:

- **Non-git folder**: when the target has no `.git`, only filesystem rules run and a `no_vcs` (LOW) finding says so — history / tracked-junk / ignored-but-tracked are not assessed. Every filesystem rule still applies, including stale entry-doc references (`docs_stale_refs`) and missing README/HANDOFF (`project_docs`); consider `git init`.
- **Foreign trees are trusted, not audited file by file**: vendored sources, bundled toolchains (`python310/`, `jdk-*/`, `ghidra_*/`, virtualenvs, `node_modules/`) and embedded `.git` clones are treated as one unit — reported once as a heavy / embedded dir, and their per-file names, binaries and credential-named samples (a bundled `cacert.pem`, an SDK's `image.py`) are suppressed. A genuine `.env` and a real leaked private key still surface as HIGH everywhere.
- **Data zones are content, not clutter**: inside `data/`, `uploads/`, `assets/`, `models/`, `datasets/`, `fixtures/`, `testdata/` a database, archive or weight file is what the placement table puts there, so it is not reported as `large_binaries`. Anything *tracked* in git is still checked by the index rules.
- **Pruned does not mean invisible**: caches, build-tool state, virtualenvs, experiment output and local model copies are not walked file by file, but their on-disk footprint is measured and reported as `heavy_dirs` (and summed in the header line), because ignored bytes still cost disk, backup, sync and index time.
- **Private modules are not throwaway scripts**: `_version.py`, `_compat.py` and other `_`-prefixed modules inside a package (a directory holding `__init__.py`) are exempt from `oneoff_scripts`; `_probe.py` at the root is not.

Every finding is a **review list, not a delete order**: heuristics produce false positives (a legitimate `debug/` module, a vendored tree, fixtures with fake credentials). Report, confirm, then act — see workflow-and-exceptions.md.
