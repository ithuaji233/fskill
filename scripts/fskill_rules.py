#!/usr/bin/env python3
"""fskill_rules.py - pattern tables, category metadata and helpers for fskill_audit.

Pure data + small pure functions. No filesystem mutation, no CLI.
Kept ASCII-only on purpose (the skill ships English text only).
"""

from __future__ import annotations

import fnmatch
import os
import re
import subprocess
from collections import OrderedDict

VERSION = "1.5.0"

# --------------------------------------------------------------------------- #
# Directory classification
# --------------------------------------------------------------------------- #

# Never descend: dependencies, caches, generated tool state.
SKIP_DIRS = {
    ".git", "node_modules", "bower_components", "__pycache__", ".pytest_cache",
    ".mypy_cache", ".ruff_cache", ".hypothesis", ".ipynb_checkpoints", ".tox",
    ".nox", ".eggs", "site-packages", ".dart_tool", ".gradle", ".cxx",
    ".externalnativebuild", ".next", ".nuxt", ".svelte-kit", ".astro",
    ".output", ".vercel", ".netlify", ".turbo", ".parcel-cache", ".angular",
    ".cache", ".sass-cache", ".idea", ".vscode", ".fleet", ".history", "pods",
    "carthage", "deriveddata", ".pub-cache", ".terraform", ".serverless",
    ".aws-sam", "coverage", "htmlcov", ".runtime", "ephemeral",
    "playwright-report", "test-results", ".lighthouseci", "__macosx", ".trash",
}
# Designated scratch / log zones: allowed to exist, not descended into.
ALLOWED_SCRATCH = {".tmp", ".dbg", ".trash", "logs"}
# Zones where temp / binary / one-off / test noise checks are relaxed.
RELAXED_ZONES = {
    ".tmp", ".dbg", ".trash", "logs", "archive", "legacy", "vendor",
    "vendor-ref", "third_party", "testdata", "fixtures",
}
# Data / media trees where numeric or dated directory names are legitimate, and
# where a binary/database/model file is expected content rather than a committed
# build artifact (the placement table sends runtime data and model copies here).
DATA_ZONES = {
    "assets", "static", "public", "media", "uploads", "upload", "images",
    "img", "files", "data", "downloads", "exports", "testdata", "fixtures",
    "samples", "sample", "photos", "storage", "blobs", "local_assets",
    "models", "weights", "checkpoints", "datasets",
}
# Heavy local copies the placement table keeps out of git. Pruned from the walk
# (they can hold millions of files) but still measured: "ignored is not free".
# Anything *tracked* inside them is still reported by the git-index checks.
DATA_PRUNE_ZONES = {"models", "weights", "checkpoints", "datasets"}
# Pruned directories worth measuring even though nothing in them is committed:
# caches, build-tool state, virtualenvs and experiment output eat disk, backup,
# cloud-sync and IDE-index time. node_modules/, __pycache__/, .git/ and IDE dirs
# are deliberately absent - flagging them on every project would be pure noise.
HEAVY_PRUNE_DIRS = {
    "coverage", "htmlcov", ".next", ".nuxt", ".output", ".svelte-kit", ".astro",
    ".angular", ".cache", ".parcel-cache", ".turbo", ".sass-cache", ".vercel",
    ".netlify", "deriveddata", "pods", "carthage", ".gradle", ".cxx",
    ".externalnativebuild", ".dart_tool", ".pub-cache", ".terraform",
    ".serverless", ".aws-sam", ".tox", ".nox", ".eggs", "site-packages",
    "playwright-report", "test-results", ".lighthouseci", ".runtime",
    "ephemeral", "wandb", "mlruns", "lightning_logs",
}

SKIP_DIR_RE = re.compile(
    r"^(\.?venv[0-9a-z_.-]*|virtualenv[0-9a-z_.-]*|env[-_.][0-9a-z]+|"
    r"selenium-profile[0-9a-z-]*|\.puppeteer_profile.*|ms-playwright.*|"
    r"wandb|mlruns|lightning_logs)$", re.I)
BUILD_LIKE_RE = re.compile(r"^(build|dist|release|out|target|exe|obj)(\d+|[-_].*)?$", re.I)
JUNK_DIR_RE = re.compile(
    r"^(\.tmp.*|\.dbg.*|\.scratch.*|tmp|temp|scratch|bak|backup"
    r"|.*_baseline|.*_backup.*|.*_clean|.*_before_.*|.*_bak|.*_old"
    r"|old_.*|_extract.*|.*_extract|__MACOSX|.*-(locked|unlocked)|.*_copy"
    # localized scratch/backup/copy drawers (Chinese): backup / new-folder /
    # untitled / " - copy" (Windows Explorer appends " - <copy-word>")
    r"|.*\u5907\u4efd.*|\u65b0\u5efa\u6587\u4ef6\u5939.*|\u4e34\u65f6.*"
    r"|\u672a\u547d\u540d.*|\u65e0\u6807\u9898.*"
    r"|.*[\s\-_(]\u526f\u672c.*|.*[\s\-_(]\u62f7\u8d1d.*|.*[\s\-_(]\u8907\u672c.*)$",
    re.I)
CATCHALL_DIR_RE = re.compile(
    r"^(other|others|misc|miscellaneous|stuff|old|junk|random"
    # localized catch-alls: other / misc
    r"|\u5176\u4ed6|\u5176\u5b83|\u6742\u9879)$", re.I)
