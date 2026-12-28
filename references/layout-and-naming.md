# 目录布局、命名与模板（Layout & Naming）

本文件给出 fkill 的落地细节：根目录白名单、标准布局模板、`.gitignore` 基线、命名规范、README / HANDOFF / 排障文档模板、重命名协议。

---

## 1. 根目录白名单

项目根目录**只允许**以下入口级文件（按需出现，不是全部都要有）：

| 类别 | 允许的例子 |
|---|---|
| 入口文档 | `README.md`、`README.zh-CN.md`、`HANDOFF.md`、`交接文档.md`、`LICENSE`、`CHANGELOG.md`、`CONTRIBUTING.md` |
| Git / 编辑器配置 | `.gitignore`、`.gitattributes`、`.editorconfig`、`.nvmrc`、`.python-version`、`.tool-versions`、`.env.example`、`.env.sample` |
| 依赖清单与锁 | `package.json`、`package-lock.json`、`pnpm-lock.yaml`、`yarn.lock`、`requirements.txt`、`pyproject.toml`、`setup.py`、`go.mod`、`go.sum`、`Cargo.toml`、`Cargo.lock`、`pubspec.yaml`、`composer.json`、`Gemfile`、`pom.xml`、`build.gradle`、`*.csproj`、`*.sln` |
| 构建 / 工具配置 | `tsconfig.json`、`vite.config.*`、`webpack.config.*`、`next.config.*`、`tailwind.config.*`、`eslint.config.*`、`prettier.config.*`、`jest.config.*`、`vitest.config.*`、`playwright.config.*`、`pytest.ini`、`Makefile`、`Dockerfile`、`docker-compose.yml`、`compose.yml`、`.dockerignore`、`Procfile`、`justfile` |
| 框架要求位于根的入口 | Next.js / Vite 的 `index.html`、`app/`、`pages/`；Android 的 `gradlew`；`manage.py` 等 |

其余一切（脚本、文档、数据、图片、日志、临时文件、测试、二进制、脚本化 SQL）都必须进子目录。

---

## 2. 通用标准布局

```
project/
├── README.md            # 唯一入口说明
├── HANDOFF.md           # 交接文档（现状、目录、运行、约定、变更）
├── .gitignore
├── <依赖清单 / 构建配置>
├── src/                 # 源码（或语言惯例目录）
├── tests/               # 测试（+ fixtures/）
├── scripts/             # 可复用脚本（运维、数据处理、代码生成）
├── docs/                # 专题文档
│   └── debug/           # 排障记录（YYYY-MM-DD-topic.md）
├── config/              # 配置模板（不含真实密钥）
├── assets/ 或 public/   # 静态资源
├── migrations/ 或 db/   # 数据库迁移 / schema
├── data/                # 运行数据（默认 gitignored）
├── .tmp/                # 临时试验（gitignored，用完删）
├── .dbg/                # 调试取证（gitignored）
├── logs/                # 运行日志（gitignored）
├── dist/ 或 build/      # 构建产物（gitignored，唯一）
└── archive/             # 废弃旧代码（集中、标注、不参与构建）
```

小项目可裁剪，但 `README.md`、`.gitignore`、源码 / 脚本目录三样必须有。

---

## 3. 分类型模板

### Node / TS 前端或全栈
```
package.json  vite.config.js  tsconfig.json  .gitignore  README.md  HANDOFF.md
src/            # components/ pages/ routes/ lib/ hooks/ stores/（按职责分层）
public/         # 原样拷贝静态资源
tests/          # vitest/jest/playwright 用例与 fixtures
scripts/        # 构建、发布、数据脚本
docs/
```
禁止：`dist/`、`node_modules/` 入库；组件散在根目录；`rcshare.html` 这类游离页面放根（应进 `public/` 或 `src/pages/`）。

