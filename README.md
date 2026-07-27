# Codex Skills

个人 Codex 技能仓库，用于在多台电脑之间同步经过验证的工作流。

## 可用技能

### `readable-engineering-reports`

面向中文工程报告、测试报告、验证记录、调试复盘和技术插图的写作与审查技能。

主要能力：

- 区分当前事实、参考资料与历史归档。
- 强制结论前置，并建立主张、证据和边界条件之间的对应关系。
- 规范工程插图的阅读引导、可访问性和新旧图片清理流程。
- 使用只读检查器发现文档结构、链接、插图和归档混杂问题。

## 在另一台电脑安装

在 Codex 中提供本仓库及技能路径：

```text
repository: TigerBruce/codex-skills
path: skills/readable-engineering-reports
```

也可以使用 Codex 自带的 skill installer：

```powershell
$codexRoot = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path ([Environment]::GetFolderPath('UserProfile')) '.codex' }
python (Join-Path $codexRoot 'skills\.system\skill-installer\scripts\install-skill-from-github.py') `
  --repo TigerBruce/codex-skills `
  --path skills/readable-engineering-reports
```

私有仓库需要该电脑已有可用的 GitHub 凭据，或者配置 `GITHUB_TOKEN` / `GH_TOKEN`。

安装完成后，新技能将在下一轮 Codex 对话中可用。
