# 案例档案（从各参考文件移出，2026-11-03 专家整理）

这些是具体案例的证据边界、四问回答和哈希索引，只在追溯时读取，不作为执行规则。原文完整保留在 `skills_backup_20261103_before_expert_review`。

## hfss-meshing-cost-and-stall.md — 本次教训的证据边界（2026-11-03快照）


- 官方板Q4a最近读取时初网格已约14小时33分，场解0次；CPU约一核持续活动。无界面会话没有可读取的Progress窗口，监控接口此前不适用。只能判“仍有计算活动、无已取得的推进证据”，不能判正常或卡死。
- 保存配置：Classic，允许Phi/fallback，Slider5，局部MeshOperations为空；导出配置圆弧1°、过孔32边。110个过孔本体约4828个CAD面；顶层阻焊/填充的当前操作拓扑记录约31143/31987面。它们不是网格单元数或耗时归因。
- 中间诊断报告22个实体、430个斜面不适合Phi；列出的body 213973映射Top_Layer。尚未证明这就是长时间耗时根因，也未证明所有异常都来自顶层铜。
- 对照现板baseline_readonly_copy.aedt确认其MeshMethod=Auto，候选为AnsoftClassic；现板另有两项绑定特定对象的接触保形操作，不能只改方法名就声称完整一致，不能原样复制对象ID。这是静态配置差异，不是实际执行算法或停滞根因的证明。
- 新纠错审计确认未落实用户默认16边，且技能整理没有保留明确默认值；此前只写“不默认32边”仍不完整，现已恢复到技能入口和建模条目。旧板也有32边不构成新建模型继续违例的理由。
- 独立静态复算：A模型296个GeometryPart，当前拓扑计83221面；Q4a冻结模型329个，逐实体取首个拓扑为136113面、取末个操作拓扑为137293面。阻焊/间隙体首个为31136/31977，末个为31143/31987；A对应4818/7981。专家的复杂度判断成立，原总数有操作版本口径差异，需原生回读最终确认，不把各历史版本累加。
- 已确认的工作失误包括未落实用户默认值、未把相关历史性能实验充分落实到本次成本预检、方法一致性核查漏掉网格算法差异、未及时取得定位长时间无进展的证据，以及回答过孔问题前遗漏历史检索。不得把这些过程失误升级成“32边/1°已证导致卡死”。
- 历史小样实测6边/Phi初网格145s、16边/Phi984s、6边/TAU50s、6边/Flex38s；整板同6边换算法有2.45GHz单点响应对照。它们支持优先评估几何表示与算法，不能冒充32边对12边的场解验收，不保证本板同样提速。

按需追溯（文件不存在则标无法复核，不恢复旧任务）：