# Content / asset directories whose localized (non-ASCII) names are legitimate:
# the skill allows content trees in the team's language, so these are exempt from
# the "non-ASCII directory name" finding. resources / materials / docs / files /
# images / assets / poster / data / media.
CONTENT_DIR_RE = re.compile(
    r"^(\u8d44\u6e90|\u8d44\u6599|\u6587\u6863|\u6587\u4ef6|\u56fe\u7247|\u7d20\u6750"
    r"|\u6d77\u62a5|\u6570\u636e|\u5a92\u4f53)$", re.I)
DEBUG_DIR_RE = re.compile(r"^(debug|debugging)$", re.I)
VENV_MARKERS = ("pyvenv.cfg", "Scripts/activate", "bin/activate")
# Third-party / reference / decompiled / bundled-toolchain trees: never
# reorganised, and file-level noise checks are suppressed inside them (the tree
# itself is the finding). Kept ASCII: \u escapes let `re` match non-ASCII names.
VENDOR_HINT_RE = re.compile(
    r"^(vendor|vendors|third_party|third-party|3rdparty|external|deps"
    r"|.*-main|.*_extract|.*_extracted|.*_decompiled?|.*decompile.*|.*jadx.*"
    r"|.*_ref|.*_reference|.*_sdk|.*-sdk"
    # dependency / package trees committed by mistake
    r"|.*_deps|.*-deps|.*_packages|.*-packages|site-packages|.*-modules"
    # bundled toolchains & runtimes (a JDK / Ghidra / Python / Node / Gradle drop)
    r"|jdk.*|jre.*|openjdk.*|.*-jdk.*|.*-jre.*|ghidra.*|ida[0-9._-]*|.*_public"
    r"|python[0-9].*|pypy[0-9._-]*|node-v[0-9].*|gradle-[0-9].*"
    r"|android-ndk.*|android-sdk.*|ndk-bundle|.*-binaries|.*_binaries"
    r"|apache-[0-9].*|nginx-[0-9].*|redis-[0-9].*|mongodb-[0-9].*|mysql-[0-9].*)$",
    re.I)
NON_PROJECT_LEAVES = {"docs", "doc", "test", "tests", "example", "examples",
                      "scripts", "tools", "assets", "samples", "fixtures"}

# --------------------------------------------------------------------------- #
# Root / project-root allowlist
# --------------------------------------------------------------------------- #

ROOT_DOTFILE_RE = re.compile(r"^\.[A-Za-z0-9_.+-]+$")
# A leading dot does NOT make a file a config dotfile. Agents frequently hide a
# throwaway script or its captured output behind '.' (e.g. `.probe.ps1`,
# `.deep2.py`, `.analysis_out.txt`). These are hidden scratch, not allowlist
# dotfiles. Recognized config dotfiles below are exempt.
KNOWN_ROOT_DOTFILE_RE = re.compile(
    r"^\.(gitignore|gitattributes|gitmodules|gitkeep|keep|nojekyll|placeholder"
    r"|editorconfig|env|env\..*|nvmrc|node-version|npmrc|yarnrc.*|babelrc.*"
    r"|python-version|tool-versions|ruby-version|.*-version|.*rc"
    r"|.*rc\.(js|cjs|mjs|json|ya?ml|toml)|dockerignore|docker-sync.*"
    r"|pre-commit-config\.ya?ml|coveragerc|flake8|pylintrc|isort\.cfg|ruff\.toml"
    r"|clang-format|clang-tidy|htaccess|travis\.yml|browserslistrc|jshintrc"
    r"|jscsrc|tern-project|fskillignore|DS_Store|.*\.example|.*\.sample"
    r"|.*\.template|.*\.dist)$", re.I)
HIDDEN_SCRATCH_RE = re.compile(
    r"^\..*(\.(ps1|sh|bash|zsh|bat|cmd|exp|py|pl|rb|log|out|tmp|temp|bak"
    r"|txt|csv|ndjson|err)$"
    r"|_(out|output|res|result|dump|log|err|state)[0-9]*\.[a-z0-9]+$)", re.I)
ROOT_DOC_RE = re.compile(
    r"^(readme|handoff|license|licence|copying|notice|patents|changelog|changes"
    r"|history|contributing|code[_-]of[_-]conduct|security|authors|contributors"
    r"|citation|codeowners|version|llms"
    # agent / AI entry files: every tool ships its own root markdown name
    r"|agents|claude|gemini|skill|qoder|trae|windsurf|copilot|cursor|codex"
    r"|aider|continue)([\w.+-]*)"
    r"(\.(md|txt|rst|adoc|mdx|html?|cff))?$", re.I)
ROOT_ENTRY_RE = re.compile(
    r"^(index|main|app|server|cli|entry|manage|bot|wsgi|asgi|run|start"
    r"|program|startup|lambda_function)"
    r"\.(py|js|mjs|cjs|ts|tsx|jsx|go|rs|rb|php|java|kt|kts|c|cc|cpp|cs|html|sh|bat|ps1)$", re.I)
