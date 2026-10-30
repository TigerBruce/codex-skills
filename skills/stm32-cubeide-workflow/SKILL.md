---
name: stm32-cubeide-workflow
description: Build, flash/download, and debug STM32CubeIDE firmware safely using project-local memory, generated makefiles, STM32 Programmer CLI, ST-LINK/SWD, serial tools, and runtime verification. Use when working with STM32CubeIDE projects, .ioc/.cproject files, STM32 firmware compile/build/download/flash tasks, Debug/Release ELF files, ST-LINK, SWD, STM32_Programmer_CLI, serial protocol bring-up, RAM readback, or when the user mentions CubeIDE, make all, burning, flashing, downloading firmware, or debugging STM32 firmware.
---

# STM32CubeIDE Workflow

Use this skill for STM32CubeIDE firmware build, flash/download, and debugging workflows. It is editor-agnostic: Zed, Cursor, VS Code, STM32CubeIDE, or a terminal are only frontends. Do not rely on editor automation for correctness.

## First Read Project Facts

Before building, flashing, or debugging, inspect project-local memory and documentation if present:

- `RULES/memory/MEMORY.md`
- `RULES/memory/*flash*`, `RULES/memory/*build*`, `RULES/memory/*stm32*`, `RULES/memory/*debug*`
- `docs/*下载*`, `docs/*烧录*`, `docs/*编译*`, `docs/*调试*`, `docs/*flash*`, `docs/*build*`, `docs/*debug*`
- `CLAUDE.md`, `.cursor/rules/*`, or other project rules when they exist

Extract only project-specific facts from those files:

- Active project root, not archived snapshots.
- CubeIDE install root and exact plugin tool paths.
- Build configuration: usually `Debug` or `Release`.
- Expected ELF path.
- Target MCU, ST-LINK connection mode, SWD frequency, serial bridge, baud rate.
- Flash pages, parameter sectors, option bytes, or calibration regions that must be preserved.
- Known debug tools, serial pages, scripts, RAM-read commands, and validation outputs.

Project memory overrides this generic skill. Do not copy private paths, serial numbers, COM ports, or hardware IDs into this skill; keep those in project memory.

## User-Visible Project and Delivery Consistency

When the user works from an existing IDE project, keep the latest intended implementation in that active project as work progresses: sources, feature switches, per-file optimization, linker configuration, post-build packaging, and the associated host UI must agree. A successful experimental build or a Review snapshot does not complete delivery while the user's normal build still produces an older feature set.

Build through the user's ordinary configuration and verify its actual output ELF, emitted flags, enabled features, and packaging before reporting completion. Keep frozen candidates as evidence, not as a substitute for the visible main project. Preserve user changes and identify unfinished experiments explicitly. Record source/build/board identities separately; synchronization never proves flashing or hardware validation. If the IDE must reload externally modified configuration, tell the user explicitly. Keep concrete paths and selected policies in project rules, not this shared skill.

## Build Workflow

If the project has a build/flash script, read it first and prefer it:

```powershell
Set-ExecutionPolicy -Scope Process Bypass -Force
.\tools\flash_firmware.ps1
```

If a remembered script path is missing, say that clearly and fall back to explicit commands only when the project memory gives enough information.

For STM32CubeIDE generated makefiles, always request the target explicitly:

```powershell
& $make -C Debug all -j8
```

Do not run bare `make -C Debug`. Some generated makefiles can resolve the first included target unexpectedly and remove the ELF.

When invoking CubeIDE's bundled tools manually:

1. Locate `make.exe` under the CubeIDE `externaltools.make` plugin.
2. Locate the GNU Arm toolchain `bin` directory under the CubeIDE `gnu-tools-for-stm32` plugin.
3. Add the GNU Arm `bin` directory to `PATH` for the process if needed.
4. Run from the project root.
5. Verify the build output, exit code, and ELF timestamp.

For measured candidates or frozen test images, bind the artifact to a successful build rather than its mere existence:

- Check each native command's exit status explicitly; PowerShell `$ErrorActionPreference='Stop'` alone does not reliably stop on a native compiler/make failure. A failed build must not freeze or download a leftover ELF.
- Record the selected configuration, actual per-file compile flags, linker/partition settings, relevant source/configuration hashes, and the output ELF hash in a successful build receipt. Verify those identities again before freezing or flashing. If the user requires O0, inspect emitted commands for overrides rather than trusting the Debug label; translation-unit counts belong to the project.
- Resolve the intended artifact name from the active configuration/generated makefiles. Renaming a CubeIDE project can change `${ProjName}` output names; verify the exact output rather than silently using an older basename. Linker garbage collection can remove debugger-only records: check required symbols in the final ELF/map and use a deliberate retained section when needed; a source-level `used` attribute alone does not prove linker retention.

