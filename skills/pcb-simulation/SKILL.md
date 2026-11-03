---
name: pcb-simulation
description: Run, resume, review, or document PCB simulations in Ansys SIwave, HFSS 3D Layout, native HFSS PCB-antenna assemblies, Q2D/Q3D, and associated PCB DCIR/Icepak workflows. Covers CAD import/export fidelity, impedance, crosstalk, timing, field plots, and reusable failure lessons. Not for generic PCB layout or impedance explanations, standalone SPICE, or Maxwell magnetic simulations.
---

# PCB 仿真与结果审查

目标：把实际 PCB、原生求解配置和接收端指标连起来，交付可以打开、可以复核、能指导设计的结果。用户当前的范围和授权优先。

本技能分四层：

| 层 | 内容 | 怎么变更 |
|---|---|---|
| 一、长期用户规则 | 第 1 节 | 只有用户能改 |
| 二、项目批准参数 | 第 2 节；数值归属各项目 | 按项目审批登记，不当作通用物理标准 |
| 三、程序检查 | 第 3 节；`scripts/aedt_preflight_audit.py` 和回归测试 | 新错误补进检查项和测试，不往本文件堆条文 |
| 四、历史案例证据 | 参考文件和[案例档案](references/archive/case-records.md) | 只追加，追溯时读 |

