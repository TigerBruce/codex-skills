# 猫项圈 HFSS 踩坑与有效做法

读完后，执行方应能在导入、成网、两步链接、运行和报数之前拦住已发生的错误。本页按 2026-11-12 专家最终记录整理，历史数值均为据专家记录，未在本次重跑或独立复算。适用对象是本项目带 µm 级细节的器件与扫描猫组合；不要把个案限制推广为所有 HFSS 模型的物理定律。

证据路径约定：`P = E:/ANSYS_Project/RF/CAT_COLLAR_SIM_R2/`；下文 `P/...` 均相对此工程。另有三个完整来源：

- **专家踩坑记录**：`C:/Users/Administrator/.claude/projects/E--ANSYS-Project-RF-NRF54-FRONTEND-LOCAL-R1/memory/pitfalls-log.md`，只采用其最终修正后的结论。
- **专家错误表**：`C:/Users/Administrator/.claude/skills/hfss-preflight-review/SKILL.md` 的“已经犯过的错误”。
- **项目经验库**：`E:/ANSYS_Project/RF/NRF54_FRONTEND_LOCAL_R1/KNOWLEDGE/RF匹配与天线经验库.md`，历史段落须连同文末“2026-11-12 更正与补充”读取。

## 几何导入与 STL

- **扫描猫裁切后报 1005**。现象 → Subtract、Intersect、裁切留下 0.13–0.63 µm 碎面，TAU、Classic 都失败且无面号；原因 → 皮肤布尔残片，X1 修碎面、X2 设 0.02 mm 去特征仍无效；做法 → 保持猫体几何，材料对照只改材料，距离对照整体刚体平移；证据路径 → 专家踩坑记录；`P/evidence/S3m/X1_sliverMesh`、`X2_catRes`、`X3_micAir`、`X5_cat3p0`。
- **距离标签不能代表可制造间距**。现象 → 2.4 mm 工况的 PC 外壳局部已距皮肤约 0.1 mm，更近工况会压入皮肤；原因 → J1/J2 标称距离没有表达外壳最近间隙；做法 → 用原生二分测距和 `cat_move.json` 核对；3.0 mm 工况用整猫 Z 向 −0.6 mm 平移，不重新裁切；证据路径 → 专家踩坑记录；`P/evidence/S3m/X4b_cat1p96`、`X5_cat3p0`。
- **STL 导出准备中的 Delete 失败**。现象 → 保留 3D 组件实例时，清理导出副本报错；原因 → 组件实例不能按普通实体处理；做法 → 仅在导出副本中先删 3D 组件实例，再导出扫描猫 STL，保留原始扫描文件；证据路径 → 专家踩坑记录末尾 X8 导出记录；`P/scripts/x8_remesh_cat.py`。
- **重网格化后出现短边、非流形边或多个实体**。现象 → h8/iso 0.45 出现 9 µm 边，h8c 脚边有 88 三角形孤岛；原因 → surface-nets 等值面与棋盘状体素及离散小连通域；做法 → 处理棋盘体素，逐次检查封闭性、非流形边、最短边和连通域；执行 `x9_keep_largest.py` 去孤岛后重查，不能只看总面数。iso 0.4 的成功参数是案例起点，不能代替每次几何验收；证据路径 → 专家踩坑记录；`P/scripts/x8_remesh_cat.py`、`P/scripts/x9_keep_largest.py`、`P/evidence/S3m/X9d_febiIE`。
- **3D 组件创建只报通用错误**。现象 → 缺坐标系报 must be included，多余坐标系报 not used，嵌套 `NANO_mXTEND1` 只报 Command execution error；原因 → `IncludedCS` 必须恰好列出部件实际使用的坐标系，本案例加密组件不能嵌套；做法 → 按原生消息逐项核对实际坐标系，不用“全部坐标系”兜底，不把加密组件强行包进新组件；证据路径 → 专家踩坑记录 Mesh Fusion 条目；`P/evidence/S3m/F1_fusionX8`、`F3_fusionX8`。
- **融合设计复制失败或工程无法文本检查**。现象 → 776 部件的融合设计 CopyDesign/Paste 报 0x80020009，加密组件宿主文本不可读；原因 → 本案例融合设计和加密组件限制；做法 → 不靠复制粘贴迁入宿主；使用源案例公开宿主和其 `proof.json` 所登记的审计命令，记录真实来源；证据路径 → 专家踩坑记录；`P/evidence/S3m/F4_fusionX8`、`N1c_source`。
- **铜几何错误也可能通过配置审计**。现象 → 弧形馈线被画成直角细线、RF4 被 x = 8 mm 简化边界短接，或 RF6 留 0.39 µm 残片；原因 → 配置正确不能证明源轮廓、网络拓扑和几何洁净；做法 → 按已有 C9 白名单核源铜、C10 查共边及点接触并对网表、全对象全材料跑 sliver 门禁；只改局部不能只扫局部；证据路径 → 专家错误表 2026-11-05/06；`P/evidence/S3c1/U`；[几何洁净门禁](geometry-cleanliness-gate.md)。

