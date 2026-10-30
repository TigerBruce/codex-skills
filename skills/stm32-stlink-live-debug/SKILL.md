---
name: stm32-stlink-live-debug
description: Use for STM32 motor-control debugging through ST-LINK/SWD, including resource-isolated mailbox tests, RAM capture, fast-loop timing optimization, same-image algorithm benchmarks, dual-axis ADC/PWM timing, and electrical R/L identification with independent validation and safe-stop proof. For non-motor projects, first assess whether the transport, timing, ownership, and safe-state model fit; never apply it automatically.
---

# STM32 Motor ST-LINK Live Debug

Use this skill primarily for powered STM32 motor-control targets where ST-LINK can carry low-rate control and evidence traffic while UART/CH340 stays available to an upper-computer monitor. It complements `stm32-cubeide-workflow`: use that skill for build/flash basics, and this one for live state inspection and hardware test execution.

## Applicability Gate

Before applying this workflow, classify the project.

Use the complete workflow by default only when all of these are true:

- The target controls a motor or another actuator whose failed command can create physical motion, current, or torque.
- The project provides a verified firmware-owned mailbox, command API, or test state machine rather than requiring arbitrary raw-address writes.
- The firmware provides an independently verifiable stop or safe state.
- ST-LINK transactions can be serialized without conflicting with CubeIDE, CubeProgrammer GUI, another CLI, or a hardware debugger.

For a non-motor project, first read its local architecture and decide whether the low-rate transport, resource ownership, target-side execution, and safe-state assumptions match. Apply only the matching parts. If there is no verified target-side command contract or safe-state proof, do not invent one and do not use this skill to justify live writes.

## First Read Local Facts

Before touching hardware, read project-local memory and scripts:

- The project's actual current-context entry, for example `RULES/memory/MEMORY.md` or `Code_X/MEMORY.md`
- `RULES/memory/*stlink*`, `RULES/memory/*debug*`, `RULES/memory/*station*`, `RULES/memory/*calib*`
- `tools/*stlink*.ps1`, `tools/*stop*.ps1`, `tools/read_*state*.ps1`, `tools/run_*scan*.ps1`
- The current `Debug/*.elf` and `.map` after any rebuild

Do not use stale addresses, stale scripts, or stale assumptions from another project.

## Root-Cause Analysis Before Another Fix

- For each fault or proposed fix, rebuild the relevant causal chain from the actual requirement and physical constraints: raw samples and timestamps, scaling and wrap handling, calibration/estimation, control actions, protection trigger, and shutdown/recovery. Re-read the current source and call sites for that chain; do not assume a previous diagnosis or patch is correct. Keep the investigation scoped to the related logic.
- Separate physical motion/current from sensor changes, numerical errors, and false protection trips. Matching an independent numerical replay proves consistency for those inputs, not their physical truth or the validity of the measurement model. Check sampling, estimation, control, and protection periods separately; a diagnostic speed spike alone does not establish mechanical acceleration.
- Correct the mechanism producing the fault and reconsider overlapping workarounds instead of stacking new conditions on unexplained behavior. A larger threshold, filter, longer window, or delay is not by itself proof of a root-cause fix. If used as mitigation, state what remains unexplained and validate both normal-operation acceptance and the required fault detection/response. Preserve the original failure and use discriminating evidence to test competing causes.

## Performance and Calibration Modes

Before selecting another calibration run, identify whether the reference is commanded field/time or an independent paired angle. Use the reference-contract section of the SIN/COS guide below to decide what speed stability is actually required, and what existing captures can already distinguish. Do not turn a provisional screening threshold into a universal calibration prerequisite.

Read only the reference needed for the current task:

