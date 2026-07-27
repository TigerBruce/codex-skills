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

4. Add or update `.clangd`.

```yaml
CompileFlags:
  CompilationDatabase: .
  Add:
    - -ICore/Inc
    - -IDrivers/STM32G4xx_HAL_Driver/Inc
    - -IDrivers/STM32G4xx_HAL_Driver/Inc/Legacy
    - -IDrivers/CMSIS/Device/ST/STM32G4xx/Include
    - -IDrivers/CMSIS/Include
    - -DUSE_HAL_DRIVER
    - -DSTM32G474xx
    - -DUSE_FULL_LL_DRIVER
    - --target=arm-none-eabi
```

5. Do not commit machine-specific `compile_commands.json`.
   - Add `compile_commands.json` to `.gitignore`.
   - Commit the generator script and `.clangd` instead.

6. Restart Zed's language server.
   - Reload the Zed window or restart Zed after generating the database.
   - If jump still fails, check Zed's clangd/language-server logs and whether clangd is installed or bundled by the Zed extension.

## Validation

Run these checks after configuration:

```powershell
node -e "const fs=require('fs'); const db=JSON.parse(fs.readFileSync('compile_commands.json','utf8')); console.log(db.length); const it=db.find(e=>e.file.endsWith('stm32g4xx_it.c')); console.log(!!it); console.log(it?.arguments?.some(a=>a.includes('Core')&&a.includes('Inc')));"
rg -n "M2_STEP_OUTER_ERR_DEADBAND" Core\Inc Core\Src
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
