# Codex Skills

本机个人维护和现用本地技能的统一源仓库。原创工作流和已采用的第三方本地技能集中维护；第三方原有署名、许可和配套资源保留。OpenAI 系统技能与插件缓存由 Codex 管理。

## 技能目录

### 硬件与选型

| 技能 | 用途 |
|---|---|
| `component-selection-rules` | 元器件选型、BOM、价格、生命周期、二供与法规核查 |
| `pcb-design-rules` | 原理图、PCB、封装、高频走线、电源时序与硬件审查 |
| `simulation-rules` | SPICE、IBIS、SI/PI、角落分析及仿真与实测对比 |

### 固件与工具链

| 技能 | 用途 |
|---|---|
| `embedded-firmware-rules` | MCU、ISR、DMA、RTOS、Flash 与嵌入式开发规则 |
| `ncs-windows-utf8-build` | Windows 下以确定性 UTF-8 构建 Nordic NCS/Zephyr |
| `stm32-cubeide-workflow` | STM32CubeIDE 构建、下载、调试和运行时验证 |
| `stm32-stlink-live-debug` | ST-LINK/SWD 在线 RAM 读回与安全硬件测试 |
| `stm32-zed-clangd` | STM32 工程的 Zed/clangd 跳转与索引配置 |

### 文档与可读性

| 技能 | 用途 |
|---|---|
| `frontend-readability-first` | 高密度调试界面、仪表板和参数面板的可读性 |
| `feishu-engineering-doc-review` | 飞书中的工程文档审阅、修改和落盘验证 |
| `readable-engineering-reports` | 正式工程报告、现行文档和技术插图的写作与验收 |
| `repo-native-docs-as-code` | Markdown、Mermaid/D2、ADR 和仓库原生文档系统 |
| `task-context-first` | 明确任务目标、约束、原始证据与验证方法 |

| [`engineering-progress-communication`](skills/engineering-progress-communication) | 工程进度、阻塞与审查反馈的详细表达范例 |

### 结构设计

| 技能 | 用途 |
|---|---|
| [`creo-flow-thermal`](skills/结构设计/creo-flow-thermal) | Creo Flow Analysis 流动与散热仿真、重算、排障及案例经验 |

安装路径：`skills/结构设计/creo-flow-thermal`。案例中的原工作区资料路径仅供追溯，原始项目与求解文件未随技能上传。

### 仿真、工具与现用第三方技能

| 技能 | 用途 |
|---|---|
| `maxwell-simulation` | Maxwell/AEDT 磁场仿真、数值审查和跨对话经验 |
| `pcb-simulation` | SIwave、HFSS、Q2D/Q3D 和 PCB 建模、验收经验 |
| `thermal-simulation` | Fluent、Icepak、Mechanical 热仿真的资源评估与结果复用 |
| `review-agent` | 对指定代码变更进行只读缺陷审查 |
| `codex-ssh-dispatch` | 两台 Windows 电脑之间的 SSH 任务派发 |
| `guizang-product-video-skill` | 代码驱动的软件宣传片制作；保留原许可 |
| `markitdown` | 文档转换与文本提取；保留原署名与许可 |
| `file-organizer` | 文件整理与重复件分析 |
| `obsidian-bases` | Obsidian Bases 文件 |
| `obsidian-markdown` | Obsidian Markdown 文件 |

## Claude 技能与射频经验

- [`claude-skills/hfss-preflight-review`](claude-skills/hfss-preflight-review/)：Claude 侧 HFSS 预检与专家审查经验。
- [`claude-skills/pcb-layout-review`](claude-skills/pcb-layout-review/)：嘉立创 EDA 专业版 PCB 布线审查：阻抗、射频场求解、回流、载流、一致性。附二维有限差分场求解器 `fd2d.py` 与 RF 实际挖空扫描脚本；射频线宽按焊盘宽度定，用挖层和共面间隙调到 50 Ω。
- [`knowledge/rf/RF匹配与天线经验库.md`](knowledge/rf/RF匹配与天线经验库.md)：射频匹配与天线历史经验，包含 GF 第 5 轮结果及适用范围。
- [`knowledge/rf/穿戴天线资料库`](knowledge/rf/穿戴天线资料库/)：自写索引、核验摘要和验收笔记；第三方 PDF、原文提取、图片和二进制依赖不上传，原文链接和本地证据路径可能只在来源电脑有效。