ROOT_CONFIG_RES = [re.compile(p, re.I) for p in [
    r"^tsconfig(\..+)?\.json$",
    r"^jsconfig\.json$",
    r"^requirements.*\.txt$",
    r"^[a-z0-9][a-z0-9._+-]*\.(config|conf)\.[a-z0-9]+$",
    r"^(docker-)?compose(\.[\w+-]+)?\.ya?ml$",
    r"^.+\.(csproj|fsproj|vbproj|sln|slnx|podspec|cabal|opam|gemspec)$",
    r"^(dockerfile|containerfile|procfile)([\w.-]*)?$",
    r"^(makefile|gnumakefile|justfile|taskfile\.ya?ml|rakefile|gemfile(\.lock)?"
    r"|brewfile|jenkinsfile|caddyfile)$",
    r"^(cmakelists\.txt|cmakepresets\.json|meson\.build|meson_options\.txt"
    r"|conanfile\.(txt|py)|vcpkg\.json|configure\.(ac|in)|autogen\.sh|build\.rs)$",
    r"^(gradlew|gradlew\.bat|gradle\.properties|settings\.gradle(\.kts)?"
    r"|build\.gradle(\.kts)?)$",
    r"^(package\.swift|package\.resolved|podfile|podfile\.lock|cartfile"
    r"|cartfile\.resolved)$",
    r"^(global\.json|nuget\.config|packages\.config|directory\.(build|packages)"
    r"\.(props|targets))$",
    r"^(build\.sbt|deps\.edn|project\.clj|mix\.exs|mix\.lock|rebar\.config"
    r"|stack\.yaml|cabal\.project|dune-project)$",
    r"^(go\.(mod|sum|work|work\.sum)|cargo\.(toml|lock)|rust-toolchain(\.toml)?"
    r"|rustfmt\.toml|clippy\.toml)$",
    r"^(pubspec\.(yaml|lock)|analysis_options\.yaml|melos\.yaml)$",
    r"^(composer\.(json|lock)|pom\.xml)$",
    r"^(pyproject\.toml|setup\.(py|cfg)|pytest\.ini|tox\.ini|noxfile\.py"
    r"|pipfile(\.lock)?|poetry\.lock|uv\.lock|pdm\.lock|manage\.py"
    r"|environment\.yml|conda\.yaml)$",
    r"^(package\.json|package-lock\.json|pnpm-lock\.yaml|pnpm-workspace\.yaml"
    r"|yarn\.lock|bun\.lockb?|deno\.jsonc?|bunfig\.toml)$",
    r"^(vercel\.json|netlify\.toml|fly\.toml|render\.yaml|railway\.json"
    r"|app\.json|angular\.json|nx\.json|turbo\.json|lerna\.json|workspace\.json"
    r"|cypress\.json|biome\.jsonc?)$",
    r"^(serverless\.ya?ml|template\.ya?ml|samconfig\.toml|pulumi\.yaml"
    r"|cdktf\.json|docker-bake\.hcl|skaffold\.yaml)$",
    r"^(azure-pipelines\.ya?ml|appveyor\.yml|bitbucket-pipelines\.yml"
    r"|codecov\.ya?ml|renovate\.json)$",
    r"^(config\.ru|chart\.yaml|values\.ya?ml|kustomization\.ya?ml)$",
    r"^index\.html?$",
    r"^(version|notice|authors|codeowners)$",
    # --- files that legitimately sit at the root of a real project ---
    # .NET / Java / Android / Sonar / Heroku property + config files
    r"^[a-z0-9][a-z0-9._+-]*\.properties$",
    r"^web\.config$",
    r"^appsettings(\.[\w-]+)?\.json$",
    # pytest root plugin file
    r"^conftest\.py$",
    # "<tool>-config.js" as well as "<tool>.config.js" (gatsby-, rollup-, ...)
    r"^[a-z0-9][a-z0-9._+-]*[-.]config\.(js|cjs|mjs|ts|json|ya?ml|toml)$",
    # static-site / docs generators and PaaS manifests
    r"^(_config|mkdocs|readthedocs|sls|vercel)\.ya?ml$",
    r"^(firebase|now)\.json$",
    r"^(book|wrangler|dprint|deno)\.toml$",
    r"^(runtime|system)\.txt$",
]]

# --------------------------------------------------------------------------- #
# File-name patterns
# --------------------------------------------------------------------------- #

WEIRD_NAME_RE = re.compile(
    r"^([0-9]+|[={}\[\]<>|&;:,.!?@#$%^*+~-]+)$"
    # OS screenshot dumps only: an image extension AND a digit right after the
    # "screenshot" prefix ("Screen Shot 2024-...", "screenshot_001.png"). This
    # deliberately does NOT match code modules such as screenshots.js.
    r"|^screen ?shot[ _\-]*\d.*\.(png|jpe?g|webp|gif|bmp|heic|tiff)$"
    # Generic image names only when the file really is an image (or has no
    # extension at all). `image.py` / `image.ts` / `image.go` are ordinary code
    # modules and must not be reported as HIGH accident names.
    r"|^image\d*(\.(png|jpe?g|webp|gif|bmp|heic|tiff|svg|ico))?$"
    # "new text document" / "new folder" / "untitled" + localized equivalents
    # (Chinese), each allowing trailing digits and a real extension
    # (.txt/.docx/...) -- the junk almost always carries one.
    r"|^(new text document|new folder|untitled"
    r"|\u65b0\u5efa\u6587\u4ef6\u5939|\u672a\u547d\u540d|\u65e0\u6807\u9898"
    r"|\u65b0\u5efa\u6587\u672c\u6587\u6863|\u65b0\u5efa microsoft)"
    r"[\s\d]*(\.[a-z0-9]{1,10})?$", re.I)