### Python 服务
```
pyproject.toml  requirements.txt  .gitignore  README.md  HANDOFF.md
app/ 或 src/<pkg>/   # 包内模块化；入口 app/main.py 或 src/<pkg>/__main__.py
tests/               # pytest
scripts/             # 运维 / 一次性数据脚本（非一次性才留这里）
migrations/
.env.example         # 仅占位
```
禁止：`.venv/`、`__pycache__/`、`*.log`、`*.sqlite`、`build*/`、`dist*/`、`exe/` 入库；入口脚本 `get_token.py`、`init_test_wallet.py`、`check_*.py` 堆在根。

### Go 服务
```
go.mod  go.sum  Makefile  .gitignore  README.md  HANDOFF.md
cmd/<app>/main.go
internal/        # 私有包
pkg/             # 可复用包
api/  migrations/  scripts/  docs/
```
禁止：把第三方整包源码（如 `rclone/`）直接放进仓库；编译产物入库。

### Flutter / 移动端
```
pubspec.yaml  analysis_options.yaml  .gitignore  README.md  HANDOFF.md
lib/  test/  assets/  android/  ios/  <platform>/
tool/ 或 scripts/    # 构建打包脚本
```
禁止：`.dart_tool/`、`build/`、`*.apk`、`*.ipa`、解包的 SDK 目录（`build-env/`、`*_extract/`）、`*.zip` 入库。

### 多项目工作区 / Monorepo
```
workspace/
├── README.md            # 项目清单：每个子项目一句话 + 入口链接
├── HANDOFF.md           # 工作区级交接：端口、部署位置、启动顺序
├── .gitignore           # 覆盖所有子项目
├── apps/                # 可部署的应用（前端/后端/App）
├── services/            # 后端服务（可按语言分）
├── packages/            # 共享库
├── tools/               # 开发辅助工具
├── docs/                # 跨项目文档（adr/、debug/、deploy/）
├── infra/               # nginx / docker / pm2 / 部署脚本
└── archive/             # 已废弃项目（统一归档并标注）
```
每个子项目仍应有自己的 `README.md`、`.gitignore`、`HANDOFF.md`。禁止用 `29/`、`对接/`、`other/`、`tools/old/` 这类无语义目录藏项目。

### 轻量脚本集合
```
README.md  .gitignore
scripts/      # 每个脚本头部写明用途、用法、依赖
```
不要为几个脚本搭出 `build/dist/src` 的架子。

---

## 4. `.gitignore` 基线

