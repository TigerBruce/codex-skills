# Maxwell 经验索引与证据

本表是跨对话检索入口，不是新项目默认参数表。状态日期：2026-09-09。执行方法见[执行手册](operations.md)；每条提升规则都应能回到原始案例。

## 当前已验证案例

MX-01至MX-09初始来自用户0906两实体磁芯出线孔任务：Windows，本机AEDT 2026 R1/v261、实际三维磁静态；CAD后处理使用OCP 8.0.1。MX-03另有0907 ALEXZ三端口独立案例补充，条件和证据见对应节。这里的匝数、NH97及具体电感不自动适用于其他项目。

当前结果与边界的权威归档：[0906三维对照报告](C:/Users/OS/Desktop/项目概览与进展/无线电刷方案/仿真/2026-09-06_用户0906磁芯出线孔/0906磁芯出线孔_三场能量对照报告.md)。实际是两组几何（带孔／填孔），每组三次真实激励，共六场；恢复记录中“三组实际场”的说法不严谨，不代表三组几何。早期API审查中的“仍求解/pending/v4现行”等字样仅为历史，不覆盖最终六场记录。

| ID／症状 | 已观察事实与经验 | 不允许扩大成 |
|---|---|---|
| MX-01 导入/对象选择 | 中文工作路径、导入选项及过宽孔面选择在早期失败；短ASCII字节一致副本、实体与差集检查形成可用路线 | 所有中文路径都不支持，或改名即可证明几何正确 |
| MX-02 匝数/源映射 | 16个逐匝源与两个Winding分组需不同归并；RZ实际等价核查和3D保存读回分层验收 | 每端子填8、200股当200匝、完整8匝矩阵再乘64；仅build读回就称场已验证 |
| MX-03 后段OOM | 0906相加场7轮后矩阵仍OOM；0907三端口矩阵阶段又发生资源压力，正常停止返回后仍继续提取，最终独占任务立即中止 | 场接近收敛就一定能导矩阵；正常停止返回即内存峰值结束；固定内存阈值通用；所有新任务必须能量法 |
| MX-04 异常包/睡眠 | 用户ZIP仅dump/XML；已有明确资源耗尽和另一时段访问异常，二者分开；墙钟等待包含睡眠 | ZIP就是工程备份；85%物理占用、故障DLL或唤醒时间关系就是根因 |
| MX-05 续算/状态/锁 | 有效相加场保留，缺失P新副本补算；旧PID已被其他程序复用；驱动误拒合法solve_returned；SHA常量误多一位曾使校验器拒绝；0908启动标记解析失败后核原Desktop只补身份绑定 | 看到solving就仍在算；旧PID可直接杀；文件存在即完整；校验器/握手拒绝就重跑场、重启AEDT或放宽门槛 |
| MX-06 能量恢复 | 六个真实场解、各组实际同网格/源电流/B叠加核验后恢复L/M；原生总能量和实体体积分交叉读取 | 一次相加场能解完整矩阵；回代自洽即独立证明；适用于任意非线性/频域复参数 |
| MX-07 小差值 | 本模型带孔/填孔Lsc约1.452714/1.453018 µH；没有第二档完整3D网格和外边界扫描 | −0.02091%就是开孔真实改善；k高就无需看绝对Lsc；静态结果保证24 W |
| MX-08 空气被画成磁材 | OCC出现跨实体false-IN；新建分类器仍复现。逐实体约束后额外13点=8孔空气+5孔壁，共同样本24981→24968 | OCC总体不可信；简单全局包围盒等于磁材；新样本数必须与旧数一致 |
| MX-09 过度重复校验 | 报告生成器在每次文字修订都重核六场与RZ，再次全量检查；可靠但小修订成本偏高 | 本项目已实现完整增量缓存；以后可只看PASS或mtime而不核真实版本 |
| MX-10 曲面离散 | 0909旧轴向单半体场收敛后，默认曲面磁芯网格体积偏差−1.14%、圆环约−6.98%；显式曲面加密后分别约−0.071%、−0.745% | 能量收敛即CAD曲面足够准确；某组曲面参数适合所有模型 |

## 精确证据和可参考实现

以下代码多为案例专用，包含固定路径/运行标签。只作为阅读、复制和参数化的起点，不直接作为新任务的通用启动器。

### MX-01／MX-02：几何与端口

- [精确几何审查及布尔差集](D:/CodexHome/simulations/user_core_0906_20260906/geometry_review/independent_geometry_review.md)
- [源定义保存读回与RZ来源凭据](D:/CodexHome/simulations/user_core_0906_20260906/fea_review/source_equivalence.json)
- [源定义验证器](D:/CodexHome/simulations/user_core_0906_20260906/fea_review/check_source_equivalence.py)
- [最终逐匝真实电流与场证据包](D:/CodexHome/simulations/user_core_0906_20260906/field_basis_bundle.json)

后续验证要点：更新CAD或端口表示后，先以小模型检查匝数/电流/符号，再扩规模；保存读回与实际场响应不能互相代替。