## 成网失败根因

- **器件周围计算域过大即失败**。现象 → T1b 仅放大 X6 空气盒、不放猫，仍 TAU 约 80 min 失败、Classic 拼接失败；原因 → 本器件 µm 级细节与过大的单一计算域组合；做法 → 器件维持独立小计算域，使用已验证的两步法；不能靠继续简化远端猫体解决该触发因素；证据路径 → `P/evidence/S3m/T1b_bigAir`；`P/evidence/S3m/TWO_STEP_SUMMARY_20261112.md` §2.1。
- **FE-BI 单独触发器件成网失败**。现象 → N1b 用 FE-BI 时 TAU 约 2 h 50 min 失败，其他配置相同的 N1c 用 Radiation 时约 1 h 15 min 成网、约 244 万四面体；原因 → 本器件与 FE-BI 的组合；做法 → 源器件保留小域与 Radiation，不用 FE-BI；证据路径 → `P/evidence/S3m/N1b_source`、`N1c_source`；两步法总结 §2.1。
- **对照实验实际用了另一种网格器**。现象 → 无器件时 Auto 选 Classic，不能直接回答 TAU 对猫几何的兼容性；原因 → 把 Auto 设置名当作实际执行算法；做法 → 先读 profile 的 `Mesh ... Type: Classic|TAU`。T4/T5 强制 TAU 对猫加空气、猫加颈组织分别约 14 s、18 s 成网；本器件的 Classic stitch 失败不能另作根因。诊断指定网格器须遵守 H4，正式模型仍按已验收方法；证据路径 → 专家踩坑记录 Corrections 与 T4/T5/X10；`P/evidence/S3m/X8t4_tau`、`X8t5_noDevice_tau`。
- **设置 Mesh Fusion 后仍整体失败**。现象 → F4b profile 只有一条 TAU、一条 Classic，Mesh Fusion Preprocessing 为 0 s；原因 → `SetDoMeshAssembly` 没有证明分组件独立成网；做法 → 以 profile 独立分块网格行为为验收依据，未见分块行不得把融合当作已生效的修复路线；证据路径 → `P/evidence/S3m/F4_fusionX8_mesh_b`；两步法总结 §2.2。
- **内存平稳后变化被误报为推进**。现象 → X8/X9d/X10 长时间单线程且内存平稳，之后内存变化；原因 → 本组案例是 TAU 放弃、Classic 后备启动；做法 → 对照 profile、资源曲线和日志时间线辨认阶段；CPU 忙或内存变化都不能单独证明有效推进，停止仍严格按 H6；证据路径 → 专家踩坑记录 T4/T5/X10；相关 `P/evidence/S3m/*/mesh/resources.jsonl`。
- **预检阈值命中不等于该几何必错**。现象 → C3 面数比 2.21 倍，按面积与过孔数归一化后只多 29%；微小接触数值残差也曾被阈值误拦；原因 → 未区分规模差异和数值容差；做法 → C1/C2 先通过，再把例外限定到经审批的模型 SHA、具体 fid/bid 和网格兜底条件，不全局跳过诊断；接触 ≤ 1 nm 的数值重合口径仅用于获批场景，不扩大成所有几何门禁的通用阈值；证据路径 → 专家错误表 2026-11-04。

