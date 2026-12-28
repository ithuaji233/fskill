# Handoff — fkill

> Last updated: 2026-12-28  |  Verified against the working tree on: 2026-12-28

## 1. Overview

`fkill` is a general-purpose Agent Skill (Qoder and other Agent Skills-compatible tools) that fights the "AI turns project folders into a junk drawer" problem. `SKILL.md` is the entry point holding 14 hard rules (R1-R14), the placement decision table, the 5-phase workflow, the takeover summary and the exception summary; it is backed by 3 reference documents loaded on demand and a read-only audit script split into 4 Python modules. The repository root **is** the skill directory, so it can be cloned straight into `~/.qoder/skills/fkill`.

Design basis: read-only surveys of real AI-assisted workspaces — the main sample was a multi-service repo with ~50 top-level directories, 19,000 tracked files, a 1.1 GB `.git`, ~15 GB of ignored/generated residue and 212 ignored-but-tracked files, plus a batch of personal folders (reverse-engineering / mobile-analysis workspaces with bundled toolchains, several of which were not git repositories at all). Those concrete findings were abstracted into 28 generic anti-pattern categories. **No real project names, server addresses, credentials or other identifying data from those surveys appear in this repo** — examples in the docs are generic illustrations.

Everything in this repo is written in English (`SKILL.md`, `references/*.md`, `README.md`, this handoff). The Python modules are ASCII-only. The one deliberate exception: the markdown docs quote a handful of **literal non-ASCII tokens** (`副本`, `服务器密码`, `.probe.ps1`, …) because those localized junk/credential names are exactly what the detector must catch — they are sample data to match, not prose. The Python side still keeps its source ASCII-only by writing those patterns as `\uXXXX` escapes.

## 2. Directory Layout & Responsibilities

```
fkill/
├── SKILL.md                          # Skill entry: frontmatter + R1-R14 + placement table + workflow + takeover + exceptions
├── README.md                         # Public README (GitHub landing page)
├── HANDOFF.md                        # This file: handoff & maintenance notes
├── LICENSE                           # MIT
├── .gitignore                        # Full hygiene baseline (scratch, logs, build output, secrets, runtime data, OS junk)
├── references/
│   ├── anti-patterns.md              # 28 anti-pattern categories (symptoms / impact / prevention)
│   ├── layout-and-naming.md          # 1 allowlist policy + 1.1 .fkillignore + 2 universal layout + 3 per-ecosystem
│   │                                 #   templates & quick reference + 4 .gitignore baseline + 5 naming & rename
│   │                                 #   protocol + 6 doc templates (README / HANDOFF / workspace index / debug)
│   │                                 #   + 7 placement cheat sheet + 8 platform notes + 9 audit tool reference
│   └── workflow-and-exceptions.md    # 1 detailed workflow & delivery gate + 2 takeover protocol (6 steps)
│                                     #   + 3 exception matrix + 4 boundary Q&A
└── scripts/
    ├── fkill_audit.py                # CLI entry: arg parsing, orchestration, text/JSON rendering (run this)
    ├── fkill_rules.py                # Pattern tables, CATEGORY_META, helpers, IgnoreConfig (.fkillignore)
    ├── fkill_scan.py                 # Auditor: walk, file/dir/root/doc checks, project discovery
    └── fkill_gitchecks.py            # GitChecksMixin: index, status, repo size, tracked-junk/secret/large checks
```

Runtime entry point is always `python scripts/fkill_audit.py <path>`; the three sibling modules are imported from the script's own directory, so the `scripts/` folder must stay intact when copying the skill.

## 3. Design Plan (Implemented)

1. **Survey**: read-only scans of messy workspaces — directory/file/size stats, git tracking, ignored-but-tracked files, nested repos, symlinks, heavy dirs, doc duplication and staleness.
2. **Abstract**: concrete findings turned into 28 anti-pattern categories (`references/anti-patterns.md`).
3. **Rule-ify**: 14 hard rules in `SKILL.md` (R1-R12 hygiene + R13 never destroy without consent + R14 leave no trace of the process), each with executable criteria.
4. **Process-ify**: Phase 0-4 workflow, expanded delivery gate, takeover protocol with baseline freeze, risk classification and a 14-step safe cleanup order.
5. **Exception-ify**: exception matrix (~24 rows) covering user instructions, existing conventions, ecosystems, deployed paths, third-party trees, embedded clones, archives, localized docs, multi-service repos, runtime data, read-only/CI, monorepos, leaked secrets, PII, parallel agents, agent/IDE state, worktrees, artifact sharing.
6. **Tool-ify**: read-only auditor with 32 finding categories, severity sorting, `--json`, `--max-examples`, `--fail-on`, sub-directory scoping, non-git (`no_vcs`) handling and `.fkillignore` project config. Localized junk/copy/credential names are matched via `\uXXXX`-escaped patterns so detection is language-aware while the source stays ASCII.
7. **Generalize**: allowlist expressed as a policy plus wide pattern tables; naming/foreign/data-zone heuristics suppress third-party and data-tree noise; docs similarity uses name cores + content containment instead of language-specific word lists.
8. **Document**: English README, three-level reference docs, this handoff.