COPY_NAME_RE = re.compile(
    # " (1)", " copy", "copy2" -- optionally followed by a real extension
    r"(\(\d+\)|\scopy\d*|\s copy)(\.[a-z0-9]{1,10})?$"
    r"|\.\.[a-z0-9]+$"
    # localized "copy" appended by the OS/Explorer: " - <copy-word>" (any ext)
    r"|[\s\-_(]\u526f\u672c|[\s\-_(]\u62f7\u8d1d|[\s\-_(]\u8907\u672c", re.I)
TEMP_FILE_RE = re.compile(
    r"(\.(bak|old|orig|tmp|swp|swo|temp|rej)$|~$|\.log(\.\d+)?$"
    r"|\.(err|out)\.(txt|log)$|^tmp[_-]|^temp[_-]|.*_backup.*$|^dump_"
    r"|\.(tsbuildinfo|eslintcache|stylelintcache)$)", re.I)
CRASH_FILE_RE = re.compile(
    r"^(nohup\.out|core|core\.\d+|hs_err_pid\d+\.log|.*\.stackdump"
    r"|npm-debug\.log.*|yarn-error\.log.*|pnpm-debug\.log.*|.*\.dmp)$", re.I)
OS_JUNK_RE = re.compile(
    r"^(thumbs\.db|desktop\.ini|\.ds_store|ehthumbs\.db|\._.*|~\$.*"
    r"|.*conflicted copy.*|.*\(conflicted.*\))$", re.I)
ONEOFF_RE = re.compile(r"^_(?!_)[^/]+$")
ONEOFF_SAFE = {
    # Next.js / Nuxt / SvelteKit special files
    "_app", "_document", "_error", "_layout", "_middleware", "_not-found",
    "_slug_", "_id_", "_variables", "_headers", "_redirects",
    # Idiomatic "private module" names. A leading underscore marks an internal
    # module in Python / Go / Rust ecosystems (and `_version.py` is generated by
    # setuptools-scm), so these are not throwaway scripts. Files with these
    # names are exempt everywhere; other `_x.py` files inside a package (a
    # directory holding `__init__.py`) are exempt too - see Auditor.check_file.
    "_version", "_compat", "_typing", "_types", "_constants", "_exceptions",
    "_errors", "_internal", "_private", "_util", "_utils", "_helpers",
    "_logging", "_deprecation", "_vendor",
}
CHECK_SCRIPT_RE = re.compile(
    r"^(check|verify|debug|diag|probe|tmp|temp|smoke|sanity)_[a-z0-9_.-]+"
    r"\.(py|js|mjs|cjs|ts|sh|ps1|bat|exp|rb|php|go)$", re.I)
SCATTERED_TEST_RE = re.compile(
    r"^(test_[^/]+\.(py|js|mjs|cjs|ts|tsx|jsx|rb|php|sh|ps1|bat)"
    r"|tests?\.(sh|ps1|bat)|.*_test\.(sh|ps1|bat))$", re.I)
TEST_DIRS = {"test", "tests", "__tests__", "spec", "specs", "e2e",
             "integration", "it", "cypress", "playwright"}
SCRIPT_DIRS = {"scripts", "tools", "bin", "script", "dev", "ops", "ci", "archive"}

BINARY_EXTS = {
    ".zip", ".tar", ".gz", ".tgz", ".bz2", ".xz", ".7z", ".rar", ".exe", ".dll",
    ".so", ".dylib", ".obj", ".o", ".a", ".class", ".jar", ".war", ".apk", ".aab",
    ".ipa", ".whl", ".pyz", ".dmg", ".pkg", ".deb", ".rpm", ".msi", ".bin",
    ".pyd", ".node", ".aar",
    # model weights / serialized tensors (R6 keeps these out of git)
    ".ckpt", ".pt", ".pth", ".onnx", ".safetensors", ".gguf", ".h5", ".pb",
    ".tflite", ".mlmodel", ".mlpackage", ".npy", ".npz", ".parquet", ".arrow",
    ".feather", ".orc",
}
DATA_EXTS = {".sqlite", ".sqlite3", ".db", ".mdb", ".accdb"}
DOC_EXTS = {".md", ".txt", ".rst", ".adoc"}
TEXT_EXTS = {
    ".md", ".txt", ".rst", ".adoc", ".json", ".jsonc", ".yml", ".yaml", ".toml",
    ".ini", ".conf", ".cfg", ".env", ".sh", ".bash", ".zsh", ".ps1", ".bat",
    ".cmd", ".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".vue", ".rb",
    ".php", ".go", ".rs", ".java", ".kt", ".kts", ".c", ".h", ".cc", ".cpp",
    ".cs", ".swift", ".dart", ".html", ".css", ".scss", ".sql", ".xml", ".csv",
    ".exp", ".tf", ".properties", ".gradle",
}
SOURCE_EXTS = {
    ".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".vue", ".go", ".rs",
    ".rb", ".php", ".java", ".kt", ".kts", ".c", ".h", ".cc", ".cpp", ".cs",
    ".swift", ".dart", ".sh", ".ps1",
}
ZERO_BYTE_ALLOW = {"__init__.py", ".gitkeep", ".keep", "py.typed", ".nojekyll",
                   "ok", "_ok", ".placeholder"}