- For slow dual-motor operation, IRQ deadlines, algorithm selection, or reducing ADC/PWM overhead, read [motor-performance-batch-tests.md](references/motor-performance-batch-tests.md). It covers whole-IRQ and section timing, single-axis same-image shadow comparisons, semantic checks, staged optimization, and real-condition qualification.
- For current-loop commissioning, measured overshoot, PI gain scaling, fixed-field probes or timer offload, read [current-loop-validation.md](references/current-loop-validation.md). It separates current tracking from angle/current-scale qualification and requires complete CPU/latency accounting.
- For electrical R/L identification, a rotor that moves during measurement, copying parameters between matching motors, or checking identification accuracy, read [electrical-identification-validation.md](references/electrical-identification-validation.md). It covers execution ownership, waveform-based settling, multi-angle tests, independent holdout validation, and external LCR boundaries.
- For SIN/COS or analog Hall calibration, loaded forward/reverse sweeps, current/temperature effects, or choosing a faster calibration speed, read [motor-sincos-calibration.md](references/motor-sincos-calibration.md). It covers angle-density bias, geometric fitting, identical-input comparisons, amplitude headroom, and fresh on-board feedback qualification.

For calibration selection, robustness across the intended conditions is a prerequisite; rank unfiltered speed standard deviation only among candidates that pass. A periodic residual that does not reproduce across independent conditions is not, by itself, a calibration failure. Use the robustness and cross-condition error-attribution criteria in the SIN/COS reference; keep local numerical targets in project evidence.

For speed-loop tuning, the user's priority is low-speed velocity stability first: allow necessary Iq modulation within protections; never prefer lower current at the cost of worse speed stability. At high speed, meet stability requirements before minimizing unnecessary current ripple. Keep this objective separate from acoustic-reference qualification; read the priority and measurement rules in [motor-sincos-calibration.md](references/motor-sincos-calibration.md).

For a user-confirmed motor quietness reference, assess both speed STD and measured centered Iq RMS in the same qualified steady window. Report mean/total Iq RMS separately; use the SIN/COS reference for metric definitions and retain numerical acoustic thresholds in the project.

When performance diagnosis is authorized, collect many useful measurements in one bounded target-side run. Keep candidates' state separate and their shadow outputs disconnected from PWM. A lower test frequency or one active motor can provide diagnostic headroom; success must still be established at the user's actual per-axis frequency, compiler settings, load, and control mode.

Use measured cost and required control behavior to choose algorithms. Preserve a requested legacy implementation behind a selector; neither an official library name nor a faster average establishes numerical equivalence, startup safety, or a passing complete IRQ budget. Do not add high-rate instrumentation to unrelated tasks merely because this skill supports it.

## Preserve Other Debug Resources

For motor debugging, prefer a verified ST-LINK path for configuration, control, REARM, target publication, capture triggering, ESTOP, and result readback when doing so keeps other interfaces available.

- Reserve UART/CH340 for the upper-computer monitor, logger, or operator console when requested. An ST-LINK-only automation script must not open a serial port.
- State the resource plan before hardware access: which process owns ST-LINK, which process owns UART, and which interfaces remain unused.
- Do not confuse the ST-LINK debugger connection with a separate ST-LINK VCP, CH340, or application UART. Identify resources from project facts, not a remembered COM number.
- Resource preservation does not make ST-LINK a continuous telemetry bus. Let the upper computer observe over UART while ST-LINK publishes low-rate mailbox requests and reads bounded evidence.
- If safety can no longer be proved through ST-LINK, do not silently take UART away from its owner. Stop, report the conflict, and request an explicit resource handoff or physical power removal.

## Core Rules

1. Treat ST-LINK as a low-rate debug/control path, not a real-time bus.
2. Hold one project-wide ST-LINK exclusion for the whole transaction: preflight, configuration, motion, stop, readback, and evidence export. Do not lock only individual CLI commands.
3. Prefer firmware-side state machines for repeated tests: write config/start once, poll `done/status`, then dump results.
4. Never drive a motor/test blindly. Read state before starting and after stopping.
5. Always have a safe-stop path ready before starting a motion/current test.
6. If a test fails, times out, or the user interrupts, safe-stop first, then diagnose.
7. Never mass erase, option-byte write, RDP change, or calibration-page erase unless the user explicitly asked and project memory says it is safe.
8. Keep the target powered for routine ST-LINK checks when power loss would also remove MCU/ST-LINK visibility. Retain physical power removal as the fallback when stop cannot be proved or target state is unknown.

