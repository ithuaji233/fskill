# fkill

**给 AI 编程助手的项目目录卫生守卫。**

[English](README.md) | 简体中文

AI 写代码很快，但也会留下一地鸡毛：临时目录、一次性脚本、调试日志、截图、散落的测试、成堆的构建产物、根目录里来历不明的文件，更糟的是把密钥提交进了 Git。折腾几轮之后，再干净的项目也会变成杂物间。

**fkill** 从源头解决这个问题：不可违反的目录卫生硬规则、文件落位决策表、每次任务的收尾门禁、接手混乱项目的安全流程，以及一个只读审计脚本。

## fkill 做什么

- **硬规则约束**——根目录白名单、临时产物隔离（`.tmp/` / `.dbg/`）、日志归位、测试归位、依赖与产物不入库、机密不入库、命名规范、Git 边界。
- **新文件先定落位**——决策表把每类产出（源码、测试、脚本、文档、配置、数据、临时产物、调试取证、构建输出）映射到对应目录。
- **交付前收尾门禁**——任务结束前必须逐项检查（git status、根目录整洁、无残留文件、命名、机密、文档更新）。
- **接手混乱项目**——只读审计 → 分类报告 → 风险分级清理计划 → 用户确认后按安全顺序清理；绝不盲删盲移。
- **知道何时让步**——项目既有约定、线上部署路径（nginx / pm2 / systemd / docker）、生态布局、第三方代码、用户明确指示、已泄露机密、只读环境都有明确的例外规则。
- **自带只读审计脚本**——`scripts/fkill_audit.py` 扫描任意项目并按严重级别输出问题，不修改任何文件。

## 覆盖的反模式

完整清单见 [references/anti-patterns.md](references/anti-patterns.md)，摘要：

1. 根目录当杂物间（一次性脚本、孤儿清单、截图、示例数据、散装文档）
2. 临时 / 基线 / 备份目录残留（`.tmp_xxx/`、`*_baseline/`、`*_clean/`、整树副本）
3. 调试产物与日志滞留仓库（`.dbg/*.env`、`run_*.log`、`.sqlite`、ndjson 日志）
4. 重定向事故与怪名文件（`8888`、`=`、`{`、`新建 文本文档.txt`、`foo..md`）
5. 一次性脚本漫天飞（`_xxx_diff9a_run.py`、`check_*.js`、`get_token.js`）
6. 测试散乱与测试产物入库（selenium profile、截图、无人认领的根级 `tests/` 抽屉）
7. 构建产物多套并存与二进制入库（`build1/ build2/`、`exe1-locked/`、`*.obj`、`*.zip`）
8. 第三方整包源码与逆向产物入库
9. 命名混乱（`runnnerctrlvue` 这类拼写错误、大小写混用、纯数字 / 中文 / 杂物目录、`sql.md` + `sql2.md`）
10. 机密进入仓库（`密码.md`、被跟踪的 `.env*`、`*.pem`、token 文件、写了 ignore 却仍被跟踪的文件）
11. 基本盘缺失与空壳目录（无 README / `.gitignore` / 交接文档，占位目录与正式项目混放）
12. 几十个无关项目共用一个 Git 仓库且没有 workspace 结构
13. AI 行为反模式（默认写根目录、复制整树做基线、`final2` 命名、未经确认移动 / 删除）
14. 交付前缺少门禁（数百条无法解释的改动、交接文档过期）

## 仓库结构

```
fkill/
├── SKILL.md                          # 技能本体（frontmatter + 规则 + 工作流）
├── README.md                         # 英文说明
├── README.zh-CN.md                   # 中文说明
├── HANDOFF.md                        # 交接与维护文档
├── references/
│   ├── anti-patterns.md              # 反模式全景目录
│   ├── layout-and-naming.md          # 布局模板、命名规范、.gitignore 基线、文档模板
│   └── workflow-and-exceptions.md    # 接手流程、清理顺序、审计报告模板、例外矩阵
└── scripts/
    └── fkill_audit.py                # 只读卫生审计脚本（Python 3，仅标准库）
```

## 安装

`fkill` 使用标准 Agent Skill 格式（带 `name` / `description` frontmatter 的 `SKILL.md`），适用于 Qoder 及其他兼容 Agent Skills 的工具。

