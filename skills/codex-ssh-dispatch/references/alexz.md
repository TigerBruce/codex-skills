# ALEXZ 环境与验证记录

核对日期：2026-09-07。以下是当日实测快照，版本、IP、任务状态会变化；不是所有项目的永久配置。

## 连接

- 主电脑用户 OS，IP 192.168.50.95；SSH 配置 `C:\Users\OS\.ssh\config`。
- SSH 别名 `alexz-sim`，远端 ALEXZ / 192.168.50.94:22，用户 JIAO。
- 私钥由已有 SSH 配置引用，仅留在主电脑，不读取其内容或传输。
- 已核验远端 Ed25519 主机指纹：`SHA256:00QYYDb5PrC1qHm/2OElYfPpyScDHHepkIoJogFBvAE`。
- 从机防火墙设置报告为仅允许主电脑访问 22；已实测主电脑公钥登录成功。
- 从机 `codex --version`：0.153.4。可用入口 `D:\JIAO\OpenAI\Runtime\Codex\bin\8e5b6932251c2c1c\codex.exe`，已在 JIAO 用户 PATH；更新后重新验证，不硬锁版本目录。

## 文件与目标任务

- `\\Alexz\jiao` 对应远端 `D:\JIAO`。
- 仿真项目 `D:\JIAO\MaxwellWorkspace`，主电脑读写映射 `\\Alexz\jiao\MaxwellWorkspace`。实际工程操作依本次授权及项目规则进行。
- 项目已有 RUNS / RETURNS 目录安排，先读项目入口，不另建无人值守派发系统。
- 连接测试的接收任务名称：**配置 ALEXZ 的 SSH 访问**。
- 测试任务 ID：`01a077dc-4e5b-7733-b288-478d934fbffc`；该对话 cwd 为 `D:\JIAO\项目`，不同于仿真项目。
- 此 ID 仅为已验证测试接收者，不是已核实的正式仿真任务 ID。派发正式工作须确定用户要继续的目标任务。

## 已通过的测试

主电脑通过 SSH 执行官方 `codex queue`，发送仅阅读项目入口并生成回执的指令。返回消息 ID `01a0780f-ed02-7713-a06d-045e6cc23dae`。

测试编号 `alexz-control-6575243c81e14fb088917025fba3d8cb`。

回执：`\\Alexz\jiao\RemoteAccess\SSH\CONTROL_TEST\alexz-control-6575243c81e14fb088917025fba3d8cb.json`。

接收任务于 2026-09-07T02:52:11+08:00 写入回执。主电脑核对编号、任务 ID、ALEXZ 主机名、项目路径与入口标题“新电脑 Maxwell 仿真接手入口”均匹配；simulation_started=false。不能将此测试宣称为实际仿真链已验收。

## 桌面 SSH 页面为何仍失败

主电脑应用版本 26.901.6511.0，远端原生 Windows CLI 0.153.4。应用日志记录 SSH 公钥认证成功后调用 `sh` / `[` 失败；远端 `where.exe sh` 确认没有 sh。此前只读检查应用启动代码包含 Unix shell 包装、nohup 和 unix socket。当前直接阻断点是桌面启动脚本与远端 shell 不兼容，而非 SSH 密钥或 CLI PATH。

本机日志证据（如仍保留）：
`C:\Users\OS\AppData\Local\Packages\OpenAI.Codex_2p2nqsd0c76g0\LocalCache\Local\Codex\Logs\2026\09\06\codex-desktop-f8574e3f-3647-42b9-a017-0f80f93979a3-44232-t0-i1-172253-0.log`，第 4391–4395 行，时间 2026-09-06T18:57:57Z。

`codex app-server daemon version` 另返回 daemon lifecycle 仅 Unix 支持；但 `codex app-server --listen stdio://` 和 `codex queue` 在这台 Windows 电脑实测可用。不能由 daemon 错误推出整个 app-server 或 queue 不可用，也不能保证只安装 Git Bash 就修复桌面接入。

官方文档于 2026-09-07 查阅：<https://learn.chatgpt.com/docs/remote-connections>。SSH 部分说明桌面用远端登录 shell 启动 app server，并要求该 shell 的 PATH 可找到 codex；没有在该页给出当前原生 Windows SSH 启动错误的具体修复。该页另说明“控制其他设备”入口可用性随发布范围变化，不应将入口缺失归因于所有 Windows 都不支持。

## 其他尚未解决的限制

通过临时 stdio app-server 读取测试任务元信息成功，但分页历史曾报 `missing source rollout`。SSH 下通过 C 盘的部分 Codex junction 路径访问失败，直接 D 盘目标路径可读；根因未确定。此历史读取问题没有阻止本次 queue 测试执行。不要改会话数据库、移动历史或重建 junction 来绕过，也不要声称所有原对话已完整同步到主电脑侧边栏。

2026-09-07 18:25补充：只读`initialize`→`thread/list`→`thread/read(includeTurns=false)`的临时stdio会话再次实测成功。远端Windows PowerShell/.NET不支持`ProcessStartInfo.StandardInputEncoding`；向`StandardInput.BaseStream`写无BOM UTF-8字节并Flush可避免`stream did not contain valid UTF-8`。长脚本直接UTF-16LE Base64会触及Windows命令行长度，已验证gzip压缩UTF-8脚本后用短EncodedCommand解包执行；也可按已有共享文件映射读取自有脚本。该进程仅作官方元数据查询，不启动turn/resume/solver。

临时app-server返回`notLoaded`只表示该实例未加载任务，不证明桌面idle/offline。元数据不含queue，`thread/list`无匹配不能宣布所有在途指令已清空；还需实际目标身份、请求记录与接收ACK。实测脚本及原始输出位于主电脑`无线电刷方案\仿真\2026-09-07_ALEXZ任务派发\readonly_executor_identity_sources_20260907.ps1`及同名前缀`_output.jsonl`。不要为单个身份核查反复重做环境检测。
