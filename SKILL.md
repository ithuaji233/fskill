---
name: fkill
description: Project folder hygiene guard that keeps repository directories clean and well-structured. Use whenever creating, moving, renaming, or deleting files in any code project — scaffolding a new project, implementing features, writing tests/scripts/docs, debugging, refactoring, taking over an existing or messy repository, or wrapping up before commit/delivery. Also applies when the user asks to 整理目录, 清理项目, 收尾检查, 接手项目, or complains about 文件乱放/目录混乱.
---

# fkill — 项目目录卫生守卫

目标：让项目里的每个文件始终"有名有姓、有家有主"。根目录是客厅，不是仓库；临时产物用完即弃；先看清现状再动手。

## 何时生效

只要任务涉及在某个项目里**新建、移动、重命名、删除文件**，本规则全程生效：

- 新建项目 / 脚手架
- 日常加功能、修 bug、写脚本、写文档、写测试
- 调试、验证、部署、数据导入等一次性操作
- 接手陌生项目、清理历史遗留、提交与交付前收尾

## 硬性规则（不可违反）

- **R1 根目录白名单**：项目根目录只允许入口级文件——`README.*`、`HANDOFF.md`（或 `交接文档.md`）、`LICENSE`、`CHANGELOG`、`.gitignore` / `.gitattributes` / `.editorconfig`、依赖清单与锁文件、构建工具配置（`tsconfig.json`、`vite.config.*`、`Makefile`、`Dockerfile` 等）、框架要求位于根的入口文件。其余一切文件都必须放进子目录。往根目录放任何新文件前，先确认它是否属于白名单或用户明确要求。
- **R2 先定落位，再创建文件**：创建文件前先回答"它是什么角色 → 该去哪个目录"，按下方《落位决策表》执行。找不到合适目录时，先说明要新建什么目录；禁止"先丢根目录回头再整理"。
- **R3 临时产物隔离**：所有试验、基线、对比、解包、一次性脚本、临时截图只允许写入仓库根的 `.tmp/`（并在 `.gitignore` 中忽略）。禁止在仓库根建兄弟目录 `.tmp_xxx/`、`xxx_baseline/`、`xxx_clean/`；禁止为做对比复制整棵项目树——用 `git stash`、`git worktree`、临时分支或 `git diff` 代替。任务结束后删除不再需要的临时内容，只保留用户要求的。
- **R4 调试与日志归位**：调试取证（`.env` 片段、抓包、复现脚本、截图、ndjson 日志）只进 gitignored 的 `.dbg/`；运行日志只进 gitignored 的 `logs/` 或项目既有日志目录。禁止在项目根、源码目录留下 `*.log`、`*.err.txt`、`*.out.txt`、`run_*.log`、`tmp_*.png`、`error_screenshot.png`。有价值的排障结论写成文档放 `docs/debug/`，而不是留下原始垃圾。
- **R5 测试与验证脚本归位**：正式测试只放 `tests/`（或生态约定位置：`__tests__/`、`*_test.go`、`*.spec.ts` 等）；`check_*.py`、`verify_*.js`、`test_*.sh`、`_run.py` 这类一次性验证脚本不是测试——用完删除，确需保留就放 `scripts/` 并在脚本顶部写清用途。测试产生的 profile、截图、报告、下载物必须写入 gitignored 输出目录，绝不入库。
- **R6 依赖与产物永不入库**：`node_modules/`、虚拟环境、`build/`、`dist/`、`release/`、`out/`、`target/`、`exe/`、打包文件（zip/tar/exe/dll/so/obj/class/apk 等）、数据库文件、日志一律 gitignore。构建输出只允许存在一套规范目录，禁止 `build1/ build2/ exe1-locked/ exe1-unlocked/`、`build314/ build314_tk/` 这类多套并行副本。第三方整包源码、解压目录、反编译/逆向产物不得提交进主仓库（需要参考就放仓库外或 gitignored 的 `vendor-ref/`）。
- **R7 命名规范**：文件名必须描述内容，禁止垃圾名：`新建 文本文档.txt`、`untitled`、纯数字/纯符号（`8888`、`=`、`{`）、末尾带点或空格、`xxx (1).ext`、`xxx copy.ext`、`方案..md`、`xxx_最终版_v2_final`。目录名用可读的小写英文（生态约定优先），新建目录不得有拼写错误（如 `runnnerxxx`）、不得随意用纯数字目录或中文目录做分类。版本递进用 git，不靠 `sql2.md`、`handler2.js`、`_v2` 堆文件。
- **R8 事故文件零容忍**：shell 重定向写错、命令失败留下的 0 字节或怪名文件（`=`、`{`、`8888`、命令片段文件名）必须当场删除。每次执行带输出的命令后，检查是否产生意外文件（`git status` / 列目录）。发现历史事故文件时报告用户，不复制、不保留。
- **R9 文档收敛**：每个项目有且仅有一个 `README.md` 作为入口、一个 `HANDOFF.md`（交接文档）；专题文档（SQL、接口约定、部署、方案、排障记录）放 `docs/`；排障过程记录放 `docs/debug/`。同一主题只保留一份文档，近似重复的合并删除。禁止在根目录平铺 `sql.md`、`sql2.md`、`debug-*.md`、`DEPLOY_GUIDE.md`、`qstash.md`、`github.md` 等散装文档；禁止无意义文件名的大文本。
- **R10 机密零入库**：密码、密钥、token、私钥、证书、`.env` 永远不能出现在仓库文件、文档、测试、脚本常量、提交记录中。仓库里只放 `.env.example`（占位值）。发现已泄露的机密：只报告文件路径与风险，不读取/复述内容，不建议"只删文件"了事——提醒用户立即轮换密钥并清理 Git 历史。
- **R11 Git 边界与卫生**：一个仓库只对应一个项目或有明确 workspace 结构的 monorepo；不要把一个 Git 仓库当几十个无关项目的杂物间。`.gitignore` 必须在产生垃圾前写好；**`.gitignore` 只对未跟踪文件生效**，已跟踪的垃圾必须 `git rm -r --cached <path>` 才会真正解除跟踪。收尾时 `git status` 必须干净可解释：没有意外新增、没有 `.tmp/.dbg/logs/dist`、没有临时脚本、没有删除后遗忘的索引项。
- **R12 模块化与归类**：单个文件过大时拆分模块；文件按职责进入对应目录（组件、服务、工具、配置、文档各归其位），禁止把新模块随手插进根目录或其他模块的文件夹。

