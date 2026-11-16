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
| U2 | **用户确认门槛**：新建或修改工程后，保存工程，导出实际图片并给出工程路径供用户检查（代理自己不打开图形界面，见 U9），拿到对这个版本的明确确认后，才能开始网格、求解或扫频。项目走专家审批队列时（如 `NRF54_FRONTEND_LOCAL_R1/EXPERT_HANDOFF/00_指令队列.md`），用户已放行的队列条目，就是对该条目版本和范围的确认，截图照常附在报告里。模型或工况范围变了，要重新确认；同一范围内的自适应轮次和扫频不逐轮询问 | 用户 2026-10-05；2026-11-03 补充队列 |
| U3 | 正式匹配电路一律用精确料号的厂商官方模型或 S 参数。先查统一库；缺的直接从厂商官网或官方模型工具下载，登记来源和日期，不需要先问；官网取不到（要登录、没有精确料号）时，列出清单请用户提供。详见[官方射频模型](references/official-rf-models.md) | 用户要求 |
| U4 | 建立或替换虚拟匹配器件前，按完整料号查原厂尺寸图。分清寄生由 EM 承担还是由电路承担。详见[逐料号尺寸](references/local-matching-coupon-lessons.md#逐料号尺寸与模型归属) | 用户 2026-10-31 |
| U5 | 新投板、返单或订单变更时，主动问本次的过孔处理方式，不沿用上次的订单。详见[过孔工艺主动确认](references/model-and-solver.md#过孔工艺主动确认) | 用户 2026-10-05 |
| U6 | 焊锡默认按每个 PCB 焊盘的真实轮廓建整片等厚层。涉及焊接时，主动问是否建焊锡模型（可选 SAC305、0.1 mm 或指定高度） | 用户偏好 |
| U7 | **天线匹配任务**：交付拓扑、位号、数值、精确料号、频段和工况，直接报告效率并评价现有网络和候选。分清裸天线辐射效率、系统辐射效率和系统总效率，先冻结参考面和目标函数 | 用户 2026-10-29 |
| U8 | **四问复盘只在阶段收尾和最终交付时写**，写法以 `task-context-first` 技能第 4 节为准（唯一定义处）；中间交审只列"未闭环事项"。射频效率相关的补充见[效率与可信度复盘](references/rf-antenna-validation.md#效率优化与可信度复盘) | 用户 2026-10-29；2026-11-03 收窄 |
| U9 | **非图形运行，不控制屏幕**：AEDT 默认非图形运行（`-ng`），用日志、原生 API 和本地轻量脚本看进度。不打开图形界面，不用 Computer Use 或其他屏幕控制工具；只有用户当轮明确要求时才用。工具报告"用户要求停止"而停下的任务，不问用户不恢复。进度通知的做法见[事件通知](references/hfss-automation-and-performance.md#完成事件通知与低开销兜底) | 用户 2026-10-29；2026-11-07 事故后收紧 |
| U10 | **快速路线每块板都要重新验证**：快速路线是把器件改成端口、再用电路外接料值，它的系统误差随几何变化很大。例如官方参考板带内电抗偏差约 2.4 Ω，相当于约 160 pH；旧 1.2 mm 本板只有 14.29 pH。规则：<br>① 每块新板或新几何，先在同一网格上与全 RLC 对照，通过后才能用快速路线；<br>② 旧板的误差界和修正量不得搬到别的板；<br>③ 谐波频点、容差门槛这类差值很小的量，快速路线的误差可能比要分辨的量还大（官方板 7.32 GHz 即是如此），用全 RLC 直接求解 | 用户 2026-11-03 |
| U11 | **加工不出来的东西不进模型**：任何材料（铜、塑料、金属、介质）的布尔残片、微米级碎面碎边，都不建模。整块残片直接删，不用问；正常实体上的碎面要修，不是删实体。ODB 原始设计里真实存在却窄于板厂能力的铜不删，报告用户。详见[几何洁净门禁](references/geometry-cleanliness-gate.md) | 用户 2026-11-06 |

## 2. 项目批准参数（登记在各项目审批里，不跨项目套用）

开始重型计算前，在准备报告中写出本项目采用的值和批准文件。没有批准值的项目，下表的默认值只作起点，要说明理由。

| 项 | 默认起点 | NRF54 项目批准值（2026-11-03） |
|---|---|---|
| 圆弧离散 | 离散**设置**不要细于实际需要：GHz 频段 PCB 约 1 µm 弦高即可，不设纳米级。**验收**看实际几何偏差：普通轮廓 ≤ 1 µm、面积差 ≤ 1%；接触边、狭缝、端口边等关键位置，按审批另定保真要求 | 同左 |
| 面数 | 单个实体约 ≤ 1.5 万面；全模型 ≤ 已验收同类模型的 1.5 倍；超出先说明原因 | 同左 |
| 网格方法 | 正式模型与已验收的参考模型一致，差异登记进方法一致性清单。项目批准时，诊断副本可以手动指定网格器来查成网失败的原因，结果不用于定值和报数 | 正式模型：Auto。诊断副本：可指定 TAU 或 Classic，放在 `diag_*` 目录（H4，2026-11-11） |
| 斜面 | 网格诊断报告斜面或"不适合 Phi"时，先判断来源：源 CAD 本应竖直、转换后才出现的倾斜，按源 CAD 修直；**设计本来就有的斜面保留**，改用能处理它的网格方法或交审 | 同左 |
| 网格阶段停滞 | 报警条件：私有内存逐字节不变，并且日志和临时目录都没有新输出。报警后先按[停滞诊断](references/hfss-meshing-cost-and-stall.md)取证。这个条件只说明没有可见进展，不能单独证明死循环 | **仅网格阶段**：连续 60 分钟满足报警条件，就用原生方式停止并交审。场求解阶段不按时间取消，按该任务协议处理 |

## 3. 程序检查（每次 GenerateMesh / Analyze 前必须执行）

**怎么运行脚本：** 脚本在 `C:\Users\Administrator\.codex\skills\pcb-simulation\scripts\`，只用标准库。下面命令里的 `python` 指任何能用的 Python 3.10 以上版本。本机 PATH 上的 `python` 可能是微软商店的空壳，报"Python was not found"时，改用 `C:\Users\Administrator\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe`，或项目登记的解释器。

1. **审计**：
   ```
   python -I scripts/aedt_preflight_audit.py 候选.aedt --setup <要运行的Setup> --reference <已验收同类模型.aedt> [--g3derr <上次网格诊断>] [--expect-vias N] --out preflight.json
   ```
   - 结果为 FAIL 就不提交。
   - 关键数据读不到、Setup 不存在、没有参考模型又没有写明理由，一律判 FAIL。
   - 第 2 节的项目值用参数传入（`--via-sides`、`--max-body-faces`、`--max-face-ratio`、`--max-iterative-residual`），并在报告中写明批准文件。
   - 工程里有多个 HFSS 设计时，必须用 `--design` 指定要跑的那个。
   - 已证明不是过孔的实体（例如带孔铜片）用 `--not-via` 列出，并在报告里说明依据。
   - 没有参考模型时，用 `--no-reference-reason <理由>` 写明原因；参考工程里有多个设计时，用 `--reference-design` 指定。
   - 项目批准了求解器类型时，加 `--expect-solver <Iterative 或 Direct>`。
   - 诊断副本手动指定了网格器时，加 `--diagnostic-mesh-method <方法> --diagnostic-reason <原因>`，两个参数必须一起给。正式模型不用这两个参数。
   - **适用范围**：只适用于原生 HFSS 工程。SIwave、3D Layout、Q3D 等按第 6 条的人工清单检查。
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
   - C9（源铜轮廓比对）和 C10（铜连通性）不在这个审计器里，是各项目自己的脚本，做法见第 4 条。范例在 `E:\ANSYS_Project\RF\CAT_COLLAR_SIM_R2\scripts\` 下的 `*_c9_*.py` 和 `*_c10_*.py`。
4. **源铜轮廓门禁（手工重画铜必做）**：配置审计 PASS 不代表几何正确。凡手工重画的铜，保存后从原生工程导出实际轮廓，逐网络、逐层与源 ODB 比较异或面积和最大边界偏差；同时核对焊盘、地边、缺口及端口落点。仅允许项目明确批准、逐处列明位置和理由的简化，清单外差异不得当作简化放过。容差取项目批准值；官方组件接触区去重单列范围、面积和不可读项。用一个真实错误版本验证门禁必须 FAIL，合格版本必须通过。证据绑定源 ODB、候选工程和脚本哈希；任何几何改动后重审。这项检查叫 C9，由项目脚本完成，独立于 C0–C8 审计器；不要为了让它通过去改审计器的判据。删除或修改铜之后，再跑 C10 连通性检查，确认没有删掉唯一的电气连接。
5. **几何洁净门禁（每次布尔运算后、每次 GenerateMesh 前必做）**：ValidateDesign、C0–C10 都不查残片，全部 PASS 的模型照样可能成不了网。回读全部对象（所有材料，不只改动过的）的面和边，运行 `python -I scripts/aedt_sliver_check.py --readback <回读.json> --plan <铜plan.json> --min-body-width-um <板厂线宽> --out sliver.json`，返回非 0 就不提交。删除、保留、修复的判断和成网失败的查法见[几何洁净门禁](references/geometry-cleanliness-gate.md)。这个脚本独立于 C0–C8 审计器，不改审计器。
6. **脚本覆盖不了的项**，按[数值化预检清单](references/hfss-meshing-cost-and-stall.md#重型计算提交前的数值化预检)人工补查：端口和参考面、RLC 取值、材料回读、空气盒留边、层叠。
   - **器件细节与 IE 预检**：带 µm 级细节的器件模型不用 FE-BI、不放大单一网格域；IE 求解关闭波长加密（`DoLambdaRefine False`）。
   - **整猫两步链接预检**：本路线的目标须为纯 IE（Hybrid Modal Network、阻抗体及 IE Hybrid Region，无 FEM 区）；源 Edit Sources 改变后，先 `ClearLinkedData()` 再更新目标。未核实目标类型或缓存刷新，不提交目标求解。
   - **重网格与融合预检**：扫描猫重网格化后，除已有几何洁净检查外，还核封闭性、非流形边和孤岛；导入实体数不符就退回准备。宣称 Mesh Fusion 独立成网前，必须在 profile 中看到分组件网格记录，不能只看开关或 API 返回。
   - **求解属性预检**：小模型不得使用真空 Solve Inside=False 或 PEC SolveInside=True 的非法组合。
   - **诊断例外与连通性补查**：g3derr 的实体按 ID 回查名称、材料；豁免只覆盖获批的模型 SHA 和具体 fid/bid，不跳过整项诊断。简化铜的连通性同时查共边、点接触并对照网表，不能只查面积相交。
   - **准备输入预检**：交给 `s3m_case.py` 的配置 JSON 必须为无 BOM UTF-8 且可解析；改动 `proof.json` 绑定脚本前核对等待中的案例，旧案例须重新 prepare 后才能使用新版。具体反例见[猫项圈踩坑](references/cat-collar-pitfalls.md)。
   - **对照改动预检（11-14）**：删改器件部件的对照沿用 N1c 小域，不回到大空气盒；改距离时近区猫和 N2 远猫同一刚体位移；挪动任何部件后，重测全部邻近导体间隙和接触集合，确认只变了目标量才可归因；按网络取面用 ODB 元数据和原生 ID，不凭网络名；磁珠等集总件用官方 S2P 逐频点换算，并在功率账本中单列。匹配选值按多距离 × 多频点平均效率，不按单一距离。详见[猫项圈踩坑](references/cat-collar-pitfalls.md) 2026-11-14 补充。
   - **补铜与加密预检（GF）**：改板上铜后，prepare 后立即跑 warning gate；加密先单独验收第一组，再批量其余组。详见[GF 补铜与加密经验](references/cat-collar-pitfalls.md#2026-11-16-补充gf-器件下方铺地对照加密一轮)。
7. **新错误入库**：
   - 能自动检查的，加检查项，并在 `scripts/tests/test_preflight.py` 加两个用例：出错模型必须 FAIL，合格模型必须 PASS。
   - 不能自动检查的，加进上面第 6 条的人工清单。
   - 案例经过写进经验记录。
   - 修改脚本后，必须跑通全部回归测试。

## 4. 工作顺序

1. 从项目入口确认输入身份、端口和端点、实际问题、已有结果和有效修订。
2. 冻结配置和验收口径。涉及导入或转换时，对照源包→EDB→求解几何，逐层回读层叠、开窗、孔和焊盘。导入"成功返回"不算验收。
3. 在独立副本中修改，保存重开后回读，然后执行第 3 节。已有结果能回答问题时，先复核，不重复求解。
4. 物理适用性、数值收敛、指标、制造和实测分开判断。一项通过不抵消另一项失败。门槛不从旧项目继承，也不为了通过而临时放宽。
5. 结论定位到网名、端点、层、坐标或工况。
6. 交付前立即清理本任务中已被替代、没有依赖的旧副本（用户要求，不需要再问），详见[版本替代与文件清理](references/evidence-and-maintenance.md#版本替代与文件清理)。原始输入、有效工程、基线和失败证据保留。

读大型 JSON、网格或日志时，先查键和数组长度，再定向摘取，不要整段展开。

## 5. 按问题读取参考（只读与当前问题相关的）

| 情况 | 读 |
|---|---|
| 布尔运算之后、成网失败、TAU 和 Classic 都失败、微米级碎面 | [几何洁净门禁](references/geometry-cleanliness-gate.md)（先读这个，再猜原因） |
| 扫描猫/STL、器件大域与 FE-BI 失败、两步近场链接、S3m 脚本链和报数 | [猫项圈踩坑与有效做法](references/cat-collar-pitfalls.md) |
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
