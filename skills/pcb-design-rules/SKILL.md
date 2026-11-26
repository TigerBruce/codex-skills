---
name: pcb-design-rules
description: Use when creating or reviewing schematics, PCB layout, footprints, pin-compatible substitutions, stackup/trace-width choices for routing, reference-design adoption, or power sequencing in EDA design files. Do not trigger for running or reviewing EM/field simulations (use pcb-simulation) or for pure component sourcing (use component-selection-rules).
---

# PCB / 硬件设计规则

适用于原理图和 Layout 设计。仿真按 `pcb-simulation`，料号的生命周期、价格、二供按 `component-selection-rules`。

删减器件以节省板面时，按[删件并网与已有走线保护](references/lceda-pro-routing.md#删件并网与已有走线保护)核对实际移除的焊盘、保留的网络约束和受影响的铜。

嘉立创 EDA 专业版的 PCB 摆件、局部改线、自动布线或制造输出审查，按任务阶段读取[布局布线与验证](references/lceda-pro-routing.md)。仅摆件时做到关键路径可布性检查；有布线或投板任务时再进入相应阶段。

## 1. 引脚兼容不等于可以直接替换

建议替代料前，逐项核对电气参数：

- 阈值电压 Vth / Vgs(th)；
- 导通电阻 Rds(on)；
- 带宽 BW / 增益带宽积 GBW；
- 共模抑制比 CMRR / 电源抑制比 PSRR；
- 失调和噪声；
- I/O 电压范围；
- ESD 等级；
- 工作温度范围；
- 封装热阻 θJA。

## 2. 封装和引脚定义至少两份资料对照

对照的两份资料：

- 原厂 datasheet 的机械图；
- 一个权威库（Ultra Librarian、SnapEDA，或原厂提供的 STEP 模型）。

重点核对：

- pin1 朝向；
- 引脚间距 pitch；
- 中心热焊盘（是否要接 GND，会不会把芯片顶起）；
- NC 引脚（有的"NC"其实是内部测试点，不能接地）。

## 3. 阻抗线宽用层叠计算，不凭经验值

50 Ω 单端、90 Ω USB、100 Ω 差分等目标阻抗，用以下工具或资料按实际层叠计算：

- Polar SI9000；
- Saturn PCB Toolkit；
- 板厂提供的层叠表或计算表。

凭印象给的线宽常有约 ±20% 的偏差。低速信号可以容忍，高速信号必须计算。

## 4. 参考设计看原厂完整文档

datasheet 末尾的"Typical Application"示意图常常缺以下内容：

- 去耦电容的布局；
- 保护元件；
- 补偿网络；
- 软启动设置；
- 测试点。

要以原厂的完整资料为准：Application Note、EVM 原理图、带 Layout 建议的 Reference Design。

## 5. 电源时序按规格书实现

多电源轨器件（FPGA、SoC、Codec、Modem）按 datasheet 的上电时序表实现，包括：

- 各电源轨的上电顺序；
- 上一轨起来后多久才允许下一轨上电；
- 下电时的顺序；
- POR 阈值。

需要时用专门的电源时序芯片（如 TPS22810、LTC2937）。

---

**版本**：2026-05-13 从 ~/.claude/CLAUDE.md 附录 D.2 抽出；2026-11-03 收窄触发范围，生命周期一节并入 component-selection-rules。