## Live Debug Loop

Use this loop for hardware tests:

1. **Preflight**
   - Check target power, fault/estop flags, control mode, current command, speed command, and whether prior tests are active.
   - Check no stale ST-LINK command, CubeIDE debug session, or CubeProgrammer GUI owns the probe.
   - Confirm the current ELF/map, runtime ABI magic/version, and project flash attestation when symbol addresses or command layout matter.
   - Classify the intended operation as reset/flash, intrusive HotPlug, or bounded mailbox control. Do not describe HotPlug as passive merely because it avoids reset.

2. **Arm**
   - Use a verified project script if present; do not reproduce raw addresses from an old log.
   - Prepare and verify the safe-stop path before enabling motion.
   - Write and read back all configuration before publishing one start request.
   - If the mailbox uses integrity fields, snapshot configuration, calculate its CRC, and publish the request sequence last.

3. **Observe**
   - Poll slow status fields only. Do not write per sample/point from the PC.
   - For high-rate data, make firmware buffer it in RAM, then read the buffer after completion.
   - Prefer a preallocated request sequence or publish-only start during high-rate capture so pre-read and polling latency cannot enter the capture window.
   - Keep UART untouched when an upper computer is using it as the independent observer.
   - Capture outputs to timestamped files under the project's waveform/data folder.

4. **Stop**
   - Run the project safe-stop script if it exists, for example `tools/stop_m2_stlink.ps1`.
   - Execute ESTOP from a `finally` path after any hardware access, including host timeout, decoder failure, or evidence-write failure.
   - Verify stop request/acknowledgement, operation owner release, control commands/references, applied voltage, and output enable state. Do not accept one stale diagnostic field as physical-state proof.
   - Dump high-rate RAM only after stop is proved.
   - If stop cannot be proved, label target state unknown and tell the operator to remove physical power.
   - Report the final state, not just "script finished".

5. **Analyze**
   - Compare against the correct baseline and note whether bases, offsets, calibration state, and units match.
   - If repeated chunks are stitched, verify they used the same absolute base or explicitly mark them as local-only.
   - Separate a motor/control failure from a host-runtime, CLI, timeout, decoder, or evidence-pipeline failure. An invalid run is not a pass or a motor failure.

## Symbol and RAM Readback Discipline

- Resolve symbols from the current ELF or map file after every rebuild.
- Do not reuse addresses copied from old logs after code changes.
- Bind evidence to the exact ELF and flashed-image attestation when the project supports it. A local ELF alone does not prove what is running on the target.
- Prefer 32-bit aligned reads/writes for 32-bit variables.
- For structs/ring buffers, verify layout from headers and compiler packing before parsing.
- If a field is updated by ISR/DMA, read consistency markers when available: write index, sequence counter, `done` flag, CRC, or sample count.
- If data can change while being read, read twice and compare metadata, or stop the producer first.
- Preserve the raw RAM capture if decoding fails. Fix or replace the decoder before considering a rerun.

## Mailbox and Transaction Integrity

- Verify mailbox magic, ABI version, request sequence, accepted/completed sequence, lease, owner, and CRC rules from current headers and call sites.
- Publish the request sequence only after the complete configuration is stable.
- Let firmware execute high-rate control, motion, capture, timeout, and safe-stop state transitions.
- Make REARM require a stopped target, no active owner, zero commands, and a bridge that remains disabled until an authenticated motion request.
- Do not overlap parameter Flash writes or autosave with active motor control. Use firmware operation ownership; if Flash ownership is unavailable, keep the save pending and retry only after motion stops.
- Pass an unforgeable parent lease/token to child scripts so the complete experiment owns one ST-LINK transaction without deadlocking on nested locks.
- Remember that a process mutex cannot exclude CubeIDE, CubeProgrammer GUI, or unknown legacy tools. Verify those clients are closed.
- Treat a failed or interrupted programmer transaction as target-state unknown until a project recovery path proves otherwise. Do not stack another exploratory HotPlug read on top of an unknown state.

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
- Require the project's strongest stop proof. For example, a fast-loop ESTOP request equal to its acknowledgement plus zero owner, commands, references, applied voltage, and disabled outputs is stronger than a cached `output_path` enum.
- Read back state and include the important fields in the answer.