## 两步法近场链接

- **目标里有散射体却只得到源远场**。现象 → FEM 目标包围源，即使放 PEC 块也不体现预期散射，挖掉源区又报 cavity ID；原因 → 本链接使用总场空间端口处理，入射场从目标 Radiation 边界进入；做法 → 本路线目标采用纯 IE：Hybrid Modal Network、猫阻抗体加 `AssignHybridRegion Type IE`、无 FEM 区；证据路径 → `P/evidence/S3m/NFtoy2` 至 `NFtoy11`、`NFtoyIE2`、`NFtoyIE3`；两步法总结 §2.3。
- **源激励改变后目标仍读旧场**。现象 → Edit Sources 改动没有及时体现；原因 → 近场链接复用缓存；做法 → 更新源激励后先 `ClearLinkedData()` 再读取/求解目标，记录源设计、激励和缓存刷新；证据路径 → 两步法总结 §2.4；`P/evidence/S3m/N2_catIE`。
- **目标功率表不能代表目标辐射效率**。现象 → `CatIE_pw.csv` 回显源功率；原因 → 链接功率字段的归属不是整猫远场积分；做法 → 按 `CatIE_ff2.csv` 的 2° 复数远场网格积分，并用源参考面入射功率归一化；证据路径 → 两步法总结 §1；`P/scripts/two_step/ffpower.py`；`P/evidence/S3m/N2_catIE`。
- **单向链接的反作用误差尚未闭环**。现象 → 小模型挡块距偶极子 0.37 λ 时场残差约 20%；原因 → 两步法忽略目标对源器件的反作用；做法 → 将本例反作用误差列待验证，不把小模型残差直接当本例误差条；对外按仿真结果报 8.9%，不堆小数位；证据路径 → 两步法总结 §1；`P/evidence/S3m/NFtoyIE2`、`NFtoyIE3`、`N2_catIE`。

## 求解设置

- **IE 默认加密造成求解规模膨胀**。现象 → 约 8.8k 三角形变 52k，hf3d 37 min 后代码 100 退出；原因 → 默认波长加密显著增大规模，退出是否内存所致仅为推断；做法 → 按本路线关闭 `DoLambdaRefine`，仍核对收敛；关闭后记录为 3 轮、约 7.5 min，内存原总结记为“14 G”（GB/GiB 未注明，精确单位待核）；证据路径 → 两步法总结 §2.5；`P/evidence/S3m/N2_catIE`。
- **求解器被接口或边界悄悄切换**。现象 → 新 setup 回到 Direct，或 FE-BI/IE 令 setup 变为 Domain Decomposition；原因 → API/边界会重置实际求解器；做法 → 保存回读并与批准的 `--expect-solver` 比较；FE-BI 单独也能触发切换，不能只检查 IE；证据路径 → 专家错误表 2026-11-03；专家踩坑记录；两步法总结 §2.7。
- **小模型构建在求解前失败**。现象 → 真空盒 Solve Inside 为假、PEC 盒 SolveInside 为真，或布尔工具名 `hole` 被当过孔；原因 → 材料/求解属性不兼容和审计名字正则碰撞；做法 → 真空与 PEC 按允许属性建模，需要排除内部求解的介质用适当有损材料；工具取不混淆过孔的名字；非过孔例外提供实体依据；证据路径 → 两步法总结 §2.7；专家踩坑记录 Near-field link。
- **转换后配置可读却已失真**。现象 → 32 边过孔、约 3.1 万面阻焊实体、约 1 nm 侧壁倾斜、Classic/Auto 不一致，或层叠材料/阻焊开窗丢失；原因 → 默认导出设置与转换字段损失；做法 → 执行已有 C1–C8 和源包→EDB→原生几何回读，实体按 ID 查名称材料，例外只覆盖具体面；证据路径 → 专家错误表 2026-11-02 至 04；项目经验库第 27 条；[导入与导出](odb-import-and-export.md)。

## 内存