## 落位决策表

| 产出物 | 去向 |
|---|---|
| 业务源码 | `src/`（或语言惯例：`lib/`、`app/`、`pkg/`、`cmd/`、`server/`） |
| 测试 | `tests/`（或生态约定位置）；测试数据 `tests/fixtures/` |
| 可复用脚本 / 运维脚本 | `scripts/`；开发辅助工具 `tools/` |
| 项目入口与配置 | 根目录白名单（见 R1） |
| 文档 | `README.md`、`HANDOFF.md`、`docs/`、`docs/debug/` |
| 静态资源 | `assets/`、`static/`、`public/` |
| 数据库迁移 / schema | `migrations/`、`db/` |
| 运行数据（sqlite、上传文件、缓存） | `data/` 或 `.runtime/`，且 gitignored |
| 临时 / 试验 / 基线 / 解包 / 对比 | `.tmp/`（gitignored，用完删） |
| 调试取证 | `.dbg/`（gitignored） |
| 日志 | `logs/`（gitignored） |
| 构建输出 | `dist/`、`build/`（gitignored，只留一套） |
| 废弃旧代码 | `archive/`（明确标注、不被构建引用；能删则删） |

## 工作流

### Phase 0 勘察（动手前 30 秒）

1. 读根目录：有没有 `HANDOFF.md` / 交接文档 / `README.md`，先读它们。
2. 看现状：顶层目录结构、`git status`、现有 `.gitignore`、依赖清单，判断项目类型与既有约定。
3. 既有约定优先级高于本 skill 默认值；没有约定才按本文档执行。

### Phase 1 规划落位

- 列出本次将新增 / 移动 / 删除的每个文件及其目标路径（按决策表）。
- 确认 `.gitignore` 已覆盖 `.tmp/`、`.dbg/`、`logs/`、构建输出、依赖目录、`.env`；没有就先补。

### Phase 2 执行

