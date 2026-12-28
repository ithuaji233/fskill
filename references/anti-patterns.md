# 反模式全景目录（Anti-Patterns Catalogue）

本文件是 fkill 的"病症总表"：归纳自真实的 AI 辅助开发工作区调研，覆盖 AI 开发过程中常见的所有目录卫生问题。看到任何一类迹象，即按对应规则处理。

严重度标记：**[H]** 高（安全/体积/不可逆风险）、**[M]** 中（可维护性）、**[L]** 低（观感/规范）。

---

## 1. 根目录当杂物间 [M]

**典型表现**
- 根目录堆一次性脚本：`check_missing.js`、`clean_finance.js`、`remove_unused.py`、`replace_importer.py`、`restart_server.sh`、`start_all.sh`、`sync_handler2.sh`、`update_cors.exp`、`verify_files.sh`
- 孤儿清单：根目录 `package.json` + `package-lock.json` 只声明两个依赖、无 name/version、没有对应源码
- 根目录散图与数据：`error_screenshot.png`、`tmp_sport_work_phone.png`、`test1.csv`、`example-sheet1.csv`、`data.sqlite`、`vite.svg`、`index.html`
- 根目录平铺几十个 md/txt：`sql.md`、`sql2.md`、`bin.md`、`qstash.md`、`github.md`、`DEPLOY_GUIDE.md`、`payload_contract.md`、`readme.md`、`新建 文本文档.txt`（数百 KB）
- 项目根同样的问题：`check_consistency.js`、`check_schema.js`、`get_token.js`、`get_admin_token.js`、`init_test_wallet.js`、`readfile.js`、`example.csv`、`test1.csv`、`湘潭大学第一次上传-sheet1.csv` 留在服务根目录

**危害**：入口与配置被淹没；新人 / 新会话无法判断哪些文件是活的；杂物随时间只增不减。

**防范**：R1 根目录白名单 + R2 先定落位 + R9 文档收敛。

---

## 2. 临时 / 基线目录残留 [H]

**典型表现**
- 仓库根出现兄弟临时目录：`.tmp_xxx_parity_baseline/`、`.tmp_xxx_status_baseline/`、`.tmp_xxx_baseline/`、`.tmp_xxx_build/`（内含 `xxx.tar`）、`.tmp_xxx_clean/`（整棵项目树副本，1 万+ 文件、近百 MB）、`.tmp_slider_baseline/`、`.tmp_ssh/`（1,400+ 顶层项、4,000+ 文件、上百 MB 的一次性部署/验证脚本与远程快照）
- 备份副本：`dist_backup_before_ui_build/`、`*_backup*`、`*_before_*`、`*_clean/`
- 解包参考目录：`_xxx_extract/`、`_xxx_demo_ref/`、`*_extract/`、`__MACOSX/`
- 明明 `.gitignore` 写了 `.tmp_*/` / `.dbg/`，但这些目录 / 文件**早已被 Git 跟踪**，规则形同虚设

**危害**：仓库体积暴涨；`git status` 噪声；副本被误当源码修改；克隆 / 备份缓慢。

**防范**：R3 临时只进 `.tmp/` 且用完即删；对比基准用 `git stash` / `git worktree` / 临时分支 / `git diff`，禁止复制整树；已跟踪的垃圾用 `git rm -r --cached` 解除（见 R11）。

---

## 3. 调试产物与日志滞留 [H]

**典型表现**
- 项目根成对的运行日志几十个：`run_ios_20261129_033229.err.log` / `.out.log`、`build314.log`、`build314_new.log`、`run_local.out.txt`、`printer_agent.log`、`dyj_console_restart.err.txt`
- `.dbg/` 目录内 `.env` 片段（`*.env`）、调试日志 `.ndjson`，且被 Git 跟踪
- 项目根运行数据：`printer_agent.sqlite3`、`data.sqlite`、`.runtime/`、资源 token 文件 `.xxx_socket_token`
- `debug/` 抽屉目录：几十个 `test_*.js`、`test_*.sh`、截图 `codelabel_*.png`、`dist_backup_before_ui_build/`、`debug-*.md` 全部混放

**危害**：日志常含路径 / 密钥 / 手机号等敏感信息；仓库膨胀；`debug/` 变成第二个杂物场。

**防范**：R4 日志进 gitignored `logs/`，调试取证进 gitignored `.dbg/`；排障结论写成 `docs/debug/` 文档，不保留原始垃圾。

---

## 4. 重定向事故与怪名文件 [H]

**典型表现**
- 0 字节怪名文件散在根目录：`8888`、`=`、`{`、`agent-admin-server`、`applyPluginStationRefund`、`ORDER_REFUND`、`证书`、`返回`
- 文件名是命令报错文本（含空格 / 换行），被提交后又在工作区删除，留下悬空的删除状态
- 文件名带错误空格 / 双点：`新建 文本文档.txt`、`财务系统实现方案..md`

**危害**：污染根目录；可能覆盖同名目录 / 文件；藏污纳垢；暴露操作事故。

**防范**：R8；执行 shell 前核对重定向目标；命令失败后立即检查并删除意外文件；收尾看 `git status`；历史事故文件只报告不保留。

