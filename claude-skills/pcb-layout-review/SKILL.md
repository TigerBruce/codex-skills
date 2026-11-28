---
name: pcb-layout-review
description: Use when reviewing a routed PCB in LCEDA/EasyEDA Pro (嘉立创EDA专业版) for signal/power integrity before ordering from JLCPCB — 50Ω single-ended and 90Ω USB impedance, RF/antenna feed (CPWG) impedance, reference-plane continuity and return vias, power trace/via current capacity, decoupling/crystal/ESD placement, schematic↔PCB consistency and DRC. Triggers: "检查布线/PCB", "阻抗对不对", "回流过孔", "电源够不够", "DRC", Catoo board reviews.
---

# PCB 布线审查（嘉立创 EDA 专业版 + 嘉立创打样）

先读叠层，再按下面的清单逐项**算**，不要凭肉眼判断。每条结论写清：网络/位号/坐标 → 现状数值 → 阈值 → 改法。

## 0. 环境
- CLI：`C:\Program Files\lceda-pro\lceda-pro.exe`（国内版 `lceda-pro`，国际版 `easyeda-pro`）。PowerShell 必须 `| Out-String` 才能拿到输出；参数 JSON 里双引号写成 `\"`。
- 会话：`lceda-pro session list` 取 sessionId；`invoke --session <id> --code-file x.js --timeout <ms>`。
- 读 PCB 前先 `eda.dmt_EditorControl.openDocument(<pcbUuid>)`；导网表前先打开一个原理图页，否则 `getNetlistFile` 返回空。
- PCB 坐标单位 mil；**`pcb_PrimitivePoured` 填充多边形单位是 10 mil**（要 ×10）；ARC 段格式为 `"ARC", 角度, x, y`。
- 画布创建器件/导线若卡死，改用 `sch_SourcePrimitiveComponent.add` / 源数据接口；画布 `create` 超时后可能稍后才落盘，必须复查防止重复。

## 1. 采集数据（scripts/）
1. `pcb_dump.js` → `pcb_dump.json`：`pcb_Layer.getStackup()`、走线、过孔、铺铜边框、规则区域、焊盘（含网络/坐标/尺寸）、器件。
2. `pcb_poured.js` → `pcb_poured.json`：DRC 规则（铜皮到走线间距）、差分对、**实际铺铜填充**；再导 `pour_map.json`（pour id→net/layer）。
3. `netlist.js` + `analyze.py`：原理图网表；`pcb_audit.js` + `pcb_compare.py`：逐焊盘对比 PCB 与原理图网络、封装、板框。
4. `pcb_si.py <dir> ['{"H":..,"er":..,"t":..}']`：阻抗表、参考平面、回流过孔、RF/USB、电源载流；`pcb_si2.py`：窄电源段落在哪些焊盘、内层覆盖率、去耦/ESD/晶振距离；`pcb_si3.py <dir> <core_mil>`：内层挖空后 RF 参考到更远层时重算。

## 2. 叠层（以实际下单叠层为准，**不要用 EDA 里默认的叠层**）
- 先问/确认下单叠层；EDA 的 `getStackup()` 常是错的（曾出现总厚 0.2mm）。同时提醒用户在 EDA 里改成实际叠层，编辑器自带的阻抗计算才对。
- 嘉立创官方叠层（外 1oz，内 0.5oz，阻抗模型外层铜取 1.6mil）：
  | 叠层 | L1–L2 PP | 芯板 L2–L3 |
  |---|---|---|
  | JLC04121H-3313（1.2mm，**Catoo 实际用**） | 0.0994mm / Er 4.10 | 0.865mm / Er 4.55 |
  | JLC04121H-7628（1.2mm） | 0.2104mm / Er 4.40 | 0.600mm / Er 4.36 |
  | JLC04161H-7628（1.6mm） | 0.2104mm / Er 4.40 | 1.065mm / Er 4.38 |
  | JLC04161H-3313（1.6mm） | 0.0994mm / Er 4.10 | 1.265mm / Er 4.42 |
  | JLC04101H-3313（1.0mm） | 0.0994mm / Er 4.10 | 0.700mm / Er 4.53 |
  | JLC04081H-3313（0.8mm） | 0.0994mm / Er 4.10 | 0.500mm / Er 4.48 |
  按"叠层全名 + 走线层 + 参考层"取 h，不能按总板厚缩放。嘉立创四层最小线宽/线距 0.09mm。
- JLC04121H-3313、顶层参考 L2（阻焊前）：单端 50Ω 微带 ≈ **6.0mil (0.15mm)**；90Ω 差分 5mil 线宽需间距 ≈4.3mil，6mil 需 ≈6.5mil。阻焊使阻抗再降 2–3Ω。

### RF 馈线规则（用户要求，优先于公式）
- **RF 线宽不按阻抗公式反推，按焊盘宽度定**：整条线宽 ≥ 匹配件焊盘宽（0402 焊盘 0.5mm → 线宽 0.5–0.61mm），避免在焊盘处阻抗突变。只在芯片引脚处（S31 ANT 焊盘 0.17mm）做 ≤0.5mm 的短渐变。
- 宽线要 50Ω，靠**挖空近层（槽）+ 顶层共面地间隙**来实现，不靠收窄线宽。乐鑫 S31 参考设计同样如此：挖 L2、参考 L3，50Ω 线宽 0.432mm、两侧间隙 0.127mm。
- **必须先扫描实际挖空几何，再计算**（教训：曾把 1.2mm 宽的 L2/L3 窄槽当成"整片挖空、只参考 L4"，用 CPWG 公式算出需要 0.09mm 间隙，实际只需 0.15mm）。窄槽的槽边离线很近（线下方 0.1mm、侧向 0.3mm），会显著拉低阻抗，**闭式公式算不了**，必须用场求解：
  - `rf_profile.py <dir>`：沿 RF 线逐点横向扫描 TOP/IN1/IN2/BOT 各层到地铜的距离（实际间隙、槽宽、参考层）。
  - `fd2d.py`：二维有限差分准静态场求解（开放边界、阻焊 Er3.8、按嘉立创 3313 叠层），`solve(w, gap_top, slot1_half, slot2_half, mask=True)` 返回 Z0、εeff。已用宽线平行板校验 εeff；窄线相对 Hammerstad 偏高约 5–10%（厚铜边缘），结论按 ±5% 看待。
