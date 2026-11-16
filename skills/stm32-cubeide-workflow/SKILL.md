---
name: stm32-cubeide-workflow
description: Build, flash/download, and debug STM32CubeIDE firmware safely using project-local memory, generated makefiles, STM32 Programmer CLI, ST-LINK/SWD, serial tools, and runtime verification. Use when working with STM32CubeIDE projects, .ioc/.cproject files, STM32 firmware compile/build/download/flash tasks, Debug/Release ELF files, ST-LINK, SWD, STM32_Programmer_CLI, serial protocol bring-up, RAM readback, or when the user mentions CubeIDE, make all, burning, flashing, downloading firmware, or debugging STM32 firmware.
---

# STM32CubeIDE Workflow

Build, flash and debug STM32CubeIDE firmware from the terminal/toolchain; the editor (Zed, Cursor, VS Code, CubeIDE) is only a frontend.

> Expert cleanup 2026-11-03 (user-approved): long case sections moved to references; no rule removed. Original: `C:\Users\Administrator\.codex\skills_backup_20261103_before_expert_review\`.

## 1. Read project facts first

Read `RULES/memory/MEMORY.md`, `RULES/memory/*flash*|*build*|*stm32*|*debug*`, `docs/*下载*|*烧录*|*编译*|*调试*|*flash*|*build*|*debug*`, and `CLAUDE.md` / `.cursor/rules/*` when present. Extract: active project root (not archived snapshots), CubeIDE tool paths, build configuration, expected ELF, target MCU, ST-LINK mode and SWD frequency, serial bridge and baud rate, Flash pages / parameter sectors / option bytes to preserve, and known scripts. Project memory overrides this skill; keep private paths, serial numbers and COM ports in project memory, not here.

## 2. Delivery consistency

- The user's normal build of the active IDE project must produce the final intended version (sources, feature switches, per-file optimization, linker config, post-build packaging, matching host UI). An experimental build or review snapshot does not complete delivery.
- Verify the actual output ELF, emitted flags and enabled features of that normal build before reporting done.
- Source sync, build, flash and board validation are separate facts — record each. Tell the user if the IDE must reload externally modified configuration.

## 3. Build

- Prefer the project's build/flash script (read it first), e.g. `.\tools\flash_firmware.ps1` with `Set-ExecutionPolicy -Scope Process Bypass -Force`. If a remembered script is missing, say so.
- Generated makefiles: always `& $make -C Debug all -j8`. **Never bare `make -C Debug`** — it can resolve an unexpected first target and delete the ELF.
- Manual tools: `make.exe` from the CubeIDE `externaltools.make` plugin; GNU Arm `bin` from `gnu-tools-for-stm32` on `PATH`; run from the project root; check exit code and ELF timestamp.
- For frozen test images: check each native command's exit status explicitly (`$ErrorActionPreference='Stop'` does not stop on native failures); never flash a leftover ELF after a failed build. Record configuration, actual per-file flags (check for O0 overrides if required), linker settings, source/config hashes and ELF hash in a build receipt. Resolve the output name from the active configuration (`${ProjName}` changes on rename). Check that debugger-only symbols survived linker GC in the final ELF/map.
- Motor timing / multi-algorithm images: use the performance reference in `stm32-stlink-live-debug`.

## 4. CubeMX regeneration and validation copies

- Custom code stays inside matching `USER CODE BEGIN/END` regions (or in independent modules).
- Check CubeMX and firmware-package versions against the `.ioc`; require generation logs and expected outputs, not just exit code 0.
- Regeneration must keep linker selection, per-file optimization, post-build hooks, Flash layout and startup — rebuild and inspect, don't assume.
- Validation copies go **outside** the production import tree with a distinct project identity, and are cleaned up before the task ends (keep only needed results, logs and hashes). This in-task cleanup is pre-authorized by the user; no extra confirmation needed.

Details (importer behaviour, duplicate-project popups, cleanup procedure): [cubemx-regeneration-and-copies.md](references/cubemx-regeneration-and-copies.md).

Adding, regenerating or enabling interrupts (IRQ handler placement in `stm32xxxx_it.c`, LL flag clearing, DMA HT/TC, Fault handling): read [stm32-interrupt-handlers.md](references/stm32-interrupt-handlers.md).

## 5. Flash

- Flash only after a successful build, or when the user explicitly asks to reflash an existing ELF.
- Prefer the project's scripted command; typical: `& $programmer -c port=SWD mode=UR freq=4000 -w Debug\ProjectName.elf -v -rst`. Use the project's known-good connect/reset mode; do not guess on sensitive boards.
- No full chip erase, mass erase, option-byte write, RDP change or calibration-page erase unless the user explicitly asks and project memory confirms the procedure. Preserve parameter/calibration pages (check linker script and flash-parameter module).

## 6. Debug

- Runtime state: identify the exact flashed ELF → resolve symbol addresses from that ELF/map (never stale addresses) → read RAM through the project's verified ST-LINK mode (often HotPlug, which is still intrusive) → compare RAM, serial output and docs before changing firmware.
- Serial: confirm device, baud and protocol mode from project memory; check TX/RX counters, frame counters, CRC errors and parser state separately; don't assume a page picked the right COM port. Browser/Web Serial or recurring host-connection failures: [serial-host-validation.md](references/serial-host-validation.md).
- Use CubeIDE launch files only after confirming they match the active project and target.

**Firmware appears not to run** — separate debugger state, boot acceptance, main-loop liveness and sampling liveness:
- check the launch config (`doReset`, `setResume`, stop-at-main, download, symbol loading); verified Flash ≠ execution started;
- BOOT + APP: map the stopped PC against both ELFs; load BOOT symbols if needed (no BOOT download required);
- read main-loop heartbeat and fast-sampling counters separately; a halted acquisition path is not a boot failure — see "Debug halt breaks sampling" in `stm32-stlink-live-debug`;
- keep BOOT integrity checks; do not bypass CRC to hide an execution problem;
- `.launch` backups inside the project appear as extra configurations — keep snapshots with a non-launch suffix;
- download, reset, autonomous run and sustained sampling are separate evidence; a reset test is not a power-cycle test.

**Flash/debug fails** — check what holds the device (CubeIDE debug, CubeProgrammer, OpenOCD, pyOCD, serial terminals, browser pages), USB/ST-LINK and target power, and the project's required connect mode. Don't switch tools blindly; they are not interchangeable unless verified for the project.

## 7. Report

Build command; ELF path and existence; size (`text/data/bss`); flash command (without private serial details); programmer result (e.g. `Download verified successfully` or the exact error); debug evidence used; target voltage/MCU only when relevant.
