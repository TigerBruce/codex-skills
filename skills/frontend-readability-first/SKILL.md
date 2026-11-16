---
name: frontend-readability-first
description: Review or build dense operational web UIs such as dashboards, hardware control panels, debug tools, real-time charts, and parameter forms where readability, state feedback, and safe operation are primary requirements. Do not trigger for ordinary marketing pages or generic frontend work.
---

# Frontend Readability First

Use this skill for dense tools where users repeatedly tune parameters, compare values, control hardware, or diagnose live state. The goal is not decoration. The goal is that a tired engineer can see state, understand consequences, change one value, and verify the hardware result without guessing.

## Research Basis

Distilled from:

- Jakob Nielsen usability heuristics: visibility of system status, match with real world, error prevention, recognition over recall.
- GOV.UK service principles: start with user needs, do the hard work to make it simple.
- W3C WAI accessibility principles: perceivable, operable, understandable, robust.
- Apple HIG, Material Design, Microsoft Fluent 2, Atlassian Design System, and IBM Carbon: hierarchy, consistency, feedback, clear affordance, and accessible interaction.

Apply these principles pragmatically to the current product domain. Do not copy consumer-app visual style into engineering tools.

## Core Rule

Readability wins over compactness. A control that fits visually but makes the user remember meaning, persistence, unit, valid range, timing, or side effect is not readable.

## Workflow

1. Identify the real task.
   - Group UI by workflow: run, tune, measure, save, diagnose.
   - Do not group first by firmware variable names, register layout, or implementation history.
   - The title of a section must describe the decision the user is making.

2. Define state and consequence for every control.
   - Label must answer: what it changes, unit, range, when it applies, and whether it is persisted.
   - Mark persistence explicitly: `RAM only`, `saved to Flash`, `chip RAM`, `chip MTP`.
   - If requested, applied, and actual values can differ, show all three.

3. Prefer recognition over recall.
   - Explain uncommon terms inline, for example: `FW 滤波系数`, `HYS 迟滞阈值`, `ANLC 输出校正`.
   - Avoid unexplained acronyms in visible UI.
   - Use selects for small known option sets, sliders for safe continuous ranges, and numeric inputs for exact tuning.

4. Make system status visible.
   - Show connection state, sync state, pending command, applied result, error state, and stale data.
   - Avoid long pipe-separated status strings for important readback.
   - Prefer short stacked lines: one line per fact, one meaning per line.

5. Prevent dangerous errors first.
   - Clamp in UI and firmware.
   - Disable inactive dependent controls.
   - Separate dangerous actions from routine actions.
   - Require confirmation or strong visual separation for Flash/MTP writes, erase, high current, high speed, and PWM stop/start actions.

6. Build hierarchy before styling.
   - One section should support one decision.
   - In a narrow side panel, complex parameter groups should usually be single column.
   - Keep headings small in tool panels; reserve large text for primary live readings.
   - Do not use a two-column layout if Chinese labels, units, or readback text become cramped.

7. Be consistent, not merely uniform.
   - Reuse component styles, spacing, readback blocks, and button semantics.
   - Same label must mean the same thing everywhere.
   - Different risk levels must look and read differently: `应用到 RAM`, `保存到 Flash`, `急停`.

8. Design for every expected operator.
   - The UI should be understandable by an intern without reading firmware code.
   - Provide visible labels, keyboard focus, contrast, non-color status cues, and stable control sizes.
   - Text must not overflow or overlap at desktop and narrow side-panel widths.

## 用户已确认的样式偏好

做电机/轴选择器、密集状态区或完成检查符号时，读 [用户已确认的界面样式偏好](references/user-style-preferences.md)（2026-10-12：A 款分段选择器、横向用满宽度、✓/— 状态符号）。

## Hardware Debug UI Checklist

- Axis and mode are visible near every control group.
- Units are visible next to every numeric value.
- Defaults and valid ranges are visible or enforced.
- Runtime-only settings are not included in `save Flash` flows unless firmware really persists them.
- Every hardware write has a readback path, or the UI says no readback exists.
- Inactive dependent inputs are disabled or visually marked inactive.
- Status blocks use readable lines, not delimiter chains.
- Charts expose scale, units, pause/export, and zoom/pan controls when used for diagnosis.
- Firmware defaults, web defaults, readback values, and save behavior agree.

## Real-Time Measurement Displays

When building or reviewing live hardware waveforms, read [references/realtime-waveforms.md](references/realtime-waveforms.md). It covers acquisition versus display timing, renderer peak preservation, gaps, viewport work, interaction races, and valid browser fixtures.

Preserve the user's accepted reference and delivery format. A request for one offline HTML can still have clearly separated inline styles and scripts. Choose rendering changes from measured bottlenecks and the exact library implementation; a framework name, smooth curve, or official-doc comparison alone does not establish the best architecture or prove physical acquisition.

## Red Flags

- A label is only a variable name.
- A value can be changed but not read back.
- A RAM-only setting sits next to `保存到 Flash` without warning.
- A section title describes one mode, but the same section appears in multiple modes.
- Error text says only `err`, `busy`, or a number.
- A select changes hidden behavior while related controls remain active and unexplained.
- UI text is cramped to preserve a two-column layout in a narrow panel.

## Validation

Before finishing UI work:

1. Inspect desktop and narrow side-panel screenshots.
2. Check longest Chinese labels, units, and readback text for overlap.
3. Exercise disconnected, pending, success, error, disabled, and stale states.
4. Confirm firmware defaults, web defaults, readback, and save behavior agree.
5. Report remaining ambiguity instead of hiding it in copy.