NONASCII_RE = re.compile(r"[^\x00-\x7f]")

MANIFESTS = {
    "package.json", "pyproject.toml", "requirements.txt", "go.mod", "cargo.toml",
    "pubspec.yaml", "composer.json", "pom.xml", "build.gradle", "build.gradle.kts",
    "mix.exs", "gemfile", "build.sbt", "package.swift", "setup.py", "meson.build",
    "cmakelists.txt", "deps.edn", "project.clj", "stack.yaml",
}
JS_LOCKFILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lockb", "bun.lock"}
WORKSPACE_MARKERS = {"pnpm-workspace.yaml", "go.work", "nx.json", "turbo.json",
                     "lerna.json", "melos.yaml", "workspace.json"}

TRACKED_JUNK_RE = re.compile(
    r"(^|/)(\.tmp(/|_[^/]*)|\.dbg|\.trash|__MACOSX|__pycache__|\.pytest_cache"
    r"|\.ipynb_checkpoints|node_modules|bower_components|\.venv[^/]*|venv"
    r"|site-packages|\.dart_tool|\.gradle|coverage|htmlcov|playwright-report"
    r"|test-results|selenium-profile[^/]*|\.lighthouseci|wandb|mlruns"
    r"|lightning_logs|ephemeral|artifacts)(/|$)"
    r"|(^|/)cypress/(screenshots|videos)(/|$)"
    r"|(^|/)[^/]*_baseline(/|$)"
    r"|(^|/)[^/]*_backup[^/]*(/|$)"
    r"|(^|/)[^/]*-(locked|unlocked)(/|$)"
    r"|(^|/)(build|dist|release|out|target|exe|obj)(\d+|[-_][^/]*)?/"
    r"|(^|/)logs?/"
    r"|\.(log|bak|tmp|orig|swp|rej|zip|tar|tgz|gz|7z|rar|exe|dll|so|dylib|obj|o"
    r"|class|jar|war|apk|aab|ipa|whl|pyc|pyo|pyd|sqlite|sqlite3|db|dmp|stackdump)$"
    r"|(^|/)_[^/]*_run\.(py|js|sh|ps1|bat|exp)$"
    r"|(^|/)_[^/]*(diff|probe|verify|check|dump|deploy|fix)[^/]*\.(py|js|sh|ps1|txt|exp)$"
    r"|(thumbs\.db|desktop\.ini|\.ds_store|/\._[^/]+|~\$[^/]+)"
    r"|(^|/)[^/]+-main(/|$)"
    # localized copy / backup / new-folder directories tracked in git
    r"|(^|/)[^/]*[\s\-_(]\u526f\u672c[^/]*(/|$)|(^|/)[^/]*[\s\-_(]\u62f7\u8d1d[^/]*(/|$)"
    r"|(^|/)\u5907\u4efd[^/]*(/|$)|(^|/)\u65b0\u5efa\u6587\u4ef6\u5939[^/]*(/|$)",
    re.I,
)

SECRET_NAME_RE = re.compile(
    r"(password|passwd|credential|secret|api[_-]?key|private[_-]?key|token"
    # localized credential words (Chinese): password / passphrase / credential /
    # credential(2) / secret-key / secret-key(2) / private-key / token
    r"|\u5bc6\u7801|\u53e3\u4ee4|\u51ed\u8bc1|\u51ed\u636e|\u5bc6\u94a5"
    r"|\u79d8\u94a5|\u79c1\u94a5|\u4ee4\u724c)", re.I)
# Public CA bundles / sample certs are not secrets even though they end in .pem.
PUBLIC_CERT_RE = re.compile(
    r"(^|[^a-z])(cacert|ca-cert|ca-bundle|ca-certificates?|certifi"
    r"|certificate|cert|chain|fullchain|bundle|rootca|root-ca|intermediate"
    r"|ca|root|pub|public)([^a-z]|$)", re.I)
PRIVATE_HINT_RE = re.compile(r"(key|private|secret|passwd|password|pwd)", re.I)
# Design-system token files contain the word "token" but are not credentials.
# Exempting the *name* is safe: real credentials inside such a file are still
# caught by the content scanner (secrets_content). Only the plural bare form is
# exempt - a file named exactly `token.json` is far more likely to be a cached
# credential, so it stays reported.
BENIGN_TOKEN_NAME_RE = re.compile(
    r"^(tokens|design[-_]?tokens?|theme[-_]?tokens?|style[-_]?tokens?"
    r"|ui[-_]?tokens?|brand[-_]?tokens?|color[-_]?tokens?)$", re.I)
BENIGN_TOKEN_EXT_RE = re.compile(r"\.(json|jsonc|ya?ml|toml|css|scss|less)$", re.I)
SECRET_NAME_EXT_RE = re.compile(
    r"\.(md|txt|json|ya?ml|ini|conf|cfg|env|csv|log|xlsx?|docx?|pem|key|p12|pfx"
    r"|jks|keystore|ppk|kdbx)$", re.I)
