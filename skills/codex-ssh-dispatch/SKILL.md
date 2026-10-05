---
name: codex-ssh-dispatch
description: 从主电脑通过 SSH 给另一台 Windows 电脑已有的 Codex 任务发送指令，并核对共享文件回执。适用于 ALEXZ 两机协作、任务派发和控制链诊断；不代表 Codex 桌面 SSH 页面已经接通。
---

# Codex SSH 任务派发

通过远端官方 `codex queue --thread <UUID> --message <文本>` 向已有任务发送用户授权的指令。共享文件夹提供文件与结果访问；文件本身不会自动触发 Codex。不要创建额外监听服务。

## 先明确目标

- 使用用户指定且已核实的远端任务 ID。不要把曾用于连接测试的任务当成所有仿真的默认接收者。
- 指令应包含唯一编号、目标主机、明确项目绝对路径、授权工作范围、完成条件与回执路径。接收任务的工作目录可能与项目目录不同。
- 要求从机核对实际任务 ID 和主机名；不匹配时停止。让从机仅执行本次指令，不顺带继续历史待办。
- 读取本技能本身不授权发送消息或启动求解。用户要求派发、协作执行或测试时，在已授权范围内继续；已授权不重复询问。
- 实际 Maxwell 工作另读可用的 maxwell-simulation 技能及该项目入口。纯连接测试不启动仿真，不操作 AEDT 或现有求解进程。

## 连接与发送

在主电脑使用已有 SSH 配置。ALEXZ 的连接、项目映射、已验证结果及已知故障见 [references/alexz.md](references/alexz.md)。首次使用或连接状态有疑问时，做新会话只读核对：

```powershell
ssh -T -o BatchMode=yes -o StrictHostKeyChecking=yes alexz-sim 'hostname && whoami && where.exe codex && codex --version'
```

主机指纹错误时核对来源，不禁用校验、不删除旧指纹来跳过错误。不复制或输出私钥。

Windows 远端默认 shell 可能为 cmd。中文、多行内容不要直接拼入远端 shell；使用 UTF-8 消息 Base64 和 UTF-16LE PowerShell EncodedCommand。以下在主电脑 PowerShell 执行；`$targetThread` 和 `$messageFile` 由本次任务提供，消息文件为 UTF-8：

```powershell
# 先赋值：$targetThread 为经核实的 UUID，$messageFile 为本次消息文件绝对路径。
if ($targetThread -notmatch '^[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}$') { throw 'Invalid thread UUID' }
$dispatchText = [IO.File]::ReadAllText($messageFile, [Text.Encoding]::UTF8)
if ([string]::IsNullOrWhiteSpace($dispatchText)) { throw 'Empty message' }
$dispatchBase64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($dispatchText))
$remoteScript = @'
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$msg = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('__MESSAGE_BASE64__'))
& codex queue --thread '__THREAD_UUID__' --message $msg
exit $LASTEXITCODE
'@
$remoteScript = $remoteScript.Replace('__MESSAGE_BASE64__', $dispatchBase64).Replace('__THREAD_UUID__', $targetThread)
$encodedScript = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($remoteScript))
ssh -T -o BatchMode=yes -o StrictHostKeyChecking=yes alexz-sim "powershell.exe -NoProfile -EncodedCommand $encodedScript"
if ($LASTEXITCODE -ne 0) { throw 'Dispatch failed or uncertain; inspect before retrying' }
```

`Queued message ...` 只证明入队，保存返回的消息编号。连接中断或结果不明时，不盲目重复发送。消息长度超出 shell 限制时，改用已核实的共享消息文件让远端读取，不能截断任务内容。

## 回执与完成判断

要求接收任务生成 UTF-8 JSON 回执，至少包含 request_id、thread_id、hostname、project_path、status、completed_at、实际产物路径。只读测试另加 simulation_started=false。相同编号已处理时，不覆盖回执、不重复执行。

主电脑不能代写成功回执。通过共享路径读取回执，核对唯一编号、目标任务、主机、项目与完成状态，再按任务性质读取实际产物进行验证。

- 入队成功、任务接收、执行完成、工程结果验收是不同状态，分别报告。
- 等待回执时适度等待并报告实质进展。超时只能说明尚未收到回执，不能推断任务未执行，也不能自动重派或另启同一任务。
- 本方法已验证已有桌面任务在线时接收测试；不承诺桌面关闭、机器休眠或任务未加载时会自动唤醒。
- 不直接改 Codex 的会话文件或数据库，不伪造调用者身份，不通过并发 resume 强行接管已有活动任务。

## 桌面页面报错的区分

普通 SSH 登录成功，并不证明桌面能启动远端 Codex 服务。按日志区分网络、SSH 认证、CLI PATH、桌面启动脚本、任务处理和产物回收；不要把某版本的 Windows 兼容问题概括成 Windows 永久不支持。

官方说明：[Remote connections](https://learn.chatgpt.com/docs/remote-connections#connect-to-an-ssh-host)。官方页面描述产品流程；当前故障及可用能力以本地日志、版本和真实回执为证据。