**Qoder — 个人技能**（所有项目可用）：

```bash
git clone https://github.com/ithuaji233/fskill ~/.qoder/skills/fkill
```

Windows PowerShell：

```powershell
git clone https://github.com/ithuaji233/fskill "$HOME\.qoder\skills\fkill"
```

**Qoder — 项目技能**（随仓库共享给所有人）：

```bash
git clone https://github.com/ithuaji233/fskill <project>/.qoder/skills/fkill
```

**Claude Code**：克隆到 `~/.claude/skills/fkill`。

> 仓库根目录**就是**技能目录——`SKILL.md` 位于顶层，直接克隆 / 复制到 `skills/` 目录即可。

## 使用

安装后，只要智能体在项目里新建、移动、重命名或删除文件，技能会自动触发。也可以显式调用：

- `用 fkill 规则给这个项目新建一个订单服务脚手架。`
- `Use fkill rules to add a refund endpoint to this project.`
- `接手这个仓库前，先用 fkill 审计一遍并给我报告。`
- `收尾：按 fkill 门禁检查本次改动。`

### 审计脚本

```bash
python scripts/fkill_audit.py <path>
python scripts/fkill_audit.py <path> --json
python scripts/fkill_audit.py <path> --max-examples 5
```

脚本**只读**（仅访问文件系统与 git 元数据），按严重级别分组输出：

- **HIGH**——Git 中跟踪了机密、写了 ignore 却仍被跟踪的文件、疑似凭据文件、事故怪名、缺少 `.gitignore`
- **MEDIUM**——垃圾目录、根目录杂物、临时 / 日志文件、一次性脚本、散落测试、构建目录膨胀、二进制、已跟踪垃圾、超大 `.git`
- **LOW**——0 字节残留、文档膨胀 / 近似重复、目录命名问题、多项目工作区缺文档、工作区有未提交改动

## 工作原理

`SKILL.md` 保持精简、按需加载；更详细的内容一跳可达：

| 需要什么 | 去哪里看 |
|---|---|
| 硬规则、落位决策表、工作流、收尾门禁 | [SKILL.md](SKILL.md) |
| 全部反模式的表现与防范 | [references/anti-patterns.md](references/anti-patterns.md) |
| 布局模板、`.gitignore` 基线、命名规范、README / HANDOFF 模板 | [references/layout-and-naming.md](references/layout-and-naming.md) |
| 接手流程、安全清理顺序、报告模板、例外矩阵 | [references/workflow-and-exceptions.md](references/workflow-and-exceptions.md) |
| 自动化只读审计 | `python scripts/fkill_audit.py <path>` |

每个任务的核心流程：**勘察（先读 HANDOFF / README / git status）→ 规划落位 → 执行 → 收尾门禁 → 更新 HANDOFF**。

## 例外与边界

fkill 默认严格，但讲究实际。以下情况优先于默认规则：

- 用户明确指示
- 被维护项目的既有约定
- 生态 / 框架布局（Go、Flutter、Android、Django、Next.js 等）
- 线上部署路径——移动前必须同步更新 nginx / pm2 / systemd / docker / cron 引用与文档
- 第三方 / 生成 / 反编译代码——整体处理，不改造内部结构
- 集中的 `archive/` / `legacy/` 归档、明确保留的 `.dbg/` 证据、只读环境、小型脚本项目、显式声明的 monorepo

完整矩阵见 [references/workflow-and-exceptions.md](references/workflow-and-exceptions.md)。

## 设计原则

- **根目录是客厅，不是仓库**——只摆入口级文件。
- **先定落位再建文件**——禁止"先丢根目录回头再整理"。
- **临时产物用完即弃**——统一的 gitignored `.tmp/`；基线对比用 git，不复制项目树。
- **未经确认绝不破坏**——审计只读、清理有计划、高风险步骤必须确认。
- **老代码可以暂时乱，新代码必须干净**——渐进收敛胜过推倒重来。
- **先读后动**——先看交接文档，并核对其路径与命令是否仍然成立。

## 参与贡献

欢迎提 Issue 和 PR。新增规则或反模式时保持通用（不绑定某个具体项目）：`SKILL.md` 写简短规则，`references/` 写细节；`SKILL.md` 控制在 500 行以内，引用链接保持一层深度。