# (compiled bytes pattern, human label, cheap substring hints used as a prefilter)
SECRET_CONTENT_PATTERNS = [
    (re.compile(rb"-----BEGIN [A-Z ]{0,20}PRIVATE KEY-----"), "private key block",
     (b"private key",)),
    (re.compile(rb"(?i)\b([a-z0-9_.\-]{0,40}(?:api[_-]?key|apikey|access[_-]?key"
                rb"|secret[_-]?key|client[_-]?secret|auth[_-]?token|access[_-]?token"
                rb"|refresh[_-]?token|password|passwd|pwd)[a-z0-9_\-]{0,20})"
                rb"\s*[:=]\s*([\"'])([^\s\"']{10,120})\2"), "credential literal",
     (b"key", b"secret", b"token", b"password", b"passwd", b"pwd")),
    (re.compile(rb"(?im)^\s*(?:export\s+)?[A-Za-z0-9_]{0,40}(?:PASSWORD|PASSWD|PWD|SECRET"
                rb"|TOKEN|API_?KEY|ACCESS_?KEY|PRIVATE_?KEY)[A-Za-z0-9_]{0,20}\s*=\s*"
                rb"[\"']?([^\s#'\"]{8,120})"), "env-style credential",
     (b"key", b"secret", b"token", b"password", b"passwd", b"pwd")),
    (re.compile(rb"(?i)\b(?:mysql|postgres(?:ql)?|mongodb(?:\+srv)?|redis|amqp"
                rb"|smtp|ftp)://[^\s/:'\"]{1,80}:[^\s@'\"/]{1,120}@"),
     "connection string with password",
     (b"://",)),
]
SECRET_VALUE_BAD_RE = re.compile(rb"[(){}\[\];<>|\\`]")
SECRET_PLACEHOLDER_RE = re.compile(
    rb"(?i)(x{4,}|your[-_]|changeme|change_me|placeholder|dummy|example|sample"
    rb"|fake|mock|fixture|redacted|<|\$\{|%s|\{\{|process\.env|os\.environ"
    rb"|config\.|env\[|getenv|secret_name|none|null|true|false)", re.I)
SECRET_PATH_SKIP_RE = re.compile(
    r"(^|/)(\.env\.(example|sample|template|dist)|[^/]*(example|sample|template"
    r"|placeholder|dummy|mock|fixture|testdata)[^/]*)(/|$)", re.I)

GITIGNORE_CORE = [
    ("secrets (.env)", re.compile(r"(^|\n)\s*!?\.env(\b|/|\*|\s|$)"), "always"),
    ("scratch (.tmp/)", re.compile(r"\.tmp(/|\b)"), "always"),
    ("debug evidence (.dbg/)", re.compile(r"\.dbg(/|\b)"), "always"),
    ("logs", re.compile(r"(^|\n)\s*(logs?/|\*\.log)"), "logs"),
    ("dependencies", re.compile(r"node_modules|\.venv|venv/|__pycache__|site-packages|vendor/"), "manifest"),
    ("build output", re.compile(r"(^|\n)\s*(dist|build|out|target|release|coverage)/?|\*\.(exe|zip|tar)"), "build"),
    ("runtime data", re.compile(r"\*\.(sqlite3?|db)|(^|\n)\s*data/|\.runtime/"), "data"),
]

DOC_REF_RE = re.compile(r"`([^`\n]{3,120})`")
DOC_REF_OK_RE = re.compile(r"^[\w./@+-]+$")