2026-09-07 ALEXZ/v261 三端口RZ补充：Circle/CoverLines/CloneTo操作历史可重复保存相同ParentPartID，应先确认所有值一致再与Coil Objects绑定，不能要求文本仅出现一次。CopyDesign可调整材料块顺序；本例按材料名称全集、无重复名及逐块全文一致核对后排除了物理变化，不能为通过而忽略材料块内容。二维未持久化UseIterativeSolver/RelativeResidual，故移除未生效的声明，不从三维API推断二维设置。原始准备失败和零调用修复保留于[本次经验](<//Alexz/jiao/MaxwellWorkspace/RUNS/core0907_innerTX_outerRX_v1_3d_20260907_01/2d/verified_experience.md>)。

### MX-03至MX-05：执行和恢复

- [最终恢复执行记录，包含原失败、合法状态、SHA修复及临时防睡眠释放](D:/CodexHome/simulations/user_core_0906_20260906/crash_recovery_173746/恢复执行记录.md)
- [异常包、Windows事件及不可归因边界](D:/CodexHome/simulations/user_core_0906_20260906/crash_recovery_173746/独立异常摘要.md)
- [本次串行继续驱动](C:/Users/OS/Desktop/项目概览与进展/无线电刷方案/仿真/2026-09-06_用户0906磁芯出线孔/continue_serial_field_pipeline.py)
- [仅任务期间防空闲睡眠的已用实现](C:/Users/OS/Desktop/项目概览与进展/无线电刷方案/仿真/2026-09-06_用户0906磁芯出线孔/run_field_job_awake.py)
- [精确归档失效锁的案例脚本](C:/Users/OS/Desktop/项目概览与进展/无线电刷方案/仿真/2026-09-06_用户0906磁芯出线孔/archive_stale_field_locks.ps1)

后续验证要点：模拟求解返回但未导出、COM断开、PID复用和错误SHA长度，验证不会误杀、误重算或把假solving当进度。维持源文档可用是保守恢复动作，关闭源是否引发本次异常仍未定因。

#### MX-03补充：0907 ALEXZ矩阵阶段正常停止未及时生效

独立案例，2026-09-07：ALEXZ／Windows，0907径向两L、P/S1/S2三端口各8匝、24显式圆环，三维线性磁静态。与0906两端口案例分开，约162万四面体不作为其它模型的资源上限。

- 可观察事实：04:05:52可用物理内存约4 GB时，对已确认独占Desktop发出正常停止，API返回stopped；后续仍有矩阵提取活动。04:12:04再次记录资源与所属进程后使用立即中止，返回stopped。完整三端口矩阵未取得，保留一个P场的部分结果；不是本次已经成功恢复。
- 原始证据：[正常停止记录](<//Alexz/jiao/MaxwellWorkspace/RUNS/core0907_parametric_tolerance_20260907_03/method3d/concentric02/memory_guard.json>)、[立即中止记录](<//Alexz/jiao/MaxwellWorkspace/RUNS/core0907_parametric_tolerance_20260907_03/method3d/concentric02/emergency_abort.json>)、[三维部分结果报告](<//Alexz/jiao/MaxwellWorkspace/RETURNS/core0907_parametric_tolerance_20260907_03/dispatch_core0907_r4_20260907_01/method3d_partial_report.md>)。共享盘不可用时，不凭本条宣称复核了新机。
- 采取动作及结果：本次所属任务中止并保留证据；从机准备关闭原生参数提取的同网格六场恢复方法，但截至本次记录尚未通过，不承诺它必然成功或省多少内存。
- 最小防复发检查：正常停止请求之后继续跟踪矩阵进程、实际停止及资源，直到确认阶段结束；预先确定仅当前所属任务可用的升级停止动作，并留有可执行的资源余量。不能只看API返回或最后一轮场能量误差。
- 适用边界与反证：已证明的是该次正常停止未及时终止矩阵阶段，不是所有版本/求解器普遍失效；约4 GB阈值不能移作其它机器的硬规则。未知根因细节仍未知，不推断为某DLL、某网格数或睡眠引起。
- 项目详细分析和与网络案例的区别见[0907审查问题记录第3.7节](<C:/Users/OS/Desktop/项目概览与进展/无线电刷方案/仿真/2026-09-07_ALEXZ任务派发/0907仿真安排_独立审查与打样门槛.md>)。

#### MX-03补充：关闭工程不等于释放同量DDR

2026-09-07 ALEXZ/v261原生恢复预检：同一AEDT进程正常保存关闭7个已完成且无活动源依赖的02工程，原定义哈希复核一致。06:18:44至06:21:31的31条采样显示AEDT工作集仅减65.4 MiB、私有提交减311.7 MiB；全机可用物理内存净增86.7 MiB，提交余量净增483.8 MiB，后两者含后台波动。AEDT仍运行、工作集约9.61 GiB，不能把这部分预先计入已释放收益。本项未启动原生重试，也未证明退出/重启AEDT后的收益或最终所需容量。主控核对58份交付哈希、7份原工程与原始计数，证据：[预检核验](<C:/Users/OS/Desktop/项目概览与进展/无线电刷方案/仿真/2026-09-07_ALEXZ任务派发/native3d_preflight_receipt_review.json>)、[从机原始采样与边界](<//Alexz/jiao/MaxwellWorkspace/RETURNS/core0907_parametric_tolerance_20260907_03/native3d_resource_validation_20260907_01/resource_preflight.json>)。可复用结论仅为：关闭后实测收益，不按关闭的工程数量或原工作集承诺可释放RAM；不推广成关闭工程总是无效。

#### MX-05补充：原生结果复制路径过长与校验器误拒分开处理

2026-09-07 ALEXZ/v261，0907 RZ配对边界点：原生结果目标路径长260字符时复制失败；保留失败工程和日志，将工作/结果路径缩短到223字符后，同物理身份的点完成求解、导出与一致性检查。21个有效新增诊断场保留，失败1次另计，未拼接孤立网格。证据：[同身份短路径成功记录](<//Alexz/jiao/MaxwellWorkspace/RUNS/core0907_parametric_tolerance_20260907_03/design_learning_core0907_20260907_01/review/native_path_recovery/successful_changed_path_evidence.json>)、[失败与恢复审查](<//Alexz/jiao/MaxwellWorkspace/RUNS/core0907_parametric_tolerance_20260907_03/design_learning_core0907_20260907_01/review/numeric_path_recovery_audit.json>)。支持把本例归为路径相关故障，不是RAM证据；260/223是本例观测，不是所有平台的通用阈值。启动前核结果深层路径，而非只看.aedt主路径；不为此擅改系统长路径配置。

同批主控审查另曾误把job名义z当作保存后的z，及要求旧参考与新候选使用相同审查JSON结构；这两项是校验器假设错误。按实际δ/η变换和有哈希绑定的两种保存读回结构修复，保留逐匝核查，五个变换回归通过，未重跑FEA。证据：[主控105引用审查及修复说明](<C:/Users/OS/Desktop/项目概览与进展/无线电刷方案/仿真/2026-09-07_ALEXZ任务派发/d12_paired_source_review.json>)。可复用原则：先定位是源模型错误还是校验器口径错误，不删除失败或降低物理检查来得到PASS。

#### MX-03／MX-05补充：重启后仍触发保留余量，状态写入异常晚于实际停止

2026-09-07 ALEXZ/v261，0907四点T0第5次累计续算：用户15:20重启，专属AEDT启动前实测可用物理21.59 GiB、提交51.35 GiB，无既存AEDT/solver。15:48:01原生开始，第6轮仍于15:51:06主动中止；当时物理可用10.1042633 GiB低于现行5.5秒策略要求10.1218085 GiB，提交38.4743805 GiB高于要求30.0819278 GiB。ASOL仍五轮、无新合格场。重启确实改变驻留状态，但本例不能证明后续峰值已可承受；小触发差额不是完成缺口，也不是OOM证据。

本次专属启动标记、空初始工程、checkpoint以及真实solver→新engine→Desktop的创建时间/owner/exe链通过只读归属审核，未实施强停。`readonly_qualified`不证明PROCESS_TERMINATE权限或真实强停有效性；同步只读检查的1秒协作式期限也不等于独立helper硬超时。第一次确认实际停止为3.594秒，末样本3.625秒均含静止观测，常规COM中止有效。

15:51:10.131445另记controller `PermissionError`，晚于15:51:10.115441首次停止确认；部分progress/receipt因此仍停留在旧running/中止中状态。不能以这个写入错误解释先前15:51:06的内存保护触发。SMB读写共享/原子替换冲突只是候选原因，未稳定复现；本次主控后续动态文件读取改用允许ReadWrite|Delete的共享句柄，未据此宣称根因修复。详细身份、源路径/哈希和独立核验见[重启接续记录](<C:/Users/OS/Desktop/项目概览与进展/无线电刷方案/仿真/2026-09-07_ALEXZ任务派发/reboot_resume_dispatch_record.json>)。无第六次自动重试。

#### MX-05补充：0908启动标记先存在、后完整；保留原Desktop补身份绑定

2026-09-08 DESKTOP-0GM75OG／Windows／AEDT v261，c0908_s3启动器在`marker.exists()`后立即解析JSON，报`Expecting value: line 1 column 1 (char 0)`；标记生产脚本直接`open(final_path,'w')`再`json.dump`，随后同一路径成为完整JSON，指向原启动PID5176、空项目且idle。原生进程已成功启动，失败发生在身份绑定前，尚未建模／FEA。未保存真实竞争瞬间的文件字节或截图；源码、解析异常及随后完整回执支持非原子发布窗口的归因，不把它说成捕获了实际空文件。

恢复核原启动参数与脚本SHA、同PID创建时间/owner/exe、marker时序和版本、唯一ROT，以及全部已知Desktop身份；对原5176重新只读确认空项目/idle，核本批账本零调用后，仅补缺失的proof和两case身份文件。补绑定阶段0次新启动、0次FEA，原启动脚本和失败证据保留。实际恢复与哈希链：[恢复记录](D:/Maxwell/c0908_s3/launch_recovery.json)、[恢复脚本](D:/Maxwell/c0908_s3/recover_existing_launch.py)、[独立只读复审](D:/Maxwell/c0908_s3/review/launch_recovery_independent_review.json)。这些属于本次专属空Desktop，不授权接管其它窗口或对已开始场解的作业照搬此恢复。

独立无COM/FEA的小回归刻意暂停在最终文件打开后，确定性复现exists为真但JSON读到空内容；同目录临时文件完整关闭后再替换，则发布后读到完整样本。见[协议回归](D:/Maxwell/c0908_s3/review/marker_protocol_regression.py)及[测试结果](D:/Maxwell/c0908_s3/review/marker_protocol_test/result.json)。这是对文件协议模式的合成复现，不能当真实AEDT竞争瞬间的回放，也不证明所有SMB/共享句柄/崩溃持久性行为。后续启动器可采用原子发布及有界完整性/身份读取；本次被冻结的运行脚本未改，不宣称生产原子发布修复已集成。解析失败先定位握手阶段，不用固定sleep或再次Popen掩盖。

2026-09-08后续本机c0908_s4已把该发布协议实际接入新启动器：原生IronPython先向同目录临时文件写完整JSON并关闭，再用`os.rename`发布到事先确认不存在的最终路径；消费者在有界期限内核完整字段、本次run/PID、AEDT版本和启动时间区间。一次新Desktop启动正常绑定，随后12场批次全部完成，未重启或重复场调用。证据：[启动器](D:/Maxwell/c0908_s4/scripts/launch_local.py)、[实际原生标记脚本](D:/Maxwell/c0908_s4/scripts/native_start_marker.py)、[绑定凭据](D:/Maxwell/c0908_s4/exclusive_desktop_launch.json)、[执行审查](D:/Maxwell/c0908_s4/review/execution_review.json)、[完成回执](D:/Maxwell/c0908_s4/solver_completion.json)。这是当前本地文件系统及v261运行时下的一次实际成功验证，不扩展成SMB替换、已有目标覆盖或崩溃持久性的保证；s3旧被冻结脚本仍保持历史原样。

#### MX-05补充：AnalyzeAll返回后先读盘、后Save导致父场误判

2026-09-07 ALEXZ/v261，T0累计第6次在用户明确指定固定1 GiB物理余量后16:13:37～16:20:02正常完成，没有保护中止。worker在AnalyzeAll返回后先`native(ref)`读磁盘ASOL，判旧5轮未合格，失败分支才`project.Save()`；保存后活动ASOL已有第6轮，profile记`Adaptive Passes converged`和`Normal Completion`。第5/6轮ee分别0.3368320%/0.2357330%，de为0.1478963%/0.0930086%，均满足原连续两轮≤0.5%；活动统计对应2,024,244四面体。唯一BlockMap与按键名取数的解析器均正常，不能把该旧快照判为永久解析错误或再次求父P。

动作：保留worker旧判定与保存后的三份小原生证据，主控独立核对并要求保存、稳定读回后无求解重验/导出；源积分、共网格和完整矩阵继续按原门槛验收。此例支持在结果资格读取前完成工程保存并核实际落盘状态，不证明所有COM返回都延迟相同时间，不推广1 GiB为通用安全阈值。证据见[1 GiB续算记录](<C:/Users/OS/Desktop/项目概览与进展/无线电刷方案/仿真/2026-09-07_ALEXZ任务派发/reserve1g_dispatch_record.json>)及[源副本身份](<C:/Users/OS/Desktop/项目概览与进展/无线电刷方案/仿真/2026-09-07_ALEXZ任务派发/reserve1g_evidence/manifest.json>)。

2026-09-07 20:21，B三端口RZ主控审查误要求导出时与最终保存后的ASOL整文件SHA相等，导致12条假失败。导出前后快照与最终快照除ASOL SHA外其余属性相同，包括每模式全部11个原生场文件path/bytes/hash、profile、完整mesh及活动解/轮次/误差/能量；脚本明确在导出后再次Save，再生成最终验证。改为核各快照的实际语义和场绑定、同时保留当前最终ASOL真实哈希校验，174项通过，0额外FEA。初稿保留，见[B审查](<C:/Users/OS/Desktop/项目概览与进展/无线电刷方案/仿真/2026-09-07_ALEXZ任务派发/B_2d_controller_review.json>)及同目录`B_2d_controller_review_draft_asol_bytecheck.json`。旧ASOL字节未保留，具体元信息变化仅为有据解释，不能声称已逐字节证明，也不能将任何哈希变化都自动忽略。

2026-09-07 A3D P补充：保留的两份5300字节ASOL证明，导出后再次Save只改变base_index时间戳及末尾索引中3条记录的排列。全部8条索引名称/pos/lin/lvl不变，各pos仍指向原生块；恢复时间数字和索引排列可逐字节重建初次快照，实际解、完整mesh及场未变。只允许时间戳变化的检查器因此误拒；采用限定的末尾索引排列证明后，文件后处理恢复成功，0新增FEA。r2检查器保留索引容器、格式、换行和其他全部字节，8个偏移/能量/重复缺项/格式负例均拒绝；主控另做独立.NET正例及5个负例。初版与r2、失败和原始快照均保留。见[精确差异](<C:/Users/OS/Desktop/项目概览与进展/无线电刷方案/仿真/2026-09-07_ALEXZ任务派发/core0907_A_3d_P_asol_save_diagnosis.json>)、[修复审查](<C:/Users/OS/Desktop/项目概览与进展/无线电刷方案/仿真/2026-09-07_ALEXZ任务派发/core0907_A_3d_P_asol_save_repair_review.json>)及[最终主控验收](<C:/Users/OS/Desktop/项目概览与进展/无线电刷方案/仿真/2026-09-07_ALEXZ任务派发/A_3d_P_controller_acceptance.json>)。本例升级了“元数据变化可能”的解释为特定快照的字节证明；不能忽略任意ASOL变化、把本例固定8条索引当所有模式结构，或放宽三维完整网格文件SHA要求。

### MX-06／MX-07：数值方法

2026-09-07定向复核的配置细节：0906已跑通的field-only副本保存为`SolveFieldOnly=true`，同时`native_matrix_removed=true`；其`SolveMatrixAtLast`仍为true。因此不能把历史成功方法描述为“只关闭SolveMatrixAtLast”。证据为`D:/CodexHome/simulations/user_core_0906_20260906/U0906v6_filled_P_fieldonly_metadata.json`的saved_readback，以及下列validate_field_basis.py对field-only和无Lturn/Lwinding定义的联合检查。具体版本和源定义变化后仍须验证实际执行阶段，不能把这个配置组合当成通用API保证。此次仅定向核查，没有重跑旧场或获得前后峰值内存节约比例。

- [最终三场证据包](D:/CodexHome/simulations/user_core_0906_20260906/field_basis_bundle.json)
- [恢复端口参数及完整精度](D:/CodexHome/simulations/user_core_0906_20260906/port_results_from_field_basis.json)
- [三场与完整活动网格只读校验器](D:/CodexHome/simulations/user_core_0906_20260906/fea_review/validate_field_basis.py)
- [校验器回归测试](D:/CodexHome/simulations/user_core_0906_20260906/fea_review/test_field_basis_validation.py)
- [实际RZ方法对照](D:/CodexHome/simulations/user_core_0906_20260906/fea_review/axisym_filled_control/field_only_energy_control/field_only_energy_equivalence.json)

后续验证要点：先区分当前声明需要的证据层级。原案例422项检查/197个文件只是这份证据包规模，不是其他任务必须凑齐的数量或物理准确度等级。

2026-09-07三端口RZ实证：两个独立几何各六个真实模式、各自P自适应后五个固定网格单pass响应，完整1 A端口、24个单匝。Negative coil对应本例实测Jy=-1 A，未激励为0；能量为27不重叠域`0.5 B·H·2πX`平面SI积分，A字段头为向量`<0,Aphi,0>`，磁链由逐匝`-2π∫rAphi dA/area`求和。不可把另一接口的rA标量再次乘r，源符号仍按实际定义校准。两个模型的完整物理mesh块（节点/单元/边界等）分别一致，仅排除已逐项审查的外层时间/版本/索引偏移；这不是三维完整网格文件SHA要求的替代。两套能量矩阵、DLD、四种P端Lsc及磁链核验通过，仍无独立网格/外边界或小差分精度认证。证据：[A审查](<C:/Users/OS/Desktop/项目概览与进展/无线电刷方案/仿真/2026-09-07_ALEXZ任务派发/A_2d_controller_review.json>)、[B审查](<C:/Users/OS/Desktop/项目概览与进展/无线电刷方案/仿真/2026-09-07_ALEXZ任务派发/B_2d_controller_review.json>)。

### MX-08：场图遮罩

- [原错误点分类与逐面距离](D:/CodexHome/simulations/user_core_0906_20260906/geometry_review/cad_mask_diagnostic/cached_vs_occ_classification.json)
- [最终13点及解析CSG、顺序复核](D:/CodexHome/simulations/user_core_0906_20260906/geometry_review/cad_mask_diagnostic/per_solid_guard_cache_difference.json)
- [按原件SHA绑定的特定几何guard](D:/CodexHome/simulations/user_core_0906_20260906/geometry_review/cad_mask_diagnostic/profile_guard.py)
- [最终v2场图、单位与实际统计](D:/CodexHome/simulations/user_core_0906_20260906/geometry_review/field_postprocess/field_basis_v2_profile_guard/field_basis_postprocess_summary.json)

原guard的四个r-z区域仅对已证明的0906几何有效。新模型应重新推导/验证几何谓词，不复制那些半径和高度。旧整体AND预测“共同集合不变”已被实际逐实体重分类覆盖；这是预期推断被反证后纠正，不是为凑数修改结果。

### MX-09：报告和依赖复用

- [实际报告生成器及重复核验调用](C:/Users/OS/Desktop/项目概览与进展/无线电刷方案/仿真/2026-09-06_用户0906磁芯出线孔/build_field_basis_report.py)
- [实际浏览器渲染QA实现](C:/Users/OS/Desktop/项目概览与进展/无线电刷方案/仿真/2026-09-06_用户0906磁芯出线孔/render_report_qa.mjs)
- [最终目视交付记录](C:/Users/OS/Desktop/项目概览与进展/无线电刷方案/仿真/2026-09-06_用户0906磁芯出线孔/report_visual_qa/final_review.json)

下一次实现优化时，先把纯数值验证、场图生成、报告排版拆成可独立失效的步骤。验证方法不降级，避免纯措辞修改重做几何分类、场数据解析和FEA。尚未实装的优化写为策略，不能写成已达到某个提速倍数。

### MX-10：CAD体积与网格体积必须分开核查

2026-09-09，本机DESKTOP-0GM75OG、AEDT 2026 R1/v261，旧轴向单半磁芯＋8个圆环，原STEP未改。D0默认曲面工况虽有4轮自适应收敛和原生8源矩阵/磁能互核，磁芯GetObjectVolume为4479.800172 mm³，场积分∫1 dV换成mm³却为4428.713016（−1.1404%）；T01原生CAD39.154300，对网格36.423099（约−6.98%）。不能只用体网格MaxLength或能量误差证明细圆截面已准确离散。

D1同一CAD/匝位置，AssignTrueSurfOp手动SurfDev=0.01 mm、NormalDev=5°，同时收严场自适应目标至0.15%；5轮完成后磁芯网格4476.629744（−0.0708%），圆环最大体积偏差约0.745%。完整8匝磁能10.86897353→10.87445872 µH。这里还改变了源分组和线性求解器，电感变化不归因于孤立的曲面参数；体积读回直接证明两次实际曲面离散不同。参数不成为其他几何默认值。

最小防复发检查：分别保存原生CAD模型单位体积与场积分SI体积，对关键薄壁/圆导线量化偏差，再决定是否需显式曲面加密；先核单位，不给三维能量额外乘2πr或体积换算系数。证据：[D0核验](D:/CodexHome/simulations/axial_single_20260909/D3_a60_e0p5_h1p2_v2/validation.json)、[D1核验](D:/CodexHome/simulations/axial_single_20260909/D3_a60_e0p15_h1p2_w8pcg_curve5/validation.json)、[报告](<C:/Users/OS/Desktop/项目概览与进展/无线电刷方案/仿真/2026-09-09_旧轴向单半磁芯8匝自感/单半磁芯8匝_盲测仿真报告.md>)。

MX-03/MX-05补充：D1虽然改为单W8端口和PCG，5轮场收敛后Lturn仍报Insufficient memory，不能宣传此方法已解决矩阵内存问题。正常Save后ASOL、5轮场及8匝J积分保留，无求解恢复磁能10.87445872 µH；矩阵导出明确无解数据，表中保留缺失。未以D0矩阵替代D1矩阵。见同目录status_at_matrix_failure.json、failure_messages.json、recover_fine_field.py及完整原生文件manifest。场可恢复不等于完整矩阵已恢复。

#### MX-10补充：显式偏差参数可能未被保存（v261）

2026-10-02，v3磁芯任务，AEDT 2026.1.0。脚本传入`ManualSettings`及`SurfDev=.02mm`、`NormalDev=10deg`，但选择码均为1；实际保存的Curved块只有Choice=1，两个偏差值完全未保存。7轮场能量收敛后，16个圆环网格体积仍较原生CAD少约6.98%，两磁芯少约1.07%／1.17%。这反证“函数调用提供了显式值就已生效”。改用当前版本已验证的Choice=2，新独立运行的保存块包含0.02mm与10deg；同日第四轮已完成场的只读抽查中，两磁芯体积偏差约−0.145%／−0.163%，P1／S1约−2.839%／−2.829%，证明本例保存控制的修正确实改变实际曲面离散；全工况最终体积验收仍未完成。证据[早期体积抽查](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/early_corrected_volume_check.json>)。不能仅凭保存块宣称几何误差已降低，也不能把一次实体抽查当完整验收。

最小防复发检查：第一次新建网格设置后、昂贵求解前，读取保存的MeshSetup，核选择码和实际数值均存在；然后仍核实体体积。这里只验证v261本例的保存行为，不猜测其他版本枚举值。源证据：[设置反例与读回审查](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/surface_control_audit.json>)、[被覆盖的粗场体积](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/aligned_coarse/PS/field.json>)。

#### MX-03／MX-05／MX-06补充：v261用户暂停及可携带校验依赖

2026-10-02，DESKTOP-0GM75OG、AEDT 2026.1.0的v3任务。用户要求暂停换机时，先按完整脚本路径、PID/创建时间核对并停止本任务调度器，避免Stop返回后自动进入下一工况；再核独占桌面、停止原生求解。正常Stop返回后3dnms仍存活，立即中止仅本任务并确认工作进程退出，Save后读回ASOL/实际网格。下移修复工程保留第一轮1,600,575四面体及真实场；16端子J、实体积分能量与原生能量核对通过，第二轮被用户中止，不能宣称第二轮完成或网格修复最终通过。证据：[暂停与保存](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/user_pause_verification.json>)。打包字节校验与另一设备实际重开/续算验证必须分开记录。

同例早期第七轮保护的直接触发为提交余量不足，不是原生OOM；用户明确授权D盘32GiB分页文件后，实际活动分页文件与提交上限即时增加，无重启；随后对齐第七轮及P/S场完成。该结果不证明所有Windows机器均可无重启生效，也不把增加分页文件当通用默认动作，系统修改仍须授权并查实际生效值。证据：[实际生效](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/pagefile_change_status.json>)、[对齐校验](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/validated_fields.json>)。

对齐PS/P/S同实际网格、真实端子电流、能量及有符号B叠加通过后，线性能量恢复完整端口参数；相同数据在Python3.12和Ansys自带Python3.10/NumPy1.23.5均通过。首次将CPython3.12二进制依赖路径插入3.10解释器导致校验导入失败，不能据此重跑FEA。换机包随带标准库解析器，验证器按解释器ABI选择数值依赖；源数据和旧基准哈希仍检查。此处只证明源/导出方法一致和一次对齐6→7轮细化，不证明三位置全部完成、互易性独立验证或实物/交流损耗准确度。证据：[交接与依赖](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/00_换机续算交接.md>)、[细化记录](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/aligned_refinement_sensitivity.json>)。

#### MX-03补充：分页峰值不等于SSD擦写，本例CIM失败后D盘SMART读回成功

2026-10-02 v3任务暂停后，本机D盘对应物理盘2，型号报告NVMe HYV1TBX4(GR)，约1.024TB。Windows分页占用快照：新增D盘32GiB文件峰值7854MiB（约7.67GiB），不能换算累计写入。Get-StorageReliabilityCounter对三盘均返回CIM不可访问；标准只读NVMe健康查询在D盘成功，C盘两种查询均返回Windows错误1。D盘设备报告生命周期主机写入3,429,164,032,000字节（3.429TB）、Percentage Used 0、Critical Warning 0、Media Errors 0、温度约40°C。尚无该作业前SMART基线及确切型号官方TBW，故不能给本轮擦写次数/写入增量/寿命消耗百分比；当前字段未显示明显磨损告警，不作绝对无损保证。原始证据：[盘符、分页与CIM结果](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/ssd_current_snapshot.json>)、[原生协议读回](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/ssd_nvme_health_query.json>)。

v3首次下移第二轮网格质量错误与内存保护分开：CAD实体有效，错误点在内磁芯内且距外圆柱面约0.1155mm，未落入线圈；在独立运行中对该面增加0.25mm网格约束，首轮完成，但第二轮由用户暂停，最终修复仍未验证。此为诊断与待验恢复记录，不把0.25mm或SkipMeshChecks策略提升成通用成功方法。见同项目lower_mesh_quality_diagnosis.json与user_pause_verification.json。

## 如何增加或更正经验

优先更新已有症状对应条目；确有新类别才分配新的稳定ID。至少记录：软件/库版本、可观察现象、证据路径、采取动作及实际结果、适用条件、尚未排除的原因、最小防复发检查、覆盖的旧判断。没有可核验证据的猜测留在项目待查项，不提升成共享规则。

源文件迁移或设备更换时，更新指向新证据的链接并验证身份；资料不在本机就明确缺失，不能凭索引文字宣称已经复核。原始项目及失败数据仍归原项目管理，技能不创建副本或后台同步。

#### MX-08补充：v261原生观察面与空白表反例（2026-10-03）

本例AEDT 2026 R1/v261保存完整Maxwell3D场，在临时NonModel矩形的NonModelFaceList绘制Mag_B，ExportModelImageToFile原生导出left/isometric通过；初始1000 µT上限小于显示最大1433 µT，改2000 µT后未截断。只能表示截面显示成功，不等于全三维空间峰值验证。CreateReport接受静态标量表达式且产出带Ansys标识PNG，仍曾只有表头；函数返回、文件存在和软件标识不能代替视觉QA。

同日恢复覆盖“CSV导入未成功/LOG8不可用”的早期状态：默认工具身份实为CodexSandboxOffline，正常用户OS会话启动本任务专用空桌面后，相同源工程LOG8、三维结构叠加观察面B_Vector及导入数值表全部成功。身份差异有直接证据，精确许可/只读内部根因尚未确定；优选子网改变锁地址但未修复旧只读问题，不能只归因网络。核实际Windows身份，不凭用户目录名推断执行身份；不猜测改注册表或重跑FEA。

正确标准量是B_Vector，早期Vector_B失败不是本版本矢量图不受支持；见[Ansys v261官方标准场量](https://ansyshelp.ansys.com/public/views/secured/electronics/v261/en/subsystems/Maxwell/Content/Maxwell/PlottingStandardFieldQuantities.htm)。本例统一箭头长度、颜色映射B；ArrowSize大则遮挡，小则难读，必须看实图，不能把长度解读为B幅值或把单平面箭头称全空间场线。原生表面Mag_B规则条纹图留为诊断，未交付或用来认证峰值。

ReportSetup恢复为：静态占位表达式→CreateReport Fields/Data Table→ImportIntoReport已核验CSV→DeleteTraces占位。原生表显示Imported且三行数值完整，CSV自动把输入µH转nH，1000倍逐行核对通过；这是软件原生排版导入数据，不是原生矩阵直接提取。最终图逐张检查、绑定哈希，0新增FEA，专用桌面正常退出。ASOL当前哈希与求解最终交接清单相同；早期PS导出时的ASOL快照哈希不同，不能将过时快照当当前目录基线。原生导出前后哈希检查与交接包身份校验分别保留。

详见[项目实证与恢复脚本](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/原生场图导出经验_20261003.md>)、[最终图片与源身份QA](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/2026-10-03_原生宣传图/大厂参考精选图/视觉QA与交付校验.json>)。本机精确ROT/COM成功、远程只读ROT失败仍仅作已观测事实，不泛化环境。

#### MX-08补充：v261真实CAD截面轮廓与H/B配套图（2026-10-03）

本例在保存完整三维场中，对两磁芯及16匝实体执行Section（CreateNewObjects=True、SectionPlane=YZ、NewPartsModelFlag=NonModel），从新截面CreateObjectFromEdges提取原生轮廓。GetEdgeIDsFromObject返回值显式转int后生成62段线；首轮字符串ID未生成线，不能据此认定Section或边提取不支持。Selections限定轮廓和观察面，避免把完整3D背后轮廓混入正视截面。轮廓沿视向偏置0.02mm仅防共面闪烁，Y/Z真实位置未改；偏置须声明，不能修改场的采样位置。

同一x=0平面原生Mag_H和Mag_B、LOG8分别导出，实际圆截面与磁芯轮廓清楚。H首图显示最小3.622e-4A/m低于1e-3下限，最终修正至1e-4～500A/m重新原生出图并逐张检查；最大282.7A/m未截断。B为0.1～2000µT，显示0.1385～1433µT。标量等值边界不是磁力线；H/B单位不同，不能直接用相同颜色比数值。源AEDT/ASOL导出前后实际哈希相同，0新增FEA，专用桌面正常退出。参数只适用本例，不成为通用色标或显示偏置默认值。见[轮廓图与原生回执QA](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/2026-10-03_原生宣传图/伍尔特式截面轮廓图/视觉QA与交付校验.json>)及[项目导出经验](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/原生场图导出经验_20261003.md>)，不提升为全空间峰值或实物验证通过。
同例颜色细化补充：8级Fringe、SmoothShade=False在宽LOG范围呈大色块。m_nLevels改64、Tone、SmoothShade=True后，Filled=True仍显示密集等值边界；实测改Filled=False才留下原生渐变与CAD轮廓，H/B两图均查看通过。Filled=False不是关闭Tone彩色显示，不按参数名称猜测效果；[官方PyAEDT源实现](https://raw.githubusercontent.com/ansys/pyaedt/main/src/ansys/aedt/core/visualization/post/field_data.py)的默认Filled=False也可作API依据，但最终仍以本版本实图为验收。图例稀疏标签不等于颜色级数；PNG像素、色标档数与FEM精度须分开。64级只细化显示，未新增解或网格。范围、源工程和活动ASOL哈希均保持相同，专用桌面退出；r4带密线试图保留，r5为交付。证据仍见上方同一轮廓图QA及项目经验，当前入口已更新为LOG64。
#### MX-08补充：v261三维曲面原生Mag_B显示恢复（2026-10-03）

早期三维表面试图规则竖向灰条由本次已验证显示组合覆盖：真实两块core全部GetFaceIDs→Surface/FacesList/Mag_B，CAD面全透明、场图不透明/MapTransparency=False；真实CAD边GetEdgeIDsFromObject转int→CreateObjectFromEdges(NonModel)叠加，Filled=False、Tone、SmoothShade=True、LOG64。立体与俯视3840×2400原生ExportModelImageToFile均实际查看通过，规则条纹消失。由于同时改变多个参数，不能单独归因或把本例色标推广为通用值；个别轮廓受场三角片遮挡短断续，长标题省略均记在QA。

此例全磁芯表面图显示最大19.51mT与此前x=0截面1.433mT属于不同采样域。截面最大不是整芯最大；原生表面最大也未经材料侧界面/局部网格独立性认证，不能直接作实际饱和余量。橙/蓝线圈几何颜色不是B色标，不透明表面会遮内部绕组；俯视可辅助确认贯通孔与槽。没有新增FEA、没有保存源工程，源AEDT/活动ASOL哈希相同，专用空桌面正常退出。

证据：[原生三维图与来源QA](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/2026-10-03_原生宣传图/三维磁密表面云图/视觉QA与交付校验.json>)、[项目方法与边界](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/原生场图导出经验_20261003.md>)；原始脚本/回执在同输出目录的三维表面控制_r1_LOG64。之前规则条纹试图仍保留为历史反证。

#### MX-08补充：v261真实三维剖切、原生向量读回与采样域差异（2026-10-04）

同物理网格P/S线性保存场，CalculatorWrite全网格B向量→目标CalculatorRead(Fields)→AddNamedExpression→有符号系数组合，本例8,955个CAD内部点上P+S对原PS的L2差0.001589%，工作系数组合对独立向量计算约7.6e-13%，原生读回通过。频率进入条件电路波形，不能叫新增100kHz非线性场求解或实测；完整周期选最大|B|相位，不能默认原边电流峰值相位。

显示副本DuplicateAlongLine(NewPartsModelFlag=NonModel)→移回原坐标→Split(YZ/NegativeOnly)，原求解实体不动；面边中点均在剖切平面识别切面，半圆柱端点会产生假阳性。NonModelFaceList上画组合B，灰色半体、橙/蓝半圈绕组与真实CAD边显示内部结构。原生3840×2400实图检查、源AEDT/ASOL哈希不变、零FEA、专用桌面正常退出；仅适用于已验证v261本例，不把同网格误差当网格独立或实物验证。

本图切面显示最大81.7mT，1mm间距、排除距CAD壳面0.15mm的3D内部采样最大31.3mT。必须分别报告；前者局部材料侧位置/网格未认证，后者漏掉边界带和采样间点，两者均不保证整芯极值。不能以较低体内值覆盖图例，也不无证据认定较高显示值为数值异常。自定义量原生标题未自动追加T，单位由已核验矢量导出明确，在说明中写清。

约2.4GB寄存器首次用IronPython hashlib逐块转换观测约2MB/s；CPython同文件SHA约5.9秒。改System.IO.FileStream＋System.Security.Cryptography.SHA256.ComputeHash后原生链通过，缓存核完整哈希/身份再复用。首次受控停止仅自建无FEA后处理实例，核PID/创建时间/exe、文件写完和源哈希；失效锁核PID后归档。该性能数值不推广为通用阈值。

证据：[原生图、源身份和数值QA](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/2026-10-04_24W_100kHz饱和评估/交付校验.json>)、[项目方法](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/原生场图导出经验_20261003.md>)。CAD内点到真实shell求距离，保留孔/槽反例；到整个solid距离0不能作内点距边界证明。本项目材料/电流/功率不进入通用默认值。


#### MX-08补充：用户指定90°扇区默认展示（2026-10-04）

参考旧报告paper_3d_density_cutaway.png只复用切去四分之一的展示样式，旧2D轴对称物理不作为当前v3基线。v261对2磁芯/16匝的NonModel副本Subtract前方x>=0/y<=0盒体，保留270°，原求解实体未改；两个径向面原生B、LOG64 Tone、3840×2400、标题带T，已实际查看。沿用24W条件模型与此前3D内部采样峰值时刻，不能叫实测或新非线性100kHz求解。原半剖PNG哈希不变、3D重组校验通过、源AEDT/ASOL哈希不变、专用桌面退出。默认视图是用户明确偏好，方法/色标以实际模型验收，不推广本项目数值。证据：[90°原生图和QA](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/2026-10-04_24W_100kHz饱和评估/90度剖切交付校验.json>)。


#### MX-08补充：v261原生相位动画与ShowHeader反例（2026-10-04）

真实同网格P/S线性字段读回，38个相位、90°显示剖切、两透明度，76张3840×2400原生PNG，固定LOG64。0新FEA、源AEDT/ASOL及原静态图哈希未变；原生P+S残差与4个代表相位在8,955体内点重组核验通过。无损WebP四个代表帧解码RGB与源PNG逐像素相等，MP4完整解码38帧，专用桌面退出。电路电流为条件预测，不是实测或独立非线性瞬态。

r1误把ExportFieldPlot的True当包含数据，实际只得195字节头、无ElemSolution，被数值校验拦住；[v261官方接口](https://ansyshelp.ansys.com/public/Views/Secured/Electronics/v261/en/Subsystems/HFSS/Subsystems/HFSS%20Scripting/Content/ExportFieldPlot.htm)说明该参数为ShowHeader。r2改False得到完整数据，解析每绘图ElemSolution的min/max再检查共同色标，失败头和运行快照仍保留。一次读入两基场后批量出帧，避免每帧重新读入大字段。固定LOG范围的分辨率与帧像素/场精度仍分开。

原静态图本例为P正峰值且对应内部采样磁密峰值；这不是“原边最大必然整芯最大”的证明，切面/体内/连续域仍分开。|B|两次峰值颜色近同，不能解读为场方向未反转。[项目动画QA](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/2026-10-04_24W_100kHz饱和评估/相位动画_90度/animation_QA.json>); [详细说明与原始帧](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/2026-10-04_24W_100kHz饱和评估/相位动画_90度/00_相位动画说明.md>). 不复制本项目的材料、电流、输出电容或色标为通用参数。

本例独立审查补充：[原始数据重算与媒体检查](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/2026-10-04_24W_100kHz饱和评估/相位动画_90度/独立审查/00_独立审查报告.md>), [机器凭据](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/2026-10-04_24W_100kHz饱和评估/相位动画_90度/独立审查/findings.json>). 审查者直接重算全周期体内向量与全部绘图数据，方法一致性通过；仍未证明网格独立或实测。并列峰值措辞和WebP容器时长已据审查修正，原媒体与求解数据未改。Pillow info在load前滞后，实际RIFF ANMF时长与名义fps计算区分；修正导出验收脚本读取容器帧头，保留原QA快照。

独立审查方法提升（2026-10-04）：本次独立实现直接检查矢量重组与全部ElemSolution实际载荷；修订终审又发现finisher中visual_QA、入口通知和经验生成模板残留旧措辞，主报告正确并不足以阻止后续重新导出复发。补齐模板后只抽取webp_durations函数验证、编译整个脚本，未执行编码/求解主流程；修订回执绑定16个最终文件，最终化重新核SHA。已提升为执行手册第7章“用户要求独立审查时”，不要求每个普通小修改都派独立Agent。[原终审及问题历史](<D:/项目概览与进展/10_项目资料/无线电刷/工程与测试/仿真/2026-10-02_v3磁芯/2026-10-04_24W_100kHz饱和评估/相位动画_90度/独立审查/document_revision_review.json>)。本轮只补方法/路由；新的技能文件身份见项目“技能经验补充_20261004”，原数值审查仍绑定其原始数据版本。
