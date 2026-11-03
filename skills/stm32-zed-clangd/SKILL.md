---
name: stm32-zed-clangd
description: Configure and debug Zed/clangd navigation for STM32CubeIDE and STM32 firmware projects. Use when jump-to-definition, find references, macro/header resolution, or C/C++ indexing fails in Zed; when compile_commands.json is missing; or when STM32CubeIDE generated makefiles need to be converted into clangd-friendly project metadata on Windows.
---

# STM32 Zed clangd

## Goal

Make Zed/clangd understand STM32CubeIDE firmware projects without relying on Eclipse metadata.

## Workflow

1. Confirm the symbol really exists.
   - Use `rg -n "SYMBOL_NAME" Core Drivers Bootloader`.
   - If `rg` finds the definition but Zed cannot jump, treat it as an indexing/config issue.

2. Confirm the project was opened at the repository root.
   - The root should contain `.cproject`, `.project`, `Core/`, `Drivers/`, and usually `Debug/`.
   - Opening only `Core/Src` often breaks include path discovery.

3. Generate `compile_commands.json`.
   - Prefer this bundled script:

```powershell
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.codex\skills\stm32-zed-clangd\scripts\generate_compile_commands.ps1" -ProjectRoot .
```

   - The script emits a clangd-friendly database, not an exact CubeIDE build command.
   - It uses absolute include paths so Zed can parse from any source subdirectory.

4. Add or update `.clangd`. Take the MCU family, device macro and other `-D` defines from the project's `.cproject` or `Debug/**/subdir.mk`, not from this example. `xx`/`<FAMILY>`/`<DEVICE>` are placeholders, e.g. `G4xx` / `STM32G474xx`.

```yaml
CompileFlags:
  CompilationDatabase: .
  Add:
    - -ICore/Inc
    - -IDrivers/STM32<FAMILY>_HAL_Driver/Inc
    - -IDrivers/STM32<FAMILY>_HAL_Driver/Inc/Legacy
    - -IDrivers/CMSIS/Device/ST/STM32<FAMILY>/Include
    - -IDrivers/CMSIS/Include
    - -DUSE_HAL_DRIVER
    - -D<DEVICE>
    - --target=arm-none-eabi
```
Add `-DUSE_FULL_LL_DRIVER` and other defines only if the project's build flags contain them.

5. Do not commit machine-specific `compile_commands.json`.
   - Add `compile_commands.json` to `.gitignore`.
   - Commit the generator script and `.clangd` instead.

6. Restart Zed's language server.
   - Reload the Zed window or restart Zed after generating the database.
   - If jump still fails, check Zed's clangd/language-server logs and whether clangd is installed or bundled by the Zed extension.

## Validation

Run these checks after configuration:

```powershell
$db = Get-Content compile_commands.json -Raw | ConvertFrom-Json; $db.Count
$it = $db | Where-Object { $_.file -like '*_it.c' } | Select-Object -First 1; [bool]$it
[bool]($it.arguments | Where-Object { $_ -like '*Core*Inc*' })
rg -n "<A_SYMBOL_THAT_FAILED_TO_JUMP>" Core\Inc Core\Src
```

Expected result:
- `compile_commands.json` parses as JSON.
- The target source file has `Core/Inc` in its arguments.
- `rg` finds the macro or function definition.

## Rules

- Do not edit CubeIDE generated `Debug/**/subdir.mk` files.
- Do not copy all CubeIDE GCC flags blindly into clangd; strip build-output flags such as dependency generation, output file, linker specs, and object file paths.
- Prefer absolute include paths in `compile_commands.json`.
- Keep `.clangd` as a readable fallback and signpost for humans.
