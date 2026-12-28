# Layout, Naming & Templates

This file holds the operational details behind fkill: root allowlist, standard layout templates, `.gitignore` baseline, naming rules, README / HANDOFF / debug record templates, and the rename protocol.

---

## 1. Root Directory Allowlist

The project root may **only** contain these entry-level files (as needed, not all):

| Category | Allowed examples |
|---|---|
| Entry docs | `README.md`, `README.zh-CN.md`, `HANDOFF.md`, `LICENSE`, `CHANGELOG.md`, `CONTRIBUTING.md` |
| Git / editor config | `.gitignore`, `.gitattributes`, `.editorconfig`, `.nvmrc`, `.python-version`, `.tool-versions`, `.env.example`, `.env.sample` |
| Dependency manifests & locks | `package.json`, `package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `requirements.txt`, `pyproject.toml`, `setup.py`, `go.mod`, `go.sum`, `Cargo.toml`, `Cargo.lock`, `pubspec.yaml`, `composer.json`, `Gemfile`, `pom.xml`, `build.gradle`, `*.csproj`, `*.sln` |
| Build / tool configs | `tsconfig.json`, `vite.config.*`, `webpack.config.*`, `next.config.*`, `tailwind.config.*`, `eslint.config.*`, `prettier.config.*`, `jest.config.*`, `vitest.config.*`, `playwright.config.*`, `pytest.ini`, `Makefile`, `Dockerfile`, `docker-compose.yml`, `compose.yml`, `.dockerignore`, `Procfile`, `justfile` |
| Framework-required root entries | Next.js / Vite `index.html`, `app/`, `pages/`; Android `gradlew`; `manage.py`, etc. |

Everything else (scripts, docs, data, images, logs, temp files, tests, binaries, ad-hoc SQL) goes into subdirectories.

---

## 2. Universal Standard Layout

```
project/
├── README.md            # Single entry document
├── HANDOFF.md           # Handoff doc (status, layout, run, conventions, change log)
├── .gitignore
├── <dependency manifests / build configs>
├── src/                 # Source code (or language convention directory)
├── tests/               # Tests (+ fixtures/)
├── scripts/             # Reusable scripts (ops, data processing, codegen)
├── docs/                # Topic docs
│   └── debug/           # Troubleshooting records (YYYY-MM-DD-topic.md)
├── config/              # Config templates (no real secrets)
├── assets/ or public/   # Static assets
├── migrations/ or db/   # DB migrations / schema
├── data/                # Runtime data (gitignored by default)
├── .tmp/                # Scratch experiments (gitignored, delete after use)
├── .dbg/                # Debug evidence (gitignored)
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
Forbidden: committing `dist/`, `node_modules/`; components scattered at root; stray pages like `rcshare.html` at root (belongs in `public/` or `src/pages/`).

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
Forbidden: dropping whole third-party source trees (e.g. `rclone/`) into the repo; committing binaries.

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
Each sub-project still needs its own `README.md`, `.gitignore`, `HANDOFF.md`. Never hide projects inside `29/`, `other/`, `tools/old/`, or a non-ASCII category directory.

### Lightweight script collection
```
README.md  .gitignore
scripts/      # each script starts with purpose, usage, dependencies
```
Do not build a `build/dist/src` scaffold for a handful of scripts.

---

## 4. `.gitignore` Baseline

```gitignore
# --- OS / editors ---
.DS_Store
Thumbs.db
.idea/
.vscode/*
!.vscode/settings.json.example

# --- dependencies / environments ---
node_modules/
.venv/
venv/
__pycache__/
*.pyc
.pytest_cache/
.mypy_cache/
.dart_tool/
.gradle/
vendor/            # only if third-party deps are explicitly not committed

# --- scratch / debug / logs ---
.tmp/
.dbg/
.trash/
logs/
*.log
*.err.txt
*.out.txt
*.bak
*.old
*.orig
*.swp
*~

# --- build output / binaries ---
dist/
build/
out/
release/
coverage/
*.exe
*.dll
*.so
*.dylib
*.obj
*.o
*.class
*.jar
*.apk
*.ipa
*.zip
*.tar
*.tar.gz
*.tgz
*.7z
*.rar

# --- runtime data ---
*.sqlite
*.sqlite3
*.db
data/
.runtime/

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
```