> 2026-11-03 专家整理（v2，用户确认）。整理前的原文在 `C:\Users\Administrator\.codex\skills_backup_20261103_before_expert_review\`。

## 1. 长期用户规则

| # | 规则 | 来源 |
|---|---|---|
| U1 | **过孔默认 16 边**：孔壁、孔芯、孔腔和盖帽一起改，保持同心、无缝隙。当前任务另行指定时，按指定边数。不继承导出器的 32 边默认值。已验收的旧结果不回头重做 | 用户 2026-10-05、2026-11-03 |
| U2 | **用户确认门槛**：新建或修改工程后，保存并打开原生工程或实际图片供用户检查，拿到对这个版本的明确确认后，才能开始网格、求解或扫频。项目走专家审批队列时（如 `NRF54_FRONTEND_LOCAL_R1/EXPERT_HANDOFF/00_指令队列.md`），用户已放行的队列条目，就是对该条目版本和范围的确认，截图照常附在报告里。模型或工况范围变了，要重新确认；同一范围内的自适应轮次和扫频不逐轮询问 | 用户 2026-10-05；2026-11-03 补充队列 |
| U3 | 正式匹配电路一律用精确料号的厂商官方模型或 S 参数。先查统一库，缺的从官方获取，取不到就让用户下载。详见[官方射频模型](references/official-rf-models.md) | 用户要求 |
| U4 | 建立或替换虚拟匹配器件前，按完整料号查原厂尺寸图。分清寄生由 EM 承担还是由电路承担。详见[逐料号尺寸](references/local-matching-coupon-lessons.md#逐料号尺寸与模型归属) | 用户 2026-10-31 |
| U5 | 新投板、返单或订单变更时，主动问本次的过孔处理方式，不沿用上次的订单。详见[过孔工艺主动确认](references/model-and-solver.md#过孔工艺主动确认) | 用户 2026-10-05 |
| U6 | 焊锡默认按每个 PCB 焊盘的真实轮廓建整片等厚层。涉及焊接时，主动问是否建焊锡模型（可选 SAC305、0.1 mm 或指定高度） | 用户偏好 |
| U7 | **天线匹配任务**：交付拓扑、位号、数值、精确料号、频段和工况，直接报告效率并评价现有网络和候选。分清裸天线辐射效率、系统辐射效率和系统总效率，先冻结参考面和目标函数 | 用户 2026-10-29 |
| U8 | **四问复盘只在阶段收尾和最终交付时写**：专家还会补做什么、从哪些原始配置核查、用了什么方法和工具、有什么独立证据，合计约 15 行。中间交审只列"未闭环事项"。详见[效率与可信度复盘](references/rf-antenna-validation.md#效率优化与可信度复盘) | 用户 2026-10-29；2026-11-03 收窄 |
| U9 | **求解等待**：默认用日志、原生 API 和本地轻量脚本看进度，不持续读取界面。需要原生诊断、查看进度窗口，或用户要求截图时，可以用界面和 Computer Use。详见[事件通知](references/hfss-automation-and-performance.md#完成事件通知与低开销兜底) | 用户 2026-10-29 |

## 2. 项目批准参数（登记在各项目审批里，不跨项目套用）

开始重型计算前，在准备报告中写出本项目采用的值和批准文件。没有批准值的项目，下表的默认值只作起点，要说明理由。

| 项 | 默认起点 | NRF54 项目批准值（2026-11-03） |
|---|---|---|
| 圆弧离散 | 离散**设置**不要细于实际需要：GHz 频段 PCB 约 1 µm 弦高即可，不设纳米级。**验收**看实际几何偏差：普通轮廓 ≤ 1 µm、面积差 ≤ 1%；接触边、狭缝、端口边等关键位置，按审批另定保真要求 | 同左 |
| 面数 | 单个实体约 ≤ 1.5 万面；全模型 ≤ 已验收同类模型的 1.5 倍；超出先说明原因 | 同左 |
| 网格方法 | 与已验收的参考模型一致，差异登记进方法一致性清单 | 参考模型为 Auto |
| 斜面 | 网格诊断报告斜面或"不适合 Phi"时，先判断来源：源 CAD 本应竖直、转换后才出现的倾斜，按源 CAD 修直；**设计本来就有的斜面保留**，改用能处理它的网格方法或交审 | 同左 |
| 网格阶段停滞 | 报警条件：私有内存逐字节不变，并且日志和临时目录都没有新输出。报警后先按[停滞诊断](references/hfss-meshing-cost-and-stall.md)取证。这个条件只说明没有可见进展，不能单独证明死循环 | **仅网格阶段**：连续 60 分钟满足报警条件，就用原生方式停止并交审。场求解阶段不按时间取消，按该任务协议处理 |

## 3. 程序检查（每次 GenerateMesh / Analyze 前必须执行）

1. **审计**：
   ```
   python -I scripts/aedt_preflight_audit.py 候选.aedt --setup <要运行的Setup> --reference <已验收同类模型.aedt> [--g3derr <上次网格诊断>] [--expect-vias N] --out preflight.json
   ```
   - 结果为 FAIL 就不提交。
   - 关键数据读不到、Setup 不存在、没有参考模型又没有写明理由，一律判 FAIL。
   - 第 2 节的项目值用参数传入（`--via-sides`、`--max-body-faces`、`--max-face-ratio`、`--max-iterative-residual`），并在报告中写明批准文件。
   - 工程里有多个 HFSS 设计时，必须用 `--design` 指定要跑的那个。
   - 已证明不是过孔的实体（例如带孔铜片）用 `--not-via` 列出，并在报告里说明依据。
   - **适用范围**：只适用于原生 HFSS 工程。SIwave、3D Layout、Q3D 等按第 4 条的人工清单检查。
2. **提交前门禁**：启动控制程序在调用 GenerateMesh / Analyze 之前，必须执行
   ```
   python -I scripts/aedt_preflight_audit.py 候选.aedt --setup <Setup> [--design <Design>] --gate preflight.json --manual-checks manual_checks.json
   ```
   返回非 0 就拒绝提交。门禁核对以下各项：
   - 报告结果为 PASS；
   - 工程文件哈希没变；
   - Design、Setup 和脚本版本都一致；
   - 人工清单绑定的是同一份文件，并且 5 项（端口和参考面、RLC 取值、材料回读、层叠、空气盒留边）都已勾选完成、附有证据。

   提交前要先在 AEDT 中保存，再审计磁盘上的文件。审计之后工程又被修改的，必须重新审计。新建、续算、批处理和失败恢复，都要经过同一个门禁。
3. **脚本覆盖**：
   - C0：文件可读、Setup 绑定；
   - C1：过孔边数必须等于要求值。过孔按名字识别，同时检查"像过孔但名字不像"的管状体，可选核对过孔数量；
   - C2、C3：面数；
   - C4、C5：网格方法和网格设置；
   - C6：斜面；
   - C7：开放边界是否存在。空气盒留边由人工按参考规则判断；
   - C8：迭代残差。
4. **脚本覆盖不了的项**，按[数值化预检清单](references/hfss-meshing-cost-and-stall.md#重型计算提交前的数值化预检)人工补查：端口和参考面、RLC 取值、材料回读、空气盒留边、层叠。
5. **新错误入库**：
   - 能自动检查的，加检查项，并在 `scripts/tests/test_preflight.py` 加两个用例：出错模型必须 FAIL，合格模型必须 PASS。
   - 不能自动检查的，加进上面第 4 条的人工清单。
   - 案例经过写进经验记录。
   - 修改脚本后，必须跑通全部回归测试。

## 4. 工作顺序

1. 从项目入口确认输入身份、端口和端点、实际问题、已有结果和有效修订。
2. 冻结配置和验收口径。涉及导入或转换时，对照源包→EDB→求解几何，逐层回读层叠、开窗、孔和焊盘。导入"成功返回"不算验收。
3. 在独立副本中修改，保存重开后回读，然后执行第 3 节。已有结果能回答问题时，先复核，不重复求解。
4. 物理适用性、数值收敛、指标、制造和实测分开判断。一项通过不抵消另一项失败。门槛不从旧项目继承，也不为了通过而临时放宽。
5. 结论定位到网名、端点、层、坐标或工况。
6. 交付前清理本任务中已被替代、没有依赖的旧副本，详见[版本替代与文件清理](references/evidence-and-maintenance.md#版本替代与文件清理)。原始输入、有效工程、基线和失败证据保留。

读大型 JSON、网格或日志时，先查键和数组长度，再定向摘取，不要整段展开。

## 5. 按问题读取参考（只读与当前问题相关的）

| 情况 | 读 |
|---|---|
| 新建或转换模型、初网格耗时长或停滞 | [初网格成本与停滞](references/hfss-meshing-cost-and-stall.md) |
| 导入、叠层、孔、裁切、组件位置、端口、续算和 API 异常 | [建模与原生求解](references/model-and-solver.md) |
| 孔壁铜厚、填孔、制造参数进入导入流程 | [钻孔与孔壁](references/model-and-solver.md#钻孔孔壁与板层铜厚)；[制造参数进入导入](references/model-and-solver.md#制造参数进入导入流程) |
| 嘉立创叠构和材料 | [制造参数与版本](references/jlc-manufacturing-versioning.md) |
| ODB++、IPC 导入，板框或阻焊开窗丢失，转原生 HFSS | [ODB++ 导入与三维导出](references/odb-import-and-export.md) |
| 原生 HFSS 交叠、轮廓、端口警告，提交前放行 | [分阶段放行与警告闭环](references/hfss-preflight-and-warning-gates.md) |
| 集总端口新建或修改、异常功率 | [集总端口接触验收](references/lumped-port-contact-validation.md) |
| 天线匹配、效率、空气盒、频段和端口确认 | [射频天线验收](references/rf-antenna-validation.md)（新配置先读其中"频段与端口主动确认"和"空气盒距离与算力"） |
| 局部匹配试件、RLC 与端口加载 | [局部匹配试件](references/local-matching-coupon-lessons.md)；[前级局部 PCB 审计](references/frontend-local-audit.md) |
| 配置读回、setter 重置、性能对照、换求解器、取消统一加密 | [HFSS 配置与性能](references/hfss-automation-and-performance.md) |
| 资源计划、并行 | [会话和资源](references/model-and-solver.md#会话和资源) |
| 表面网格导出 | [原生表面网格导出](references/native-surface-mesh-export.md) |
| S 参数加载、串扰、TDR、时序 | [时域与配置](references/signal-analysis.md) |
| 截面、互感互容、场图 | [截面与场图](references/fields-and-rf.md) |
| DC 压降、温升 | [DC 与热](references/dc-and-thermal.md) |
| 历史案例和证据追溯 | [经验记录](references/hfss-experience-log.md)；[来源与维护](references/evidence-and-maintenance.md)；[案例档案](references/archive/case-records.md) |

## 6. 交付

- 按任务规模交付。简短查证只给证据、结论和下一步。完整交付时列出：原生工程路径、有效 setup 和 sweep、工况表（输入版本、驱动和负载、判据、结果、数值检查、剩余边界）。
- 未知的写"未知"。图要绑定原始数据、单位和处理脚本。
- 报告先写结论和数值，限制条件只写会影响决定的。不要在每段后面重复"不能宣称……""不等于……"。