## 4. Install & Usage

- Install: clone to `~/.qoder/skills/fkill` (personal) or `<project>/.qoder/skills/fkill` (project); Claude Code uses `~/.claude/skills/fkill`.
- Trigger: any task creating / moving / renaming / deleting files triggers it; users can also name fkill explicitly.
- Audit:

```bash
python scripts/fkill_audit.py <path>
python scripts/fkill_audit.py <path> --json --max-examples 5
python scripts/fkill_audit.py <path> --fail-on high     # delivery gate / CI
```

- `.fkillignore` (optional, committed, in the audited root): `@allow-root <glob>` extends the root allowlist; plain patterns exclude paths; `!pattern` re-includes (last match wins); `dir/` form is directory-only; patterns without `/` match at any level.

## 5. Verification Status (2026-12-28)

- Python 3.11 on Windows. `python scripts/fkill_audit.py .` on this repo: only the expected `git_dirty` finding (work in progress), everything else clean.
- Synthetic messy fixture (git repo with accident files, tracked `.env`/secrets, tracked build output, parallel build dirs `build1` + `build2` + `dist`, lockfile conflict, orphan manifest, nested repo, near-duplicate docs, stale README reference, incomplete `.gitignore`): all 21 expected categories reported; `--fail-on high` exits 1; `.fkillignore` correctly suppresses declared paths and allowlists root files.
- Real messy workspace (read-only): 26 categories reported in ~12s (5 HIGH incl. 212 ignored-but-tracked files, 48 credential-literal files, 25 secret-like tracked files; 1,770 tracked junk paths; 15.4 GB of ignored/generated dirs; 2 embedded repos; 1.1 GB `.git`).
- Sub-directory audit (`<workspace>/<service>`): git checks scoped to the target, no false "missing .gitignore", repo-root note printed.
- All four modules are ASCII-only; `--json` output parses as valid JSON; exit code 2 for a non-directory target.
- v1.3.0 re-verified on real folders (read-only): a non-git RE workspace reported `no_vcs` + real `*_private.pem` HIGH secrets while its bundled Ghidra/JDK/Python trees produced **no** per-file noise; a repo with a committed venv stopped flagging `cacert.pem` / `cert.pem` / `ca.pem` (public certs) but kept `key.pem` / `*_private.pem` / `id_rsa`; localized junk (`服务器密码`, `服务器凭证`, `rebuild - 副本`, `... (1).apk`) and hidden dotfile scratch (`.probe.ps1`, `.analysis_out.txt`) are now caught; a 443 KB README is flagged oversized; the `screenshots.js` code module is **not** misread as a junk screenshot name (only `Screen Shot <digits>…png` is).

Re-verify after any change: run the audit on this repo, on the fixture pattern above, and on one real repo; confirm `--json` still parses.

## 6. Development Conventions & Maintenance Guide

- **Rule changes**: short criteria go in `SKILL.md` (R1-R14 / placement table / workflow / exceptions summary); details go in the matching `references/*.md`. Keep "SKILL.md gives criteria, references give details" — never duplicate long text.
- **Adding an anti-pattern**: append a numbered section to `references/anti-patterns.md` (symptoms / impact / prevention) and mention it in the README list.
- **Adding an audit rule**: put patterns in `scripts/fkill_rules.py` (register severity/title/detail in `CATEGORY_META`), call `self.note(category, example)` from `scripts/fkill_scan.py` (filesystem) or `scripts/fkill_gitchecks.py` (index). Never write to disk from these modules.
- **Suppressing false positives**: prefer context guards (foreign/vendor trees, data zones, relaxed zones, `in_pruned_zone`) over deleting a rule; document the guard next to the pattern.
- **Performance**: keep the walk pruning aggressive (`SKIP_DIRS`, `SKIP_DIR_RE`, build-like, scratch), keep bounded budgets (`size_budget`, `text_scan_budget`), keep regexes free of nested unbounded quantifiers (they caused a 20x slowdown once), and use cheap substring hints before expensive content regexes.
- **Language policy**: everything in English; Python modules ASCII-only.
- **Keep `SKILL.md` under 500 lines**, reference links one level deep.
- **Never write real project names, server addresses, passwords or keys** into this repo — it is public.
- Update the change log below after every modification.

