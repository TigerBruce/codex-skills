# Debug Halts and Sampling Continuity — case detail

Moved from SKILL.md on 2026-11-03 (expert cleanup, user-approved). Original text unchanged.

A debug halt may stop the CPU and its DWT cycle counter while hardware triggers, ADC conversions, and DMA continue. Firmware that replenishes injected queues or validates absolute frame timing can then latch a sampling fault on resume even though the main loop remains alive.

- Reproduce the first fault with a bounded hardware breakpoint at the existing fault handler when appropriate, then capture the caller, trigger state, queue context, and DMA flags. Avoid adding high-rate ISR logging solely to catch the event.
- Audit every timer feeding the sampling pipeline, including slower DMA acquisition. In a verified STM32G4 case, freezing only HRTIM left TIM6-driven DMA accumulating both half-transfer and transfer-complete flags; freezing both addressed that identified mismatch. Timer names and freeze bits are device/project-specific, not a universal recipe.
- Set supported DBGMCU timer-freeze bits before enabling acquisition when halted-debug operation is intended. Establish the exact MCU behavior from its reference manual and existing LL definitions. Freezing a trigger timer does not imply an already-started ADC conversion or every downstream peripheral freezes atomically.
- Distinguish a fresh reset/start passing from arbitrary mid-conversion or mid-ISR pause/resume passing. Repeated arbitrary halts still broke absolute frame continuity in the observed case after both timers were frozen. Preserve the protective stop and use a stopped-state reset or explicit acquisition restart; do not relax sync/time guards or automatically re-enable motor output to make the test pass.
- Timer freezing is not a safe-stop mechanism for an energized motor bridge: hardware may hold an output level during a halt. Prove the project's safe state before intrusive debugging.

Record failures as well as successful download/reset cycles. Do not claim that loading missing BOOT symbols fixed execution, that every "not running" symptom is caused by debug freeze, or that arbitrary halt/resume is supported without a passing test.
