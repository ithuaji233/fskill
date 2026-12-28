#!/usr/bin/env python3
"""fskill_gitchecks.py - git-index / repository hygiene checks for fskill_audit.

Implemented as a mixin so the filesystem scanner in fskill_scan.py stays small.
All checks are read-only: they only run `git ls-files`, `git status`,
`git count-objects` and `git rev-parse`.
"""

from __future__ import annotations

import os

from fskill_rules import (
    BINARY_EXTS,
    COPY_NAME_RE,
    DATA_EXTS,
    GITIGNORE_CORE,
    TRACKED_JUNK_RE,
    WEIRD_NAME_RE,
    dir_size,
    git_list,
    git_run,
    human_size,
    is_secret_name,
)


class GitChecksMixin:
    """Requires the host class to provide: root, config, stats, note(),
    has_git, repo_root, at_repo_root(), evidence, project_dirs, nested_repos,
    max_examples, in_pruned_zone(), check_docs_refs()."""

    # -- index snapshot ----------------------------------------------------- #

    def git_prepare(self):
        """Collect the git index before walking so file checks can use it."""
        if not self.has_git:
            return
        self.git_pathspec = [] if self.at_repo_root() else ["--", "."]
        tracked = git_list(self.root, ["ls-files", "-z", *self.git_pathspec])
        if tracked is None:
            return
        self.tracked_list = tracked
        self.tracked_set = set(tracked)
        self.tracked_ready = True

    # -- repository level checks -------------------------------------------- #

    def check_git(self):
        if not self.has_git or not self.tracked_ready:
            return
        pathspec = self.git_pathspec

        gi_local = os.path.isfile(os.path.join(self.root, ".gitignore"))
        gi_repo = False
        if self.repo_root and not self.at_repo_root():
            gi_repo = os.path.isfile(os.path.join(self.repo_root, ".gitignore"))
        if not gi_local and not gi_repo:
            self.note("git_missing_ignore", ".gitignore")
        if gi_local:
            self.check_gitignore_completeness(os.path.join(self.root, ".gitignore"))

        ignored_tracked = git_list(self.root, ["ls-files", "-z", "-ci",
                                               "--exclude-standard", *pathspec]) or []
        ignored_set = set(ignored_tracked)
        for p in sorted(ignored_set):
            if self.config.is_ignored(p):
                continue
            self.note("git_ignored_tracked", p)

        self.check_tracked(self.tracked_list, ignored_set)
        self.check_status(pathspec)
        self.check_repo_size()

        suffixes = set()
        for p in self.tracked_list:
            parts = p.split("/")
            for k in range(len(parts)):
                suffixes.add("/".join(parts[k:]))
        self.check_docs_refs(suffixes)

    def check_status(self, pathspec):
        status = git_list(self.root, ["status", "--porcelain", "-z", *pathspec])
        if not status:
            return
        modified = 0
        untracked = []
        i = 0
        while i < len(status):
            rec = status[i]
            code = rec[:2]
            path = rec[3:]
            i += 2 if code.startswith(("R", "C")) else 1
            if code == "??":
                untracked.append(path)
            else:
                modified += 1
        total = modified + len(untracked)
        if not total:
            return
        samples = []
        for p in untracked:
            key = "/".join(p.split("/")[:2])
            if key not in samples:
                samples.append(key)
            if len(samples) >= 3:
                break
        tail = f"; untracked e.g. {', '.join(samples)}" if samples else ""
        self.note("git_dirty",
                  f"{modified} modified/deleted, {len(untracked)} untracked{tail}",
                  count=total)

    # -- tracked file checks ------------------------------------------------ #

    def check_tracked(self, tracked, ignored_set):
        low_map = {}
        for p in tracked:
            if self.config.is_ignored(p):
                continue
            name = p.rsplit("/", 1)[-1]
            low = name.lower()
            low_map.setdefault(p.lower(), []).append(p)
            foreign = self.is_foreign(p)
            hard_env = low == ".env" or low.startswith(".env.")

            weird = (any(ord(c) < 32 for c in p) or name != name.rstrip(" .")
                     or WEIRD_NAME_RE.match(name) or COPY_NAME_RE.search(name))
            if weird and not foreign and not os.path.exists(os.path.join(self.root, *p.split("/"))):
                self.note("weird_names", f"{p}  (in git index, missing from working tree)")

            # A credential name inside a vendored/toolchain/dependency tree is the
            # vendor's own file (a CA bundle, an SDK sample) - suppress it, except
            # .env which is never legitimate there. Tracked vendor trees are still
            # reported as a whole via git_tracked_junk / git_ignored_tracked.
            if is_secret_name(name) and (not foreign or hard_env):
                self.note("git_secrets", p)
            elif p not in ignored_set and TRACKED_JUNK_RE.search(p):
                self.note("git_tracked_junk", p)

            ext = os.path.splitext(name)[1].lower()
            if (ext in BINARY_EXTS or ext in DATA_EXTS) and not foreign and self.in_pruned_zone(p):
                self.note("large_binaries", f"{p}  (tracked)")

        for group in low_map.values():
            if len(group) > 1:
                self.note("case_collisions", " <> ".join(sorted(group)))

        big = []
        for p in tracked:
            if self.config.is_ignored(p):
                continue
            if self.is_foreign(p):
                continue
            full = os.path.join(self.root, *p.split("/"))
            try:
                size = os.path.getsize(full)
            except OSError:
                continue
            if size <= 5 * 1024 * 1024:
                continue
            if self._is_lfs(full):
                continue
            big.append((size, p))
        for size, p in sorted(big, reverse=True):
            self.note("tracked_large", f"{p}  ({human_size(size)})")

    @staticmethod
    def _is_lfs(full: str) -> bool:
        try:
            with open(full, "rb") as fh:
                return fh.read(64).startswith(b"version https://git-lfs")
        except OSError:
            return False

    # -- .gitignore / repo size / sub-projects ------------------------------- #

    def check_gitignore_completeness(self, path: str):
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                text = "\n" + fh.read()
        except OSError:
            return
        missing = []
        for label, rx, needs in GITIGNORE_CORE:
            if needs != "always" and not self.evidence.get(needs):
                continue
            if not rx.search(text):
                missing.append(label)
        if missing:
            self.note("gitignore_incomplete", "missing: " + ", ".join(missing))

    def check_repo_size(self):
        size = None
        out = git_run(self.root, ["count-objects", "-v"])
        if out:
            vals = {}
            for line in out.splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    vals[k.strip()] = v.strip()
            try:
                loose = int(vals.get("size", "0").split()[0])
                pack = int(vals.get("size-pack", "0").split()[0])
                size = (loose + pack) * 1024
            except (ValueError, IndexError):
                size = None
        if size is None:
            git_dir = os.path.join(self.root, ".git")
            if os.path.isdir(git_dir):
                size = dir_size(git_dir)
            elif os.path.isfile(git_dir):
                common = git_run(self.root, ["rev-parse", "--git-common-dir"])
                if common:
                    cand = common.strip()
                    if not os.path.isabs(cand):
                        cand = os.path.join(self.root, cand)
                    if os.path.isdir(cand):
                        size = dir_size(cand)
        if size:
            self.stats["git_size"] = size
            if size > 300 * 1024 * 1024:
                label = ".git (at repo root)" if not self.at_repo_root() else ".git"
                self.note("git_huge", f"{label} = {human_size(size)}")

    def check_projects(self):
        groups = {}
        for rel in self.project_dirs:
            groups.setdefault(rel.split("/")[0], []).append(rel)
        if len(groups) >= 3:
            if self.workspace_manifest:
                self.stats["monorepo"] = True
            else:
                self.note("multi_project",
                          f"{len(groups)} sub-projects: "
                          + ", ".join(sorted(groups)[:self.max_examples]))
        for rel in self.project_dirs:
            try:
                entries = {e.lower() for e in os.listdir(os.path.join(self.root, *rel.split("/")))}
            except OSError:
                continue
            missing = []
            if not any(e.startswith("readme") for e in entries):
                missing.append("README")
            if not any(e.startswith("handoff") for e in entries):
                missing.append("HANDOFF")
            if missing:
                self.note("project_docs", f"{rel}/  (missing {' + '.join(missing)})")