## Common Failure Patterns

- **Motor did not move**: first verify command path and mode in RAM, not the UI. Check watchdog, open-loop/closed-loop path, current/speed command, enable flags, and faults.
- **Data looks shifted**: check mechanical/electrical base, pole pairs, zero/homing, and whether chunks shared the same `BaseOverride`.
- **Script stalls**: check lingering `STM32_Programmer_CLI`, CubeIDE/CubeProgrammer ownership, host timeout, exact PowerShell version, and target power. Do not blame the target before isolating a host-script incompatibility.
- **Host exits before firmware**: budget the firmware lease and host timeout separately. The host timeout must cover the firmware execution budget plus ST-LINK/USB/CLI overhead.
- **PowerShell-only failure**: test syntax with the actual host version. Windows PowerShell 5.1 does not accept every newer numeric-literal form, and `$args` is an automatic variable that must not be reused for command construction.
- **Results changed after rebuild**: re-resolve symbols and verify the flashed ELF.
- **High-frequency data requested**: buffer in firmware RAM; ST-LINK polling cannot observe 20 kHz control events directly.
- **Stop field looks stale**: judge the physical state from handshake, owner, commands, references, voltage, enable, current, and speed together; do not infer continued drive from one cached enum.
- **Power-off proposed for routine readback**: keep the target powered when safe visibility depends on it. Use physical cutoff only for unknown or unconfirmed-safe state.

## Debug Halts and Sampling Continuity

A debug halt may stop the CPU and its DWT cycle counter while hardware triggers, ADC conversions, and DMA continue. Firmware that replenishes injected queues or validates absolute frame timing can then latch a sampling fault on resume even though the main loop remains alive.

- Reproduce the first fault with a bounded hardware breakpoint at the existing fault handler when appropriate, then capture the caller, trigger state, queue context, and DMA flags. Avoid adding high-rate ISR logging solely to catch the event.
- Audit every timer feeding the sampling pipeline, including slower DMA acquisition. In a verified STM32G4 case, freezing only HRTIM left TIM6-driven DMA accumulating both half-transfer and transfer-complete flags; freezing both addressed that identified mismatch. Timer names and freeze bits are device/project-specific, not a universal recipe.
- Set supported DBGMCU timer-freeze bits before enabling acquisition when halted-debug operation is intended. Establish the exact MCU behavior from its reference manual and existing LL definitions. Freezing a trigger timer does not imply an already-started ADC conversion or every downstream peripheral freezes atomically.
- Distinguish a fresh reset/start passing from arbitrary mid-conversion or mid-ISR pause/resume passing. Repeated arbitrary halts still broke absolute frame continuity in the observed case after both timers were frozen. Preserve the protective stop and use a stopped-state reset or explicit acquisition restart; do not relax sync/time guards or automatically re-enable motor output to make the test pass.
- Timer freezing is not a safe-stop mechanism for an energized motor bridge: hardware may hold an output level during a halt. Prove the project's safe state before intrusive debugging.

Record failures as well as successful download/reset cycles. Do not claim that loading missing BOOT symbols fixed execution, that every “not running” symptom is caused by debug freeze, or that arbitrary halt/resume is supported without a passing test.

## Reporting Standard

Every hardware-debug answer should include:

- What was run.
- Why this project passed the applicability gate.
- Resources used, resources deliberately left free, and the owner of ST-LINK/UART during the test.
- Exact firmware/ABI identity and whether the ST-LINK operation was intrusive.
- Whether final state is safe.
- Output files created.
- Key numeric results.
- What the result proves and what it does not prove.
- Any remaining risks before the next physical test.