- Catoo 实测结构（L2、L3 各挖 1.2mm 宽槽，L4 地完整，含阻焊）的场求解结果：
  | 线宽 | 顶层地间隙 0.10 | 0.15 | 0.20 | 0.25 | 0.30mm |
  |---|---|---|---|---|---|
  | 0.54mm | 43Ω | **50Ω** | 55Ω | 59Ω | 62Ω |
  | 0.61mm（间隙 0.267） | | | | 58.6Ω | |
  槽宽 > 1.1mm 后再加宽几乎不变（≈56Ω 封顶）；槽收窄到 0.9mm 会再降约 3Ω。
- 传输线判定（2.4GHz，εeff≈3.3–3.5，λg≈67–69mm；λg/10≈6.8mm，λg/20≈3.4mm）：匹配网络之后到连接器的馈线（本板约 5mm）**按 50Ω 受控传输线做**；ANT 到首个匹配元件（2–3mm）按含寄生的集总处理，但应尽量缩短，仍以 50Ω 为目标；7.2GHz 谐波下 3mm 已约 48°，不能完全忽略。乐鑫 S31 芯片侧调试目标是从 ANT 看入约 **40+j0Ω**，谐波 4.8/7.2GHz 的 S21 < −35dB。
- 乐鑫 S31 芯片侧匹配拓扑为 CLCCL（并联 C – 串联 L – 并联 C – 串联 C – 并联 L），匹配件紧靠 ANT 并呈 Z 字形摆放；缺少两只并联电容之间的串联 L 时，只剩 C38（可改容值）和两侧并联位可调。
- 审查 RF 时检查：①线宽 ≥ 焊盘宽且全程一致，ANT 0.17mm 焊盘处对称短渐变；②用 `rf_profile.py` 读实际槽宽和间隙，用 `fd2d.py` 算阻抗，目标 50Ω ±10%；③给 RF 网络单独设铺铜间距规则；④两侧地过孔中心距约 1.0mm（兼顾 7.2GHz 谐波），孔中心离 RF 铜边 ≥0.30mm（嘉立创过孔到线 0.20mm）；⑤线宽 = 焊盘宽时不需要再做焊盘下局部挖空；J5（IPEX）下方按乐鑫 IPEX 布局图做各层净空；⑥建议做同叠层的直线阻抗测试条（TDR）和 VNA 验证。

## 3. 审查清单与阈值
| 项目 | 判定 |
|---|---|
| 单端阻抗（SPI/I²S/时钟） | 目标 50Ω ±10%；低速 GPIO/I²C 不强求 |
| USB 2.0 全速 | 90Ω 差分 ±15% 即可；对内等长 ≤ 50mil；全程同层、下方完整地；串阻、ESD 靠近连接器（ESD ≤ 3–5mm） |
| RF 馈线（2.4GHz） | 线宽 = 焊盘宽（见上方 RF 规则）；先 `rf_profile.py` 读实际挖空，再 `fd2d.py` 场求解到 50Ω ±10%（不要用 CPWG 公式套窄槽结构）；两侧地过孔中心距约 1.0mm、离线边 ≥0.3mm；匹配件、天线座紧靠；不打孔换层 |
| 参考平面 | 信号下方相邻层必须有完整平面；跨分割、过孔反焊盘排列成"槽"时要标出；底层信号参考 L3 |
| 回流过孔 | 信号过孔 2mm(≈80mil) 内应有地过孔；高速信号 ≤ 1mm |
| 电源线宽 | IPC-2221 外层：I = 0.048·ΔT^0.44·(w·t)^0.725（mil，ΔT=10℃）；区分主电流通路与小电流支路（看两端焊盘） |
| 过孔载流 | 0.3mm 孔保守 0.5A/孔；大电流节点 ≥ 2–4 孔 |
| 开关电源 | SW 节点铜面积小、线宽 ≥ 峰值电流；输入电容紧贴 VIN/GND；电感紧贴 SW |
| 去耦 | 芯片电源脚到 100nF ≤ 2mm(80mil)，到大电容 ≤ 5mm |
| 晶振 | 晶体到 XTAL 脚 ≤ 5mm，走线下方完整地，远离开关节点/RF |
| 一致性 | PCB 与原理图逐焊盘网络一致、器件数一致、无重复位号、器件在板框内；PCB DRC 0 错误 |

## 4. 输出
按 🔴 必改 / 🟠 建议改 / 🟢 达标 分级，每条给数值和具体改法（改到多宽、移到哪里、加几个孔）。能用公式算清的直接给结论；对 RF 等拿不准的，提出导出 ODB++ 做场仿真。

## 5. 公式备注
- 微带：Hammerstad–Jensen（含铜厚修正），误差约 ±3%。
- CPWG：Wadell 椭圆积分近似（`cpwg(w, s, h, er)`），误差约 ±5%。
- 边耦合差分：Zdiff ≈ 2·Z0·(1 − 0.48·e^(−0.96·s/h))，粗估用，精确值以嘉立创阻抗计算器为准。
