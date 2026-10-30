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

## 用户已确认的电机选择样式

用户于 2026-10-12 在 M1/M2 上位机中选定 A 款分段选择器。对此类少量互斥的电机／轴选择，默认将选项放在同一个圆角底座内，以浅色选中背景、清晰文字和键盘焦点区分当前项；避免旧款亮色粗边框、底部装饰及需展开的下拉框。未选中的选项保持低强调，但可读。

这是电机操作界面的偏好，不将其扩展为所有表单控件必须采用分段按钮。保留一次只选一个电机、操作中锁定切换、按轴保存草稿及真实能力门控；切换外观不能改变命令路由或授权范围。用户选定样式后默认展示该款；此前用于比较的本机偏好应一次性迁移，之后尊重新的显式选择。未经用户要求，不持续同时展示多个候选款。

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

## 用户已确认的横向利用率与状态符号

用户于2026-10-12要求工程上位机的密集状态区充分用满容器可用横向宽度，避免信息只堆在左侧而右侧闲置。相同检查项跨少量设备/轴比较时，优先使用全宽对照表，项目标签一列、每设备一列；共享标签只出现一次，按钮按可用行宽合理分配。不以缩小字体、强制不换行或横向溢出来达成“用满”。

闭环准备一类完成检查默认用绿色“✓”表示完成，用“—”表示未完成；不在每个单元重复“已完成/未完成”。未知、过期不得画对勾；以title/无障碍名称保留未确认、进行中、失败等具体语义，失败另有可辨识样式。该偏好不替代需要具体数值、故障解释或操作后果的详细内容，也不改变控制门禁。

- 用户补充：横向空间利用率指减少无效留白与纵向堆叠，不是把按钮等宽拉大。状态提示与相关轻量操作优先合并为紧凑工具行，按钮按内容宽度排列，减少上下margin和padding；空间不足自然换行。避免短提示独占一行、下面再放大按钮占满一行。
