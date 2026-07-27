---
name: ncs-windows-utf8-build
description: Build and debug Nordic NCS/Zephyr firmware on Windows with deterministic UTF-8 Python encoding. Use when west, CMake, partition_manager.py, YAML files such as pm_static.yml, Chinese comments, UnicodeDecodeError, GBK, CP936, or Windows encoding issues appear during firmware build or flash workflows.
---

# NCS Windows UTF-8 Build

## Core Rule

Keep repository files UTF-8. Do not remove Chinese comments or rewrite YAML just to avoid Windows decoding failures. Fix the process boundary: every NCS Python/west build entrypoint on Windows must force UTF-8.

Use these environment variables for every `west build` process and any Node/Python wrapper that starts it:

```powershell
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONLEGACYWINDOWSSTDIO = '0'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new()
$OutputEncoding = [System.Text.UTF8Encoding]::new()
```

When Codex or another sandbox user invokes a Windows-owned NCS checkout, also make Git trust that checkout only for the current process:

```powershell
$env:GIT_CONFIG_COUNT = '1'
$env:GIT_CONFIG_KEY_0 = 'safe.directory'
$env:GIT_CONFIG_VALUE_0 = '*'
```

This avoids `dubious ownership` while keeping global Git config unchanged.

Set both `Path` and `PATH` on Windows wrappers, then point `CMAKE` at the NCS toolchain copy if west cannot find CMake:

```powershell
$ncsPath = "$toolchainBin;$mingwBin;$env:Path"
$env:Path = $ncsPath
$env:PATH = $ncsPath
[Environment]::SetEnvironmentVariable('Path', $ncsPath, 'Process')
[Environment]::SetEnvironmentVariable('PATH', $ncsPath, 'Process')
$env:CMAKE = Join-Path $toolchainBin 'cmake.exe'
```

Prefer invoking west as:

```powershell
& $pythonPath -X utf8 .\tools\ncs_west_utf8.py @westArgs
```

Before using the bundled wrapper on a new computer, configure the local NCS installation. Never commit these machine-specific values into the skill:

```powershell
$env:NCS_WORKSPACE_ROOT = 'C:\path\to\ncs\vX.Y.Z'
$env:NCS_PYTHON = 'C:\path\to\ncs\toolchains\<id>\opt\bin\python.exe'
$env:NCS_TOOLCHAIN_BIN = 'C:\path\to\ncs\toolchains\<id>\opt\bin'
$env:NCS_MINGW_BIN = 'C:\path\to\ncs\toolchains\<id>\mingw64\bin'
```

## Standard Wrapper

Prefer the project wrapper when the repository already has one. Otherwise invoke the bundled wrapper with explicit machine and project paths:

```powershell
$codexRoot = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path ([Environment]::GetFolderPath('UserProfile')) '.codex' }
$wrapper = Join-Path $codexRoot 'skills\ncs-windows-utf8-build\scripts\invoke-west-utf8.ps1'
$appDir = (Resolve-Path '.').Path
$buildDir = Join-Path $appDir 'b\f'

powershell.exe -NoProfile -ExecutionPolicy Bypass -File $wrapper `
  build `
  -b nrf54l15dk/nrf54l15/cpuapp `
  $appDir `
  --build-dir $buildDir `
  --pristine
```

If west cannot find CMake or the manifest, run:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File $wrapper -CheckEnv
```

When PowerShell parsing of `--` or `-D...` is suspicious, use an argument array and invoke the NCS Python directly:

```powershell
$westArgs = @('build', '-b', 'nrf54l15dk/nrf54l15/cpuapp', $appDir, '--build-dir', $buildDir, '--pristine', '--', '-DCONF_FILE=prj_esb.conf')
& $pythonPath -X utf8 -m west @westArgs
```

## Diagnosis Workflow

1. Confirm the exact failing command and branch with `git status --short --branch`.
2. If the log contains `UnicodeDecodeError`, `gbk`, `cp936`, `partition_manager.py`, or `pm_static.yml`, rerun with `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8`, and `python -X utf8`.
3. If west cannot load the manifest or reports `dubious ownership`, add the process-local Git safe-directory environment above.
4. If the UTF-8 run passes, fix the caller that launched west. Do not edit firmware layout or comments.
5. For web/Node tools, pass the UTF-8 and Git variables in `child_process` `env`.
6. Validate with a pristine build before claiming the firmware is fixed.

## Windows/NCS Guardrails

- Run `west build` from the NCS workspace root, not from the app directory.
- Use PowerShell argument arrays for west arguments.
- Use a short build directory on Windows, for example `<firmware-repo>\b\f`; deep `.tmp\...\build...` paths can break Ninja dependency-file creation.
- Do not use broad `Get-ChildItem -Recurse` over `.tmp`, `build`, or NCS generated trees; use `rg` or targeted paths.
- Treat generated worktrees and build outputs as disposable unless the user asks to commit artifacts.
- If a build succeeds only through the web tool but fails manually, compare environment variables first.