- **无损组织超出预算**。现象 → σ = 0 对照第 2 轮峰值约 106.6 GiB，第 3 轮预计 128–149 GiB；原因 → 无损场扩展到全身，历史有损案例约 58 GiB；做法 → 无损对照单独做资源预算，预计超限不提交下一轮；不能把有损案例峰值直接沿用；证据路径 → `P/evidence/S3m/M3_mechanism.md`、`M3_stage_review.json`；专家踩坑记录 Memory。
- **简化远组织几乎不省内存**。现象 → 距器件 38 mm 外组织改肌肉表面阻抗，效率只变约 0.003 dB，但峰值约 61.9 对 58 GiB；原因 → 该模型内存主要来自板和外壳细节；做法 → 先看资源剖面，不能把减猫面数当必然节省内存；Zs≈50.8+j6.1 Ω 仅对应此例 2.44 GHz；证据路径 → 专家踩坑记录 Memory；`P/evidence/S3m/X6_farImp`。此局部替代试验不代表整猫遮挡影响只有 0.003 dB。

## 脚本链和运行机制

- **跳过网格审查无法启动 solve**。现象 → 缺 `mesh/review.json` 被拒绝；原因 → `s3m_case.py` 有阶段门禁；做法 → prepare → mesh → review → solve → `s3m_review_solution.py` → `s3m_post.py`，不伪造阶段文件；证据路径 → 专家踩坑记录 Scripts；`P/scripts/s3m_case.py`。
- **prepare 重试或中途改审计脚本使案例失效**。现象 → 失败 prepare 留副本，修改绑定文件后 mesh/solve 拒绝；原因 → 案例身份由 `proof.json` 哈希绑定；做法 → 重试用新案例名；改审计脚本前查等待中的 prepared/meshing 案例，必要时新名重新 prepare；本次只改文档，不改脚本；证据路径 → 专家踩坑记录 T1_bigAir/BOM；两步法总结 §2.6；`P/evidence/S3m/T1_bigAir`。
- **求解期间 launch 拒绝新 AEDT**。现象 → `hf3d.exe` 在运行时无法启动新实例；原因 → 本项目 `launch()` 的占用门禁；做法 → 在场求解前或结束后准备新案例，不绕过项目运行器。脱离终端启动需配完成通知或轮询 `state.json`，不能凭 Start-Process 返回就声称完成；证据路径 → 专家踩坑记录 Scripts；`P/scripts/s3m_case.py`。
- **大 .aedt 文本搜索没有命中**。现象 → Select-String 搜不到 `Air_Region`；原因 → 工程可含加密/非普通文本内容；做法 → “搜不到”标为未知，获准使用 AEDT 时才用原生 API 回读；禁止启动 AEDT 的任务中保留模型，不用空搜索结果证明没有依赖；证据路径 → 专家踩坑记录 Scripts 与融合设计条目。
- **配置 JSON prepare 报 Unexpected UTF-8 BOM**。现象 → PowerShell 5.1 `Out-File -Encoding utf8` 生成 BOM；原因 → 消费端要求无 BOM UTF-8；做法 → 用 `[IO.File]::WriteAllText` 配 `UTF8Encoding($false)`，读取开头字节与 JSON 解析做提交前检查；证据路径 → 专家踩坑记录 X9；`P/evidence/S3m/X9_febiIE`。
- **脚本辅助函数和搜索方式误用**。现象 → `idx_of` 输入不符，或全盘 ripgrep 超时；原因 → 前者要求以 `REFS` 为键的 dict，后者检索范围过大；做法 → `dict(zip(m.REFS, values))` 并核长度，检索先限定工程与文本类型，必要时逐目录 `Select-String -List`；证据路径 → 专家踩坑记录 Scripts。
- **网格临时文件可能泄露令牌**。现象 → `G3dMesher.env` 曾被打印；原因 → `*.env`、`*_env.dump` 存进程环境，`runtime_environment.json` 同受保护；做法 → 不读取、不打印这些内容；已授权临时目录清理只核元数据与占用，按精确路径删，不把环境文件当日志；证据路径 → 专家踩坑记录 11-11；项目 AGENTS.md H7。

## Codex 启动

