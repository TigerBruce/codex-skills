---
name: stm32-stlink-live-debug
description: Use when debugging STM32 firmware through ST-LINK/SWD with STM32_Programmer_CLI, especially live RAM readback, HotPlug inspection, firmware-side test state machines, motor-control bring-up, calibration capture, or repeated hardware tests that must end in a safe stop.
---

# STM32 ST-LINK Live Debug

This skill is for non-resetting ST-LINK/SWD debug loops on a powered STM32 target. It complements `stm32-cubeide-workflow`: use that skill for build/flash basics, and this one for live state inspection and hardware test execution.

## First Read Local Facts

Before touching hardware, read project-local memory and scripts:

- `RULES/memory/MEMORY.md`
- `RULES/memory/*stlink*`, `RULES/memory/*debug*`, `RULES/memory/*station*`, `RULES/memory/*calib*`
- `tools/*stlink*.ps1`, `tools/*stop*.ps1`, `tools/read_*state*.ps1`, `tools/run_*scan*.ps1`
- The current `Debug/*.elf` and `.map` after any rebuild

Do not use stale addresses, stale scripts, or stale assumptions from another project.

## Core Rules

1. Treat ST-LINK as a low-rate debug/control path, not a real-time bus.
2. Run only one `STM32_Programmer_CLI` operation at a time. Do not parallelize ST-LINK reads/writes.
3. Prefer firmware-side state machines for repeated tests: write config/start once, poll `done/status`, then dump results.
4. Never drive a motor/test blindly. Read state before starting and after stopping.
5. Always have a safe-stop path ready before starting a motion/current test.
6. If a test fails, times out, or the user interrupts, safe-stop first, then diagnose.
7. Never mass erase, option-byte write, RDP change, or calibration-page erase unless the user explicitly asked and project memory says it is safe.

## Live Debug Loop

Use this loop for hardware tests:

1. **Preflight**
   - Check target power, fault/estop flags, control mode, current command, speed command, and whether prior tests are active.
   - Check no stale ST-LINK command is still running.
   - Confirm the exact ELF currently flashed if symbol addresses matter.

2. **Arm**
   - Use a project script if present, for example `tools/read_m2_stlink_state.ps1`.
   - Use HotPlug/non-reset readback for live state unless the project explicitly requires reset or connect-under-reset.
   - For motion tests, write all configuration first, then one start command.

3. **Observe**
   - Poll slow status fields only. Do not write per sample/point from the PC.
   - For high-rate data, make firmware buffer it in RAM, then read the buffer after completion.
   - Capture outputs to timestamped files under the project's waveform/data folder.

4. **Stop**
   - Run the project safe-stop script if it exists, for example `tools/stop_m2_stlink.ps1`.
   - Verify command current/speed are zero and faults are clear.
   - Report the final state, not just "script finished".

5. **Analyze**
   - Compare against the correct baseline and note whether bases, offsets, calibration state, and units match.
   - If repeated chunks are stitched, verify they used the same absolute base or explicitly mark them as local-only.

## Symbol and RAM Readback Discipline

- Resolve symbols from the current ELF or map file after every rebuild.
- Do not reuse addresses copied from old logs after code changes.
- Prefer 32-bit aligned reads/writes for 32-bit variables.
- For structs/ring buffers, verify layout from headers and compiler packing before parsing.
- If a field is updated by ISR/DMA, read consistency markers when available: write index, sequence counter, `done` flag, CRC, or sample count.
- If data can change while being read, read twice and compare metadata, or stop the producer first.

## Firmware-Side State Machines

For scans, calibrations, and repeated station tests:

- PC should write config once: point count, range, current, limits, settle/window timing, base override.
- Firmware should advance points, judge stability, accumulate averages, and set `done/error`.
- PC should poll low-rate fields such as `active`, `state`, `sample`, `station`, `error`.
- PC should dump RAM/CSV only after `done`.
- This avoids fragile "one ST-LINK write per point" loops and avoids Windows/USB/ST-LINK latency becoming part of the control loop.

## Motor-Control Safety Checks

Before any motor motion or current injection:

- Confirm bus voltage is plausible.
- Confirm estop/fault/current-sample flags are healthy.
- Confirm selected motor/channel is the intended one.
- Confirm requested current/speed/position limits are within the user's latest constraints.
- Confirm calibration state needed for the test is valid, or explicitly state that the test is pre-calibration.

After the test:

- Zero the command path.
- Restore watchdog/command timeout behavior if a script disabled it.
- Read back state and include the important fields in the answer.

## Common Failure Patterns

- **Motor did not move**: first verify command path and mode in RAM, not the UI. Check watchdog, open-loop/closed-loop path, current/speed command, enable flags, and faults.
- **Data looks shifted**: check mechanical/electrical base, pole pairs, zero/homing, and whether chunks shared the same `BaseOverride`.
- **Script stalls**: check lingering `STM32_Programmer_CLI`, CubeIDE debug sessions, serial/browser access, and target power.
- **Results changed after rebuild**: re-resolve symbols and verify the flashed ELF.
- **High-frequency data requested**: buffer in firmware RAM; ST-LINK polling cannot observe 20 kHz control events directly.

## Reporting Standard

Every hardware-debug answer should include:

- What was run.
- Whether final state is safe.
- Output files created.
- Key numeric results.
- What the result proves and what it does not prove.
- Any remaining risks before the next physical test.
