# Handoff — fskill

> Last updated: 2026-12-29  |  Verified against the working tree on: 2026-12-29

## 1. Overview

`fskill` is a general-purpose Agent Skill (Qoder and other Agent Skills-compatible tools) that fights the "AI turns project folders into a junk drawer" problem. `SKILL.md` is the entry point holding 14 hard rules (R1-R14), the placement decision table, the 5-phase workflow, the takeover summary and the exception summary; it is backed by 3 reference documents loaded on demand and a read-only audit script split into 4 Python modules. The repository root **is** the skill directory, so it can be cloned straight into `~/.qoder/skills/fskill`.

Design basis: read-only surveys of real AI-assisted workspaces — the main sample was a multi-service repo with ~50 top-level directories, 19,000 tracked files, a 1.1 GB `.git`, ~15 GB of ignored/generated residue and 212 ignored-but-tracked files, plus a batch of personal folders (reverse-engineering / mobile-analysis workspaces with bundled toolchains, several of which were not git repositories at all). Those concrete findings were abstracted into 28 generic anti-pattern categories — 29 since v1.4.0, when the over-broad-ignore-rule hazard was added from a self-review rather than from a surveyed workspace. **No real project names, server addresses, credentials or other identifying data from those surveys appear in this repo** — examples in the docs are generic illustrations.

Language policy: the **skill content** (`SKILL.md`, `references/*.md`) and this handoff are English, because they are instructions consumed by an agent. The **README is bilingual** — `README.md` (English) and `README.zh-CN.md` (简体中文), each linking to the other; keep the two in sync when either changes. The Python modules are ASCII-only. The one deliberate exception: the markdown docs quote a handful of **literal non-ASCII tokens** (`副本`, `服务器密码`, `.probe.ps1`, …) because those localized junk/credential names are exactly what the detector must catch — they are sample data to match, not prose. The Python side still keeps its source ASCII-only by writing those patterns as `\uXXXX` escapes.

## 2. Directory Layout & Responsibilities

```
fskill/
├── SKILL.md                          # Skill entry: frontmatter + R1-R14 + placement table + workflow + takeover + exceptions
├── README.md                         # Public README, English (GitHub landing page)
├── README.zh-CN.md                   # Public README, 简体中文 (kept in sync with README.md)
├── HANDOFF.md                        # This file: handoff & maintenance notes
├── LICENSE                           # MIT
├── .gitignore                        # Full hygiene baseline (scratch, logs, build output, secrets, runtime data, OS junk)
├── references/
│   ├── anti-patterns.md              # 29 anti-pattern categories (symptoms / impact / prevention)
│   ├── layout-and-naming.md          # 1 allowlist policy + 1.1 .fskillignore + 2 universal layout + 3 per-ecosystem
│   │                                 #   templates & quick reference + 4 .gitignore baseline + 5 naming & rename
│   │                                 #   protocol + 6 doc templates (README / HANDOFF / workspace index / debug)
│   │                                 #   + 7 placement cheat sheet + 8 platform notes + 9 audit tool reference
│   └── workflow-and-exceptions.md    # 1 detailed workflow & delivery gate + 2 takeover protocol (6 steps)
│                                     #   + 3 exception matrix + 4 boundary Q&A
└── scripts/
    ├── fskill_audit.py               # CLI entry: arg parsing, orchestration, text/JSON rendering (run this)
    ├── fskill_rules.py               # Pattern tables, CATEGORY_META, helpers, IgnoreConfig (.fskillignore)
    ├── fskill_scan.py                # Auditor: walk, file/dir/root/doc checks, project discovery
    └── fskill_gitchecks.py           # GitChecksMixin: index, status, repo size, tracked-junk/secret/large checks
```