- **进程启动后长期空闲**。现象 → 未绕过执行策略导致约一天未实际执行；原因 → PowerShell 启动脚本未成功运行；做法 → 按项目启动器使用 `powershell -NoProfile -ExecutionPolicy Bypass -File ...run_codex.ps1`，约 1 min 后确认本次 `.err` 增长并核对阶段状态，再报告已运行；证据路径 → 专家踩坑记录 Codex launch。
- **PS 5.1 启动脚本误读中文路径**。现象 → 无 BOM UTF-8 `.ps1` 路径乱码，队列曾提前约 15 s 启动 S3n；原因 → 脚本编码与 PS 5.1 解码不一致；做法 → 该启动链自写 `.ps1` 不嵌中文字面路径，必要时用 `00_*Codex*.md` 定位且确认唯一匹配；这与配置 JSON 必须无 BOM 是两个不同消费端；证据路径 → 专家踩坑记录 Codex launch。

## 报数

- **文件名和会话笔记误导模型身份**。现象 → `Final_1p96.aedt` 实际与 2.4 mm 基准逐字节相同，旧板 E1v2 的 0.0973 曾被当新板 E1 的 0.096；原因 → 用命名或转述替代来源校验；做法 → 查工程 SHA-256、几何版本、有效 setup 和结果文件，明确 0.8 mm 新板、约 1.2 mm 旧板与约 1.55 mm 参考板；未读原始结果只说“据专家记录”；证据路径 → 专家踩坑记录 Cat geometry/Quoting numbers；项目 AGENTS.md H10；`P/evidence/S3m/M4_distance.md`。
- **跨板搬误差或只看网格文件哈希**。现象 → 旧板约 14.29 pH 修正不能代表官方板约 160 pH，导入网格字节变化也不能单独证明网格不同；原因 → 几何与序列化身份混淆；做法 → 新几何按 U10 做同网格全 RLC 对照；登记源工程和源网格哈希，结合源网格登记、四面体数及原生统计判身份；u_mesh 按获批两板末两轮交叉组合计算，不拿单板逐轮 ΔΓ 替代；证据路径 → 专家错误表 2026-11-03/04。
- **显示坐标误作仿真姿态**。现象 → 扫描猫在 HFSS 坐标中四脚朝上；原因 → 导入坐标和宣传展示坐标用途不同；做法 → 仅为显示整体旋转并核四脚着地，保留仿真坐标、源数据和变换记录；证据路径 → 两步法总结 §2.8；`P/scripts/two_step/stand.py`。本次不操作宣传目录或其数据。

## 2026-11-14 补充（S3n 电池/MIC、S3o 组合与 P3 诊断）

本节由专家按 S3n/S3o 交审报告整理；数值据报告，未独立重跑。