---

## 5. 一次性脚本漫天飞 [M]

**典型表现**
- 根目录 `_xxx_diff9a_deploy_run.py` … `_xxx_diff9f_finalize_run.py` 系列 + `_diff_xxx.txt`
- 临时目录内上百个 `_deploy_*_run.py`、`_fix_*`、`_check_*`、`verify_*`、`_probe_*`、`_remote_*` 快照
- 项目根 `get_token.js`、`get_admin_token.js`、`init_test_wallet.js`、`check_wallets.js`、`_xxx_diff.py`
- 脚本名带随机 / 序号 / 情绪后缀：`final2`、`v2`、`fix2`、`_new`、`_again`

**危害**：真正入口难辨；脚本里常硬编码账号 / 密码 / token；接手人不敢删。

**防范**：R2 / R5 / R7；一次性脚本写 `.tmp/`、用完删除；确需保留 → `scripts/` 并用 动词-对象 命名，脚本头部注明用途、参数、维护者；禁止 `_` 前缀临时命名入正式目录。

---

## 6. 测试散乱与测试产物入库 [M]

**典型表现**
- 仓库根一个 `tests/` 大抽屉：`benchmark_rpc.js`、`stress_test_debug.js`、`load_test_performance.js`、`test_*.js`、`plugin_station_test_utils.js` 混放，且不归属任何单个项目
- 测试残留被提交：`selenium-profile-*/`（多个 profile 目录）、`artifacts/`、`login.png`、报告 / 下载文件
- 伪测试散落：`.tmp_ssh/test_*.py`、`debug/test_*.sh`、项目根 `check_*.js`、`verify_*.py`
- 测试与业务项目没有归属关系，根级 `tests/package.json` 自成一体

**危害**：测试无法稳定运行与归属；profile 目录动辄上万文件入库；"测试"与一次性验证混淆。

**防范**：R5；正式测试进对应项目 `tests/`；一次性验证脚本用完删；测试产物写入 gitignored 输出（如 `tests/artifacts/` 进 ignore 或全局 `test-results/`）；CI 只认规范测试目录。

---

## 7. 构建产物多套并存与二进制入库 [H]

**典型表现**
- 同一项目并存多套构建输出：`build/ build1/ build2/ build3/`、`build314/ build314_tk/`、`dist/ dist314/ dist314_tk/`、`release/ exe/`
- 变体目录代替构建参数：`exe1/ exe1-locked/ exe1-unlocked/`、`dist_integrated_xxx/ dist_run_2026xxxx_root/ dist_test_track/`
- 根目录散落编译中间产物：`*.obj`、`*.dll`、`*.zip`、`*.bin`、`gyro.csv` 输出、`temp_test.gga`、`build2.zip`、`__MACOSX/`
- `.git` 膨胀到 GB 级（大量二进制历史）
- 大型 SDK / 安装包目录整份塞进项目：`Windows SDK 2.3.1/`、`build-env/`、`*.zip` 留在项目根

**危害**：磁盘与 Git 仓库爆炸；无法判断哪套产物有效；CI / 克隆缓慢；二进制冲突不可合并。

**防范**：R6；只留一套规范输出目录（gitignored），不同构建目标靠参数 / 环境变量而非复制目录；大文件走 Release / 对象存储；中间产物即时清理。

---

## 8. 依赖、第三方源码与逆向产物入库 [H]

**典型表现**
- 第三方整包源码提交进项目：`rclone/`（数千文件，含 testdata 的 `*.key`）、`adb_kit-main/`、`FloatingX/`、`fcitx5-android-0.1.2/`、`yidan-vue/`
- 逆向 / 反编译产物整套提交：某分析目录下 8,000+ 个反编译 `.java` 与资源文件
- 旧版本整包副本：`other/old/...`、`tools/old/`
- 依赖清单外的裸目录：`tools/` 里混放 `chaxnodejs/ gui/ nodejs/ yidan-vue/ old/ mainserver_backup.py`

**危害**：仓库被非自研代码淹没；版权与安全风险；升级困难；搜索被噪声淹没。

**防范**：R6；外部依赖走包管理器；参考源码放仓库外或 gitignored `vendor-ref/`；确需 vendor 的固定版本 + `vendor/` 内 README 说明来源与升级方式；反编译产物永不入库。

---

## 9. 命名混乱、拼写错误与乱分类 [M]

**典型表现**
- 拼写错误目录：`runnnerctrlvue`（三个 n）、`onedirverapi`（driver 拼错）、`r2mange`（manage 缺字母）
- 风格混杂无体系：`AgentUploadApp`（大驼峰）、`agent-admin-web`（短横线）、`chaxnodejsserverpy`（全小写连写）、`wxminiappchaxun`、`photoshowctrlapp`
- 乱分类：纯数字目录 `29/`（里面再藏 8 个子项目）、中文目录 `对接/`、`other/`（1924 个跟踪文件的大杂烩）、`tools/`（无关项目集中营）
- 文档命名：`sql.md` + `sql2.md`；`安心跑保障功能完整报告与实施规划.md` 与 `安心跑保障功能实施规划.md` 两份近义文档并存；`财务系统实现方案..md`；`新建 文本文档.txt`；`update_server_again.exp`
- 同一项目 `README.md` / `readme.md` / `Readme.md` 大小写不一致
- `old/` 归档目录同时出现在 `tools/old` 与 `other/old`，无说明