Runtime entry point is `python <skill-dir>/scripts/fskill_audit.py <project-path>`, where `<skill-dir>` is this skill's install directory (`~/.qoder/skills/fskill`) — **not** the audited project. `python scripts/fskill_audit.py <path>` only works when the working directory is the skill directory itself. The three sibling modules are imported from the script's own directory (Python puts the script's dir on `sys.path`), so the `scripts/` folder must stay intact when copying the skill; it then runs correctly from any working directory. Requires Python 3.8+ and `git`; no third-party packages.

## 3. Design Plan (Implemented)

1. **Survey**: read-only scans of messy workspaces — directory/file/size stats, git tracking, ignored-but-tracked files, nested repos, symlinks, heavy dirs, doc duplication and staleness.
2. **Abstract**: concrete findings turned into 29 anti-pattern categories (`references/anti-patterns.md`).
3. **Rule-ify**: 14 hard rules in `SKILL.md` (R1-R12 hygiene + R13 never destroy without consent + R14 leave no trace of the process), each with executable criteria.
4. **Process-ify**: Phase 0-4 workflow, expanded delivery gate, takeover protocol with baseline freeze, risk classification and a 14-step safe cleanup order.
5. **Exception-ify**: exception matrix (~24 rows) covering user instructions, existing conventions, ecosystems, deployed paths, third-party trees, embedded clones, archives, localized docs, multi-service repos, runtime data, read-only/CI, monorepos, leaked secrets, PII, parallel agents, agent/IDE state, worktrees, artifact sharing.
6. **Tool-ify**: read-only auditor with 32 finding categories, severity sorting, `--json`, `--max-examples`, `--fail-on`, sub-directory scoping, non-git (`no_vcs`) handling and `.fskillignore` project config. Localized junk/copy/credential names are matched via `\uXXXX`-escaped patterns so detection is language-aware while the source stays ASCII.
7. **Generalize**: allowlist expressed as a policy plus wide pattern tables; naming/foreign/data-zone heuristics suppress third-party and data-tree noise; docs similarity uses name cores + content containment instead of language-specific word lists.
8. **Document**: English README, three-level reference docs, this handoff.

## 4. Install & Usage

- Install: clone to `~/.qoder/skills/fskill` (personal) or `<project>/.qoder/skills/fskill` (project); Claude Code uses `~/.claude/skills/fskill`. Repository name, directory name and skill name are all **`fskill`** — clone it into a folder called `fskill` so the frontmatter name, the folder name and the repo name agree.
- Trigger: any task creating / moving / renaming / deleting files triggers it; users can also name fskill explicitly.
- Audit (the script lives in the skill directory, so use its installed path when auditing another project):

```bash
python ~/.qoder/skills/fskill/scripts/fskill_audit.py <path>
python ~/.qoder/skills/fskill/scripts/fskill_audit.py <path> --json --max-examples 5
python ~/.qoder/skills/fskill/scripts/fskill_audit.py <path> --fail-on high     # delivery gate / CI
```

```powershell
python "$HOME\.qoder\skills\fskill\scripts\fskill_audit.py" <path> --fail-on high
```

Inside this repository (working directory = skill directory) the short form `python scripts/fskill_audit.py .` also works.

- `.fskillignore` (optional, committed, in the audited root): `@allow-root <glob>` extends the root allowlist; plain patterns exclude paths; `!pattern` re-includes (last match wins); `dir/` form is directory-only; patterns without `/` match at any level.

## 5. Verification Status (2026-12-29)

- Python 3.11 on Windows. `python scripts/fskill_audit.py .` on this repo: only the expected `git_dirty` finding (work in progress), everything else clean.
- Synthetic messy fixture (git repo with accident files, tracked `.env`/secrets, tracked build output, parallel build dirs `build1` + `build2` + `dist`, lockfile conflict, orphan manifest, nested repo, near-duplicate docs, stale README reference, incomplete `.gitignore`): all 21 expected categories reported; `--fail-on high` exits 1; `.fskillignore` correctly suppresses declared paths and allowlists root files.
- Real messy workspace (read-only): 26 categories reported in ~12s (5 HIGH incl. 212 ignored-but-tracked files, 48 credential-literal files, 25 secret-like tracked files; 1,770 tracked junk paths; 15.4 GB of ignored/generated dirs; 2 embedded repos; 1.1 GB `.git`).
- Sub-directory audit (`<workspace>/<service>`): git checks scoped to the target, no false "missing .gitignore", repo-root note printed.
- All four modules are ASCII-only; `--json` output parses as valid JSON; exit code 2 for a non-directory target.
- v1.3.0 re-verified on real folders (read-only): a non-git RE workspace reported `no_vcs` + real `*_private.pem` HIGH secrets while its bundled Ghidra/JDK/Python trees produced **no** per-file noise; a repo with a committed venv stopped flagging `cacert.pem` / `cert.pem` / `ca.pem` (public certs) but kept `key.pem` / `*_private.pem` / `id_rsa`; localized junk (`服务器密码`, `服务器凭证`, `rebuild - 副本`, `... (1).apk`) and hidden dotfile scratch (`.probe.ps1`, `.analysis_out.txt`) are now caught; a 443 KB README is flagged oversized; the `screenshots.js` code module is **not** misread as a junk screenshot name (only `Screen Shot <digits>…png` is).

- v1.4.0 verified on Python 3.11 / Windows with a throwaway false-positive fixture in `.tmp/` (deleted afterwards): legit `image.py` / `image.ts`, `_version.py` + `_internal.py` inside a package, and the root files `conftest.py`, `local.properties`, `web.config`, `appsettings.json`, `Program.cs`, `_config.yml`, `mkdocs.yml`, `firebase.json`, `wrangler.toml`, `book.toml`, `runtime.txt`, `gatsby-config.js`, `CITATION.cff`, `QODER.md`, plus `tokens.json`, data/app.sqlite, uploads/sample.zip, a 60 MB `coverage/`, a 60 MB models/bert.safetensors and a README with two stale refs. Result: HIGH 2 -> 0, root clutter 17 -> 4 (all four are genuine non-allowlisted source files at the root), both heavy dirs sized and summed in the header line, no `large_binaries` inside data zones, and root `project_docs` reported only once a manifest marked the target as a project root.
- The `.gitignore` hazard was proven, not assumed: in a scratch repo, `git check-ignore -v` showed `build*/` matching builder/x.js and buildsystem/y.go, and unanchored `data/`, `models/`, `outputs/`, `env/` matching src/data/z.py, app/models/w.py, tools/outputs/o.json and env/helper.py. After anchoring and narrowing (`build[0-9]*/`, `/data/`, `/models/`, `/outputs/`, `/env/`) those nested source paths no longer match, while the positive controls build2/a.o, build-old/b.js, data/c.sqlite, models/d.safetensors, outputs/e.json and an Office ~$ lock file still do.
- **Residual boundary**: `/env/` still ignores a *root-level* `env` package. Accepted on purpose — a root `env/` is a virtualenv in the overwhelming majority of projects, and committing one costs far more than renaming one package; the baseline and anti-pattern #29 both tell the reader to add `!env/` when the project really has one.
- Entry point re-verified from an unrelated working directory using an absolute script path (the installed-skill scenario); `--fail-on high` exits 0 on this repo and `--json` still parses.
- v1.5.0 (2026-12-29) rename + bilingual README verified: after `git mv` of the four modules and a byte-level fkill -> fskill replacement across all 10 text files, `git grep fkill` returns nothing, all four modules still compile and stay ASCII-only, and `python scripts/fskill_audit.py .` runs as `fskill audit v1.5.0` with imports resolving from the renamed siblings. The config file name was renamed in all four places that matter (the loader path, the root-dotfile allowlist regex, the CLI "loaded" message, and the docs). Byte-level replacement was used on purpose: it is encoding-agnostic, so the literal non-ASCII sample tokens in the markdown survived untouched (verified by re-counting non-ASCII characters per file).
- README.md rewritten (badges, before/after tree, sample audit output, rules table, collapsible anti-pattern list) and README.zh-CN.md added. Both are entry docs, so the stale-reference check applies to them: it reported exactly one finding, an illustrative multi-segment path wrapped in backticks, which was de-backticked — a live confirmation of the §6 constraint. Final self-audit: 0 HIGH, 0 MEDIUM, only the expected `git_dirty` while editing.

Re-verify after any change: run the audit on this repo, on the fixture pattern above, and on one real repo; confirm `--json` still parses.

## 6. Development Conventions & Maintenance Guide

- **Rule changes**: short criteria go in `SKILL.md` (R1-R14 / placement table / workflow / exceptions summary); details go in the matching `references/*.md`. Keep "SKILL.md gives criteria, references give details" — never duplicate long text.
- **Adding an anti-pattern**: append a numbered section to `references/anti-patterns.md` (symptoms / impact / prevention) and mention it in the README list.
- **Adding an audit rule**: put patterns in `scripts/fskill_rules.py` (register severity/title/detail in `CATEGORY_META`), call `self.note(category, example)` from `scripts/fskill_scan.py` (filesystem) or `scripts/fskill_gitchecks.py` (index). Never write to disk from these modules.
- **Suppressing false positives**: prefer context guards (foreign/vendor trees, data zones, relaxed zones, `in_pruned_zone`) over deleting a rule; document the guard next to the pattern.
- **Performance**: keep the walk pruning aggressive (`SKIP_DIRS`, `SKIP_DIR_RE`, build-like, scratch), keep bounded budgets (`size_budget`, `text_scan_budget`), keep regexes free of nested unbounded quantifiers (they caused a 20x slowdown once), and use cheap substring hints before expensive content regexes.
- **Language policy**: skill content (`SKILL.md`, `references/`) and this handoff stay English — they are instructions consumed by an agent. The README is bilingual: `README.md` (English) + `README.zh-CN.md` (简体中文), cross-linked at the top, and **both must be updated together** whenever features, rules, counts or commands change. Python modules ASCII-only.
- **Backticks in the entry docs are path-scanned**: `docs_stale_refs` extracts every backticked token that contains a `/`, consists only of `[\w./@+-]`, and has two or more segments or a file extension, then reports it when the path does not exist. This applies to `README.md`, `README.zh-CN.md` and `HANDOFF.md`. So never wrap *illustrative* paths in backticks in those files — write them as plain text, or use a single segment (`builder/`), or a form the extractor rejects (a leading `/` or `.`, a `*`, `<`, `!`, or a full command containing spaces). Documents under `references/` are not scanned, so examples are free there.
- **Keep `SKILL.md` under 500 lines**, reference links one level deep.
- **Never write real project names, server addresses, passwords or keys** into this repo — it is public.
- Update the change log below after every modification.

## 7. Known Boundaries & Future Work

- The auditor is heuristic: it produces a **review list, not a delete order**. Known residual false positives: legitimate `debug/` modules, vendored trees that no hint matches, fixture files with realistic-looking credentials, docs that mention paths living only on a server.
- No auto-fix by design: cleanup requires user confirmation and the takeover flow.
- Secret-content detection is name/pattern based on the first 64 KB of tracked text files; it is not a real secret scanner (no entropy analysis, no history scanning).
- `docs_stale_refs` only checks backticked tokens with `/` or a file extension inside root README/HANDOFF-like docs. It runs with or without git (without git there is no index to cross-check, so a path that exists only on a server is reported as missing). An *illustrative* path written in backticks is indistinguishable from a real reference and will be reported — write examples as plain text (see §6).
- **Over-broad `.gitignore` rules (anti-pattern #29) cannot be detected automatically**: the auditor cannot tell whether an ignored path was meant to be build output or real source. Detection is manual — `git check-ignore -v <source-path>` must print nothing, and a fresh clone must build. This is why the rule is written into R11, the delivery gate and the cleanup order instead of into a finding category.
- Data zones (`data/`, `uploads/`, `models/`, `datasets/`, `fixtures/`, `testdata/`, …) are not checked for `large_binaries`, and pruned trees (caches, build-tool state, virtualenvs, model copies) are measured but not walked file by file — tracked files inside them are still covered by the git-index checks.
- Near-duplicate doc detection needs one of: identical name core, high name similarity plus >=55% content containment. Renamed-but-duplicated docs can be missed.
- No CI workflow file is shipped yet; `--fail-on high` is the intended hook (add `.github/workflows/` if the repo wants it).
- Possible future work: history-level secret scanning helper, `--explain <category>`, machine-readable fix suggestions, per-ecosystem layout validator, an `assets/` folder with a printable checklist.
- Repository: https://github.com/ithuaji233/fskill, MIT license.

## 8. Change Log

- 2026-12-28: v1.0.0 — SKILL.md, 3 references, read-only audit script, bilingual README, handoff doc.
- 2026-12-28: Pushed to https://github.com/ithuaji233/fskill (README install URLs replaced with the real repo URL; kept MIT LICENSE).
- 2026-12-28: Rewrote skill content in English, switched HANDOFF.md to English, made the audit script ASCII-only.
- 2026-12-28: v1.2.0 — deep-research pass and generalization:
  - Rules expanded to R1-R14 (added "never destroy without consent" and "leave no trace of the process"); placement table gained generated code, test output, infra, agent rules/state, datasets/models, notebooks, quarantine.
  - Anti-patterns expanded from 14 to 24 categories; all examples de-identified (no real project names).
  - Layout doc: allowlist rewritten as a policy + wide pattern tables; new `.fskillignore` mechanism; 12 extra ecosystem quick-reference rows; `.gitignore` baseline extended (OS/sync junk, agent state, test artifacts, ML output, crash logs, caches) plus negation / `.git/info/exclude` / LFS / `git clean` warnings; naming rules extended (version stacking, casing, data-dir exemption, localized content dirs); rename protocol extended (server configs, symlinks, quarantine, platform checks); HANDOFF template gained "Do Not Touch" and "Legacy Debt & Cleanup Backlog"; added workspace README index template, platform notes (Windows/macOS/Linux) and audit tool reference.
  - Workflow doc: Phase 0-4 rewritten (repo root vs project root, PowerShell equivalents, destructive-command ban, background-process cleanup), delivery gate expanded to 15 items, takeover protocol now 6 steps with baseline freeze, expanded report template, risk table with forbidden operations, 14-step cleanup order, post-takeover discipline; exception matrix ~24 rows; boundary Q&A expanded to 15 questions.
  - Audit script v1.2.0, split into 4 modules and extended with: `.fskillignore` config, `--fail-on`, sub-directory scoping (repo root detection, scoped `ls-files`/`status`), credential-literal content scanning, tracked accident names (control chars / dangling deletions), tracked junk for build/dependency/test-artifact/log dirs, tracked large files (LFS-aware), nested git repos, symlinks/junctions (skipped + reported), OS junk, crash dumps, lockfile conflicts, orphan manifests, heavy ignored dirs with sizes, `.gitignore` completeness (evidence-based), case collisions, near-duplicate docs (name core + content containment), stale doc references, project discovery up to any depth with per-project root clutter checks, explicit-monorepo exemption, foreign/vendor/data-zone noise suppression, and a ~9x speed-up (1.1 GB repo: 113s -> 12s).
  - Repo made English-only: `README.zh-CN.md` removed, README rewritten, `.gitignore` upgraded to the full shipped baseline.
- 2026-12-28: v1.3.0 — localized / non-git / RE-workspace pass, driven by a read-only survey of real personal folders:
  - Anti-patterns expanded 24 -> 28 (localized junk & credential docs, scratch hidden behind a leading dot, a working folder with no git / loose wrapper folder, oversized entry doc).
  - `SKILL.md`: R7 extended (localized junk names + "a leading dot does not make scratch legitimate"); R10 extended (credential-named files in any language, public-cert vs private-key distinction); R9 extended (split oversized entry docs); R11 extended (non-git folder + wrapper-folder attic guidance); new RE / mobile-analysis workspace exception bullet; delivery-gate checklist updated.
  - `references`: localized-name and dotfile-scratch guidance in naming rules; a reverse-engineering / mobile-analysis layout template; non-git + foreign-tree-reading notes in the audit reference and takeover Step 1; four new anti-pattern sections.
  - `scripts/fskill_rules.py`: VENDOR_HINT_RE widened (jdk/ghidra/python310/ndk/apache/nginx/… toolchains); SECRET_NAME_RE + COPY_NAME_RE + WEIRD_NAME_RE + JUNK/CATCHALL/CONTENT dir patterns made locale-aware via `\uXXXX` (password/credential/copy/untitled in Chinese); `is_secret_name` rewritten (bare credential-name files, no-extension docs; public certs `*.crt`/`cert.pem`/`ca.pem` exempt, private keys kept); `is_hidden_scratch` for dotfile scratch; screenshot junk restricted to real `Screen Shot <digits>…png`; oversized-doc category `no_vcs` added to CATEGORY_META.
  - `scripts/fskill_scan.py` + `fskill_gitchecks.py`: foreign/vendor/embedded-repo trees suppress per-file noise on both filesystem and git sides (secrets still surface for `.env`); new `check_structure` (nested repos, project discovery, `no_vcs`) and `check_oversized_docs`; `fskill_audit.py` calls `check_structure`.
  - Verified on real folders; no new false positives in the self-audit (only expected `git_dirty`).
- 2026-12-28: v1.4.0 — self-review pass: a silent-data-loss hazard, HIGH false positives, generality of the entry point:
  - **The shipped `.gitignore` baseline could silently drop source.** `build*/` also matches a source dir named `builder/`; unanchored `data/` / `models/` / `env/` / `outputs/` also match a nested source `data` folder, a Django models package and a Python `env` package. Confirmed with `git check-ignore -v`. Baseline rewritten: runtime-data rules anchored (`/data/`, `/models/`, `/env/`, `/outputs/`), `build*/` replaced by `build[0-9]*/` + `build[-_]*/`, `*~$*` narrowed to `~$*`, public-cert negations added (`!cert.pem`, `!ca.pem`, …), and an optional per-ecosystem block kept commented (with the warning never to blanket-ignore `*.jar`). New anti-pattern **#29 Over-broad ignore rules silently dropping source [H]**; R11, the delivery gate, cleanup steps 2 and 13 and the boundary Q&A now require `git check-ignore -v` plus a fresh-clone build check. This repo's own `.gitignore` was anchored to match.
  - **HIGH false positives fixed**: `image.py` / `image.ts` were reported as accident names (the `image\d*` pattern accepted any extension) — now restricted to real image extensions; `tokens.json` (design tokens) was reported as a credential file — now exempt by name, while content scanning still catches a real token dump inside it.
  - **Root allowlist widened** to real root files that were flagged as clutter: `conftest.py`, `*.properties` (`local.properties`), `web.config`, `appsettings*.json`, `Program.cs` / `Startup.cs` / `lambda_function.py`, `_config.yml`, `mkdocs.yml`, `firebase.json`, `wrangler.toml`, `book.toml`, `runtime.txt`, `<tool>-config.js`, `llms.txt`, `CITATION.cff`, and the agent entry files `QODER.md` / `CURSOR.md` / `WINDSURF.md` / `COPILOT.md`. Allowlist table in `layout-and-naming.md` kept in sync.
  - **Private modules no longer read as throwaway scripts**: `_x.py` inside a package (a directory holding `__init__.py`) is exempt from `oneoff_scripts`, plus an explicit safe-name list (`_version`, `_compat`, `_internal`, `_constants`, …) — `_version.py` is generated by setuptools-scm and was flagged before.
  - **Placement table and auditor now agree**: a database / archive / model weight inside a data zone (`data/`, `uploads/`, `models/`, `datasets/`, …) is content, not `large_binaries`; model-weight and tensor extensions added to the binary table so an untracked 4 GB weight outside a data zone is still reported.
  - **"Ignored is not free" is now actually measured**: pruned trees (caches, build-tool state, virtualenvs, experiment output) and local model/dataset copies are size-reported as `heavy_dirs` — previously a multi-GB `coverage/` or `models/` produced no finding at all. `node_modules/`, `__pycache__/`, `.git/` and IDE dirs stay unreported on purpose.
  - **Non-git coverage gap closed**: `docs_stale_refs` was only called from `check_git()`, so a folder without `.git` never got stale-reference checks even though the docs promised them; it now also runs from `check_structure()`. New `check_root_docs()` reports a missing README/HANDOFF at the audited root, guarded by `_looks_like_project_root()` so an arbitrary sub-directory is not nagged.
  - **Entry-point generality documented**: every doc now writes `python <skill-dir>/scripts/fskill_audit.py <project>` — the script ships with the skill, not with the audited project, so the old relative path failed in exactly the situation the skill is installed for. Python 3.8+ / no-third-party-dependency requirement and a no-Python fallback (manual git commands + checklists) are stated in SKILL.md, README, the audit reference and the takeover protocol. Repo name (`fskill`) versus the then skill name (`fkill`) documented in README and here — superseded by v1.5.0, which renamed the skill to `fskill` and removed the mismatch note.
  - Robustness / redundancy: `check_docs()` no longer raises if a root doc disappears mid-run; the per-directory lowercase filename set is built once per directory instead of three times.
  - Verified with a throwaway fixture in `.tmp/` (deleted afterwards): HIGH findings 2 -> 0 and root-clutter 17 -> 4 (the remaining 4 are genuine non-allowlisted source files at the root); `heavy_dirs` now reports `coverage/` and `models/` with sizes; root `project_docs` fires only when the target looks like a project root; self-audit `--fail-on high` exits 0; `--json` still parses; the tool runs from an unrelated working directory via an absolute script path.
- 2026-12-29: v1.5.0 — renamed the skill `fkill` -> **`fskill`** and made the README bilingual:
  - **Rename**: the repository has always been `fskill`; `fkill` was a wrong spelling propagated through every file. Renamed for consistency, not cosmetics — the skill name in the frontmatter, the four module filenames (`git mv`, so history follows), all cross-module imports, the CLI banner, the `--json` tool id, the docstrings and all 179 textual occurrences across 10 files. The project config file was renamed too: `.fkillignore` -> **`.fskillignore`** (loader path, root-dotfile allowlist regex, CLI "loaded" message, and every doc that mentions it). Done as a byte-level replacement so the literal non-ASCII sample tokens in the markdown were untouched; verified by `git grep fkill` returning nothing, all modules compiling, ASCII-only preserved, and the tool running as `fskill audit v1.5.0`.
  - **Breaking change**: a project that already declared exceptions in a `.fkillignore` must rename that file to `.fskillignore`. Accepted without a compatibility shim because the project is days old and no such consumer exists; recorded here so the reason is not lost.
  - Removed the now-obsolete "repo name vs skill name" mismatch note from the README and from §4 — all three names agree. The v1.4.0 change-log line that mentioned the mismatch was restored to its historical wording (fkill) with a pointer to this entry, instead of being silently rewritten into a self-contradiction by the mass replacement.
  - **README.md rewritten**: shields.io badge row (license, Python, zero dependencies, Agent Skill, read-only audit, rule/anti-pattern/category counts, PRs, last commit, repo size, stars), centered header with a language switcher, a before/after directory tree showing the mess fskill removes, a feature table, a real-format sample audit output, a compact R1-R14 table, the 29 anti-patterns inside a collapsible `<details>`, `.fskillignore` usage, repository layout, a docs map, design principles and contributing.
  - **README.zh-CN.md added**: full 简体中文 counterpart with the same structure, badges and switcher. The auditor's own output stays English (cross-team and CI friendly) and the Chinese README says so explicitly.
  - Both READMEs are entry docs, so `docs_stale_refs` scans them; the rewrite initially produced one finding — an illustrative multi-segment docs path wrapped in backticks — which was de-backticked. That constraint is documented in §6 and now names all three scanned entry docs.