```gitignore
# --- OS / 编辑器 ---
.DS_Store
Thumbs.db
.idea/
.vscode/*
!.vscode/settings.json.example

# --- 依赖 / 环境 ---
node_modules/
.venv/
venv/
__pycache__/
*.pyc
.pytest_cache/
.mypy_cache/
.dart_tool/
.gradle/
vendor/            # 若明确不提交第三方依赖

# --- 临时 / 调试 / 日志 ---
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

# --- 构建产物 / 二进制 ---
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

# --- 运行数据 ---
*.sqlite
*.sqlite3
*.db
data/
.runtime/

# --- 机密 ---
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

**重要**：`.gitignore` 只对**未跟踪**文件生效。历史已提交的垃圾必须先解除跟踪：

```bash
git rm -r --cached <path>        # 只移除索引，保留本地文件
git ls-files -ci --exclude-standard   # 检查"被忽略却仍被跟踪"的文件
```

提交历史中的机密需用 `git filter-repo` 或 BFG 清理，并**先轮换密钥**。

---

## 5. 命名规范

### 目录
- 代码目录统一小写，优先 `kebab-case`（`order-service`）或语言生态约定（Python 包 `snake_case`、Go 包短小写单词）。
- 禁止：中文目录（文档目录如 `docs/` 内正文可用中文，目录名仍用英文）、空格、纯数字（`29/`）、拼写错误（`runnnerctrlvue`、`onedirverapi`、`r2mange`）、无语义分类（`other/`、`misc/`、`stuff/`、`temp/`）。
- 成对角色用一致后缀：`xxx-web` / `xxx-server`、`xxx-app` / `xxx-admin`，不用大小写驼峰混搭。
- 归档统一叫 `archive/`（或 `legacy/`），全仓最多一处。

### 文件
- 文件名 = 内容摘要：`deploy-release.sh`、`sync-orders.py`、`order-service.js`。
- 禁止：`新建 文本文档.txt`、`untitled*`、纯数字 / 纯符号、尾部空格或点、`foo (1).ext`、`foo copy.ext`、`foo..md`、`xxx2` / `_final` / `_v2` / `_new` / `_again`。
- 日期用 ISO：`2026-12-28-topic.md`（放 `docs/debug/`）。
- 脚本命名用 动词-对象；禁止 `_xxx_run.py`、`_diff_xxx.txt` 进入正式目录。

### 文档
- 入口固定 `README.md`；交接固定 `HANDOFF.md`（或 `交接文档.md`，二选一）。
- 专题文档：`docs/architecture.md`、`docs/api-contract.md`、`docs/deploy.md`、`docs/sql-schema.md`。
- 排障记录：`docs/debug/YYYY-MM-DD-<topic>.md`。
- 同一主题只保留一份；写完新方案删除旧方案或合并。

### 重命名 / 移动协议
1. 全局搜索引用：`rg "旧路径|旧名称"`（代码、配置、nginx、pm2、Docker、CI、脚本、文档）。
2. 逐处更新引用；外部部署路径先同步服务器配置。
3. 用 `git mv old new` 移动（保留历史）；跨平台大小写改名走两步：`git mv Foo tmp && git mv tmp foo`。
4. 运行构建 / 测试验证。
5. 在 `HANDOFF.md` 变更记录中登记旧→新映射。

---

## 6. 文档模板

### README.md（最小版）
```markdown
# <项目名>

一句话说明这是什么。

## 快速开始
<安装、启动、构建命令>

## 目录结构
<关键目录说明表>

## 文档索引
- 交接与现状：[HANDOFF.md](HANDOFF.md)
- 专题文档：docs/
```

### HANDOFF.md（交接文档）
```markdown
# 交接文档 — <项目名>

> 最后更新：YYYY-MM-DD

## 1. 项目概述
这是什么、给谁用、当前状态（开发中 / 已上线 / 已废弃）。

## 2. 目录结构
关键目录与文件职责（列出入口与不可乱动的位置）。

## 3. 运行与部署
- 本地启动命令
- 生产 / 服务器部署位置、进程管理（pm2 / systemd / docker）、端口
- 依赖服务（数据库、Redis、第三方）

## 4. 配置与密钥
只写"配置文件位置与变量名"，**绝不写真实值**；说明密钥由谁保管、如何申请。

## 5. 开发约定
命名、目录、脚本使用方式、测试命令。

## 6. 已知问题与注意事项
接手人必须先知道的事（不可移动的路径、历史包袱、待清理项）。

## 7. 变更记录
- YYYY-MM-DD：改动摘要
```

### docs/debug/YYYY-MM-DD-topic.md（排障记录）
```markdown
# <现象标题>

- 日期 / 环境 / 影响范围
- 现象与复现步骤
- 根因
- 修复方式（改了哪些文件）
- 验证方式
- 遗留问题
```

---

## 7. 落位速查（按生命周期）

| 文件处境 | 处理 |
|---|---|
| 新写的业务代码 | 进 `src/` 对应模块目录 |
| 新写的一次性验证脚本 | 写 `.tmp/`，用完删除 |
| 有长期价值的脚本 | 整理后进 `scripts/`，头部写用途 |
| 新写的专题文档 | `docs/`；排障记录 `docs/debug/` |
| 新增测试 | 对应项目 `tests/` |
| 需要保留的调试材料 | `.dbg/`（gitignored） |
| 旧的、不再使用的代码 | 删除；确需保留 → `archive/` 并写说明 |
| 大文件 / 二进制 / 数据 | 不提交；必须分发走 Release / 对象存储 |
