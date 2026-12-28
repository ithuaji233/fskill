#!/usr/bin/env python3
"""fskill_scan.py - filesystem scanner for fskill_audit (read-only).

Walks a project tree and reports folder-hygiene findings. Git-index checks live
in fskill_gitchecks.GitChecksMixin; pattern tables live in fskill_rules.
"""

from __future__ import annotations

import difflib
import json
import os
import re

from fskill_gitchecks import GitChecksMixin
from fskill_rules import (
    ALLOWED_SCRATCH,
    BINARY_EXTS,
    BUILD_LIKE_RE,
    CATCHALL_DIR_RE,
    CATEGORY_META,
    CHECK_SCRIPT_RE,
    CONTENT_DIR_RE,
    COPY_NAME_RE,
    CRASH_FILE_RE,
    DATA_EXTS,
    DATA_PRUNE_ZONES,
    DATA_ZONES,
    DEBUG_DIR_RE,
    DOC_EXTS,
    DOC_REF_OK_RE,
    DOC_REF_RE,
    HEAVY_PRUNE_DIRS,
    JS_LOCKFILES,
    JUNK_DIR_RE,
    MANIFESTS,
    NONASCII_RE,
    NON_PROJECT_LEAVES,
    ONEOFF_RE,
    ONEOFF_SAFE,
    OS_JUNK_RE,
    RELAXED_ZONES,
    SCATTERED_TEST_RE,
    SCRIPT_DIRS,
    SEV_RANK,
    SKIP_DIRS,
    SKIP_DIR_RE,
    SOURCE_EXTS,
    SECRET_CONTENT_PATTERNS,
    SECRET_PATH_SKIP_RE,
    SECRET_PLACEHOLDER_RE,
    SECRET_VALUE_BAD_RE,
    TEMP_FILE_RE,
    TEST_DIRS,
    TEXT_EXTS,
    VENDOR_HINT_RE,
    WEIRD_NAME_RE,
    WORKSPACE_MARKERS,
    ZERO_BYTE_ALLOW,
    IgnoreConfig,
    dir_size,
    doc_core,
    git_run,
    human_size,
    is_allowed_root_name,
    is_hidden_scratch,
    is_junction,
    is_secret_name,
    looks_like_venv,
    safe_repr,
)