- **整块 MIC 删除后成网失败不是"删几何"造成的**。现象 → S3g2 删除 MIC+触点后 TAU、Classic 均失败；B1 删除同一批 155 个对象、用 N1c 小域和 Radiation 后正常成网求解；原因 → 两者器件几何一致，只有空气域（体积比约 7.2）和近区组织不同，首要嫌疑是大计算域与器件细节组合，未唯一证明；做法 → 删改器件内部件的对照一律套 N1c 小域，不改回大空气盒；证据路径 → `P/evidence/S3n/MIC_FIX_REPORT.md`、`BM_20261114_admin/S3g2_vs_new_NoMIC_geometry.json`。
- **磁珠等效与功率账本**。做法 → 磁珠用精确料号官方 S2P 在求解频点换算成每桥串联 R+L（BLM15GA750SN1D 2.44 GHz ≈ 1998+j30.9 Ω，L≈2.013 nH；20 °C、无直流偏置），只是单频诊断等效；磁珠自身吸收约 0.13–0.17 W/1 W 入射，必须单列进功率账本，不能只看组织吸收下降；宽带结论需逐频点换算；证据路径 → `P/evidence/S3n/BM_20261114_bead_models`、`BM_20261114_B_Bead/post/power.json`、`P/evidence/S3o/S3o_C1/post/power.json`。
- **改距离时整猫 N2 的远猫必须同移**。现象 → 近区猫后移而远猫未动会使两步链接几何不一致；做法 → 近区猫和 N2 远猫用同一刚体位移，写入 `cat_move.json` 并在 N2 前核对；距离口径固定为 J1/J2 两顶针沿 Z 到皮肤的平均值，不是外壳最近间隙，报数时同时给外壳最近点；证据路径 → `P/evidence/S3n/progress.md`、`P/evidence/S3o/distance_control_identity.json`。
- **"单变量"对照实际改了两个间隙**。现象 → P3（电池内侧减薄、让出电池—MIC 间隙）比 P0 低约 1 dB，但电池—FPC 地尾片间隙同时从约 0.60 mm 变为 0.35 mm，正极镍片路径也随动，MIC 与电池/镍片损耗分别从 0.006/0.005 W 升到 0.136/0.055 W；原因 → 移动对象后没有复查所有邻近导体间隙；做法 → 任何挪动后，对全部邻近导体对重测间隙和接触集合，确认只改了目标间隙再归因，否则只能报"该挪法不好"；证据路径 → `P/evidence/S3o/REPORT_S3o.md`、`REPORT_S3o_P3_section.md`、`P3_diagnosis/`。
- **按网络名选 MIC 地会选到空网络**。现象 → MIC_GND 电流按名字 `N0` 导出，ODB 映射显示 N0 是空网；做法 → 用 ODB 网络元数据（本例 `MIC_T_N7_0`/`MIC_B_N9_0`）和原生 ID 选面，导出前核对面积非零；证据路径 → `P/evidence/S3o/progress.md`。
- **STL 三角化节点不是 CAD 顶点**。现象 → 用 STL 节点匹配推算镍片顶点位移得出误导结果；做法 → 位移和工艺判断只用原生顶点/面或受控剖面；证据路径 → `P/evidence/S3o/progress.md`（`nickel_vertex_moves.json` 已作废）。
- **从正在运行的工程复制副本碰到锁**。现象 → 复制活动源的 P0 场副本碰到 semaphore，副本失败；做法 → 等源队列结束再复制，复制时排除 `.lock`/semaphore 文件，失败副本保留不覆盖，新副本用新名；证据路径 → `P/evidence/S3o/progress.md`。
- **两个 Codex 并行的分工方式可行**。做法 → 一个任务的场求解进行时，另一个只做复制、审计、成网（独立 AEDT 实例、合计内存 ≤95%），每 5 分钟查一次 hf3d，空闲后再提交场求解；共享对话文件先读后追加；证据路径 → `P/evidence/S3o/progress.md`、`receipt_append.json`。
- **匹配选值按多距离平均**（用户 11-15）。做法 → 不以单一佩戴距离最优定值；在佩戴范围内多个距离 × 2.40/2.44/2.48 GHz 取线性 η 等权平均，同时报最差点；整猫"重调"列只沿用近区最优匹配，未按整猫重新遍历时要写明；证据路径 → `P/codex_runs/p_s3p_multidist.txt`、`P/evidence/S3p/`。

清理模型时保留本页所指 evidence 文本、日志、JSON 和原始数据；本页的历史案例路径不意味着可以跳过清理任务的引用、锁和占用复核。


## 2026-11-16 补充（GF 器件下方铺地对照、加密一轮）

以下做法由 GF 规格、脚本及六轮只读审查整理；历史运行结果据原记录，本次未重跑。项目性能数字见 RF 匹配与天线经验库同日条目。