CATEGORY_META = OrderedDict([
    ("git_secrets", ("HIGH", "Secret-like files tracked by git",
                     "Credentials must never live in git. Report paths, rotate keys, purge history.")),
    ("secrets_content", ("HIGH", "Credential-like literals inside tracked text files",
                         "Replace with placeholders + .env.example and rotate anything real. Only paths are reported.")),
    ("secrets", ("HIGH", "Possible secret / credential files in the working tree",
                 "Keep secrets out of the repo; ship .env.example placeholders instead.")),
    ("git_ignored_tracked", ("HIGH", "Files tracked by git despite being ignored",
                             ".gitignore does not apply to tracked files. Use: git rm -r --cached <path>")),
    ("weird_names", ("HIGH", "Accident-style or junk file names (working tree or git index)",
                     "Delete stray redirect output / junk names at once; tracked ones also need git rm.")),
    ("git_missing_ignore", ("HIGH", "Git repository has no .gitignore",
                            "Add .gitignore before generating any scratch, logs or build output.")),
    ("junk_dirs", ("MEDIUM", "Scratch / baseline / backup / debug drawers left behind",
                   "Scratch belongs in one gitignored .tmp/; debug evidence in .dbg/; write-ups in docs/debug/.")),
    ("root_clutter", ("MEDIUM", "Files in a project root outside the allowlist",
                      "A root holds entry docs, manifests and build configs only.")),
    ("temp_files", ("MEDIUM", "Temp / log / backup / crash files outside their zones",
                    "Logs go to gitignored logs/, debug evidence to .dbg/, backups never into a repo.")),
    ("oneoff_scripts", ("MEDIUM", "One-off or check/verify scripts outside scripts/",
                        "Delete throwaway scripts, or move reusable ones into scripts/ with a header comment.")),
    ("scattered_tests", ("MEDIUM", "Test files outside tests/ directories",
                         "Tests belong in the owning project's tests/ (or ecosystem convention).")),
    ("build_sprawl", ("MEDIUM", "Multiple parallel build / output directories",
                      "Keep one canonical gitignored output directory; use flags instead of copies.")),
    ("heavy_dirs", ("MEDIUM", "Generated / cached / scratch / data directories eating large disk space",
                     "Ignored is not free: prune build output, caches, logs, scratch and local model copies.")),
    ("large_binaries", ("MEDIUM", "Archives / binaries / database files inside the source tree",
                        "Do not commit build artifacts, archives or runtime databases.")),
    ("tracked_large", ("MEDIUM", "Large files (>5MB) tracked by git",
                       "Ship big assets via Releases / object storage / Git LFS instead of plain git.")),
    ("nested_repos", ("MEDIUM", "Embedded git repositories inside the project",
                      "Reference clones live outside the repo, or must be declared submodules.")),
    ("git_tracked_junk", ("MEDIUM", "Junk or generated files tracked by git",
                          "Untrack generated files and add ignore rules before re-committing.")),
    ("git_huge", ("MEDIUM", "Large .git directory",
                  "History likely holds binaries. Clean history and move assets out of git.")),
    ("zero_byte", ("LOW", "Zero-byte files (failed redirects / leftovers)",
                   "Remove unless intentionally empty (e.g. __init__.py).")),
    ("docs_sprawl", ("LOW", "Root document sprawl or near-duplicate documents",
                     "One README + one HANDOFF; topic docs into docs/; merge duplicates.")),
    ("docs_stale_refs", ("LOW", "Entry documents reference paths that no longer exist",
                          "Verify README/HANDOFF references at takeover; fix or drop stale paths.")),
    ("naming_dirs", ("LOW", "Directory naming issues",
                     "Short lowercase semantic names; no spaces, non-ASCII categories, numbers or catch-alls.")),
    ("lockfile_conflict", ("LOW", "Several package-manager lockfiles in one directory",
                            "Pick one package manager and delete the other lockfiles.")),
    ("orphan_manifest", ("LOW", "Orphan or incomplete dependency manifest",
                          "A root manifest without name/version usually marks a leftover one-off install.")),
    ("os_junk", ("LOW", "OS / sync-client junk files present",
                  "Delete Thumbs.db / desktop.ini / .DS_Store / lock files and ignore them.")),
    ("links", ("LOW", "Symlinks or junctions pointing outside the project",
                "They break on other machines; replace with docs or real files.")),
    ("gitignore_incomplete", ("LOW", ".gitignore exists but misses core patterns",
                              "Add the missing baseline rules (see layout-and-naming.md).")),
    ("case_collisions", ("LOW", "Tracked paths differing only by letter case",
                          "Case-only duplicates break on case-insensitive filesystems.")),
    ("multi_project", ("LOW", "Workspace holds several sub-projects",
                       "One repo per project, or an explicit monorepo layout with workspace docs.")),
    ("project_docs", ("LOW", "Project roots missing README or HANDOFF",
                      "Every project root - the audited one and each sub-project - needs its own README and handoff doc.")),
    ("no_vcs", ("LOW", "No git repository at this level",
                "Only filesystem checks ran (history / tracked-junk / ignored-but-tracked not assessed). "
                "Hygiene rules still apply; consider `git init` for rollback, history and the delivery gate.")),
    ("git_dirty", ("LOW", "Working tree has uncommitted changes",
                   "Review git status before delivery; every change must be explainable.")),
])

SEV_RANK = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
FAIL_RANK = {"never": 99, "high": 0, "medium": 1, "low": 2}


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #

def is_secret_name(name: str) -> bool:
    low = name.lower()
    if low == ".env" or low.endswith(".env") or (
            low.startswith(".env.") and not re.search(r"\.(example|sample|template|dist)$", low)):
        return True
    # A dedicated certificate / public-key extension is public by definition.
    if re.search(r"\.(crt|cer|der|pub)$", low):
        return False
    # Hard private containers - always a secret regardless of the name.
    if re.search(r"\.(key|p12|pfx|jks|keystore|ppk|kdbx)$", low):
        return True
    if low.startswith(("id_rsa", "id_ed25519", "id_ecdsa")) and not low.endswith(".pub"):
        return True
    # .pem is ambiguous (a cert or a key): a private hint wins, then a clear
    # public-cert name is exempt, otherwise stay conservative and report it.
    if low.endswith(".pem"):
        if PRIVATE_HINT_RE.search(low):
            return True
        return not PUBLIC_CERT_RE.search(low)
    stem = os.path.splitext(low)[0]
    if BENIGN_TOKEN_NAME_RE.match(stem) and BENIGN_TOKEN_EXT_RE.search(low):
        return False
    if SECRET_NAME_RE.search(stem):
        ext = os.path.splitext(low)[1]
        # A credential keyword (any language) is enough for a doc/config file, or
        # for a file with NO extension at all (a bare "credentials" / a localized
        # "server-password" / "server-credential" file left at the root).
        if not ext or SECRET_NAME_EXT_RE.search(low):
            return True
    return False


def is_hidden_scratch(name: str) -> bool:
    """A dot-prefixed file that is really throwaway scratch, not a config dotfile."""
    return bool(HIDDEN_SCRATCH_RE.match(name)) and not KNOWN_ROOT_DOTFILE_RE.match(name)


