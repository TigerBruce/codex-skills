# HFSS 可追溯经验记录

更新：2026-10-29；用户要求将历史经验加入本地 SKILL 与后续可读取的经验。归档形成于 2026-10-28，主要试验发生于 2026-10-05；软件为 AEDT 2026 R1 / PyAEDT 0.26.1。本文是持久化经验，不是当前工程状态或新的精度认证。通用方法见[配置与性能](hfss-automation-and-performance.md)、[表面导出](native-surface-mesh-export.md)、[射频验收](rf-antenna-validation.md)。

## 本次复核做了什么

只读提取并校验归档全部 1,875 个去重原始文件，SHA-256 与大小全部匹配归档清单；没有打开/修改原 HFSS 工程，没有启动网格或场求解。独立脚本重新解析实心铜分支原生 CSV 与 Touchstone 的 GHz/MA/50 Ω 头，复算复数 S11、功率比例、增益换算与等面积多边形误差。原始工程、数据库及制造输入被排除，不能据本包重新验收当前几何或进行完整复现。

## 后续必须记住的反例

新增端口案例及预防步骤见[集总端口接触验收与反例](lumped-port-contact-validation.md)：2026-10-29 已确认四角检查覆盖不足、虚拟端口存在共面面积重叠及未收敛数据异常；重叠是否为根因、修复是否有效仍待结果验证，不能当作已确认的实物短路。

