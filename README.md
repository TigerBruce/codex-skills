# Codex Skills

个人维护的 Codex 技能源仓库。这里保存可独立安装、需要跨电脑同步的原创工作流；OpenAI 系统技能、插件缓存和第三方技能不在本仓库镜像。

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
| `readable-engineering-reports` | 工程报告、验证记录、证据链和技术插图 |
| `repo-native-docs-as-code` | Markdown、Mermaid/D2、ADR 和仓库原生文档系统 |

## 仓库边界

- `codex-skills` 是以上个人技能的唯一版本源。
- 全局目录只保留 Codex 管理的系统技能；个人技能按项目链接到 `.agents/skills`。
- 工作站恢复仓库只记录安装来源，不再保存技能副本。
- 第三方技能从原作者仓库安装并单独记录版本。
- `.system` 技能和插件技能由 Codex 管理，不提交到这里。

## 项目级使用

每个项目只链接实际需要的技能。例如：

```text
<project>/.agents/skills/component-selection-rules
  -> D:/AI-Skills/codex-skills/skills/component-selection-rules
```

不要把整个技能库链接到项目，也不要把个人技能重新复制到全局目录。这样名称和描述只在相关项目进入路由上下文，减少误触发和冲突。已验证项目需要固定技能版本时，应链接到固定 commit 的 Git worktree，而不是让所有项目共同跟随同一个工作树。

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
