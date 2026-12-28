# 交接文档 — fkill

> 最后更新：2026-12-28

## 1. 项目概述

`fkill` 是一个通用的 Agent Skill（适用于 Qoder 及兼容 Agent Skills 的工具），用于治理"AI 开发项目时把文件夹搞得乱七八糟"的问题。它以 `SKILL.md` 作为规则与工作流入口，配套 3 份按需加载的 references、1 个只读审计脚本，以及中英双语 README，仓库本身可直接上传 GitHub 或克隆到 `~/.qoder/skills/fkill` 使用。

设计依据：对某真实多项目杂乱工作区（约 50 个顶层目录、19,000+ 受跟踪文件、1GB+ `.git`）做了只读调研，归纳出 14 类典型病症，全部抽象成通用反模式写入 `references/anti-patterns.md`，不包含任何原项目私密信息。

## 2. 目录结构与职责

```
fkill/
├── SKILL.md                          # 技能本体：frontmatter + 12 条硬规则 + 落位表 + 5 阶段工作流 + 接手流程 + 例外摘要
├── README.md                         # 英文说明（GitHub 入口）
├── README.zh-CN.md                   # 中文说明
├── HANDOFF.md                        # 本文件：交接与维护说明
├── .gitignore                        # 忽略 __pycache__、.tmp、.dbg 等
├── references/
│   ├── anti-patterns.md              # 14 类反模式完整清单（表现 / 危害 / 防范）
│   ├── layout-and-naming.md          # 根目录白名单、分类型布局模板、.gitignore 基线、命名规范、README/HANDOFF/排障模板、重命名协议
│   └── workflow-and-exceptions.md    # 工作流细化、收尾门禁、接手协议、审计报告模板、风险分级、安全清理顺序、例外矩阵、边界问答
└── scripts/
    └── fkill_audit.py                # 只读审计脚本（Python 3 标准库，无第三方依赖）
```

## 3. 设计规划（已落地）

1. **调研**：只读扫描原工作区，统计目录 / 文件 / 体积、git 跟踪与未提交状态，抽取全部问题类型。
2. **归纳**：把具体问题抽象为 14 类反模式（见 anti-patterns.md），覆盖：根目录杂物、临时/基线目录、调试日志、重定向事故、一次性脚本、测试散乱、构建产物与二进制、第三方/逆向产物、命名混乱、机密入库、基本盘缺失、多项目单仓、AI 行为反模式、缺少交付门禁。
3. **规则化**：提炼 12 条硬规则（R1–R12）写入 SKILL.md，均配可执行判据。
4. **流程化**：Phase 0–4 标准工作流 + 收尾门禁清单 + Takeover 接手流程（只读审计 → 报告 → 确认 → 安全顺序清理 → 渐进收敛）。
5. **例外化**：单列例外矩阵（用户指示、既有约定、生态布局、部署路径、第三方代码、archive、只读环境、小项目、monorepo、机密泄露、多智能体协作、接手后情况等）。
6. **工具化**：`scripts/fkill_audit.py` 只读扫描并输出 HIGH/MEDIUM/LOW 分级报告，支持 `--json`。
7. **文档化**：中英双语 README；SKILL.md 控制在一屏可读范围（<500 行），引用保持一层深度，符合渐进披露原则。

## 4. 安装与使用

- 安装：克隆到 `~/.qoder/skills/fkill`（个人）或 `<project>/.qoder/skills/fkill`（项目）；Claude Code 放 `~/.claude/skills/fkill`。仓库根即技能目录。
- 触发：任何涉及在项目中新建 / 移动 / 重命名 / 删除文件的任务都会自动触发；也可在提示中显式点名 fkill。
- 审计脚本：

```bash
python scripts/fkill_audit.py <path>
python scripts/fkill_audit.py <path> --json --max-examples 5
```

- 已验证：Python 3.11 下对自身目录（0 问题）和一个真实混乱工作区（命中 19 类问题，含 HIGH 4 类）运行通过；脚本全程只读。

## 5. 开发约定与维护指南

- **改规则**：短规则改 `SKILL.md`（R1–R12 / 落位表 / 工作流 / 例外摘要）；详细说明改对应 `references/*.md`。避免两处重复写长文，保持"SKILL.md 给判据、references 给细节"。
- **加反模式**：在 `references/anti-patterns.md` 追加编号章节（表现 / 危害 / 防范），若可自动检测，同步在 `scripts/fkill_audit.py` 增加规则并更新 `CATEGORY_META`。
- **加审计规则**：在 `Auditor` 对应检查点调用 `self.note(category, example)`，并在 `CATEGORY_META` 注册严重度、标题、说明。禁止让脚本产生任何写操作。
- **改脚本后**：至少在自身目录与一个含 git 的测试目录各跑一次（只读运行），确认 `--json` 输出合法 JSON。
- **保持 SKILL.md < 500 行**、所有引用链接一层深度（直接指向 `references/` 文件）。
- **不要写入任何真实项目名、服务器地址、密码或密钥**：本仓库要公开上传 GitHub。
- 修改后更新本文件"变更记录"。

## 6. 已知边界与后续可做

- 审计脚本按名称 / 路径模式启发式判断，存在少量误报（如第三方文档中提到 password、名为 `debug/` 的合法目录）；报告定位是"待复核清单"，不作为删除依据。
- 脚本不进行自动修复 / 移动 / 删除（这是刻意设计，清理必须经用户确认并按 Takeover 流程执行）。
- 目前校验 / 清理流程依赖人工确认，未提供 CI 集成配置。
- 仓库地址：https://github.com/ithuaji233/fskill，采用 MIT LICENSE（仓库初始化自带）。

## 7. 变更记录

- 2026-12-28：初始版本 v1.0.0 —— SKILL.md、3 份 references、只读审计脚本、中英双语 README、交接文档。
- 2026-12-28：推送至 https://github.com/ithuaji233/fskill（README 安装地址替换为实际仓库地址，保留仓库自带的 MIT LICENSE）。