后续两类警告与执行缺口已纳入[分阶段放行与警告闭环](hfss-preflight-and-warning-gates.md)：交叠显式排除已通过原生 CAD 与保存重开检查；共享面压印只达到 CAD 阶段，新网格与 RF 效果未验。Clean Stop 退出时间差、界面证据陈旧和完整组件预览检查见[自动化与性能](hfss-automation-and-performance.md#clean-stop-的返回与后台退出时间差)。本次没有重算任何频点，不把规则更新称为电磁复验成功。

| ID | 观察与证据 | 今后的处理与边界 |
|---|---|---|
| H01 | 1493/1524：加密工程 getter 走工厂默认回退，setup/dataset 空字典不等于缺失 | 查 Native OO/DataModel 和原生数据集导出；不可读就未知，保留来源 |
| H02 | 1501：只写 Classic，却将表面 Manual 改 Slider5、Flex True 改 False；源哈希未变、未启动计算 | 完整设置清单、前后及保存重开差异；不能称只改算法 |
| H03 | 0895：Flex 的独立网格与场作业必须合计；原生验证/缓存有额外成本 | 各阶段、失败路径和统计口径分开；实际 profile 判断执行算法 |
| H04 | 0714/0741：实心铜与树脂孔芯差异含物理变化、验证缓存和失败成本 | 不能把成功工作流下降全称算法加速，也不能无同算法 RF 对照证明等效 |
| H05 | 0705/0667：反序八对象分组与单独导出三角集合逐一相等，创建固定开销显著 | 按版本核对 Drawing 映射；只证明导出关系，不证明全表面覆盖/连接 |
| H06 | 0937/0920：RF1 50 Ω 是参考端口，已记录实际芯片非50 Ω；旧数值未修改，解释被修正 | 芯片负载、VNA 支路与全无源装配效率分开；不从负载牵引最优点伪造源阻抗 |
| H07 | 0592/0593/0681/0713：CSV、MA Touchstone 与功率比例一致；功率单位空 | 解析头/单位、复算比值；同一解交叉导出不是独立物理验证 |
| H08 | 0905/0937：有完成单点和 DeltaS 收敛，也有未解决的接触/ModelResolution 资格限制 | 保留 formal_accuracy_qualified=false 的边界，不能用完成或相对差小覆盖 |
| H09 | 等面积正多边形解析复算：六边径向误差约 −4.769%/+9.964%，十六边约 −0.646%/+1.300% | 面积相等不证明轮廓/壁厚相等；边数由制造/几何及 RF 敏感性决定，不设历史默认 |
| H10 | 制造模型只扣孔芯，留下9个介质/填充体与铜管的1119个优先级提示；显式扣铜管后4476壁内点及原生CAD检查通过 | 建模时同时处理孔芯和铜壁的材料占据；保留实际铜，不能以info级别跳过用户要求修复的提示 |
| H11 | r1公开端口实际三角边界偏移约0.848 µm，面积差约0.413%；r3共享面只完成CAD验收 | CAD、实际网格与收敛场解分关；微小边、全局warning归因和Imprint效果不能未经实证推广 |
| H12 | 原生停止返回时HFSSCOMENGINE仍在退出，控制器保护异常；稍后独立确认安全停止并保存 | 显式cleanup_pending状态、有限观察、不重复Analyze、不把False改True、不覆盖历史异常 |
| H13 | 仅导出实体选择的整体预览未显示原厂天线，加入公开组件显示部件后可见 | 原生组件清单加实际图片检查；文件非空不代表装配完整 |
| H14 | 先验首点的范围变更发生在整个setup已提交之后 | 提交前读回所有启用sweep和提交粒度；频率/相位/远场方向分开，不假称会停在首点 |

## 历史结果仅作有边界的案例

以下均为各分支 2.45 GHz、50 Ω 参考口的历史单点；匹配网络及天线装配包含于无源模型。不能称裸天线效率或实际芯片发射效率，更不能当 2026-10-29 审查的 r2 工程验收结果。

| 分支 | S11 dB | Radiation Efficiency | Total Efficiency | 关键限制 |
|---|---:|---:|---:|---|
| R6 | −2.297826 | 38.652927% | 15.881002% | 接触/几何警告未闭环，单点 |
| Flex | −2.286195 | 38.403876% | 15.718001% | 相对基线对照，不是绝对误差 |
| 实心铜 | −2.305004 | 38.816356% | 15.985909% | 改变填充物理模型；同算法树脂 RF 对照缺失 |

本次用原生 CSV/Touchstone 离线重算实心铜数据：复数 S11 差约 6.15×10⁻¹⁵；Prad/Paccepted 与 CSV 辐射效率差约 7.22×10⁻¹⁶。它们支持导出和算术一致性，不能证明真实效率达到该精度。IncidentPower=1 保留归一化口径，不补写 W。

R6 原生流程 14,227 s；Flex 已选网格+场作业 3,128+3,884=7,012 s，是记录到的工作流差异。实心铜主 Mesh 2,220→2,014 s，但整网格作业还混有验证缓存差异；计入失败的 API 网格成本约 4,665.6 s，高于对照约 4,385.9 s。不要把更短成功路径当总成本下降；这些值不是新电脑/工程的预算保证。

未吸收为通则：六边/十六边默认、删除“远处”过孔、实心铜替代真实孔工艺、历史审批/资源偏好、旧快照整份覆盖当前 SKILL、当前板的最佳匹配料号，以及没有同条件 RF/实测证明的精度结论。

## 每次复盘的四问：本次回答

1. **专家补做什么：** 本次补查 getter/setter 的反例、成本归因、参考面修正及导出独立算术。后续依具体工程补齐同条件收敛/边界/端口敏感性、真实材料与器件损耗、全带效率及不确定性预算；本轮没有替这些实验签通过。
2. **从哪些最原始配置开始：** 本次从保留的 setter 前后配置、原生日志/导出、CSV、Touchstone、原始脚本与哈希清单开始；整理报告只作索引。完整工程复审还缺原 PCB/钻孔/订单叠构/装配 BOM、原厂模型、AEDT 实际端口/边界/网格与实测原件。
3. **具体方法工具：** 本次使用 Python 标准库 hashlib/json/csv/cmath/math 做身份、文件头和代数复核；未来按任务用原生 AEDT/PyAEDT/PyEDB 读回、HFSS–Circuit 多端口联合优化、独立 S 参数计算、校准 VNA 与 OTA。新求解需遵守当前版本授权，不因经验提炼启动。
4. **独立证据是什么：** 本次归档清单一致性、原生 CSV/Touchstone 交叉核对及解析几何计算各自支持有限结论。它们不独立于原求解的物理模型；真实匹配/效率仍需同板同装配 VNA+OTA、数值敏感性、适当的异方法或原厂基准和不确定性记录，不能靠助手意见或软件品牌。

## 原始证据索引

路径失效时按文件名/哈希定位用户归档；找不到则标无法追溯。下列哈希绑定原文件，不把阅读副本的路径改写视为原始字节。

- [0592_SC_Native_S11_2450.csv](<E:/ANSYS_Project/RF/HFSS全机经验与结果_不含原始工程_20261028/原始资料/02_实心铜对照与表面网格/0592_SC_Native_S11_2450.csv>): SHA-256 `e868c7801f2ce52c6fc121af8ca4613ec18e5309fd44053c2cdd2db2eb081083`。
- [0593_SC_Native_Antenna_2450.csv](<E:/ANSYS_Project/RF/HFSS全机经验与结果_不含原始工程_20261028/原始资料/02_实心铜对照与表面网格/0593_SC_Native_Antenna_2450.csv>): SHA-256 `52dc831e6748a0f5ece0c6b7a8d4b0e31ce01fd154f70e55977b8d58a8e9340a`。
- [0629_results.json](<E:/ANSYS_Project/RF/HFSS全机经验与结果_不含原始工程_20261028/原始资料/02_实心铜对照与表面网格/0629_results.json>): SHA-256 `11976a4191c6cdf1da887c138fb408236fdb024fc22dd10e3bfdc00b4b57cf45`。
- [0667_surface_api_timing.json](<E:/ANSYS_Project/RF/HFSS全机经验与结果_不含原始工程_20261028/原始资料/02_实心铜对照与表面网格/0667_surface_api_timing.json>): SHA-256 `0c14af69aea7f6b8ea9b25ccb69be1cd642402ce825b157b58c9f45edee4f3ca`。
- [0681_native_S11_2450MHz.s1p](<E:/ANSYS_Project/RF/HFSS全机经验与结果_不含原始工程_20261028/原始资料/02_实心铜对照与表面网格/0681_native_S11_2450MHz.s1p>): SHA-256 `654110b2bb5a013e55daf7575c8a8037be46e6a3a959bcf22f3120e3122c422a`。
- [0685_native-surface-mesh-export_skill_snapshot.md](<E:/ANSYS_Project/RF/HFSS全机经验与结果_不含原始工程_20261028/原始资料/02_实心铜对照与表面网格/0685_native-surface-mesh-export_skill_snapshot.md>): SHA-256 `502ee69f305e16ec3cb7a326efbc8aedb1cfde2b0e7bf99d2458ee3a53a55743`。
- [0705_group_trial8.json](<E:/ANSYS_Project/RF/HFSS全机经验与结果_不含原始工程_20261028/原始资料/02_实心铜对照与表面网格/0705_group_trial8.json>): SHA-256 `1a7e5deda26ff4277fdc670e6fe561e25ff0d8d10c67419fb91e5171387a3932`。
- [0713_completed_rf_verification.json](<E:/ANSYS_Project/RF/HFSS全机经验与结果_不含原始工程_20261028/原始资料/02_实心铜对照与表面网格/0713_completed_rf_verification.json>): SHA-256 `5b6b405ffa16e4d382468d647684500c8f8a89dafe600517ef1f9c675c387317`。
- [0714_completed_mesh_comparison.json](<E:/ANSYS_Project/RF/HFSS全机经验与结果_不含原始工程_20261028/原始资料/02_实心铜对照与表面网格/0714_completed_mesh_comparison.json>): SHA-256 `613c6deea548e640ff89444ec4ee1749e6565fc12080d9aba866f2be8d05a5c6`。
- [0741_accounted_task_costs.json](<E:/ANSYS_Project/RF/HFSS全机经验与结果_不含原始工程_20261028/原始资料/02_实心铜对照与表面网格/0741_accounted_task_costs.json>): SHA-256 `bd714443cc141569c8a5242dec460de2e1737e7f6fa2cb2ad8ddcef004133111`。
- [0895_selected_flex_total_timing.json](<E:/ANSYS_Project/RF/HFSS全机经验与结果_不含原始工程_20261028/原始资料/01_过孔与网格提速/0895_selected_flex_total_timing.json>): SHA-256 `023e00b6dfa22a865c283af5743d59013e9ebe1de70dc60a80f4105e3e58acbb`。
- [0905_field_vs_frozen_baseline.json](<E:/ANSYS_Project/RF/HFSS全机经验与结果_不含原始工程_20261028/原始资料/01_过孔与网格提速/0905_field_vs_frozen_baseline.json>): SHA-256 `422578db496ae4c7c12e8156aac6012a65efc06169f8abdb4d1ce1be627f89b6`。
- [0920_芯片匹配与VNA验证说明.md](<E:/ANSYS_Project/RF/HFSS全机经验与结果_不含原始工程_20261028/原始资料/03_R6基线与官方匹配/0920_芯片匹配与VNA验证说明.md>): SHA-256 `3896f8cb9b843b0e4a56f2462f54c3651abde88c7ff61511ceb854419b636182`。
- [0937_quick6_results.json](<E:/ANSYS_Project/RF/HFSS全机经验与结果_不含原始工程_20261028/原始资料/03_R6基线与官方匹配/0937_quick6_results.json>): SHA-256 `128100abdc966c7f93d5c2f19271479b80ad664194ad282ec8b356a6654b8335`。
- [1493_skill_网格读取与setter复验建议.md](<E:/ANSYS_Project/RF/HFSS全机经验与结果_不含原始工程_20261028/原始资料/01_过孔与网格提速/1493_skill_网格读取与setter复验建议.md>): SHA-256 `0fbc7f6c8f4c8375c15c0f98c0447104ff489b617f1adea8cdea876590e4008b`。
- [1501_minimal_native_setter_probe.json](<E:/ANSYS_Project/RF/HFSS全机经验与结果_不含原始工程_20261028/原始资料/01_过孔与网格提速/1501_minimal_native_setter_probe.json>): SHA-256 `0f63d68833d3f370b293b32cdc3f76dc533e2d03ef99bf5d1b2a7cba191bf0af`。
- [1524_audit_r2_factory_reader_failure.json](<E:/ANSYS_Project/RF/HFSS全机经验与结果_不含原始工程_20261028/原始资料/01_过孔与网格提速/1524_audit_r2_factory_reader_failure.json>): SHA-256 `cdc97ae83743a1e7bdf50136459059bf810ea9e6189f1e44b3d943c2ea9a1ca1`。

## 同网格求解器对照案例

原生HFSS、AEDT 2026 R1 / PyAEDT 0.26.1，RF1 2.44 GHz。输入与模型保持，Direct第二轮导入同网格后验证请求Iterative的实际DCS-L2路径。内存显著下降、结果差异很小，矩阵墙钟没有缩短；这不是整板收敛或实物准确度认证。方法、数值和操作边界统一维护在[同网格替换](hfss-automation-and-performance.md#内存受限时的同网格求解器替换)。

证据：[对照验收](<C:/Users/Administrator/Documents/ChatGPT/硬件/hfss_chip_baseline_20261029/precision_performance_validation/tprep00_preparation/convergence_r4_18/SOLVER_EQUIVALENCE_REVIEW.md>)、[Direct数值](<C:/Users/Administrator/Documents/ChatGPT/硬件/hfss_chip_baseline_20261029/precision_performance_validation/tprep00_preparation/convergence_r4_18/pass2_results/validated_result.json>)、[对照数值与实际路径](<C:/Users/Administrator/Documents/ChatGPT/硬件/hfss_chip_baseline_20261029/precision_performance_validation/tprep00_preparation/convergence_r4_18/itercheck_restart_results/validated_result.json>)、[完成的原生profile](<C:/Users/Administrator/Documents/ChatGPT/硬件/hfss_chip_baseline_20261029/precision_performance_validation/tprep00_preparation/convergence_r4_18/itercheck_restart_results/profile.prof>)。

本例另有已复现的脚本问题：同名文件键覆盖导致假阴性；复制当前semaphore导致检查点失败；完成后读取已清理scratch导致证据缺失。修复检查脚本，不以放宽响应一致性条件或重新场解掩盖。

## 统一加密取消后的连续收敛案例

原生HFSS / AEDT 2026 R1、PyAEDT 0.26.1，当前PCB的RF1、2.44 GHz。禁用过孔50 µm、元件/端口面20 µm、焊锡50 µm三项统一长度操作，保留几何、32边树脂孔、损耗和端口；经同网格求解器替换验证后继续自适应，到全局第五轮停止。

最后两次ΔS为0.005703和0.0024185。最终Z=6.443498+j4.872734 Ω，Prad/Pacc=36.546786%，50 Ω Prad/Pinc=14.673995%；最后三网格最大复阻抗差0.261236 Ω、两种效率范围0.720901/0.469970个百分点，满足本阶段声明的诊断分辨率。相对旧细网格第四轮差0.071419 Ω、−0.073541/−0.022717个百分点。旧网格不是真值，独立损耗积分与实物精度未验证；该结果不是RF4对标结果。

第四至第五轮未知量18,711,637→22,679,891（约+21.2%），hf3d峰值48.591→80.363 GiB（约+65.4%），最低可用RAM3.903 GiB；实际DCS-L2、HFSS核外关闭、系统分页保留。没有证明存储增长的具体内部机制，此反例只支持不能按未知量固定比例预算RAM。最后一轮API耗时21.84 min；到达诊断停止条件后没有再普遍加密。

结论是本例不需恢复三项统一播种，并可将此方法作为相似任务起点；不推广成所有天线不需局部网格、不证明近远孔分组或孔芯简化，也不继承到RF4新接口。通用处理见[验收与复用](hfss-automation-and-performance.md#取消统一长度加密后的验收与复用)。

证据：[最终验收](<C:/Users/Administrator/Documents/ChatGPT/硬件/hfss_chip_baseline_20261029/precision_performance_validation/tprep00_preparation/convergence_r4_18/RF1_2440_FINAL_REVIEW.md>)、[数值与资源](<C:/Users/Administrator/Documents/ChatGPT/硬件/hfss_chip_baseline_20261029/precision_performance_validation/tprep00_preparation/convergence_r4_18/pass5_resume_results/validated_result.json>)、[原生收敛](<C:/Users/Administrator/Documents/ChatGPT/硬件/hfss_chip_baseline_20261029/precision_performance_validation/tprep00_preparation/convergence_r4_18/pass5_resume_results/convergence.txt>)、[原生profile](<C:/Users/Administrator/Documents/ChatGPT/硬件/hfss_chip_baseline_20261029/precision_performance_validation/tprep00_preparation/convergence_r4_18/pass5_resume_results/profile.prof>)。


## RF4 局部试件准备与网格警告复盘

2026-10-31，AEDT 2026 R1 / PyAEDT 0.26.1。已建窄片 RLC、同几何端口、宽片 RLC 三个独立局部变体；首轮五个片面实际网格覆盖筛查通过。三次 GenerateMesh 调用合计 307.656 s，从第一次开始到第三次结束的窗口为 1189.800 s；其余 882.143 s 含诊断、脚本修正、读回/保存及等待，不能全部归为 CAD，更不是整轮任务总耗时。

同一 RF4 铜皮/阻焊填充体的接触变化警告在局部 MRL 调整及 Imprint 后仍存在。Boolean 候选的阻焊体积变化超过声明阈值，被拦截并不保存回退。复盘快照时未提交场解，没有 V0/V1/V2 的 RF 响应差异结论；后续结果以项目当前状态为准。更小 MRL 诊断仍待验，不能写成已验证修复。

实际脚本失误包括假定裁切端口四条边、未沿用自动改名后的实际对象名、对片面读取实体属性；材料检查失败后的原生读回一致，未单独证实失败根因一定是缓存。主工程约 812 MiB，首点副本约 541 MiB，局部裁切并没有得到可保证快速重开的轻量工程。

通用方法集中在[局部试件防错](local-matching-coupon-lessons.md)。原始证据、时点快照、完整复盘及后续状态入口见[RF4 项目复盘](E:/ANSYS_Project/RF/RF4_LOCAL_CONTACT_R1/POSTMORTEM_20261031/复盘与踩坑经验.md)与[证据清单](E:/ANSYS_Project/RF/RF4_LOCAL_CONTACT_R1/POSTMORTEM_20261031/evidence_manifest.json)。

## 逐料号尺寸与等效模型边界复盘

2026-10-31，RF4：把统一片宽当成各器件真实宽度的解释被原厂尺寸图纠正。最大外宽、底部端电极宽和PCB焊盘宽并不总相同；零厚度间隙边界也不是器件本体。另从原始EDB查到，第二层为GND不代表三件间隙正下方有连续地铜。既有两级三频结果支持近似共同串联电感解释，不能据此认证某个宽度或主张高度永远不能建。

用户新增要求已进入SKILL主入口：建立每件虚拟匹配器件前，逐一核原厂完整料号尺寸图，以实物确定模型与连接；区分实际三维模型和等效边界，明确参考面及寄生归属。尺寸相符、数值收敛、物理准确分别判断。通用操作见[逐料号尺寸与模型归属](local-matching-coupon-lessons.md#逐料号尺寸与模型归属)；具体尺寸、拟合数字、原始证据及缺口见[项目复盘](E:/ANSYS_Project/RF/RF4_LOCAL_CONTACT_R1/POSTMORTEM_20261031/复盘与踩坑经验.md#器件尺寸等效片与物理准确性的复盘2026-10-31)。


## 正常网格完成但反馈文件缺省：按实际结果恢复（2026-10-31）

RF4 R4 在 AEDT 2026 R1 中 GenerateMesh 正常完成，耗时 3197.257 s，原生消息没有新增警告/错误，但未生成 `*.g3derr/defn_*.g3derr`。控制器把反馈文件存在作为必要条件，造成误停。恢复时没有重复 CAD 校验或 GenerateMesh：核查原生完成消息、实际 .asol 索引及 150214480 字节 current.ngmesh（SHA256 1f266a18297d490b8e3948f0581005523bfa3392f8de104abe7b8f68940151e8）、导出 profile/mesh stats（2167944 单元），逐一导出 C7/L1/L3/RF4 的实际表面网格，覆盖和边界检查全通过，再接续首轮场解。

通用经验：诊断反馈文件可能是条件性输出，不以“缺少错误文件”单独判失败，也不能反过来把缺文件当无错证明。先核求解返回、消息、结果身份、网格规模与关键接触覆盖；已有有效结果的后处理失败，修后处理并恢复该阶段，不盲目重跑昂贵计算。旧失败日志保留。证据：`E:/ANSYS_Project/RF/RF4_BOARD_TERMINAL_R4/mesh_run.json`、`mesh_run_feedback_assertion_history.json`、各 `mesh_*/port_coverage_check.json`；恢复脚本 `E:/ANSYS_Project/RF/RF4_LOCAL_CONTACT_R1/recover_r4_existing_mesh_acceptance.py`。本条只证明初始网格几何筛查，场解精度另验。


## 场解已完成、网络导出接口失败时保留结果（2026-10-31）

RF4 R4 首轮原生 profile 为 Normal Completion，ReportSetup 可读取实际复数S11，但 PyAEDT `_export_touchstone` 调用 ExportNetworkData 报 gRPC 错误。该错误不是场解失败。保留失败记录，从原生 Modal Solution Data 在实际求解频点读取复数S11，按50 Ω Touchstone RI格式写文件，并通过原生Z=50(1+S)/(1−S)、Pacc/Pinc=1−|S|²、两种效率与功率比的一致性检查。首轮检查误差小于1e−7，完整结果库保存后继续第二轮，未重跑首轮。具体 ExportNetworkData 失败根因未独立确认，不泛化为API普遍失效。

控制器应支持已完成场解的后处理恢复，以实际网格索引/完成轮次及原生profile识别结果；不要因CSV/Touchstone输出失败而从头计算。文件应注明由实际原生复数数据组装，不冒充原生ExportNetworkData直接导出。证据：RF4_BOARD_TERMINAL_R4/field_run_export_failure_history.json、pass_01/power/、pass_01/network.s1p、pass_01/full。


## 前级局部模型的准备阶段复盘

2026-10-31：EDB 全局坐标、实际铜边间隙、Boundary 对象 ID 读回、原生历史压缩和网络消元交叉核对，见[前级局部 PCB 审计](frontend-local-audit.md)。本条只记录已完成的准备/代数验证；初始网格及场解结论以项目当前记录为准。


## 专家评审的证据收敛与后台等待经验

记录日期：2026-11-01（Asia/Singapore）。这是只读复盘和技能更新，不改专家的仿真工程、控制器或队列。首次复盘时混合对照尚在运行；本次读取完成记录后更新下述定位，仍不认证换料能力。

已核证据：旧前级pass03与单位修正后的同网格RLC原生模型/材料区块一致；296份Parasolid数据仅规范化保存路径元数据后全部一致。同网格RLC的RF1约61.69+j30.11 Ω、接受到输出损失0.4117 dB；按原定义重建C4端口仍异常。因此撤回“七端口副本存在额外实体铜短路”的归因，保留“端口表示呈现RF3等效低阻抗”的观察。该几何比较本身尚未定位具体端口，RLC实物准确度并未由该对照证明。

值得复用的做法：先找到既有反证并明确撤回旧判断；把S参数换成有明确终端条件的阻抗帮助定位；固定几何/网格、部分替换边界来区分竞争解释；复用已修复电容单位的实现；在独立副本/会话中按资源证据串行运行，记录真实阶段。通用动作见[端口异常对照方法](frontend-local-audit.md#用既有对照收窄端口异常)。表达和推理要求已并入readable-engineering-reports的“复杂工程诊断的表达方式”。

通知机制核查：读取diagnose_hybrid_port_rlc.py（UTF-8文本SHA-256：d01e95a8695fbb2ddd3c49faa5a328376de8276454f9ce3e14b644a9ab2e725c）。脚本以blocking=True等待每个求解，顺序运行两组，写阶段/结果；except保存错误并重新抛出，finally尝试释放会话。这支持正常退出/可捕获错误的持久记录。脚本本身未实现完成通知投递、通知确认、外部watchdog或求解硬期限；完成标志写在finally清理之前，run.json使用直接写入而非原子替换。专家工具可能提供这些外层能力，但本轮没有核实，不能从截图承诺通知必达、跨应用退出或重启恢复。未修改该脚本。

应学习“完成事件为主、轻量异常兜底、模型平时休眠”，不学成完全无人检查或固定高频唤醒模型。它节省模型调用、重复日志/截图及上下文；不降低HFSS本身求解量。具体规则见[完成事件通知与低开销兜底](hfss-automation-and-performance.md#完成事件通知与低开销兜底)。本轮未创建任何监守或通知任务。

本次复盘四问：专家进一步做的是复用已有反证、提出可区分因素的混合对照；原始依据是.aedt、网格身份、诊断run.json及实际脚本，而非只读整理结论；方法是原生文件差异/哈希与独立网络复算、只读控制器审计；能推翻归因的证据是边界子集替换后的响应，能验证真实精度的仍需独立参考/实测。后续完成结果现已纳入，机制和跨工况资格仍未完成。

已核混合对照：run.json为hybrid_diagnostic_complete、source_unchanged=true；两组记录的体网格SHA-256均为0ff628ca623405d2551bae8c85c339210b5dadc5ab037fae7b0ecff9ce850e62，与源记录相同。只保留C4及L4/C3为端口、L5/L6换RLC时，RF1为4.8186−j17.7934 Ω，接受到输出损失36.5215 dB，ΔΓ=1.11531；只将C4换RLC、其余四件仍为端口时，RF1为61.8700+j29.9553 Ω，损失0.409405 dB，相对同网格全RLC的ΔΓ=0.00179035、损失差0.00227031 dB。两次analyze耗时369.13/395.19 s，合计764.32 s；不含准备/导出/清理，不当整轮墙钟。关闭会话与约62 GB峰值为专家报告，本次未独立查询进程或复核资源曲线。

该互补对照支持将异常定位到当前P_C4端口表示相关，停止把排查对象笼统写为所有五个端口。“多个端口同接孤岛必然异常”不符合本例恢复结果；不能扩写成所有多端口交互均排除。其余四个端口只在2.44 GHz、A组、当前固定网格和C4为RLC的条件下获得组合验证，未证明各自全频/全料值准确。专家建议的新片、不做imprint是待验证干预，不记成已确认根因或已修复。

新增的表达经验：先用一张互补对照表给出定位，再解释哪些假说不再优先、哪些机制仍未知，最后只给一个能改变决策的下一步。不要因保留物理边界而继续停留在泛泛的“什么都不能排除”；也不要从一次响应恢复跳到通用资格。读者应能立即分清“定位到C4”和“已知道C4为什么失效”。

结果证据：[固定网格混合对照run.json](E:/ANSYS_Project/RF/NRF54_FRONTEND_LOCAL_R1/DIAGNOSTIC_HYBRID_PORT_RLC/run.json)。本次未启动任何新片实验或后台监控。

原始证据入口（只读）：[同网格RLC修复记录](E:/ANSYS_Project/RF/NRF54_FRONTEND_LOCAL_R1/DIAGNOSTIC_RLC_ON_PASS3/unit_fix/run.json)、[C4重建](E:/ANSYS_Project/RF/NRF54_FRONTEND_LOCAL_R1/DIAGNOSTIC_C4_REBUILT/run.json)、[原生几何对照](E:/ANSYS_Project/RF/NRF54_FRONTEND_LOCAL_R1/PORT_MODEL_REVIEW_R2/RF3_native_geometry_and_impedance_audit.json)、[专家混合诊断脚本](E:/ANSYS_Project/RF/NRF54_FRONTEND_LOCAL_R1/diagnose_hybrid_port_rlc.py)。这些只作历史证据，不能代替工程当前状态。