def safe_repr(text: str) -> str:
    out = []
    for ch in text:
        code = ord(ch)
        out.append(ch if code >= 32 else "\\x%02x" % code)
    return "".join(out)


def looks_like_venv(path: str, name: str) -> bool:
    if not re.match(r"^(\.?venv|virtualenv|env)", name, re.I):
        return False
    if name.lower() in (".venv", "venv", "virtualenv"):
        return True
    for marker in VENV_MARKERS:
        if os.path.exists(os.path.join(path, *marker.split("/"))):
            return True
    return False


def is_junction(path: str) -> bool:
    if hasattr(os.path, "isjunction"):
        try:
            return os.path.isjunction(path)
        except Exception:
            return False
    try:
        st = os.lstat(path)
    except OSError:
        return False
    return bool(getattr(st, "st_reparse_tag", 0))


def dir_size(path: str, max_files: int = 200000) -> int:
    total = 0
    seen = 0
    for base, dirs, files in os.walk(path, topdown=True, onerror=lambda e: None):
        dirs[:] = [d for d in dirs
                   if d.lower() not in SKIP_DIRS and not SKIP_DIR_RE.match(d)
                   and not os.path.islink(os.path.join(base, d))
                   and not is_junction(os.path.join(base, d))]
        for f in files:
            seen += 1
            if seen > max_files:
                return total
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


def git_run(root: str, args, timeout: int = 300):
    try:
        proc = subprocess.run(["git", "-C", root, *args], capture_output=True, timeout=timeout)
    except Exception:
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout.decode("utf-8", "replace")


def git_list(root: str, args, timeout: int = 300):
    out = git_run(root, args, timeout)
    if out is None:
        return None
    return [p for p in out.split("\0") if p]


def glob_to_regex(pattern: str) -> re.Pattern:
    out = []
    i = 0
    while i < len(pattern):
        c = pattern[i]
        if c == "*":
            if pattern[i:i + 2] == "**":
                out.append(".*")
                i += 2
                if pattern[i:i + 1] == "/":
                    i += 1
                continue
            out.append("[^/]*")
        elif c == "?":
            out.append("[^/]")
        else:
            out.append(re.escape(c))
        i += 1
    return re.compile("^" + "".join(out) + "$")


def doc_core(name: str) -> str:
    stem = os.path.splitext(name)[0].lower()
    stem = re.sub(r"(final|new|old|backup|copy|draft|wip|tmp|temp|v\d+"
                  r"|\u526f\u672c|\u62f7\u8d1d|\u8907\u672c|\u5907\u4efd|\u65b0\u5efa)",
                  "", stem)
    return re.sub(r"[\d_\-\s.()\[\]{}~!@#$%^&+=|:;,?/\\]+", "", stem)


def is_allowed_root_name(name: str, config) -> bool:
    if config.root_allowed(name):
        return True
    # A leading dot alone is not enough: hidden scratch (.probe.ps1, .deep2.py)
    # is clutter, only recognized config dotfiles are allowed at the root.
    if ROOT_DOTFILE_RE.match(name) and not is_hidden_scratch(name):
        return True
    if ROOT_DOC_RE.match(name):
        return True
    if ROOT_ENTRY_RE.match(name):
        return True
    return any(rx.match(name) for rx in ROOT_CONFIG_RES)


# --------------------------------------------------------------------------- #
# .fskillignore
# --------------------------------------------------------------------------- #

class IgnoreConfig:
    """Project-level audit config: path exclusions + extra root allowlist names."""

    def __init__(self):
        self.rules = []
        self.allow_root = []
        self.loaded = False

    def load(self, root: str):
        path = os.path.join(root, ".fskillignore")
        if not os.path.isfile(path):
            return
        self.loaded = True
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                lines = fh.read().splitlines()
        except OSError:
            return
        for raw in lines:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.lower().startswith("@allow-root"):
                parts = line.split(None, 1)
                pat = parts[1].strip() if len(parts) > 1 else ""
                if pat:
                    self.allow_root.append(pat.lower())
                continue
            negate = line.startswith("!")
            pat = line[1:].strip() if negate else line
            if not pat:
                continue
            dir_only = pat.endswith("/")
            pat = pat.replace("\\", "/").strip("/")
            if not pat:
                continue
            anchored = "/" in pat
            self.rules.append((negate, glob_to_regex(pat), dir_only, anchored))

    def root_allowed(self, name: str) -> bool:
        low = name.lower()
        return any(fnmatch.fnmatch(low, pat) for pat in self.allow_root)

    def is_ignored(self, rel: str, is_dir: bool = False) -> bool:
        if not self.rules:
            return False
        rel = rel.replace("\\", "/").strip("/")
        if not rel:
            return False
        parts = rel.split("/")
        ignored = False
        for i in range(1, len(parts) + 1):
            prefix = "/".join(parts[:i])
            seg = parts[i - 1]
            prefix_is_dir = (i < len(parts)) or is_dir
            for negate, rx, dir_only, anchored in self.rules:
                if dir_only and not prefix_is_dir:
                    continue
                hit = rx.match(prefix) if anchored else (rx.match(prefix) or rx.match(seg))
                if hit:
                    ignored = not negate
        return ignored

    @property
    def counts(self):
        return len(self.rules), len(self.allow_root)