- **从已有填充体生成补铜**。现象 → 手画薄铜容易与原层边界错位；原因 → 独立重建的表面不能保证与原生几何一致；做法 → 复制铜层填充体 `PCB_TrackFill_k_0`，与在 `PCB_ODB` 坐标系下建立的贯穿棱柱求交，从原填充体扣除交集，再并入该层地对象。铜层上下表面及既有接触边继承已有几何，裁切面来自棱柱，不另手绘铜面；查询前先设 WCS=Global。每次布尔后扫描全部对象，断言非目标对象属性不变，以及目标地/填料的材料、Model、Solve Inside 不变；范围外轮廓、体积守恒与电气连通性另验，不能用同名 Unite 或有限点阵代替；证据路径 → `P/scripts/gf_fill_b.py`、`P/codex_runs/gf_review1_last.txt`、`gf_review2_last.txt`。
- **圆角起点附近的裁切产生碎面**。现象 → GF try1 留下约 3.4 µm 碎面，H11 未拦住，`s3n_bm_warning_gate` 在成网前拦截；原因 → 棱柱边在既有铜边转入圆角前几 µm 处相交；做法 → 棱柱边离任何圆角或圆弧起点至少 0.1 mm，prepare 后立即跑 warning gate，不等到 mesh；H11 PASS 不代替制造警告门禁；证据路径 → `P/evidence/GF/GF_B1_try1/`、`P/scripts/gf_fill_b.py`、`P/codex_runs/gf_review3_last.txt`。
- **公共宿主克隆的限定差异**。现象 → 本链条的 `Nickel_Positive_J3` 出现只记录命令的 `CloneTo` 历史节点差异；原因 → 克隆历史变化，不是已证明的实体几何变化；做法 → 只容忍这一条已证明的差异，锁定已验收源/宿主历史哈希对并绑定等价证明；不能仅按错误文字放行任意历史哈希；证据路径 → `P/scripts/gf_host_nickel_check.py`、`P/evidence/GF/host_test/`、`P/codex_runs/gf_review2_last.txt`。
- **已解工程加密一轮的验收**。现象 → 复用结果或通用 PASS 不保证新增轮次完成，换材料后继承轮 ΔS 可为 N/A；原因 → 首次新材料场解没有同材料前轮可比较，旧审查器还可能漏认父目录；做法 → 复制已解工程并带上结果（`copy_results`），本例从四轮续算时用 `adaptive_extension`，设 `MinimumPasses=MaximumPasses=5`。同时验收 convergence 第 5 轮 ΔS 为数字且达到本项目判据、profile 含 Adaptive Pass 5 且正常完成、网格增长；换材料后的第 4 轮 N/A 属正常，但不能作为已收敛证据。先单独完成并验收第一组，再批量其余组；父结果身份与同材料轮次另外绑定；证据路径 → `P/scripts/gf_pass5_check.py`、`P/codex_runs/gf_review5_last.txt`、`gf_review6_last.txt`、`P/evidence/GF/GF_B0r/pass5_check.json`。
- **派生脚本与已绑定脚本分开**。现象 → 改公共脚本会使已 prepare 案例的 proof 哈希失配；原因 → 运行证据绑定文件字节；做法 → 对原脚本作文本替换，每处断言恰好命中一次，记录原/派生哈希及替换到 `derivation.json`（本链条为 `derivation_<mode>.json`）。需要改变已绑定脚本行为时，以包装脚本的 `sys.modules` 替换加 `runpy` 实现，让旧 proof 绑定文件逐字节不变；新包装脚本和替代模块在成功准备后完整绑定，再发布就绪状态；证据路径 → `P/scripts/gf_run.py`、`gf_run_b.py`、`P/codex_runs/gf_review3_last.txt`。
- **正式比较不得跳过缺组**。现象 → 排名和损耗拆分仍可输出不完整结果；原因 → 缺文件或缺排名时使用 continue；做法 → 正式比较前断言所有预定组完成，验收、导出及排名输入齐全且同版；证据路径 → `P/scripts/gf_rank.py`、`gf_decomp.py`、`P/codex_runs/gf_review5_last.txt`。
- **存储迁移要覆盖 scratch**。现象 → E 盘空间不足影响大工程运行；原因 → 模型、结果与临时文件占用大；做法 → 先征得用户同意，模型和 scratch 迁到 `D:/ANSYS_GF_work`，E 盘只留脚本和证据，并让监控读取真实临时目录；证据路径 → `P/evidence/GF/00_GF_spec.md`、`P/scripts/gf_launch.py`、`P/codex_runs/gf_review2_last.txt`。
- **结论绑定实际几何改动**。现象 → 局部补地差值容易被推广成所有铺地方式的规律；原因 → 本例只补 L6，同时把地边推近天线，包含两个几何影响；做法 → 只称为这一 L6 延伸方案在指定负载、频点和各自重调后的净效果，固定料值与重调分别报告，不外推所有铺地方式或未做配对的整猫负载；证据路径 → `P/evidence/GF/00_GF_spec.md`、`01_GF_结论.md`、`P/codex_runs/gf_review6_last.txt`。