- 只往既定路径写文件；临时内容写 `.tmp/`；需要对比基准用 git 而不是复制目录树。
- 不顺手重构无关文件，不擅自移动已部署 / 被引用路径。

### Phase 3 收尾门禁（交付前必查）

- [ ] `git status` 中每个改动 / 新增都能解释；没有意外文件（事故文件、日志、截图、临时脚本）
- [ ] 根目录没有白名单之外的新文件
- [ ] 没有留下 `.tmp_*` 等临时目录、一次性验证脚本、运行日志
- [ ] 测试在正确位置，测试产物未入库
- [ ] 新文件命名合规，无 `2/final/v2` 后缀、无怪名
- [ ] 没有密码 / 密钥 / env 被写入任何文件
- [ ] 依赖 / 构建产物未被提交，`.gitignore` 已更新
- [ ] `HANDOFF.md` 已更新（新增目录、命令、约定），README 用法变化时同步更新
- [ ] 可选：运行 `python scripts/fkill_audit.py .` 无新增 HIGH 级别告警

### Phase 4 交接

- 更新 `HANDOFF.md` 的目录结构、运行方式、变更记录。
- 跨 AI / 跨人接手时：先读交接文档并核对其中的路径与命令是否仍然成立，再动手。

## 接手混乱项目（Takeover）

对已经一团乱的项目，**禁止**直接大扫除或推倒重来。流程详见 [references/workflow-and-exceptions.md](references/workflow-and-exceptions.md)：

1. **只读审计**：`python scripts/fkill_audit.py <path>`，产出问题清单（按严重级别）。
2. **分类报告**：临时残留 / 事故文件 / 根目录杂物 / 散落测试 / 文档重复 / 产物与依赖 / 命名 / 机密 / Git 卫生。
3. **给计划并确认**：删除、移动、改名前必须得到用户确认；机密泄露只报告并建议轮换。
4. **安全顺序清理**：先补 `.gitignore` → `git rm --cached` 解除已跟踪垃圾 → 删除生成物 → 归档 / 删除临时目录 → 一次性脚本进 `scripts/` 或删除 → 合并文档 → 最后才改目录名 / 移动路径（先查引用，同步改配置与文档）。
5. **渐进收敛**：老代码保持原位不动，新代码一律按本规范落位；每完成一类清理单独验证与提交。

## 例外与边界（优先级高于默认规则）

- **用户明确指示优先**：用户指定了路径 / 命名，照做，不争论。
- **项目既有约定优先**：接手已有项目时沿用其现行结构，不在无关任务里重排目录。
- **生态 / 框架约定优先**：Go 的 `cmd/ pkg/ internal/`、Flutter、Android、Django、Next.js 等按各自惯例，不硬套通用模板。
- **已部署路径不可盲动**：被 nginx、pm2、systemd、Docker、cron、外部链接引用的路径，移动前先全局搜索引用并同步更新配置和交接文档。
- **第三方 / 生成代码不改造**：`vendor/`、`node_modules/`、自动生成文件、反编译源码只整体处理（忽略或移出仓库），不整理其内部结构。
- **`archive/`、`legacy/`、`old/`**：允许存在，但必须集中、有说明、不参与构建，且新代码不得写入。
- **只需保留的调试证据**：放 `.dbg/` 并保持 gitignored，交付说明里写明用途与保留期限。
- **无法删除的环境**：不硬删，把待删项写入审计报告或 `.trash/` 交给用户处理。
- **小型脚本 / 一次性项目**：最小结构即可（README + `.gitignore` + 脚本目录），不为了"规范"过度工程化。
- **机密已泄露**：不自行修改密码、不把内容写进报告；给出泄露文件清单和轮换建议。
- **只读权限限制、CI 无交互**等情况：产出报告，不做破坏性操作。

## 参考资源

- 全部反模式清单与典型病症：[references/anti-patterns.md](references/anti-patterns.md)
- 标准目录布局、命名规范、模板、.gitignore 基线：[references/layout-and-naming.md](references/layout-and-naming.md)
- 接手流程、清理顺序、审计报告模板、边界情况处理：[references/workflow-and-exceptions.md](references/workflow-and-exceptions.md)
- 只读审计脚本：`scripts/fkill_audit.py`（用法 `python scripts/fkill_audit.py <path> [--json]`）