## 7. Known Boundaries & Future Work

- The auditor is heuristic: it produces a **review list, not a delete order**. Known residual false positives: legitimate `debug/` modules, vendored trees that no hint matches, fixture files with realistic-looking credentials, docs that mention paths living only on a server.
- No auto-fix by design: cleanup requires user confirmation and the takeover flow.
- Secret-content detection is name/pattern based on the first 64 KB of tracked text files; it is not a real secret scanner (no entropy analysis, no history scanning).
- `docs_stale_refs` only checks backticked tokens with `/` or a file extension inside root README/HANDOFF-like docs.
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
  - Layout doc: allowlist rewritten as a policy + wide pattern tables; new `.fkillignore` mechanism; 12 extra ecosystem quick-reference rows; `.gitignore` baseline extended (OS/sync junk, agent state, test artifacts, ML output, crash logs, caches) plus negation / `.git/info/exclude` / LFS / `git clean` warnings; naming rules extended (version stacking, casing, data-dir exemption, localized content dirs); rename protocol extended (server configs, symlinks, quarantine, platform checks); HANDOFF template gained "Do Not Touch" and "Legacy Debt & Cleanup Backlog"; added workspace README index template, platform notes (Windows/macOS/Linux) and audit tool reference.
  - Workflow doc: Phase 0-4 rewritten (repo root vs project root, PowerShell equivalents, destructive-command ban, background-process cleanup), delivery gate expanded to 15 items, takeover protocol now 6 steps with baseline freeze, expanded report template, risk table with forbidden operations, 14-step cleanup order, post-takeover discipline; exception matrix ~24 rows; boundary Q&A expanded to 15 questions.
  - Audit script v1.2.0, split into 4 modules and extended with: `.fkillignore` config, `--fail-on`, sub-directory scoping (repo root detection, scoped `ls-files`/`status`), credential-literal content scanning, tracked accident names (control chars / dangling deletions), tracked junk for build/dependency/test-artifact/log dirs, tracked large files (LFS-aware), nested git repos, symlinks/junctions (skipped + reported), OS junk, crash dumps, lockfile conflicts, orphan manifests, heavy ignored dirs with sizes, `.gitignore` completeness (evidence-based), case collisions, near-duplicate docs (name core + content containment), stale doc references, project discovery up to any depth with per-project root clutter checks, explicit-monorepo exemption, foreign/vendor/data-zone noise suppression, and a ~9x speed-up (1.1 GB repo: 113s -> 12s).
  - Repo made English-only: `README.zh-CN.md` removed, README rewritten, `.gitignore` upgraded to the full shipped baseline.
- 2026-12-28: v1.3.0 — localized / non-git / RE-workspace pass, driven by a read-only survey of real personal folders:
  - Anti-patterns expanded 24 -> 28 (localized junk & credential docs, scratch hidden behind a leading dot, a working folder with no git / loose wrapper folder, oversized entry doc).
  - `SKILL.md`: R7 extended (localized junk names + "a leading dot does not make scratch legitimate"); R10 extended (credential-named files in any language, public-cert vs private-key distinction); R9 extended (split oversized entry docs); R11 extended (non-git folder + wrapper-folder attic guidance); new RE / mobile-analysis workspace exception bullet; delivery-gate checklist updated.
  - `references`: localized-name and dotfile-scratch guidance in naming rules; a reverse-engineering / mobile-analysis layout template; non-git + foreign-tree-reading notes in the audit reference and takeover Step 1; four new anti-pattern sections.
  - `scripts/fkill_rules.py`: VENDOR_HINT_RE widened (jdk/ghidra/python310/ndk/apache/nginx/… toolchains); SECRET_NAME_RE + COPY_NAME_RE + WEIRD_NAME_RE + JUNK/CATCHALL/CONTENT dir patterns made locale-aware via `\uXXXX` (password/credential/copy/untitled in Chinese); `is_secret_name` rewritten (bare credential-name files, no-extension docs; public certs `*.crt`/`cert.pem`/`ca.pem` exempt, private keys kept); `is_hidden_scratch` for dotfile scratch; screenshot junk restricted to real `Screen Shot <digits>…png`; oversized-doc category `no_vcs` added to CATEGORY_META.
  - `scripts/fkill_scan.py` + `fkill_gitchecks.py`: foreign/vendor/embedded-repo trees suppress per-file noise on both filesystem and git sides (secrets still surface for `.env`); new `check_structure` (nested repos, project discovery, `no_vcs`) and `check_oversized_docs`; `fkill_audit.py` calls `check_structure`.
  - Verified on real folders; no new false positives in the self-audit (only expected `git_dirty`).
