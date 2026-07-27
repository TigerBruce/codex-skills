---
name: pcb-design-rules
description: PCB / 原理图 / 硬件设计规则集。Use when working with PCB design, schematic, footprint cross-check, pin compatible 替代料, 阻抗 / 高频走线 / layer stackup, reference design, lifecycle status (NRND / EOL), 电源时序 / power sequencing. 处理 .sch / .pcb / .kicad_pcb / .step / footprint library / Altium / EasyEDA / 嘉立创原理图时触发。
---

# PCB / 硬件设计规则

进入 PCB 设计 / 硬件原理图场景时遵守下面 6 条。

## 1. "Pin compatible" ≠ "Drop-in replacement"

建议替代料前必须**逐项核对电气参数**：

- 阈值电压 Vth / Vgs(th)
- 导通电阻 Rds(on)
- 带宽 BW / 增益带宽积 GBW
- 共模抑制 CMRR / 电源抑制 PSRR
- 输入失调 / 噪声
- I/O 电压范围 Vio
- ESD 等级
- 工作温度范围
- 封装散热（Pkg θJA）

引脚一样**不代表**电气特性兼容。一个参数不对都可能让"看起来能用"变成"上电就坏"。

## 2. AI 给的 footprint / 引脚定义必须 cross-check

至少两份资料对照：

- 原厂 **datasheet 机械图**（带 pin1 朝向标记和 pitch / pad 尺寸）
- 至少一个**权威库**（Ultra Librarian / SnapEDA / 原厂提供的 STEP 模型）

特别核对：
- **pin1 朝向**（机械图 vs 实际焊接方向）
- **pitch**（引脚间距，0.5 mm vs 0.65 mm vs 1.27 mm）
- **热焊盘**（中心 thermal pad 是否需要焊到 GND，会不会顶起芯片）
- **NC 引脚**（标"NC"的引脚是真不连还是悬空，有些"NC"实际是内部测试点不能接地）

## 3. 阻抗 / 高频走线参数不凭"经验值"给

50Ω 单端 / 90Ω USB / 100Ω 差分（以太网/HDMI）必须用 **layer stackup 计算**：

- Polar SI9000（专业工具）
- Saturn PCB Toolkit（免费）
- 原厂提供的层叠表 / 计算电子表格

AI 凭印象给的"线宽 W mil"通常偏差 ±20%，**对 USB 3.0 / PCIe / DDR / SerDes 级速率会显著误码**。低速信号（< 100 Mbps）可以容忍，高速信号必须算。

## 4. 生命周期状态必须实时查

每个料号都要查当前 **lifecycle status**：

- Active：在产，可量产
- NRND（Not Recommended for New Designs）：还在卖但官方不建议新设计用
- Obsolete / EOL（End of Life）：停产，库存清完就没了
- LTB（Last Time Buy）：宣布停产，最后采购窗口
- Preview / Preliminary：还没量产或文档未定稿

AI 训练数据里的"Active"**现在可能已经 NRND**。量产 BOM 关键料必须**实时查原厂 product status 页**，不允许凭训练数据答。

## 5. 参考设计要核对原厂 Reference Design 文档

不是只看 datasheet 末尾的"Typical Application"示意图——那个常常缺关键的：

- 去耦电容布局（多大值 / 几颗 / 怎么放）
- 保护元件（TVS / ESD / 反向保护二极管）
- 反馈补偿（DC-DC 的 Type II / III 补偿网络）
- 启动电阻 / 软启动时序
- 测试点配置

要看的是原厂的：
- Application Note（AN-xxx）
- EVM / EVB 原理图
- Reference Design 完整文档（含 PCB layout 推荐）

## 6. 电源时序 / 上电顺序按规格书表 1:1 实现

多电源轨器件（FPGA / SoC / Codec / Modem）的上电时序错了会：

- 锁死（reset 进不去）
- 长期可靠性下降（漏电流大、IO 退化）
- 静默损坏（看着能跑但内部已经损伤）

AI 容易简化成"加个 LDO 就行"——**不行**。必须按 datasheet 的 power sequencing 表精确实现：

- 哪个轨先起来
- 起来后多久允许下一轨
- 关电时反向顺序
- 多电压门限（POR 阈值）

需要时用专门的 power sequencer IC（如 TI TPS22810 / LTC2937）。

---

**版本**：2026-05-13，从 ~/.claude/CLAUDE.md 附录 D.2 抽出独立 skill