For motor timing experiments and multiple algorithms in one image, use the performance reference in `stm32-stlink-live-debug` when that skill is available; its diagnostic profiles do not qualify the ordinary production control path automatically.

## CubeMX Regeneration and Validation Copies

Use this section when checking generated-code preservation or creating a CubeIDE project copy for validation.

- A filesystem copy is not an isolated IDE project. CubeIDE's project-file importer can recursively discover nested `.project` files when the user opens the production `.project` or `.cproject`. Same-named backups inside that tree can therefore trigger a replacement dialog on every open. Check the actual importer behavior/version and project identities; do not infer isolation from a different directory alone.
- Keep runnable validation projects outside the production project's import tree. Give them a distinct project identity and an explicitly isolated workspace/integration target before invoking full project generation. CubeMX CLI generation can invoke CubeIDE services; `-q` and a separate Java `user.home` do not establish workspace isolation. If integration cannot be isolated, use the supported source-only generation path when sufficient, or perform source-region checks and an isolated build, stating which full-generation checks remain unverified.
- For generated files, keep custom executable code, includes, declarations, and startup hooks inside matching `USER CODE BEGIN/END` regions. Both numbered IRQ regions can be valid preservation locations. Independently maintained modules need no CubeMX markers. Verify attributes declared in protected headers still affect the built functions, rather than altering an unprotected generated signature.
- Check the installed CubeMX and firmware-package versions against the `.ioc`. Require successful generation logs and expected output files as well as the exit code: a CLI can exit successfully while reporting generation failure. Compare protected regions and custom modules before/after an actual regeneration when that claim is required.
- Regeneration must preserve effective build settings too: Debug and Release linker selection, existence of the referenced script, per-file optimization settings, post-build hooks, Flash layout, and startup behavior. Some generator versions normalize a custom linker path differently between configurations; inspect regenerated settings and build them rather than assuming preservation from a selected filename.
- Immediately clean up completed validation copies before finishing the task. First retain only necessary results, logs, source/configuration hashes, and any specifically needed tested artifact; then remove the task's temporary project trees, generated build intermediates, and isolated caches, preferring recoverable recycling when appropriate. Renaming `.project` or `.launch` files alone is not final cleanup. Keep a full copy only when the user explicitly requests retention or it still has a concrete pending use; record that use and its cleanup point. Check resolved absolute targets and active ownership before removal, skip reparse points, and preserve production files, unique user data, and other tasks' active copies. Verify temporary paths are gone and retained artifacts are intact. If removal is blocked, deactivate discoverable import/launch entries as a temporary containment measure and report the remaining cleanup explicitly.
- For a duplicate-project popup, compare the dialog's registered and incoming absolute paths. Remove the specific duplicate discovery source or verified pending import request. Keep the production workspace registration intact; replacing the production project, deleting workspace metadata, or making the user repeatedly click No is not a repair. Do not disable a legitimate conflict check merely to conceal duplicate identities.
- Verification includes the user's real opening workflow and absence of the unwanted import dialog, not just compilation. Scan for remaining nested active duplicate `.project` files and check that production source/configuration/ELF content was preserved. Record project-specific paths, versions, and evidence in project memory; keep this shared skill generic.

## Flash / Download Workflow

Flash only after a successful build or when the user explicitly asks to reflash an existing ELF.

Prefer the project's remembered or scripted command. A typical safe pattern is:

```powershell
& $programmer -c port=SWD mode=UR freq=4000 -w Debug\ProjectName.elf -v -rst
```

Use the project's known-good connection mode and reset mode when documented. Common modes include `mode=UR`, `mode=HotPlug`, and hardware reset options, but do not guess if the board is sensitive.

Do not perform full chip erase, mass erase, option byte writes, readout-protection changes, or calibration-page erase unless the user explicitly asks and the project memory confirms the safe procedure.

Preserve parameter/calibration Flash pages. Check linker scripts, flash-parameter modules, and project memory before changing erase behavior.

## Debug Workflow

Use project memory to select the right debug route:

