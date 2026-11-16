---
name: simulation-rules
description: Use when running or reviewing circuit-level simulations — SPICE, IBIS/IBIS-AMI, circuit-level SI/PI, corner, Monte Carlo, or transient/AC/DC analysis — including convergence and simulation-versus-measurement comparison. Do not trigger for Ansys/HFSS/SIwave/Q3D/Maxwell/Icepak field solvers (use pcb-simulation, maxwell-simulation or thermal-simulation) or for informal hand calculations.
---

# 电路仿真规则（SPICE / IBIS / 电路级 SI、PI）

适用于电路级仿真。电磁场仿真（HFSS、SIwave、Q3D、Maxwell、Icepak）按对应技能执行，不套用本文件。项目已有的判据和预算优先于本文件。

## 1. 模型用原厂或公认权威来源

- 不凭参数表自拼等效模型：自拼模型在大信号和高频下常常偏差很大。
- 来源：原厂模型库（带版本号或日期），或公认的权威库（如 Würth 电感库、Murata 电容库）。
- IBIS-AMI 需要 `.ami`、`.dll/.so`、`.ibs` 三件齐全。
- 在仿真文件里注明每个模型的来源 URL 和下载日期。
- 缺模型时，直接从厂商官网下载并登记来源；官网取不到（要登录、没有精确料号）时问用户。不从第三方转载处下载。

## 2. 结论只在仿真过的工况内成立

标称条件（25 °C、标称电压、typical 工艺角）下的结果，不能直接推广到极端温度、电源容差、工艺角或老化后的情况。

- 结论要用于这些工况时，按需要补跑：工艺角（slow / typical / fast）、温度点（如 −40 / 25 / 85 °C）、Monte Carlo。
- 次数和范围按项目要求定；项目没规定时，说明所选次数的理由（Monte Carlo 通常要几百次才能看分布）。
- 没有跑的工况，在结论里写明"未覆盖"。

## 3. 不收敛先找根因

常见原因：步长和容差设置（GMIN / ABSTOL / RELTOL）、初始条件（.IC）、模型缺陷、非物理回路（理想电压源串联、理想电流源并联、过陡的阶跃）。

先排查这几类原因，再调整设置。不要直接放宽 `.OPTIONS` 硬凑收敛：那样会掩盖精度问题。

## 4. 寄生参数要建模

理想元件得出的结论要打折看。按需要显式建模（最好做成 subcircuit）：

- 走线电感（约 1 nH/mm）；
- 电容 ESR / ESL；
- 电感 DCR / SRF；
- 变压器漏感；
- 运放 GBW；
- 二极管反向恢复时间 Trr。

## 5. 与实测对照

- 有实测数据时，关键结论要和实测对照。没有实测时，结论标为"仅仿真"，写明下一步最有判别力的测量。
- 仿真和实测差异超出预期（例如幅度差超过 20%、频率差超过 5%）时，按这个顺序查：模型 → 未建模的 PCB 寄生 → 测量方法（探头带宽、地线环路、共模注入）。

---

**版本**：2026-05-13 从 ~/.claude/CLAUDE.md 附录 D.3 抽出；2026-11-03 收窄触发范围（排除场求解器），"必须全跑"改为按结论用途补跑。