**Important**: `.gitignore` only affects **untracked** files. Already committed junk must be untracked explicitly:

```bash
git rm -r --cached <path>            # removes from index, keeps local files
git ls-files -ci --exclude-standard  # list ignored-but-tracked files
```

Secrets already in history require `git filter-repo` or BFG, and the secret must be **rotated first**.

---

## 5. Naming Rules

### Directories
- Use lowercase for code directories: prefer `kebab-case` (`order-service`) or the language ecosystem convention (Python packages `snake_case`, Go packages short lowercase words).
- Forbidden: non-ASCII directory names for categories, spaces, purely numeric names (`29/`), typos (`runnnerctrlvue`, `onedirverapi`, `r2mange`), meaningless catch-alls (`other/`, `misc/`, `stuff/`, `temp/`).
- Paired roles use consistent suffixes: `xxx-web` / `xxx-server`, `xxx-app` / `xxx-admin`; do not mix casing styles.
- One archive directory only: `archive/` (or `legacy/`), at most one per repo.

### Files
- File name = content summary: `deploy-release.sh`, `sync-orders.py`, `order-service.js`.
- Forbidden: `New Text Document.txt`, `untitled*`, pure numbers/symbols, trailing spaces or dots, `foo (1).ext`, `foo copy.ext`, `foo..md`, `xxx2` / `_final` / `_v2` / `_new` / `_again`.
- Dates in ISO format: `2026-12-28-topic.md` (under `docs/debug/`).
- Script names use verb-object; never let `_xxx_run.py` or `_diff_xxx.txt` into formal directories.

### Documentation
- Entry fixed as `README.md`; handoff fixed as `HANDOFF.md`.
- Topic docs: `docs/architecture.md`, `docs/api-contract.md`, `docs/deploy.md`, `docs/sql-schema.md`.
- Troubleshooting records: `docs/debug/YYYY-MM-DD-<topic>.md`.
- Keep one doc per topic; delete or merge old plans when a new one supersedes them.

### Rename / Move Protocol
1. Global reference search: `rg "old-path|old-name"` (code, config, nginx, pm2, Docker, CI, scripts, docs).
2. Update every reference; sync server configs first for deployed paths.
3. Move with `git mv old new` (preserves history); case-only rename on mixed platforms takes two steps: `git mv Foo tmp && git mv tmp foo`.
4. Run build / tests to verify.
5. Record the old -> new mapping in the `HANDOFF.md` change log.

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

> Last updated: YYYY-MM-DD

## 1. Overview
What this is, who it serves, current status (in development / live / deprecated).

## 2. Directory Layout
Key directories and file responsibilities (entry points and paths that must not be moved casually).

## 3. Run & Deploy
- Local start commands
- Production / server locations, process manager (pm2 / systemd / docker), ports
- Dependent services (database, Redis, third parties)

## 4. Configuration & Secrets
Only state "where config files live and variable names"; **never real values**; say who holds keys and how to request them.

## 5. Development Conventions
Naming, directory rules, script usage, test commands.

## 6. Known Issues & Cautions
What a successor must know first (paths that cannot move, legacy baggage, pending cleanup).

## 7. Change Log
- YYYY-MM-DD: summary of change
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
| New application code | Goes into the matching module directory under `src/` |
| New one-off verification script | Write to `.tmp/`, delete after use |
| Script with long-term value | Clean up, move to `scripts/`, add a purpose header |
| New topic doc | `docs/`; troubleshooting records under `docs/debug/` |
| New test | The owning project's `tests/` |
| Debug material to keep | `.dbg/` (gitignored) |
| Old unused code | Delete; if retention is required -> `archive/` with a note |
| Large file / binary / data | Never commit; distribute via Releases / object storage |