- [模型配置纠错审批](E:/ANSYS_Project/RF/NRF54_FRONTEND_LOCAL_R1/EXPERT_HANDOFF/00_专家审批_Q4a模型配置纠错与立即重启.md)：本例16边、1µm和面数成本目标；其中“弦高误差不小于1µm”按前文上限要求区分容差参数与实测误差，不照抄为反向验收。
- [专家停滞处理意见](E:/ANSYS_Project/RF/NRF54_FRONTEND_LOCAL_R1/EXPERT_HANDOFF/00_专家审批_Q4a初始网格停滞处理.md)：吸收其对照成功模型、全模型扫描和网格先验方法；停滞保护规则与根因证明分开。
- [当前案例准备报告](E:/ANSYS_Project/RF/NRF54_FRONTEND_LOCAL_R1/QUEUE_Q3B_X9_MASK_20261102/00_Q3b阻焊修复与官方板准备报告.md)、[冻结工程](E:/ANSYS_Project/RF/NRF54_FRONTEND_LOCAL_R1/QUEUE_Q4A_X9_20261102/prepared_before_solve.aedt)、[阶段记录](E:/ANSYS_Project/RF/NRF54_FRONTEND_LOCAL_R1/QUEUE_Q4A_X9_20261102/center_run.json)。运行状态会变化，本快照不是实时状态。
- [历史实测报告](E:/ANSYS_Project/RF/HFSS全机经验与结果_不含原始工程_20261028/阅读报告/1007_优化收益与精度边界_当前结果.md)。
- [32/12边讨论的原始范围](C:/Users/Administrator/Documents/ChatGPT/硬件/hfss_chip_baseline_20261029/precision_performance_validation/COMPARISON_DETAILS.md)：明确保留32边，未改12边。
- [Ansys进度窗口](https://ansyshelp.ansys.com/public/views/secured/electronics/v252/en/Subsystems/HFSS/Content/runsim/MonitoringtheSolutionProcess.htm)、[微软WPR/WPA线程诊断](https://learn.microsoft.com/en-us/troubleshoot/windows-server/support-tools/support-tools-xperf-wpa-wpr)。接口与当前安装版本核对后使用。

## hfss-preflight-and-warning-gates.md — 当前案例的证据边界（2026-10-29）


在本地项目 `E:/ANSYS_Project/RF/HFSS_R2_CHIPLOAD_20261029/geometry_cleanup_evidence/`：

- `geometry_cleanup_r2.json`、`r2_reopened_wall_probes.json`：9个介质/填充体的显式差集，原1119组合的4476个壁内点检查；保护铜/匹配等不变量。
- `geometry_conformal_r3.json`、`r3_saved_reopen_verification.json`、`r3_native_validation.log`：共享面候选、保存重开与 CAD 校验通过，原生校验1138.093秒、日志为空；不代表已完成网格验收。
- `r1_stopped_port_mesh/`：旧版端口实际网格281节点/499三角；面积差约0.41319%，已测自由边偏移约0.847905 µm。不是新项目默认容差，不证明唯一全局 warning 来源。
- `r3_review_gate.json`：截至本条写入，新网格/场解尚未启动，当前版本仍待用户确认。后续状态以项目记录为准；不得把本条当已修复效率问题的证据。

## lumped-port-contact-validation.md — 本案例四问


1. **专家会补做什么：** 已补全端口面/边检查、独立轮廓、积分线及旧版实际网格复核；新版本网格、收敛后功率及敏感性验证仍待完成。
2. **从哪些原始配置入手：** PCB 焊盘/网名、实际铜面与端口边、原生边界和积分线、首轮求解日志及原始 S/Z/功率；不能只信整理后的“检查通过”。
3. **使用什么方法工具：** AEDT 原生几何/API 相交与接触查询、真实边数据的独立多边形计算、原生局部截图、profile/convergence 和功率导出；有限采样只作辅助。
4. **什么独立证据支持结果：** 独立几何计算支持构造一致性，但不证明电磁精度；收敛/敏感性检查、同参考面校准 VNA 和 OTA 才分别补足数值、阻抗及辐射效率验证。本条不将它们标为已完成。

## frontend-local-audit.md — 本次证据边界


2026-10-31 前级案例已完成坐标/接触审计、实际原生预览、保存重开、历史压缩不变量检查及网络消元代数对照。写入本条时初始网格仍在运行；端口/RLC 等效、裁切敏感性和 A/B 性能尚未得到场解验证，不能从本经验条目推定通过。项目记录见 E:/ANSYS_Project/RF/NRF54_FRONTEND_LOCAL_R1/F1_NOTES.md、F1_AUDIT.md、history_compaction.json、post_compaction_boundaries.json、network_implementation_check.json；扩大裁切证据位于相邻 NRF54_FRONTEND_LOCAL_EXPANDED_R1。


## hfss-experience-log.md — 每次复盘的四问：本次回答


1. **专家补做什么：** 本次补查 getter/setter 的反例、成本归因、参考面修正及导出独立算术。后续依具体工程补齐同条件收敛/边界/端口敏感性、真实材料与器件损耗、全带效率及不确定性预算；本轮没有替这些实验签通过。
2. **从哪些最原始配置开始：** 本次从保留的 setter 前后配置、原生日志/导出、CSV、Touchstone、原始脚本与哈希清单开始；整理报告只作索引。完整工程复审还缺原 PCB/钻孔/订单叠构/装配 BOM、原厂模型、AEDT 实际端口/边界/网格与实测原件。
3. **具体方法工具：** 本次使用 Python 标准库 hashlib/json/csv/cmath/math 做身份、文件头和代数复核；未来按任务用原生 AEDT/PyAEDT/PyEDB 读回、HFSS–Circuit 多端口联合优化、独立 S 参数计算、校准 VNA 与 OTA。新求解需遵守当前版本授权，不因经验提炼启动。
4. **独立证据是什么：** 本次归档清单一致性、原生 CSV/Touchstone 交叉核对及解析几何计算各自支持有限结论。它们不独立于原求解的物理模型；真实匹配/效率仍需同板同装配 VNA+OTA、数值敏感性、适当的异方法或原厂基准和不确定性记录，不能靠助手意见或软件品牌。


## hfss-experience-log.md — 原始证据索引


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