- Serial or upper-computer tools for protocol/state validation.
- STM32 Programmer CLI RAM reads for live state inspection.
- ELF symbol tools such as `arm-none-eabi-nm` or map files for variable addresses.
- STM32CubeIDE debug launch files only after confirming they match the active project and target.

When runtime state matters:

1. Build or locate the exact ELF currently flashed.
2. Find symbol addresses from the ELF or map file; do not reuse stale addresses after code changes.
3. Read RAM through the project's verified ST-LINK mode, often `HotPlug` for non-halting inspection.
4. Compare RAM, serial output, and project documentation before changing firmware.

If serial debugging is involved:

- Confirm the actual USB serial device, baud rate, and protocol mode from project memory.
- Check TX/RX counters, frame counters, CRC errors, and parser state separately.
- Do not assume a browser or upper-computer page selected the intended COM port.

For browser/Web Serial delivery or recurring host connection failures, read [references/serial-host-validation.md](references/serial-host-validation.md). It covers validation through the user's actual client, connection-stage evidence, preserving failure records across disconnect, and separating transport timeout from firmware rejection. A CLI probe or raw-frame replay cannot by itself validate the browser's device selection and stream lifecycle.

## Downloaded Firmware Appears Not to Run

Separate debugger state, boot acceptance, main-loop liveness, and peripheral sampling liveness before naming a root cause.

- Inspect the actual launch configuration used, including `doReset`, `setResume`, stop-at-main, image download, and symbol loading. For a fresh download/start workflow, ensure the intended post-download reset and resume occur; attach-only workflows have different requirements. A successful Flash verification does not prove execution started.
- For BOOT + APP, map the stopped PC against both exact ELFs. A stop at BOOT Reset_Handler with APP-only symbols can show “no debug information” without a fault. Load BOOT symbols separately when needed; loading symbols does not require downloading BOOT.
- Read main-loop heartbeat and fast-sampling counters separately. A running main loop with frozen sample counters and a latched sampling fault is a stopped acquisition/control path, not necessarily a boot failure.
- If connecting or halting a debugger reproduces the failure, inspect the trigger timers, ADC queues, DMA events, and DBGMCU freeze configuration. Read the matching live-debug guidance below rather than assuming HotPlug is non-intrusive.
- Keep BOOT integrity checks intact. Do not bypass CRC or distinguish ST-LINK from UART using an unchecked development flag merely to hide an execution problem.
- CubeIDE can discover `.launch` backups inside the project as additional configurations. Keep snapshots with a non-launch suffix, refresh the project, close stale configuration dialogs, and select the intended launch again.
- Verify download, reset, autonomous execution, and sustained sampling separately. Bind captures to the tested ELF; subsequent rebuilds and a user's confirmation of the current IDE Run are separate evidence. A reset test does not prove physical power-cycle behavior.

For motor/ADC/DMA failures specifically induced by debug halts, read the **Debug Halts and Sampling Continuity** section in `stm32-stlink-live-debug/SKILL.md` when that skill is available.

## Validation

Report the important verification facts:

- Build command used.
- ELF path and whether it exists after build.
- Size summary when available, such as `text`, `data`, and `bss`.
- Flash command used, excluding unnecessary private serial details.
- Programmer result, especially `Download verified successfully` or the exact failure.
- Debug evidence used: serial response, RAM readback, symbol address source, or tool log.
- Target voltage/target MCU only when relevant to the user's task.

If flashing or debugging fails:

1. Check whether STM32CubeIDE debug, STM32CubeProgrammer, OpenOCD, pyOCD, serial terminals, browser serial pages, or another process holds the device.
2. Check USB/ST-LINK connection and target power.
3. Re-read project memory for required reset/connect-under-reset/HotPlug mode.
4. Do not switch tools blindly. `pyocd`, OpenOCD, Keil, and CubeProgrammer are not interchangeable unless the project has verified them.

## Editor Notes

This skill works regardless of whether the user edits with Zed, Cursor, VS Code, or STM32CubeIDE.

- Zed can stay open while creating or using the skill.
- Cursor or VS Code may index large generated folders; avoid relying on their search when the terminal can inspect exact files.
- Exclude or ignore generated folders such as `Debug`, `Release`, `Drivers`, `.git`, and large PDFs during broad searches when possible.
- Building, flashing, and low-level debugging are terminal/toolchain actions, not editor actions.