**危害**：跨平台路径大小写问题；搜索 / 引用困难；无法判断权威版本；目录语义失效。

**防范**：R7；新目录命名前拼写检查；一个仓库统一命名风格；分类只用语义化英文目录；近似文档合并；`archive/` 单一归档点；重命名前全量搜索引用（见 layout-and-naming.md）。

---

## 10. 机密进入仓库 [H]

**典型表现**
- 根目录明文凭据文档：`各服务器密码.md`、`r2 存储密钥.md`
- 被跟踪的环境与密钥文件：`.env.local`、`.env.production`、`.dbg/*.env`、`private_key.pem`、`cert.pem`、`.xxx_socket_token`、`public_key.pem`
- 第三方 testdata 里的密钥样例文件被一并提交（`client-ca.key`、`client.key` 等）
- `.gitignore` 后来补了 `.dbg/`、`.tmp_*/`，但文件早已 tracked，规则不生效
- 脚本 / 文档中硬编码的服务器密码、数据库口令

**危害**：凭据公开泄露；轮换成本高；合规事故；`.git` 历史永久保留。

**防范**：R10 / R11；`.gitignore` 先于文件产生；`.env.example` 占位；定期 `git ls-files -ci --exclude-standard` 检查"已忽略但仍被跟踪"；泄露后 = 轮换密钥 + 清理 Git 历史（`git filter-repo` / BFG）+ 审计访问日志，单纯删除文件无效。

---

## 11. 项目基本盘缺失与空壳目录 [M]

**典型表现**
- 几十个顶层项目里大部分没有 README、没有 `.gitignore`、没有交接文档；只有个别项目有 `接手.md` / `项目交接手册.md`
- 空壳 / 占位目录与完整项目混放：只有 3~5 个文件的 `runnerserver/`、`camphotouploadserver/`、`ordershowserver/`、`DownloadCenter/`（仅 1 个文件）
- 职责错位：`mainserver/` 后端目录里塞进 `Android/`、`public/`、`backupdatabase/`、`exports/`
- 交接信息散落在多份互不引用的根级文档（`服务器交接操作手册.md`、`服务器项目部署情况.md`、`DEPLOY_GUIDE.md`、`readme.md`）

**危害**：接手成本极高；不知道哪些在跑、哪些可删；项目边界模糊。

**防范**：R9 + 交接模板；新建项目脚手架自带 `README.md` + `HANDOFF.md` + `.gitignore`；废弃 / 空壳项目集中 `archive/` 并标注状态；部署信息只维护一份权威交接文档。

---

## 12. 多项目混居一个 Git 仓库、边界失控 [H]

**典型表现**
- 一个根 `.git` 管着 50+ 顶层目录、近 2 万跟踪文件、数百未提交改动、`.git` 体积 1 GB+
- 根目录孤儿 `package.json`，根级 `tests/`、`tools/` 试图服务所有项目
- 没有 workspace 清单；一次提交混合多个无关项目；任何构建脚本都可能误触其他项目
- 敏感项目与普通项目共享同一仓库权限

**危害**：diff 噪声巨大；无法独立版本 / CI / 权限控制；冲突频发；一处泄露全局泄露。

**防范**：R11；优先一项目一仓库；确需 monorepo 时用明确布局（`apps/ services/ packages/ tools/ docs/`）+ 根 README 项目清单 + 每个子项目自己的 README / HANDOFF；工作区根只作为编排层。

---

## 13. AI 智能体行为反模式 [M]

**典型表现**
- 默认把新文件写项目根 / 当前目录，想不起来建子目录
- "先写个临时脚本" → 在根目录生成 `xxx_check.py`，用完不删
- 为对比结果新建 `xxx_baseline/`、`xxx_backup/`、`xxx_clean/` 整树副本
- 用 `_`、`final`、`v2`、`fix2`、`again` 命名脚本并无限堆叠
- 把验证日志、截图、构建日志留在仓库根
- 未经用户确认就移动 / 删除既有文件；删了被跟踪文件却不处理索引
- 把配置里的密码抄进 md 文档、命令回显或测试脚本
- 接手时不读交接文档，按自己习惯直接另起一套结构

**防范**：严格走本 skill 的 Phase 0–4；任何删除 / 移动先确认；临时只进 `.tmp/`；收尾跑门禁清单与审计脚本。

---

## 14. 交付前缺少门禁 [M]

**典型表现**
- 交付后 `git status` 几百条杂乱改动，混杂事故文件、临时目录、日志、未忽略产物
- 交接文档未更新，接手人找不到入口、命令与部署位置
- 已跟踪的垃圾与 `.gitignore` 长期不一致

**防范**：Phase 3 收尾门禁 + `python scripts/fkill_audit.py .` + 更新 `HANDOFF.md`。