class Auditor(GitChecksMixin):
    def __init__(self, root: str, max_examples: int):
        self.root = os.path.abspath(root)
        self.max_examples = max_examples
        self.buckets = {}
        self.seen = set()
        self.stats = {"dirs": 0, "files": 0}
        self.config = IgnoreConfig()
        self.repo_root = None
        self.has_git = False
        self.project_dirs = []
        self.project_set = set()
        self.workspace_dirs = set()
        self.foreign_prefixes = []
        self.workspace_manifest = False
        self.gitmodules = set()
        self.nested_repos = []
        self.root_docs = []
        self.sized_dirs = set()
        self.size_budget = 60
        self.text_scan_budget = 3000
        self.evidence = {"manifest": False, "build": False, "logs": False, "data": False}
        self.tracked_set = set()
        self.tracked_list = []
        self.git_pathspec = []
        self.tracked_ready = False

    # -- reporting ---------------------------------------------------------- #

    def note(self, category: str, example: str, count: int = 1):
        example = safe_repr(example)
        key = (category, example)
        if key in self.seen:
            return
        self.seen.add(key)
        bucket = self.buckets.setdefault(category, {"count": 0, "examples": []})
        bucket["count"] += count
        if len(bucket["examples"]) < self.max_examples:
            bucket["examples"].append(example)

    def rel(self, path: str) -> str:
        return os.path.relpath(path, self.root).replace(os.sep, "/")

    def findings(self):
        items = []
        for category, bucket in self.buckets.items():
            severity, title, detail = CATEGORY_META.get(
                category, ("LOW", category.replace("_", " ").title(), ""))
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

    # -- setup -------------------------------------------------------------- #

    def load_config(self):
        self.config.load(self.root)
        gm = os.path.join(self.root, ".gitmodules")
        if os.path.isfile(gm):
            try:
                for line in open(gm, "r", encoding="utf-8", errors="replace"):
                    m = re.match(r"\s*path\s*=\s*(.+)", line)
                    if m:
                        self.gitmodules.add(m.group(1).strip().replace("\\", "/"))
            except OSError:
                pass
        try:
            names = {n.lower() for n in os.listdir(self.root)}
        except OSError:
            names = set()
        self.workspace_manifest = bool(names & WORKSPACE_MARKERS)
        if "package.json" in names:
            try:
                with open(os.path.join(self.root, "package.json"), "r",
                          encoding="utf-8", errors="replace") as fh:
                    data = json.load(fh)
                if isinstance(data, dict) and ("workspaces" in data or "private" in data):
                    self.workspace_manifest = True
            except Exception:
                pass

    def detect_repo(self):
        top = git_run(self.root, ["rev-parse", "--show-toplevel"])
        if top:
            self.has_git = True
            self.repo_root = top.strip().replace("\\", "/").rstrip("/")
            self.stats["repo_root"] = self.repo_root
            self.stats["scoped"] = not self.at_repo_root()

    def at_repo_root(self) -> bool:
        if not self.repo_root:
            return True
        a = os.path.normcase(os.path.abspath(self.repo_root))
        b = os.path.normcase(os.path.abspath(self.root))
        return a.rstrip("\\/") == b.rstrip("\\/")

    # -- path context ------------------------------------------------------- #

    def relaxed(self, rel: str) -> bool:
        parts = rel.split("/")[:-1]
        return any(p.lower() in RELAXED_ZONES or p.lower().startswith((".tmp", ".dbg"))
                   for p in parts)

    def in_data_zone(self, rel: str) -> bool:
        for p in rel.split("/")[:-1]:
            if p.lower() in DATA_ZONES or CONTENT_DIR_RE.match(p):
                return True
        return False

    def is_foreign(self, rel: str) -> bool:
        """True for third-party / reference / decompiled / dependency / scratch trees.

        Used to suppress per-file noise (secrets, one-off scripts, temp files,
        binaries) inside trees the project does not own: a committed venv or a
        bundled JDK/Python/Ghidra runtime is reported once as a whole (tracked
        junk / heavy dir / nested repo), not file by file.
        """
        for seg in rel.replace("\\", "/").split("/")[:-1]:
            low = seg.lower()
            if (low in RELAXED_ZONES or low in SKIP_DIRS
                    or VENDOR_HINT_RE.match(seg) or CATCHALL_DIR_RE.match(seg)
                    or SKIP_DIR_RE.match(seg)):
                return True
            if low.startswith((".tmp", ".dbg")):
                return True
        for repo in self.nested_repos:
            if rel == repo or rel.startswith(repo + "/"):
                return True
        for prefix in self.foreign_prefixes:
            if rel == prefix or rel.startswith(prefix + "/"):
                return True
        return False

    def in_pruned_zone(self, rel: str) -> bool:
        """True when the walk never inspects this path (skipped / build / scratch)."""
        for seg in rel.split("/")[:-1]:
            low = seg.lower()
            if low in SKIP_DIRS or low in ALLOWED_SCRATCH \
                    or BUILD_LIKE_RE.match(seg) or SKIP_DIR_RE.match(seg):
                return True
        return False

    # -- file checks -------------------------------------------------------- #

    def check_file(self, rel: str, name: str, size: int, in_script_dir: bool,
                   in_package: bool = False):
        if self.config.is_ignored(rel):
            return
        low = name.lower()
        ext = os.path.splitext(low)[1]
        foreign = self.relaxed(rel) or self.is_foreign(rel)

        # .env files are never legitimate inside a vendored/toolchain tree; other
        # credential-name hits there (a bundled CA cert, an SDK sample) are the
        # vendor's own files and are suppressed to keep the report trustworthy.
        hard_env = low == ".env" or low.startswith(".env.")
        if is_secret_name(name) and (not foreign or hard_env):
            self.note("secrets", rel)
        # Everything below is a signal about how the PROJECT named/organised a
        # file. Inside a vendored, bundled-toolchain or embedded-repo tree the
        # vendor chose those names (a bundled python's image.py, a nested repo's
        # files) - not the user - so per-file noise stops at the .env check.
        if foreign:
            return
        if OS_JUNK_RE.match(name):
            self.note("os_junk", rel)
        if WEIRD_NAME_RE.match(name) or COPY_NAME_RE.search(name) or name != name.rstrip(" ."):
            self.note("weird_names", rel)
        if any(ord(c) < 32 for c in name):
            self.note("weird_names", rel)
        if size == 0 and low not in ZERO_BYTE_ALLOW:
            self.note("zero_byte", rel)
        if TEMP_FILE_RE.search(name) or CRASH_FILE_RE.match(name) or is_hidden_scratch(name):
            self.note("temp_files", rel)
        # A database / archive / model file inside a data zone (data/, uploads/,
        # models/, fixtures/, ...) is exactly what the placement table puts
        # there, so it is content rather than a committed build artifact.
        if (ext in BINARY_EXTS or ext in DATA_EXTS) and not self.in_data_zone(rel):
            self.note("large_binaries", rel)
        stem = os.path.splitext(name)[0]
        # A leading underscore marks a private module in most ecosystems; only
        # read it as a throwaway script when it is not part of a package.
        private_module = in_package and ext == ".py"
        if ONEOFF_RE.match(name) and stem.lower() not in ONEOFF_SAFE and not private_module:
            if ext in (".py", ".js", ".mjs", ".cjs", ".ts", ".sh", ".ps1", ".bat",
                       ".cmd", ".txt", ".exp", ".sql", ".md"):
                self.note("oneoff_scripts", rel)
        elif CHECK_SCRIPT_RE.match(name) and not in_script_dir:
            self.note("oneoff_scripts", rel)
        if SCATTERED_TEST_RE.match(name):
            parts = {p.lower() for p in rel.split("/")[:-1]}
            if not (parts & TEST_DIRS):
                self.note("scattered_tests", rel)
        scannable = ext in TEXT_EXTS or low == ".env" or low.startswith(".env.")
        if scannable and 0 < size <= 256 * 1024 \
                and not SECRET_PATH_SKIP_RE.search(rel) \
                and not self.in_data_zone(rel) \
                and not low.endswith((".min.js", ".min.css", ".map", ".css")) \
                and (not self.tracked_ready or rel in self.tracked_set):
            self.scan_secret_content(rel)

    def scan_secret_content(self, rel: str):
        """Report the path of a file holding a credential literal. Never the value."""
        if self.text_scan_budget <= 0:
            return
        self.text_scan_budget -= 1
        path = os.path.join(self.root, *rel.split("/"))
        try:
            with open(path, "rb") as fh:
                blob = fh.read(64 * 1024)
        except OSError:
            return
        if b"\x00" in blob[:4096]:
            return
        blob_low = blob.lower()
        for rx, label, hints in SECRET_CONTENT_PATTERNS:
            if not any(h in blob_low for h in hints):
                continue
            m = rx.search(blob)
            if not m:
                continue
            if label in ("credential literal", "env-style credential"):
                value = m.group(m.lastindex) or b""
                if not isinstance(value, bytes):
                    continue
                if SECRET_VALUE_BAD_RE.search(value):
                    continue
                if SECRET_PLACEHOLDER_RE.search(value):
                    continue
                if value.isdigit() or len(set(value)) <= 3:
                    continue
            self.note("secrets_content", f"{rel}  ({label})")
            return

    def check_link(self, rel: str, full: str):
        try:
            target = os.path.realpath(full)
        except OSError:
            return
        root = os.path.normcase(os.path.realpath(self.root))
        if not os.path.normcase(target).startswith(root + os.sep):
            self.note("links", f"{rel}  -> {target}")

    def size_heavy(self, rel: str, full: str, label: str):
        if len(self.sized_dirs) >= self.size_budget or rel in self.sized_dirs:
            return
        self.sized_dirs.add(rel)
        size = dir_size(full)
        if size > 50 * 1024 * 1024:
            self.note("heavy_dirs", f"{rel}/ = {human_size(size)}  ({label})")
            self.stats["heavy_bytes"] = self.stats.get("heavy_bytes", 0) + size

    # -- directory walk ----------------------------------------------------- #

    def walk(self):
        for dirpath, dirnames, filenames in os.walk(self.root, topdown=True, onerror=lambda e: None):
            self.stats["dirs"] += 1
            self.stats["files"] += len(filenames)
            rel_dir = self.rel(dirpath)
            rel_dir = "" if rel_dir == "." else rel_dir

            if rel_dir and self.config.is_ignored(rel_dir, is_dir=True):
                dirnames[:] = []
                continue

            build_siblings = [d for d in dirnames if BUILD_LIKE_RE.match(d)]
            dir_names_low = {d.lower() for d in dirnames}
            build_variants = [d for d in build_siblings if re.search(r"\d", d) or "-" in d or "_" in d]
            if len(build_variants) >= 2 or any(re.search(r"\d", d) for d in build_siblings):
                parent = rel_dir or "."
                self.note("build_sprawl", f"{parent}/{{{', '.join(sorted(build_siblings))}}}")

            dirnames[:] = self.filter_dirs(dirpath, rel_dir, dirnames)

            in_script_dir = any(p.lower() in SCRIPT_DIRS for p in rel_dir.split("/")) if rel_dir else False
            names_low = {f.lower() for f in filenames}
            # A directory holding __init__.py is a Python package: `_x.py` files
            # in it are private modules, not throwaway scripts.
            in_package = "__init__.py" in names_low
            for f in filenames:
                full = os.path.join(dirpath, f)
                rel_file = (rel_dir + "/" + f) if rel_dir else f
                try:
                    size = os.path.getsize(full)
                except OSError:
                    size = 0
                self.check_file(rel_file, f, size, in_script_dir, in_package)

            self.collect_evidence(filenames, names_low, dir_names_low, build_siblings)
            self.check_dir_level(rel_dir, filenames, names_low)

    def filter_dirs(self, dirpath: str, rel_dir: str, dirnames: list) -> list:
        keep = []
        for d in list(dirnames):
            low = d.lower()
            rel_child = (rel_dir + "/" + d) if rel_dir else d
            full_child = os.path.join(dirpath, d)

            if os.path.islink(full_child) or is_junction(full_child):
                self.check_link(rel_child, full_child)
                continue
            if self.config.is_ignored(rel_child, is_dir=True):
                continue
            venv = looks_like_venv(full_child, d)
            skip_re = bool(SKIP_DIR_RE.match(d))
            if low in SKIP_DIRS or skip_re or venv:
                # Nothing here is ever committed, but it still costs disk,
                # backup, sync and index time - measure the ones that get big.
                if low in HEAVY_PRUNE_DIRS or skip_re or venv:
                    self.size_heavy(rel_child, full_child, "ignored cache / build state")
                continue
            if low in DATA_PRUNE_ZONES:
                # Local model / dataset copies live outside git by design:
                # prune the walk, report the footprint, leave the files alone.
                self.size_heavy(rel_child, full_child, "local models / datasets")
                continue
            if low in ALLOWED_SCRATCH:
                self.size_heavy(rel_child, full_child, "scratch / logs")
                continue
            if BUILD_LIKE_RE.match(d):
                self.size_heavy(rel_child, full_child, "build output")
                continue
            if JUNK_DIR_RE.match(d):
                self.note("junk_dirs", rel_child + "/")
                self.size_heavy(rel_child, full_child, "scratch / backup")
                continue
            if os.path.exists(os.path.join(full_child, ".git")) and rel_child not in self.gitmodules:
                self.nested_repos.append(rel_child)

            parent_ctx = (rel_dir + "/x") if rel_dir else "x"
            if not self.in_data_zone(parent_ctx) and not self.is_foreign(parent_ctx):
                self.check_dir_name(rel_child, d)
            keep.append(d)
        return keep

    def check_dir_name(self, rel_child: str, d: str):
        if DEBUG_DIR_RE.match(d):
            self.note("junk_dirs", rel_child + "/  (debug drawer - prefer .dbg/ + docs/debug/)")
        elif CATCHALL_DIR_RE.match(d):
            self.note("naming_dirs", rel_child + "/  (catch-all dir)")
        elif re.fullmatch(r"\d+", d):
            self.note("naming_dirs", rel_child + "/  (purely numeric name)")
        elif NONASCII_RE.search(d) and not CONTENT_DIR_RE.match(d):
            self.note("naming_dirs", rel_child + "/  (non-ASCII name)")
        elif " " in d or d != d.rstrip(" ."):
            self.note("naming_dirs", rel_child + "/  (space / trailing char)")

    def collect_evidence(self, filenames, names_low, dir_names_low, build_siblings):
        if names_low & MANIFESTS:
            self.evidence["manifest"] = True
        if build_siblings or any(os.path.splitext(f)[1].lower() in SOURCE_EXTS for f in filenames):
            self.evidence["build"] = True
        if any(f.lower().endswith(".log") for f in filenames) or "logs" in dir_names_low:
            self.evidence["logs"] = True
        if any(os.path.splitext(f)[1].lower() in DATA_EXTS for f in filenames) \
                or {"data", ".runtime"} & dir_names_low:
            self.evidence["data"] = True

    def check_dir_level(self, rel_dir: str, filenames, names_low: set):
        locks = names_low & JS_LOCKFILES
        if len(locks) >= 2:
            self.note("lockfile_conflict", f"{rel_dir or '.'}/{{{', '.join(sorted(locks))}}}")
        if not rel_dir:
            self.check_root_files(filenames)
        elif names_low & MANIFESTS:
            leaf = rel_dir.rsplit("/", 1)[-1].lower()
            if leaf not in NON_PROJECT_LEAVES and not self.is_foreign(rel_dir + "/x"):
                self.register_project(rel_dir, names_low)
                self.check_project_root(rel_dir, filenames)

    def register_project(self, rel_dir: str, names_low: set):
        parent = rel_dir.rsplit("/", 1)[0] if "/" in rel_dir else ""
        if parent and parent in self.project_set and parent not in self.workspace_dirs:
            # A dependency manifest inside another project: vendored copy, not a project.
            self.foreign_prefixes.append(rel_dir)
            return
        self.project_dirs.append(rel_dir)
        self.project_set.add(rel_dir)
        if self.dir_has_workspace(rel_dir, names_low):
            self.workspace_dirs.add(rel_dir)

    def dir_has_workspace(self, rel_dir: str, names_low: set) -> bool:
        if names_low & WORKSPACE_MARKERS:
            return True
        if "package.json" in names_low:
            try:
                with open(os.path.join(self.root, *rel_dir.split("/"), "package.json"),
                          "r", encoding="utf-8", errors="replace") as fh:
                    data = json.load(fh)
                return isinstance(data, dict) and ("workspaces" in data or data.get("private") is True)
            except Exception:
                return False
        return False

    # -- root / project-root checks ----------------------------------------- #

    def check_root_files(self, filenames):
        clutter = []
        for f in filenames:
            if is_allowed_root_name(f, self.config):
                continue
            clutter.append(f)
            self.note("root_clutter", f)
        self.root_docs = [f for f in clutter if os.path.splitext(f)[1].lower() in DOC_EXTS]
        self.check_orphan_manifest("", filenames)

    def check_project_root(self, rel_dir: str, filenames):
        for f in filenames:
            if is_allowed_root_name(f, self.config):
                continue
            self.note("root_clutter", f"{rel_dir}/{f}")
        self.check_orphan_manifest(rel_dir, filenames)

    def check_orphan_manifest(self, rel_dir: str, filenames):
        names_low = {f.lower(): f for f in filenames}
        prefix = (rel_dir + "/") if rel_dir else ""
        pkg = names_low.get("package.json")
        if pkg:
            try:
                with open(os.path.join(self.root, rel_dir, pkg) if rel_dir
                          else os.path.join(self.root, pkg), "r",
                          encoding="utf-8", errors="replace") as fh:
                    data = json.load(fh)
            except Exception:
                data = None
            if isinstance(data, dict):
                if not data.get("name") and not data.get("version") and "workspaces" not in data:
                    self.note("orphan_manifest",
                              f"{prefix}{pkg}  (no name/version - leftover one-off install?)")
            elif data is None:
                self.note("orphan_manifest", f"{prefix}{pkg}  (unparsable JSON)")
        else:
            for lock in ("package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lockb"):
                if lock in names_low:
                    self.note("orphan_manifest",
                              f"{prefix}{names_low[lock]}  (lockfile without package.json)")
                    break

    # -- document checks ---------------------------------------------------- #

    def check_docs(self):
        docs = []
        for f in self.root_docs:
            try:
                if os.path.getsize(os.path.join(self.root, f)) < 4 * 1024 * 1024:
                    docs.append(f)
            except OSError:
                continue
        for i in range(len(docs)):
            for j in range(i + 1, len(docs)):
                a, b = docs[i], docs[j]
                ca, cb = doc_core(a), doc_core(b)
                if not ca or not cb:
                    continue
                same_core = ca == cb
                ratio = difflib.SequenceMatcher(None, ca, cb).ratio()
                if not (same_core or ratio >= 0.75
                        or (min(len(ca), len(cb)) >= 4 and (ca in cb or cb in ca))):
                    continue
                cont = self._content_containment(a, b)
                if same_core or cont >= 0.55:
                    extra = f"  ({int(cont * 100)}% of the shorter doc overlaps the other)" if cont else ""
                    self.note("docs_sprawl", f"{a} / {b}{extra}")
        if len(self.root_docs) >= 6:
            self.note("docs_sprawl",
                      f"{len(self.root_docs)} topic documents in the project root (move them to docs/)")
        self.check_oversized_docs()

    def check_oversized_docs(self):
        """A single enormous entry doc (a 400 KB README) should be split into docs/."""
        try:
            names = os.listdir(self.root)
        except OSError:
            return
        for name in names:
            if os.path.splitext(name)[1].lower() not in DOC_EXTS:
                continue
            full = os.path.join(self.root, name)
            if not os.path.isfile(full):
                continue
            try:
                size = os.path.getsize(full)
            except OSError:
                continue
            if size > 256 * 1024:
                self.note("docs_sprawl",
                          f"{name} = {human_size(size)}  "
                          f"(oversized entry doc - split topic sections into docs/)")

    def check_structure(self):
        """Structure checks that must run even without git (nested repos,
        sub-projects, entry docs, stale references, no-version-control advisory)."""
        for rel in self.nested_repos:
            self.note("nested_repos", f"{rel}/  (embedded git repo)")
        self.check_projects()
        self.check_root_docs()
        if not self.has_git:
            if self.stats.get("files", 0) > 0:
                self.note("no_vcs", self.root)
            # No index to cross-check against, but a reference to a path that
            # does not exist on disk is still a fact worth reporting.
            self.check_docs_refs(set())

    def check_root_docs(self):
        """R9: the audited root is a project root, so it needs entry docs too."""
        if not self._looks_like_project_root():
            return
        try:
            entries = {e.lower() for e in os.listdir(self.root)}
        except OSError:
            return
        missing = []
        if not any(e.startswith("readme") for e in entries):
            missing.append("README")
        if not any(e.startswith("handoff") for e in entries):
            missing.append("HANDOFF")
        if missing:
            self.note("project_docs", f"./  (missing {' + '.join(missing)})")

    def _looks_like_project_root(self) -> bool:
        """Guard: never demand entry docs from an arbitrary sub-directory."""
        if self.at_repo_root():
            return True
        try:
            entries = {e.lower() for e in os.listdir(self.root)}
        except OSError:
            return False
        if entries & MANIFESTS or entries & WORKSPACE_MARKERS:
            return True
        return bool(entries & {"src", "lib", "app", "cmd", "internal",
                               "packages", "services", "apps"})

    def _content_containment(self, a: str, b: str) -> float:
        """Share of the shorter doc covered by matching blocks of the longer one."""
        try:
            ta = self._read_text(a)
            tb = self._read_text(b)
        except OSError:
            return 0.0
        if not ta or not tb:
            return 0.0
        if len(ta) > len(tb):
            ta, tb = tb, ta
        sm = difflib.SequenceMatcher(None, ta, tb)
        matched = sum(block.size for block in sm.get_matching_blocks())
        return matched / max(1, len(ta))

    def _read_text(self, name: str) -> str:
        with open(os.path.join(self.root, name), "r", encoding="utf-8", errors="replace") as fh:
            return fh.read(8000)

    def check_docs_refs(self, tracked_suffixes):
        for name, text in self._entry_docs():
            for token in DOC_REF_RE.findall(text):
                tok = token.strip().rstrip(".,;:)!?")
                if "/" not in tok or not DOC_REF_OK_RE.match(tok):
                    continue
                if tok.startswith((".", "/", "-", "@")) or "://" in tok or "*" in tok:
                    continue
                segs = [s for s in tok.split("/") if s]
                if not segs:
                    continue
                has_ext = bool(re.search(r"\.[A-Za-z0-9]{1,8}$", segs[-1]))
                if len(segs) < 2 and not has_ext:
                    continue  # generic prose such as `docs/` or `debug/`
                ext = os.path.splitext(segs[-1])[1].lower()
                if ext in DATA_EXTS or ext in BINARY_EXTS or ext == ".log":
                    continue  # runtime data / artifacts are not expected in git
                if os.path.exists(os.path.join(self.root, *segs)):
                    continue
                if tok in tracked_suffixes:
                    continue
                self.note("docs_stale_refs", f"{name}: `{tok}` (path not found)")

    def _entry_docs(self):
        out = []
        try:
            names = os.listdir(self.root)
        except OSError:
            return out
        for name in names:
            low = name.lower()
            if not low.endswith((".md", ".txt", ".rst")):
                continue
            if not (low.startswith(("readme", "handoff")) or self.config.root_allowed(name)):
                continue
            full = os.path.join(self.root, name)
            try:
                if os.path.getsize(full) > 512 * 1024:
                    continue
                with open(full, "r", encoding="utf-8", errors="replace") as fh:
                    out.append((name, fh.read()))
            except OSError:
                continue
        return out