## 仓库边界与同步

- 本仓库保存本地技能的版本历史；系统技能与插件缓存不在同步范围内，第三方署名、许可和配套资源保留。
- 当前这台电脑（2026-11-01）的实际技能目录为 `C:/Users/Administrator/.codex/skills`，Git 工作副本为 `C:/Users/Administrator/Documents/ChatGPT/硬件/codex-skills-expert-update`。二者是独立目录，修改技能不会自动进入 Git。
- 同步时比较实际目录与仓库内容，保留双方有效修改，检查后提交并推送；以远端分支提交号确认上传。仓库工作区干净不代表实际技能目录已经同步。
- 本轮同步文件、来源字节 SHA-256 和基线提交见 [2026-11-01 同步清单](maintenance/skill-sync-20261101.json)。这次只归档已有技能与经验，没有重新执行或认证其中的仿真实验。
- 最新 PCB 仿真技能增量见 [2026-11-03 同步清单](maintenance/skill-sync-20261103-pcb-simulation.json)，包含专家整理后的规则、预检脚本及回归测试；没有重新启动仿真。
- 其余本地技能已补齐，23 个技能、154 个文件的全量核对见 [2026-11-03 全部本地技能同步清单](maintenance/skill-sync-20261103-all-local.json)。本次新增同步 4 个技能的 7 个文档文件，没有执行编译、烧录或硬件操作。
- [早期目录来源记录](maintenance/local-skill-sources.json)保留 2026-10-05 另一套目录布局：`D:/CodexHome/skills` 链接到 `D:/AI-Skills/codex-skills/skills`。它是历史记录，不能用来判断当前电脑是否自动同步。
- 经验中的本地工程路径和哈希保留为来源索引；原始工程与求解结果未随技能上传，其他电脑不保证能打开这些路径。未验证结论和失败记录保留原有边界。
- Git 推送不会自动更新其他电脑的技能安装。其他电脑应先取得该提交，再按实际加载目录安装或合并；不要照抄历史盘符。

- 2026-11-16 同步工作副本为 `D:/skill_sync/codex-skills`，按 SHA-256 逐文件比较，只复制差异，保留仓库独有文件；清单及未上传原因见 [GF 经验同步清单](maintenance/skill-sync-20261116.json)。本次只整理已有记录，未运行仿真。

## 项目级使用

不使用本机全局入口的项目或其他电脑，可按需链接实际需要的技能。例如：

```text
<project>/.agents/skills/component-selection-rules
  -> D:/AI-Skills/codex-skills/skills/component-selection-rules
```

全局入口已经发现同一技能时，无需再创建同名项目入口。已验证项目需要固定技能版本时，应链接到固定 commit 的 Git worktree，避免无意切换项目基线。

## 在另一台电脑安装

安装单个技能时，在 Codex 中提供仓库和技能路径：

```text
repository: TigerBruce/codex-skills
path: skills/readable-engineering-reports
```

也可以使用 Codex 自带的 skill installer：

```powershell
$codexRoot = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path ([Environment]::GetFolderPath('UserProfile')) '.codex' }
$installer = Join-Path $codexRoot 'skills\.system\skill-installer\scripts\install-skill-from-github.py'

python $installer `
  --repo TigerBruce/codex-skills `
  --path skills/readable-engineering-reports
```

一次安装多个技能时，在同一个 `--path` 后依次列出多个技能路径。私有仓库要求该电脑已有可用的 GitHub 凭据，或者配置 `GITHUB_TOKEN` / `GH_TOKEN`。

安装完成后，新技能将在下一轮 Codex 对话中可用。
