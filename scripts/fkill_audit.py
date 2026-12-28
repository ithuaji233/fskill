#!/usr/bin/env python3
"""fkill_audit.py - read-only project folder hygiene auditor for the fkill skill.

Usage:
    python scripts/fkill_audit.py [path] [--json] [--max-examples N]

The script only reads the filesystem and git metadata. It never modifies,
moves, or deletes anything. Exit code is 0 on success.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections import OrderedDict

VERSION = "1.0.0"

# --------------------------------------------------------------------------- #
# Patterns
# --------------------------------------------------------------------------- #

# Directories we never descend into: dependencies, generated output, caches.
SKIP_BASE = {
    ".git", "node_modules", ".venv", "venv", "env", "__pycache__",
    ".dart_tool", ".gradle", ".next", ".nuxt", ".svelte-kit", ".cache",
    ".idea", ".vscode", ".tox", ".mypy_cache", ".pytest_cache", "pods",
    ".pub-cache", ".terraform", "coverage", ".runtime", ".angular",
    ".parcel-cache", ".turbo", ".yarn", "testdata", "fixtures",
}
# Build-like dirs are not descended into, but are inspected for sprawl.
BUILD_LIKE_RE = re.compile(r"^(build|dist|release|exe|out|target|bin|obj)(\d+|[-_].*)?$", re.I)
# Designated scratch zones: allowed to exist, never descended into.
ALLOWED_SCRATCH = {".tmp", ".dbg", ".trash", "logs"}

JUNK_DIR_RE = re.compile(
    r"^(\.tmp.*|\.dbg.*|\.scratch.*|tmp|temp|scratch"
    r"|.*_baseline|.*_backup.*|.*_clean|.*_before_.*|.*_bak"
    r"|_extract.*|.*_extract|__MACOSX|.*-(locked|unlocked))$",
    re.I,
)
CATCHALL_DIR_RE = re.compile(r"^(other|others|misc|miscellaneous|stuff|old|\u6742\u9879|\u6742\u4e03\u6742\u516b)$", re.I)
DEBUG_DIR_RE = re.compile(r"^debug$", re.I)

ROOT_ALLOW_RES = [re.compile(p, re.I) for p in [
    r"^(readme|handoff|skill)(\.[a-z0-9-]+)*$",
    r"^\u4ea4\u63a5\u6587\u6863?(\.[a-z]+)?$",
    r"^(license|licence|changelog|contributing|code_of_conduct|security)(\.(md|txt|rst))?$",
    r"^\.(gitignore|gitattributes|editorconfig|dockerignore|gitmodules|npmrc|yarnrc|nvmrc"
    r"|node-version|python-version|ruby-version|tool-versions|browserslistrc"
    r"|env\.example|env\.sample|env\.template|prettierrc(\.[a-z]+)?|eslintrc(\.[a-z]+)?"
    r"|eslintignore|prettierignore|babelrc(\.[a-z]+)?|stylelintrc(\.[a-z]+)?)$",
    r"^(package\.json|package-lock\.json|pnpm-lock\.yaml|pnpm-workspace\.yaml|yarn\.lock|bun\.lockb"
    r"|tsconfig(\..+)?\.json|jsconfig\.json)$",
    r"^(vite|webpack|rollup|next|nuxt|astro|svelte|tailwind|postcss|eslint|prettier|jest"
    r"|vitest|playwright|cypress|karma|storybook|babel|electron|drizzle|prisma)\.config\.[a-z]+$",
    r"^(requirements.*\.txt|pyproject\.toml|setup\.py|setup\.cfg|pytest\.ini|tox\.ini|manage\.py"
    r"|pipfile|pipfile\.lock|poetry\.lock|uv\.lock)$",
    r"^(go\.mod|go\.sum|go\.work|go\.work\.sum|cargo\.toml|cargo\.lock|rust-toolchain(\.toml)?)$",
    r"^(makefile|gnumakefile|cmakelists\.txt|meson\.build|dockerfile|containerfile|procfile"
    r"|justfile|taskfile(\.ya?ml)?|rakefile|gemfile|gemfile\.lock|brewfile)$",
    r"^(docker-)?compose(\.[\w-]+)?\.ya?ml$",
    r"^(pubspec\.yaml|pubspec\.lock|analysis_options\.yaml|melos\.yaml)$",
    r"^(composer\.json|composer\.lock|pom\.xml|build\.gradle(\.kts)?|settings\.gradle(\.kts)?"
    r"|gradle\.properties|gradlew(\.bat)?|mix\.exs|mix\.lock|rebar\.config)$",
    r"^.*\.(csproj|sln|fsproj)$",
    r"^index\.html$",
]]

WEIRD_NAME_RE = re.compile(
    r"^([0-9]+|[={}\[\]<>|&;:,.!?@#$%^*+~-]+)$"
    r"|^(\u65b0\u5efa|\u672a\u547d\u540d|\u65b0\u5efa\u6587\u672c\u6587\u6863|new text document|untitled)(\s.*)?$",
    re.I,
)
COPY_NAME_RE = re.compile(r"(\(\d+\)|\s copy|\u526f\u672c)\.[a-z0-9]+$|\.\.[a-z0-9]+$", re.I)
TEMP_FILE_RE = re.compile(
    r"(\.(bak|old|orig|tmp|swp|swo|temp)$|~$|\.log(\.\d+)?$|\.(err|out)\.(txt|log)$"
    r"|^tmp[_-]|^temp[_-]|.*_backup.*$|^dump_)",
    re.I,
)
ONEOFF_RE = re.compile(r"^_(?!_)[^/]+$")
ONEOFF_SAFE = {"_app", "_document", "_error", "_layout", "_middleware", "_not-found", "_variables"}
CHECK_SCRIPT_RE = re.compile(r"^(check|verify|debug|diag|probe|tmp|temp)_[a-z0-9_]+\.(py|js|mjs|cjs|ts|sh|ps1|bat)$", re.I)
SCATTERED_TEST_RE = re.compile(r"^(test_[^/]+\.(py|js|mjs|cjs|ts|tsx|jsx|rb|php|sh|ps1|bat)|tests?\.(sh|ps1|bat))$", re.I)
TEST_DIRS = {"test", "tests", "__tests__", "spec", "specs", "e2e", "integration", "it"}

BINARY_EXTS = {
    ".zip", ".tar", ".gz", ".tgz", ".bz2", ".xz", ".7z", ".rar", ".exe", ".dll",
    ".so", ".dylib", ".obj", ".o", ".a", ".class", ".jar", ".war", ".apk", ".aab",
    ".ipa", ".whl", ".pyz", ".dmg", ".pkg", ".deb", ".rpm", ".msi", ".bin",
}
DATA_EXTS = {".sqlite", ".sqlite3", ".db"}
DOC_EXTS = {".md", ".txt", ".rst", ".adoc"}
ZERO_BYTE_ALLOW = {"__init__.py", ".gitkeep", ".keep", "py.typed", ".nojekyll", "ok", "_ok", ".placeholder"}

CJK_RE = re.compile(r"[\u3400-\u9fff]")
TRACKED_JUNK_RE = re.compile(
    r"(^|/)(\.tmp_[^/]*|\.dbg|__MACOSX)(/|$)"
    r"|(^|/)[^/]*_baseline(/|$)"
    r"|(^|/)[^/]*_backup[^/]*(/|$)"
    r"|(^|/)(build|dist|release|exe|out)\d+[^/]*(/|$)"
    r"|(^|/)[^/]*-(locked|unlocked)(/|$)"
    r"|\.(log|bak|tmp|orig|swp|zip|tar|tgz|gz|7z|rar|exe|dll|so|dylib|obj|o|class|jar"
    r"|apk|ipa|whl|pyc|sqlite|sqlite3|db)$"
    r"|(^|/)_[^/]*_run\.(py|js|sh|ps1|bat)$"
    r"|(^|/)_[^/]*(diff|probe|verify|check)[^/]*\.(py|js|sh|ps1|txt)$"
    r"|\u65b0\u5efa\s*\u6587\u672c\u6587\u6863"
    r"|(^|/)node_modules(/|$)",
    re.I,
)

MANIFESTS = {
    "package.json", "pyproject.toml", "requirements.txt", "go.mod", "cargo.toml",
    "pubspec.yaml", "composer.json", "pom.xml", "build.gradle", "build.gradle.kts",
    "mix.exs", "gemfile",
}

# category -> (severity, title, detail)
CATEGORY_META = OrderedDict([
    ("git_secrets", ("HIGH", "Secret-like files tracked by git",
                     "Credentials must never live in git. Report paths, rotate keys, purge history.")),
    ("git_ignored_tracked", ("HIGH", "Files tracked by git despite being ignored",
                             ".gitignore does not apply to tracked files. Use: git rm -r --cached <path>")),
    ("secrets", ("HIGH", "Possible secret / credential files in working tree",
                 "Keep secrets out of the repo; provide .env.example placeholders instead.")),
    ("weird_names", ("HIGH", "Accident-style or junk file names",
                     "Delete stray redirect outputs / junk names immediately.")),
    ("git_missing_ignore", ("HIGH", "Git repository has no .gitignore",
                            "Add .gitignore before generating any scratch, logs or build output.")),
    ("junk_dirs", ("MEDIUM", "Scratch / baseline / backup directories left behind",
                   "Scratch belongs in a single gitignored .tmp/ and should be removed after use.")),
    ("root_clutter", ("MEDIUM", "Files in project root outside the allowlist",
                      "Root should only hold entry documents, manifests and build configs.")),
    ("temp_files", ("MEDIUM", "Temp / log / backup files outside designated folders",
                    "Logs go to gitignored logs/, debug evidence to .dbg/, backups do not belong in a repo.")),
    ("oneoff_scripts", ("MEDIUM", "One-off or check/verify scripts outside scripts/",
                        "Delete throwaway scripts or move reusable ones into scripts/ with a header comment.")),
    ("scattered_tests", ("MEDIUM", "Test files outside tests/ directories",
                         "Tests belong in the project's tests/ directory (or ecosystem convention).")),
    ("build_sprawl", ("MEDIUM", "Multiple parallel build / output directories",
                      "Keep one canonical gitignored output directory; use flags instead of copies.")),
    ("large_binaries", ("MEDIUM", "Archives / binaries / database files inside source tree",
                        "Do not commit build artifacts, archives or runtime databases.")),
    ("git_tracked_junk", ("MEDIUM", "Junk or generated files tracked by git",
                          "Untrack generated files and add ignore rules before re-committing.")),
    ("git_huge", ("MEDIUM", "Large .git directory",
                  "History likely contains binaries. Consider cleaning history and moving assets out of git.")),
    ("zero_byte", ("LOW", "Zero-byte files (check for failed redirects / leftovers)",
                   "Remove unless intentionally empty (e.g. __init__.py).")),
    ("docs_sprawl", ("LOW", "Root document sprawl or near-duplicate document names",
                     "Keep one README + one HANDOFF; move topic docs to docs/ and merge duplicates.")),
    ("naming_dirs", ("LOW", "Directory naming issues",
                     "Use short lowercase semantic names; avoid spaces, CJK, pure numbers and catch-all dirs.")),
    ("multi_project", ("LOW", "Workspace contains multiple sub-projects",
                       "Prefer one repo per project or an explicit monorepo layout with clear workspace docs.")),
    ("project_docs", ("LOW", "Sub-projects missing README or HANDOFF",
                      "Every sub-project should have its own README and handoff doc.")),
    ("git_dirty", ("LOW", "Working tree has uncommitted changes",
                   "Review git status before delivery; keep changes explainable.")),
])

SEV_RANK = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #

def is_secret_name(name: str) -> bool:
    low = name.lower()
    if low == ".env" or low.endswith(".env") or (
            low.startswith(".env.") and not re.search(r"\.(example|sample|template|dist)$", low)):
        return True
    if re.search(r"\.(pem|key|p12|pfx|jks|keystore|ppk)$", low) and "public" not in low:
        return True
    if re.search(r"(\u5bc6\u7801|\u5bc6\u94a5|\u53e3\u4ee4|\u79c1\u94a5|\u51ed\u8bc1)", name):
        return True
    if re.search(r"(password|passwd|credential|secret)", low) and re.search(
            r"\.(md|txt|json|ya?ml|ini|conf|cfg|env|csv|log|xlsx?|docx?)$", low):
        return True
    if "token" in low and re.search(r"\.(md|txt|json|env|ya?ml|ini|conf|csv|log)$", low):
        return True
    if low.startswith(("id_rsa", "id_ed25519", "id_ecdsa")) and not low.endswith(".pub"):
        return True
    return False


def norm_stem(name: str) -> str:
    stem = os.path.splitext(name)[0].lower()
    stem = re.sub(r"(final|new|old|backup|copy|\u6700\u65b0|\u6700\u7ec8\u7248|\u6700\u7ec8|\u5b8c\u6574\u7248)", "", stem)
    return re.sub(r"[\d_\-\s.()\uff08\uff09]", "", stem)


def dir_size(path: str) -> int:
    total = 0
    for base, _dirs, files in os.walk(path, onerror=lambda e: None):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(base, f))
            except OSError:
                pass
    return total


def human_size(num: float) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if num < 1024 or unit == "TB":
            return f"{num:.1f}{unit}" if unit != "B" else f"{int(num)}B"
        num /= 1024.0
    return f"{num:.1f}TB"


def git_run(root: str, args, timeout: int = 120):
    try:
        proc = subprocess.run(
            ["git", "-C", root, *args],
            capture_output=True, timeout=timeout,
        )
    except Exception:
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout.decode("utf-8", "replace")


# --------------------------------------------------------------------------- #
# Scanner
# --------------------------------------------------------------------------- #

class Auditor:
    def __init__(self, root: str, max_examples: int):
        self.root = os.path.abspath(root)
        self.max_examples = max_examples
        self.buckets = {}
        self.stats = {"dirs": 0, "files": 0}

    def note(self, category: str, example: str, count: int = 1):
        bucket = self.buckets.setdefault(category, {"count": 0, "examples": []})
        bucket["count"] += count
        if len(bucket["examples"]) < self.max_examples and example not in bucket["examples"]:
            bucket["examples"].append(example)

    def rel(self, path: str) -> str:
        rel = os.path.relpath(path, self.root)
        return rel.replace(os.sep, "/")

    # -- single file checks ------------------------------------------------ #

    def check_file(self, rel: str, name: str, size: int, in_script_dir: bool):
        path_low = rel.lower()

        if is_secret_name(name):
            self.note("secrets", rel)

        low = name.lower()
        if WEIRD_NAME_RE.match(name) or COPY_NAME_RE.search(name):
            self.note("weird_names", rel)
        elif name != name.rstrip(" ."):
            self.note("weird_names", rel)

        if size == 0 and low not in ZERO_BYTE_ALLOW:
            self.note("zero_byte", rel)

        in_scratch_zone = any(part in ("logs", ".dbg", ".tmp", "archive") for part in rel.split("/")[:-1])
        if not in_scratch_zone:
            if TEMP_FILE_RE.search(name):
                self.note("temp_files", rel)
            ext = os.path.splitext(low)[1]
            if ext in BINARY_EXTS or ext in DATA_EXTS:
                self.note("large_binaries", rel)

            stem = os.path.splitext(name)[0]
            if ONEOFF_RE.match(name) and stem.lower() not in ONEOFF_SAFE:
                if ext in (".py", ".js", ".mjs", ".cjs", ".ts", ".sh", ".ps1", ".bat", ".cmd", ".txt"):
                    self.note("oneoff_scripts", rel)
            elif CHECK_SCRIPT_RE.match(name) and not in_script_dir:
                self.note("oneoff_scripts", rel)

            if SCATTERED_TEST_RE.match(name):
                parts = {p.lower() for p in rel.split("/")[:-1]}
                if not (parts & TEST_DIRS):
                    self.note("scattered_tests", rel)

    # -- directory walk ---------------------------------------------------- #

    def walk(self):
        for dirpath, dirnames, filenames in os.walk(self.root, topdown=True, onerror=lambda e: None):
            self.stats["dirs"] += 1
            self.stats["files"] += len(filenames)
            rel_dir = self.rel(dirpath)
            rel_dir = "" if rel_dir == "." else rel_dir

            # Root-level file checks (clutter + docs sprawl + root allowlist).
            if not rel_dir:
                self.check_root_files(filenames)

            # Inspect children dirs before pruning.
            build_siblings = [d for d in dirnames if BUILD_LIKE_RE.match(d)]
            build_variants = [d for d in build_siblings if re.search(r"\d", d) or "-" in d or "_" in d]
            if len(build_variants) >= 2 or any(BUILD_LIKE_RE.match(d) and re.search(r"\d", d) for d in build_siblings):
                parent = rel_dir or "."
                self.note("build_sprawl", f"{parent}/{{{', '.join(sorted(build_siblings))}}}")

            keep = []
            for d in dirnames:
                low = d.lower()
                rel_child = (rel_dir + "/" + d) if rel_dir else d
                if low in ALLOWED_SCRATCH or low in SKIP_BASE or BUILD_LIKE_RE.match(d):
                    continue
                if JUNK_DIR_RE.match(d):
                    self.note("junk_dirs", rel_child)
                    continue
                if DEBUG_DIR_RE.match(d):
                    self.note("junk_dirs", rel_child + "/  (debug dir - prefer .dbg/ or docs/debug/)")
                elif CATCHALL_DIR_RE.match(d):
                    self.note("naming_dirs", rel_child + "/  (catch-all dir)")
                elif CJK_RE.search(d):
                    self.note("naming_dirs", rel_child + "/  (non-ASCII name)")
                elif re.fullmatch(r"\d+", d):
                    self.note("naming_dirs", rel_child + "/  (purely numeric name)")
                elif " " in d or d != d.rstrip(" ."):
                    self.note("naming_dirs", rel_child + "/  (space/trailing char)")
                keep.append(d)
            dirnames[:] = keep

            # File checks in this directory.
            in_script_dir = any(part.lower() in ("scripts", "tools", "bin", "archive") for part in rel_dir.split("/")) \
                if rel_dir else False
            for f in filenames:
                full = os.path.join(dirpath, f)
                rel_file = (rel_dir + "/" + f) if rel_dir else f
                try:
                    size = os.path.getsize(full)
                except OSError:
                    size = 0
                self.check_file(rel_file, f, size, in_script_dir)

    def check_root_files(self, filenames):
        doc_stems = {}
        for f in filenames:
            if any(r.match(f) for r in ROOT_ALLOW_RES):
                continue
            self.note("root_clutter", f)
            ext = os.path.splitext(f.lower())[1]
            if ext in DOC_EXTS:
                doc_stems.setdefault(norm_stem(f), set()).add(f)

        dup_groups = {k: sorted(v) for k, v in doc_stems.items() if len(v) > 1}
        for _k, group in dup_groups.items():
            self.note("docs_sprawl", " / ".join(group) + "  (similar doc names)")

    # -- git checks -------------------------------------------------------- #

    def check_git(self):
        if git_run(self.root, ["rev-parse", "--is-inside-work-tree"]) is None:
            return
        if not os.path.exists(os.path.join(self.root, ".git")):
            # Inside a parent repo, still useful but skip repo-level file listing
            # to avoid auditing files outside this directory.
            pass

        has_gitignore = os.path.isfile(os.path.join(self.root, ".gitignore"))
        if not has_gitignore:
            self.note("git_missing_ignore", ".gitignore")

        tracked_raw = git_run(self.root, ["ls-files", "-z"], timeout=180)
        tracked = [p for p in (tracked_raw or "").split("\0") if p]

        ignored_raw = git_run(self.root, ["ls-files", "-z", "-ci", "--exclude-standard"], timeout=180)
        ignored_tracked = {p for p in (ignored_raw or "").split("\0") if p}
        for p in sorted(ignored_tracked):
            self.note("git_ignored_tracked", p)

        secret_paths = set()
        for p in tracked:
            name = p.rsplit("/", 1)[-1]
            if is_secret_name(name):
                secret_paths.add(p)
                self.note("git_secrets", p)
            elif p not in ignored_tracked and TRACKED_JUNK_RE.search(p):
                self.note("git_tracked_junk", p)

        status_raw = git_run(self.root, ["status", "--porcelain"], timeout=180)
        if status_raw is not None:
            dirty = len([ln for ln in status_raw.splitlines() if ln.strip()])
            if dirty:
                self.note("git_dirty", f"{dirty} uncommitted change(s)", count=dirty)

        git_dir = os.path.join(self.root, ".git")
        if os.path.isdir(git_dir):
            size = dir_size(git_dir)
            self.stats["git_size"] = size
            if size > 500 * 1024 * 1024:
                self.note("git_huge", f".git = {human_size(size)}", count=1)
            elif size > 200 * 1024 * 1024:
                self.note("git_huge", f".git = {human_size(size)}", count=1)

        # Multi-project workspace detection (top-level dirs with manifests).
        try:
            children = [
                d for d in os.listdir(self.root)
                if not d.startswith(".") and os.path.isdir(os.path.join(self.root, d))
                and d.lower() not in SKIP_BASE and not BUILD_LIKE_RE.match(d)
            ]
        except OSError:
            children = []
        projects = []
        for d in children:
            dp = os.path.join(self.root, d)
            try:
                entries = {e.lower() for e in os.listdir(dp)}
            except OSError:
                continue
            if entries & MANIFESTS:
                projects.append((d, entries))
        if len(projects) >= 3:
            self.note("multi_project", f"{len(projects)} sub-projects: " +
                      ", ".join(p[0] for p in projects[:self.max_examples]))
            for name, entries in projects:
                has_readme = any(e.startswith("readme") for e in entries)
                has_handoff = any(e.startswith("handoff") or e.startswith("\u4ea4\u63a5") for e in entries)
                if not (has_readme and has_handoff):
                    missing = []
                    if not has_readme:
                        missing.append("README")
                    if not has_handoff:
                        missing.append("HANDOFF")
                    self.note("project_docs", f"{name}/ (missing {' + '.join(missing)})")

    # -- report ------------------------------------------------------------- #

    def findings(self):
        items = []
        for category, bucket in self.buckets.items():
            severity, title, detail = CATEGORY_META.get(
                category, ("LOW", category.replace("_", " ").title(), "")
            )
            items.append({
                "category": category,
                "severity": severity,
                "title": title,
                "detail": detail,
                "count": bucket["count"],
                "examples": bucket["examples"],
            })
        items.sort(key=lambda x: (SEV_RANK.get(x["severity"], 9), -x["count"]))
        return items


# --------------------------------------------------------------------------- #
# Output
# --------------------------------------------------------------------------- #

def render_text(root: str, stats: dict, findings: list) -> str:
    summary = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
    for f in findings:
        summary[f["severity"]] = summary.get(f["severity"], 0) + 1

    lines = [
        f"fkill audit v{VERSION} - {root}",
        f"Scanned {stats.get('dirs', 0)} directories, {stats.get('files', 0)} files "
        f"(dependencies / generated / scratch dirs skipped).",
    ]
    if stats.get("git_size") is not None:
        lines.append(f"Git repo detected (.git = {human_size(stats['git_size'])}).")
    lines.append(
        f"Findings: {len(findings)} categories "
        f"(HIGH {summary['HIGH']} | MEDIUM {summary['MEDIUM']} | LOW {summary['LOW']})"
    )
    lines.append("")

    if not findings:
        lines.append("No hygiene issues detected.")
        return "\n".join(lines)

    for f in findings:
        lines.append(f"[{f['severity']}] {f['title']} ({f['count']})")
        if f["detail"]:
            lines.append(f"  {f['detail']}")
        for ex in f["examples"]:
            lines.append(f"  - {ex}")
        if f["count"] > len(f["examples"]):
            lines.append(f"  ... and {f['count'] - len(f['examples'])} more")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="fkill audit - read-only project folder hygiene auditor."
    )
    parser.add_argument("path", nargs="?", default=".", help="project directory to audit (default: .)")
    parser.add_argument("--json", action="store_true", help="output machine-readable JSON")
    parser.add_argument("--max-examples", type=int, default=8, help="max examples per finding (default: 8)")
    args = parser.parse_args(argv)

    root = os.path.abspath(args.path)
    if not os.path.isdir(root):
        print(f"fkill audit: not a directory: {root}", file=sys.stderr)
        return 2

    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(errors="replace")
        except Exception:
            pass

    auditor = Auditor(root, max(1, args.max_examples))
    auditor.walk()
    auditor.check_git()
    findings = auditor.findings()

    if args.json:
        payload = {
            "tool": "fkill_audit",
            "version": VERSION,
            "root": root,
            "stats": auditor.stats,
            "findings": findings,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(render_text(root, auditor.stats, findings))
    return 0


if __name__ == "__main__":
    sys.exit(main())
