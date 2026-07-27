---
name: simulation-rules
description: SPICE / IBIS / 原理验证 / 信号完整性仿真规则集。Use when running SPICE / LTSpice / TINA / PSpice simulation, IBIS modeling, signal integrity (SI), power integrity (PI), corner analysis, Monte Carlo, transient / AC / DC sweep, 收敛问题, 寄生参数建模, 仿真 vs 实测对比. 处理 .asc / .ibis / .ibs / .lib / .cir / .sub / .raw 文件时触发。
---

# 仿真 / 原理验证规则

进入电路仿真场景（SPICE / IBIS / SI / PI）时遵守下面 5 条。

## 1. SPICE / IBIS 模型必须从原厂或公认权威下载

**禁止凭参数表自拼模型**——AI 自拼的等效电路在大信号 / 高频段经常严重偏差（动态特性、非线性、温度系数都会缺）。

合规来源：
- 原厂官网的 model library（带版本号 / 日期）
- 公认权威（如 Wuerth Elektronik 的电感模型库、Murata 的电容模型库）
- IBIS-AMI 模型必须含 .ami + .dll/.so + .ibs 三件套，缺一不可

每条模型在仿真文件里**注明来源 URL + 下载日期**，方便后续溯源。

## 2. 仿真结果不能跨工作点 / 跨温度 / 跨工艺角外推

在 25°C / 标称电压 / typical corner 下收敛 **不代表** 在以下条件下能跑：

- -40°C / +85°C / +125°C 极端温度
- Vcc ±10%（电源容差）
- Slow / Fast / Typical 工艺角
- 老化（age）后的参数漂移

AI 容易答"应该差不多"——**不接受**。必须强制跑：
- Corner 分析（slow / typical / fast 全跑一遍）
- Monte Carlo（≥ 500 次，看分布而非单点）
- 温度扫描（-40 → +25 → +85 三个温度点至少）

## 3. 仿真不收敛先查根因，不要直接动 .OPTIONS 硬塞

不收敛**通常意味着**：
- 步长 / 容差设置不合理（GMIN / ABSTOL / RELTOL）
- 初始条件（.IC）不对
- 模型本身缺陷（缺 series resistance、不收敛的非线性段）
- **非物理回路**（理想电压源串联、理想电流源并联、瞬态阶跃过陡）

正确做法：先排查上面 4 类原因，找到根因再调。

**错误做法**：让 AI 直接动 `.OPTIONS RELTOL=0.01 ABSTOL=1u VNTOL=1m` 硬塞收敛——**掩盖问题**，会让你以为电路工作正常但实际仿真精度已经垮了，上板测出来又对不上。

## 4. 寄生参数必须建模

理想元件给的结论**必须打折看**。需要建模的寄生：

- **PCB 走线电感**：约 1 nH / mm（短走线影响小，电源滤波回路、复位线、晶振线必算）
- **电容 ESR / ESL**：陶瓷电容 ESR 几 mΩ - 几十 mΩ，ESL 0.5-3 nH（取决于封装）
- **电感 DCR / SRF**：直流电阻 DCR 影响损耗，自谐振频率 SRF 决定高频失效点
- **变压器漏感**：典型 1-5% 主电感
- **运放 GBW**：有限带宽-增益积导致高频补偿响应不对
- **二极管反向恢复时间 Trr**：开关速度限制

仿真要在原理图里**显式画出**这些寄生（最好做成 subcircuit），不要靠 SPICE 默认。

## 5. 仿真结果必须用实物测量对照

仿真 ≠ 现实。每个关键结论都要用实测验证。

仿真和实测**差异超过预期时**（如波形幅度差 > 20% / 频率差 > 5%）：

- **首先反查模型**（最常见原因：模型不准 / 参数缺失 / 温度不对）
- 然后查 PCB 寄生（仿真没建模的实际存在）
- **不要立刻怀疑测量**——除非：
  - 探头带宽不够（用 100 MHz 探头测 1 GHz 信号）
  - 接地环路引入耦合（探头地线长 → 寄生电感大）
  - 共模注入（差分信号用单端探头）

测量方法本身的局限性是已知项，先排其他原因。

---

**版本**：2026-05-13，从 ~/.claude/CLAUDE.md 附录 D.3 抽出独立 skill
