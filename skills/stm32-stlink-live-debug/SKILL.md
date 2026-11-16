---
name: stm32-stlink-live-debug
description: Use for STM32 motor-control debugging through ST-LINK/SWD, including resource-isolated mailbox tests, RAM capture, fast-loop timing optimization, same-image algorithm benchmarks, dual-axis ADC/PWM timing, and electrical R/L identification with independent validation and safe-stop proof. For non-motor projects, first assess whether the transport, timing, ownership, and safe-state model fit; never apply it automatically.
---

# STM32 Motor ST-LINK Live Debug

For powered STM32 motor-control targets, where ST-LINK carries low-rate control and evidence traffic while UART/CH340 stays free for an upper-computer monitor. Build/flash basics live in `stm32-cubeide-workflow`.

> Expert cleanup 2026-11-03 (user-approved): duplicates merged, case detail moved to references; no rule removed. Original: `C:\Users\Administrator\.codex\skills_backup_20261103_before_expert_review\`.

## 1. Applicability gate

Use the full workflow only when all hold:
- the target drives a motor or actuator (failed commands can cause motion/current/torque);
- the firmware provides a verified mailbox / command API / test state machine (no arbitrary raw-address writes);
- the firmware provides an independently verifiable safe state;
- ST-LINK transactions can be serialized with no CubeIDE, CubeProgrammer GUI, other CLI or debugger competing.

For non-motor projects, apply only the matching parts. With no verified command contract or safe-state proof, do not invent one or do live writes.

## 2. Read local facts first

Before touching hardware read: the project's current memory entry (e.g. `RULES/memory/MEMORY.md`, `Code_X/MEMORY.md`), `RULES/memory/*stlink*|*debug*|*station*|*calib*`, `tools/*stlink*.ps1|*stop*.ps1|read_*state*.ps1|run_*scan*.ps1`, and the current `Debug/*.elf` + `.map`. Never reuse addresses, scripts or assumptions from an old log or another project.

## 3. Core rules

1. ST-LINK is a low-rate debug/control path, not a real-time bus. High-rate data is buffered in firmware RAM and read after completion; ST-LINK polling cannot see 20 kHz events.
2. Hold one project-wide ST-LINK exclusion for the whole transaction (preflight → config → motion → stop → readback → export). Pass a parent lease/token to child scripts. A process mutex cannot exclude CubeIDE/CubeProgrammer GUI — verify they are closed.
3. Prefer firmware-side state machines: PC writes config once (points, range, current, limits, settle/window, base override), firmware advances, judges stability and sets `done/error`, PC polls low-rate fields and dumps RAM after `done`. No per-point writes from the PC.
4. Resource plan before access: who owns ST-LINK, who owns UART, what stays unused. ST-LINK-only automation never opens a serial port. Identify interfaces from project facts, not a remembered COM number. If safety can no longer be proved over ST-LINK, do not take UART from its owner — stop, report, request handoff or power removal.
5. Never mass erase, write option bytes, change RDP or erase calibration pages unless the user explicitly asked and project memory says it is safe.
6. Keep the target powered for routine checks when power loss would remove visibility; physical power removal is the fallback when stop cannot be proved.
7. Root cause before another fix: rebuild the causal chain (raw samples/timestamps → scaling/wrap → estimation → control → protection → shutdown) from current source. Separate physical motion from sensor/numerical/false-trip effects. A bigger threshold, filter, window or delay is mitigation, not a fix — say what stays unexplained and re-validate fault detection.

## 4. Safety: before start and stop proof (single source)

**Before any motion/current:** bus voltage plausible; estop/fault/current-sample flags healthy; intended motor/channel selected; limits within the user's latest constraints; required calibration valid (or test declared pre-calibration); no stale ST-LINK command or debug session; current ELF/map, ABI magic/version and flash attestation confirmed when layout matters; safe-stop path prepared and verified.

**Stop (always from a `finally` path, including host timeout, decoder or evidence-write failure):**
- run the project stop script (e.g. `tools/stop_*_stlink.ps1`);
- prove stop with the strongest available evidence: ESTOP request = acknowledgement, owner released, commands/references zero, applied voltage zero, outputs disabled — not one cached enum;
- zero the command path, restore watchdog/command-timeout if a script disabled it;
- dump high-rate RAM only after stop is proved;
- if stop cannot be proved: state unknown, tell the operator to remove power. A failed/interrupted programmer transaction also means state unknown — no further exploratory HotPlug reads on top.

## 5. Live test loop

1. **Preflight** — section 4 checks; classify the operation as reset/flash, intrusive HotPlug, or bounded mailbox control (HotPlug is not passive just because it avoids reset).
2. **Arm** — use the verified project script; write and read back all config; if the mailbox has integrity fields, snapshot config, compute CRC, publish the request sequence last.
3. **Observe** — poll slow status fields only; prefer a preallocated sequence / publish-only start so polling latency cannot enter a capture window; leave UART to the upper computer; save outputs to timestamped files in the project data folder.
4. **Stop** — section 4.
5. **Analyze** — compare against the right baseline (bases, offsets, calibration state, units); stitched chunks must share the same absolute base or be marked local-only; separate motor/control failure from host/CLI/timeout/decoder failure — an invalid run is neither a pass nor a motor failure.

## 6. Symbols, RAM and mailbox integrity

- Resolve symbols from the current ELF/map after every rebuild; bind evidence to the flashed-image attestation where supported.
- 32-bit aligned access for 32-bit variables; verify struct/ring layout and packing from headers.
- For ISR/DMA-updated data use consistency markers (write index, sequence, `done`, CRC, count), or read twice, or stop the producer.
- Keep raw RAM captures when decoding fails; fix the decoder before rerunning.
- Verify mailbox magic, ABI version, request/accepted/completed sequence, lease, owner and CRC rules from current headers.
- REARM requires a stopped target, no active owner, zero commands, and the bridge disabled until an authenticated motion request.
- No parameter-Flash write or autosave during active motor control; keep it pending until motion stops.

## 7. Failure patterns not covered above

- **Motor did not move** — check command path and mode in RAM (watchdog, open/closed-loop path, enables, faults), not the UI.
- **Data shifted** — mechanical/electrical base, pole pairs, homing, shared `BaseOverride`.
- **Script stalls** — lingering `STM32_Programmer_CLI`, CubeIDE/CubeProgrammer ownership, host timeout, PowerShell version, target power; isolate host issues before blaming the target.
- **Host exits before firmware** — host timeout must cover the firmware lease plus ST-LINK/USB/CLI overhead.
- **PowerShell 5.1** — some newer numeric-literal forms fail; never reuse the automatic `$args` variable.
- **Debug halt breaks sampling** — a halt can stop the CPU while timers/ADC/DMA continue: audit every timer feeding acquisition and DBGMCU freeze bits; restart acquisition from a stopped state rather than relaxing guards; timer freeze is not a safe stop. Case detail: [debug-halt-sampling-case.md](references/debug-halt-sampling-case.md).

## 8. Task references (read only what applies)

| Task | Read |
|---|---|
| Dual-motor timing, IRQ deadlines, algorithm selection, ADC/PWM overhead | [motor-performance-batch-tests.md](references/motor-performance-batch-tests.md) |
| Fast loop vs slow-path masking, multi-writer snapshots, PRIMASK/BASEPRI, worst-case latency | [hard-realtime-fast-loop.md](references/hard-realtime-fast-loop.md) |
| Current-loop commissioning, overshoot, PI scaling, fixed-field probes | [current-loop-validation.md](references/current-loop-validation.md) |
| Electrical R/L identification and its validation | [electrical-identification-validation.md](references/electrical-identification-validation.md) |
| SIN/COS / analog Hall calibration, speed-loop and quietness priorities | [motor-sincos-calibration.md](references/motor-sincos-calibration.md) |

Performance runs: collect many measurements in one bounded target-side run; keep candidates' shadow outputs disconnected from PWM; qualify at the real per-axis frequency, compiler settings, load and mode. Keep a requested legacy implementation behind a selector; a faster average or library name is not equivalence.

## 9. Reporting

For a **hardware test**: what ran; ST-LINK/UART owners and free resources; firmware/ABI identity and whether access was intrusive; final safe state with key fields; output files; key numbers; open risks before the next physical test.
For a **routine readback**: the values read, their ELF identity, and the final state — nothing more.
