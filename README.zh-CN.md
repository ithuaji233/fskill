<div align="center">

# fskill

**面向 AI 编码智能体的项目目录卫生守卫。**

不可妥协的归位规则、交付门禁、混乱仓库的安全接管流程，以及一个只读审计器——
让 AI 协作的项目不再沦为杂物抽屉。

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)](#)
[![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen)](#)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-8A2BE2)](SKILL.md)
[![Audit mode: read-only](https://img.shields.io/badge/audit-read--only-2E8B57)](#)
[![Hard rules: 14](https://img.shields.io/badge/hard%20rules-14-orange)](SKILL.md)
[![Anti-patterns: 29](https://img.shields.io/badge/anti--patterns-29-red)](references/anti-patterns.md)
[![Finding categories: 32](https://img.shields.io/badge/finding%20categories-32-yellowgreen)](#)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-informational)](#)
[![Last commit](https://img.shields.io/github/last-commit/ithuaji233/fskill)](https://github.com/ithuaji233/fskill/commits/main)
[![Repo size](https://img.shields.io/github/repo-size/ithuaji233/fskill)](https://github.com/ithuaji233/fskill)
[![Stars](https://img.shields.io/github/stars/ithuaji233/fskill)](https://github.com/ithuaji233/fskill/stargazers)

[English](README.md) | **简体中文**

</div>

---

## 问题

AI 智能体写代码很快——留下的尾巴也很长。

```
your-project/                      your-project/
├── app.py                         ├── README.md
├── check_thing.py                 ├── HANDOFF.md
├── check_thing2.py                ├── .gitignore
├── check_thing_final.py           ├── .env.example
├── test_real.py                   ├── src/
├── New Text Document.txt          │   └── generated/
├── 8888                           ├── tests/
├── error_screenshot.png           ├── scripts/
├── server-passwords.md            ├── docs/
├── .env.production                │   └── debug/
├── .probe.ps1                     ├── infra/
├── build/  build1/  build2/       └── dist/          (已忽略，唯一产物目录)
├── dist_legacy/  dist_legacy_tk/
├── node_modules/   (被提交了)      治理前  ->  23 条发现，其中 5 条 HIGH
├── .tmp_parity_baseline/          治理后  ->  0 条发现，--fail-on high 退出码 0
├── 项目 - 副本/
├── logs/run.err.log  nohup.out
└── README.md  readme.md  Readme.md
```

上面每一行都是真实模式，来自对 AI 协作工作区的只读勘察：一个多服务仓库有约 50 个顶层目录、
19,000 个被跟踪文件、1 GB 的 `.git`、数十 GB 残留，以及 212 个**已被忽略却仍被跟踪**的文件。

## fskill 做什么

| | |
|---|---|
| **14 条硬规则（R1-R14）** | 根目录白名单、先定位再创建、草稿隔离、调试与日志分区、测试归位、生成物与大文件不入库、命名、文档归并、零机密、git 边界、模块化、**未经同意不得销毁**、**过程零残留** |
| **归位决策表** | 每一类产物——源码、生成代码、测试、测试输出、脚本、基础设施、文档、智能体规则、数据集、笔记本、草稿、调试证据、日志、构建产物、归档、待删隔离——都映射到它该在的位置 |
| **5 阶段工作流** | 勘察 → 规划归位 → 执行 → **交付门禁** → 交接。门禁是智能体宣布任务完成前必须逐项通过的清单 |
| **接管流程** | 只读审计 → 冻结基线 → 带"禁止触碰清单"的分类报告 → 按风险分级的方案 → 经用户确认后按安全顺序清理，每类一次提交。绝不盲目删除或移动 |
| **只读审计器** | 3 个严重级别共 32 类发现，支持子目录作用域、`.fskillignore` 例外声明、`--json`、CI 用的 `--fail-on`。一个字节都不写、不移、不删 |
| **知道何时让步** | 用户明确指令、既有约定、生态布局、已部署路径、第三方/生成/反编译树、多服务仓库、本地化文档名、运行时数据、只读环境、CI、多智能体并行、已泄露机密——全部有成文例外 |
| **语言无关** | 能抓本地化垃圾名与凭据名（`副本`、`新建文件夹`、`服务器密码`、`凭证`）和伪装成点文件的草稿（`.probe.ps1`），同时不会把公钥证书 `cert.pem` 误判为私钥 |

## 快速开始

**作为智能体技能安装**——仓库根目录**就是**技能目录：

```bash
git clone https://github.com/ithuaji233/fskill ~/.qoder/skills/fskill     # Qoder 个人级
git clone https://github.com/ithuaji233/fskill <project>/.qoder/skills/fskill  # Qoder 项目级
git clone https://github.com/ithuaji233/fskill ~/.claude/skills/fskill     # Claude Code
```

```powershell
git clone https://github.com/ithuaji233/fskill "$HOME\.qoder\skills\fskill"
```

安装后，任何涉及创建 / 移动 / 重命名 / 删除文件的任务都会自动触发；也可以显式调用：
*"用 fskill 给订单服务搭个新项目"*、*"接管前先用 fskill 审一遍这个仓库"*、
*"收尾：拿 fskill 交付门禁检查这些改动"*。

**运行审计器**（需要 Python 3.8+ 与 `PATH` 上的 `git`，无任何三方依赖）：

```bash
python <skill-dir>/scripts/fskill_audit.py <path>                 # 人类可读报告
python <skill-dir>/scripts/fskill_audit.py <path> --json          # 机器可读
python <skill-dir>/scripts/fskill_audit.py <path> --max-examples 5
python <skill-dir>/scripts/fskill_audit.py <path> --fail-on high  # CI / 交付门禁：有 HIGH 则退出码 1
```

```powershell
python "$HOME\.qoder\skills\fskill\scripts\fskill_audit.py" D:\proj --fail-on high
```

脚本位于**技能**目录，不在被审计的项目里——两个路径都要给。`scripts/` 目录必须保持完整：
入口脚本从自身所在目录导入另外三个模块，因此它在任意工作目录下都能正常运行。

### 输出样例

```text
fskill audit v1.5.0 - /srv/legacy-workspace
Scanned 1,204 directories, 19,318 files (dependencies / generated / scratch dirs skipped).
Git repo detected (.git = 1.1GB).
Ignored/generated directories on disk: 15.4GB.
Findings: 14 categories (HIGH 5 | MEDIUM 6 | LOW 3)

[HIGH] Secret-like files tracked by git (25)
  Credentials must never live in git. Report paths, rotate keys, purge history.
  - .env.production
  - docs/server-passwords.md
  ... and 23 more

[HIGH] Files tracked by git despite being ignored (212)
  .gitignore does not apply to tracked files. Use: git rm -r --cached <path>
  - .dbg/session-01.ndjson
  ... and 210 more

[MEDIUM] Multiple parallel build / output directories (4)
  Keep one canonical gitignored output directory; use flags instead of copies.
  - ./{build, build1, build2, dist_legacy}

[MEDIUM] Generated / cached / scratch / data directories eating large disk space (9)
  Ignored is not free: prune build output, caches, logs, scratch and local model copies.
  - .tmp_parity_baseline/ = 104.2MB  (scratch / backup)
  ... and 8 more
```

（审计器输出为英文，便于跨团队与 CI 使用。）

各级别包含：

- **HIGH** —— 被 git 跟踪的机密、被跟踪文本中的凭据字面量、疑似机密文件（任何语言）、已忽略却仍被跟踪的文件、工作区**或索引**中的事故/垃圾文件名、缺失 `.gitignore`
- **MEDIUM** —— 草稿/备份/调试抽屉、根目录杂物（仓库根**与**子项目根）、临时/日志/崩溃文件、一次性脚本、散落的测试、并行构建产物、占地的已忽略目录、数据区之外的二进制、被跟踪的大文件、内嵌仓库、被跟踪的垃圾、巨大的 `.git`
- **LOW** —— 零字节残留、文档蔓延与近重复、超大入口文档、失效的文档引用（有无 git 都查）、目录命名、锁文件冲突、孤立清单、系统垃圾、逃逸的符号链接、`.gitignore` 不完整、大小写冲突、多项目工作区、项目根缺 README/HANDOFF、工作区脏、`no_vcs`

## 14 条硬规则

| # | 规则 | 一句话 |
|---|---|---|
| R1 | 根目录白名单 | 根目录只放入口文档、依赖清单与构建配置 |
| R2 | 先定位再创建 | 写文件**之前**先确定它归哪个目录 |
| R3 | 草稿隔离 | 实验与基线只进已忽略的 `.tmp/`；用 git 而不是复制目录树 |
| R4 | 调试与日志分区 | 证据进 `.dbg/`，日志进 `logs/`，结论写成 docs/debug 下的文档 |
| R5 | 测试归位 | 真测试放 `tests/`；一次性验证脚本要么删掉要么升级进 `scripts/` |
| R6 | 生成物不入库 | 依赖、构建产物、二进制、模型权重、第三方树全部留在 git 之外 |
| R7 | 命名 | 名字要能说明内容；禁止 `final2`、`_v9`、`copy`、`副本`，禁止把草稿伪装成点文件 |
| R8 | 零事故文件 | 零字节与垃圾命名的残留立刻清除——工作区**和索引**都要清 |
| R9 | 文档归并 | 一个 README、一个 HANDOFF，专题文档进 `docs/`；不允许近重复，不允许入口文档膨胀成 wiki |
| R10 | 零机密 | 任何语言的密码、密钥、令牌、`.env`、生产数据、真实用户截图都不入库 |
| R11 | git 边界 | 一仓一项目；垃圾产生**之前**就要有 `.gitignore`；不允许宽到吞掉源码的规则 |
| R12 | 模块化 | 拆分过大文件；按职责分组；新模块绝不扔在根目录 |
| R13 | 未经同意不得销毁 | 不 `git clean -fdx`、不 `reset --hard`、不静默删除——先隔离再征求同意 |
| R14 | 过程零残留 | 停掉自己起的服务、删掉自己造的临时文件、报告删不掉的、更新 HANDOFF |

完整条文见 [SKILL.md](SKILL.md)。

## 覆盖的反模式

<details>
<summary><b>29 类，全部提炼自真实的 AI 协作工作区</b></summary>

1. 根目录变成垃圾场
2. 残留的草稿 / 基线 / 备份目录
3. 遗留的调试产物与日志
4. 重定向事故与垃圾文件名
5. 到处都是的一次性脚本
6. 散落的测试与被提交的测试产物
7. 并行构建产物与被提交的二进制
8. 内联的第三方源码与反编译产物
9. 命名混乱、拼写错误与失效的分类
10. 提交进仓库的机密
11. 缺失的基础件与空壳目录
12. 多个无关项目共用一个 git 仓库
13. 智能体行为反模式（含破坏性 git 捷径）
14. 没有交付门禁
15. git 索引里的事故文件名（控制字符、悬空删除）
16. 内嵌仓库与游离的参考克隆
17. 孤立清单与冲突的锁文件
18. 用版本号堆文件替代 git 历史
19. 磁盘上遗留的巨型生成物 / 日志 / 草稿
20. 智能体与 IDE 本地状态混进仓库
21. 过期文档与漂移的引用
22. `.gitignore` 不完整导致永久未跟踪噪音
23. 子项目根目录沦为第二个垃圾场
24. 文件内容里的凭据与生产数据
25. 本地化垃圾名与凭据文档（`副本`、`新建文件夹`、`服务器密码`）
26. 藏在点号后面的草稿（`.probe.ps1`、`.analysis_out.txt`）
27. 完全没有 git 的工作目录，或只是几个无关项目的松散外壳
28. 超大入口文档变 wiki（400 KB+ 的 README）
29. 过宽的 `.gitignore` 规则静默吞掉源码（`build*/` 同时命中 `builder`，未锚定的 `data/` 同时命中嵌套的源码目录）

每一类都含症状 / 影响 / 预防：[references/anti-patterns.md](references/anti-patterns.md)

</details>

## 项目自声明例外：`.fskillignore`

合理的本地约定应当被声明，而不是被反复争论：

```gitignore
# 运维仍然照这份遗留指南部署
@allow-root DEPLOY_GUIDE.md
# 保留的上游参考树，作为整体处理
vendor-ref/
```

`@allow-root <glob>` 扩展根目录白名单；普通模式排除路径；`!pattern` 重新纳入（后匹配优先）；
`dir/` 形式仅匹配目录。每一条都要写注释说明存在理由——绝不能拿它藏草稿、日志、构建产物、
机密或事故文件。

## 仓库结构

```
fskill/
├── SKILL.md                          # 技能本体：frontmatter + R1-R14 + 工作流
├── README.md                         # 英文
├── README.zh-CN.md                   # 本文件（简体中文）
├── HANDOFF.md                        # 交接与维护说明
├── LICENSE                           # MIT
├── .gitignore
├── references/
│   ├── anti-patterns.md              # 完整反模式目录（29 类）
│   ├── layout-and-naming.md          # 白名单策略、.fskillignore、各生态布局模板、
│   │                                 # .gitignore 基线、命名、文档模板、重命名流程、
│   │                                 # 平台注意事项、审计工具参考
│   └── workflow-and-exceptions.md    # 详细工作流、交付门禁、接管流程、风险分级、
│                                     # 清理顺序、报告模板、例外矩阵、边界问答
└── scripts/
    ├── fskill_audit.py               # CLI 入口（只读审计器）——运行这个
    ├── fskill_rules.py               # 模式表、类别元数据、.fskillignore
    ├── fskill_scan.py                # 文件系统扫描器
    └── fskill_gitchecks.py           # git 索引 / 仓库检查
```

## 该读哪一份

| 当你需要… | 读 |
|---|---|
| 硬规则、决策表、工作流、交付门禁 | [SKILL.md](SKILL.md) |
| 全部已知反模式及其症状与修法 | [references/anti-patterns.md](references/anti-patterns.md) |
| 白名单策略、`.fskillignore`、布局模板、`.gitignore` 基线、命名、文档模板、平台注意事项 | [references/layout-and-naming.md](references/layout-and-naming.md) |
| 接管流程、安全清理顺序、风险分级、报告模板、例外矩阵、问答 | [references/workflow-and-exceptions.md](references/workflow-and-exceptions.md) |
| 交接说明、维护指南、验证状态、已知边界 | [HANDOFF.md](HANDOFF.md) |

每个任务的核心工作流：**勘察**（项目根 vs 仓库根、HANDOFF / README / `git status` /
既有约定）→ **规划归位** → **实现**（不用破坏性捷径）→ **交付门禁** → **更新 HANDOFF**。

## 设计原则

- **根目录是客厅，不是仓库** —— 每个项目根都只放入口级文件。
- **创建文件前先定位** —— 不许"先扔根目录回头再收拾"。
- **草稿是用完即弃的** —— 一个已忽略的 `.tmp/`，用完清理；基线用 git 而不是复制目录树。
- **忽略不等于免费** —— 构建产物、缓存、日志、草稿照样吃磁盘、同步和备份；定期清。
- **过宽的忽略规则比缺失更糟** —— 缺失只是噪音，过宽会静默丢掉源码。
- **未经同意不得销毁** —— 审计只读，清理先规划先隔离，破坏性 git 命令一律禁止。
- **老代码可以脏，新代码必须干净** —— 渐进收敛胜过推倒重写。
- **动手前先读** —— 先看交接文档，并验证其中的路径与命令是否仍然成立。
- **报告，而不是掩盖** —— 每条发现都是待审清单，每个例外都要落成文字。

## 参与贡献

欢迎 issue 与 PR。提出新规则或新反模式时请保持通用（不绑定单个项目，不含真实项目名或凭据），
并在 [SKILL.md](SKILL.md) 写成简短规则、把细节放进 `references/` 下对应文件；可自动化的部分
在 `scripts/fskill_rules.py` 与扫描器中补检测规则。请保持 `SKILL.md` 在 500 行以内、引用链接
只下一层、技能正文用英文（README 为中英双语）。

## 许可

MIT —— 见 [LICENSE](LICENSE)。
