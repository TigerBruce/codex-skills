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
| `readable-engineering-reports` | 所有回答的通用表达：结论优先、依据紧随、通俗解释；附工程报告与技术插图规则 |
| `repo-native-docs-as-code` | Markdown、Mermaid/D2、ADR 和仓库原生文档系统 |

### 仿真、工具与现用第三方技能

| 技能 | 用途 |
|---|---|
| `maxwell-simulation` | Maxwell/AEDT 磁场仿真、数值审查和跨对话经验 |
| `pcb-simulation` | SIwave、HFSS、Q2D/Q3D 和 PCB 建模、验收经验 |
| `codex-ssh-dispatch` | 两台 Windows 电脑之间的 SSH 任务派发 |
| `guizang-product-video-skill` | 代码驱动的软件宣传片制作；保留原许可 |
| `markitdown` | 文档转换与文本提取；保留原署名与许可 |
| `file-organizer` | 文件整理与重复件分析 |
| `obsidian-bases` | Obsidian Bases 文件 |
| `obsidian-markdown` | Obsidian Markdown 文件 |

## 仓库边界

- 本仓库的 `skills/` 是以上 20 个本地技能的唯一维护位置。
- 本机 `D:/CodexHome/skills` 是指向 `D:/AI-Skills/codex-skills/skills` 的目录链接，两条路径访问同一份文件。
- 根据用户 2026-10-05 的集中更新要求，这 20 个技能通过上述全局入口发现；仅在任务匹配时读取正文。不要再把它们复制到项目安装目录。
- `skills/.system` 保留 Codex 管理的系统技能，已通过 `.gitignore` 排除，不提交、不人工合并其版本。
- 插件技能仍由插件管理器维护，不迁入个人技能目录。
- 工作站恢复仓库只记录当前安装来源；已有导出、备份和交接快照是历史证据，不作为现行编辑入口。
- 第三方本地技能集中保存的是当前采用版本，不能以文件时间判断上游最新版，也不覆盖其署名与许可。

## Codex 实际调用入口

```text
D:/CodexHome/skills
  -> D:/AI-Skills/codex-skills/skills
     |-- maxwell-simulation/SKILL.md
     |-- pcb-simulation/SKILL.md
     |-- ...其余本地技能
     `-- .system/                 Codex 管理，Git 忽略
```

本机 Codex 的 `skills/list` 已用于核查加载路径。更新本仓库文件即可更新加载入口；技能选择列表未刷新时，重启 Codex 后核对。Git 提交记录版本，推送后另一台电脑才能取得该提交；Git 本身不会自动更新其他电脑。

其他机器需先克隆仓库，再连接它自己的 Codex 技能目录。实际加载路径随机器的 `CODEX_HOME`、用户目录和项目设置变化，不照抄本机的盘符。官方说明另支持用户的 `~/.agents/skills` 与项目 `.agents/skills`，并跟随技能目录链接：[Where Codex loads local skills](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)。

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
