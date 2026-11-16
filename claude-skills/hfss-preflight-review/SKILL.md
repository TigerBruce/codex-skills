---
name: hfss-preflight-review
description: Use whenever reviewing a Codex HFSS model, preparation report, or a long/stalled mesh or solve for the nRF54 RF projects — run the read-only .aedt preflight audit and check the known basic errors (32-sided vias, nm-level arc faceting, face-count blowup, mesh method mismatch, oblique faces, oversized airbox, stalled runs) before approving or while a run is in progress.
---

# HFSS 预检审查（专家侧）

用途：专家审查执行方（Codex）的仿真准备或运行时，主动查已经犯过的低级错误，不等用户来问。专家只读，不操作 AEDT。

## 什么时候用

- 执行方交来准备报告，或者开始 GenerateMesh / Analyze 时；
- 任何网格或求解阶段的耗时，明显超过同类已验收模型时；
- 用户问"为什么这么慢""是不是参数设细了"时。

## 步骤

1. 运行只读审计，参考模型选同项目中已验收的同类模型：
   ```
   E:\ANSYS_Project\RF\hfss_python_20261029\Scripts\python.exe -I C:\Users\Administrator\.codex\skills\pcb-simulation\scripts\aedt_preflight_audit.py 候选.aedt --setup <Setup> --reference 参考.aedt --g3derr <mesher_diagnostics\*.g3derr> --out <scratchpad>\preflight.json
   ```
   - 只要有 FAIL，就写进审批文件，并在队列中暂停或要求修正。
   - 执行方交来的 preflight.json，用 `--gate preflight.json` 核对它确实对应当前工程文件和 Setup。
   - 修改脚本后，必须跑通 `scripts\tests\test_preflight.py`（目前 20 个用例）。
   - 停滞停止规则**只适用于网格阶段**。场求解阶段不按时间取消。
2. 脚本查不到的项目，人工核对：
   - 端口位置和参考面是否与审批一致（例如 RF4 在 C7.2）；
   - RLC 器件的取值是否来自厂商模型、每个频点单独换算；
   - 材料的 Dk、Df、μr 回读值；
   - 层叠是否与权威来源一致；
   - 两块板的方法一致性清单是否登记了所有差异。
3. 正在运行的任务，判断有没有进展。G3dMesher 或求解进程的**私有内存逐字节不变**，并且临时目录或日志**没有新输出**，就是没有进展。CPU 占满一个核不能证明在推进。
   - 达到无进展停止规则的条件（项目规则：连续 60 分钟），就给出诊断，请用户确认停止。

## 已经犯过的错误（每犯一个新错误，加一行，并补进脚本或清单）

| 日期 | 错误 | 后果 | 检查方法 |
|---|---|---|---|
| 2026-11-06 | 布尔残片 `PCB_L1_N3_1`（减天线接触区留下的 RF6 三角条，平均宽 0.39 µm）让 TAU、Classic 都失败；专家先后猜切猫、J5、弦差、晶振，还拿 48 地柱 coupon 的 65 s 当基准；扫描只覆盖改动对象，漏掉主板铜 | 全模型试错 4 小时，查找约 10 小时 | 脚本 `aedt_sliver_check.py` 扫全部对象、全部材料；成网失败先跑它，再分块到单个对象，用"只删它"验证 |
| 2026-11-03 | 过孔用了 32 边，违反用户 2026-10-05 定的 16 边规则；执行方的经验日志还把这条规则写成"未吸收为通则" | 网格负担加重 | 脚本 C1 |
| 2026-11-03 | 阻焊开窗和开窗间隙体的圆弧离散到纳米级（约 3.1 万面/实体，参考模型约 5 千） | 初网格停滞 14.5 小时 | 脚本 C2、C3 |
| 2026-11-03 | 网格方法为 Classic，参考模型为 Auto；准备报告漏查 | 同上 | 脚本 C4、C5 |
| 2026-11-05 | 专家定的简化边界 x = 8 mm 正好切在 RF4 上，简化地和 RF4 共边短路；门禁只查轮廓和面积相交，都通过了，用户在软件里看出来 | R1 撤回 | 简化边界不能切射频铜；连通性按共边、点接触查，并和网表比；交付用户前先过独立审查 |
| 2026-11-05 | 手工重画的试验板把 ODB 弧形馈线画成直角细线、宽铜区画成细线，配置审计全 PASS，用户在软件里才发现；专家的批准文件只写"简化地平面"，没写清哪些铜不能动 | 五个模型作废重做 | 凡手工重画的铜，导出后与源 ODB 逐网络比轮廓（门禁 C9）；有意简化必须列白名单；批准文件写明"未列入简化的一律照源" |
| 2026-11-04 | 专家自己跑 S1 时：①凭坐标把 g3derr 斜面实体猜成"地铜边"，实际是阻焊介质填充体贴着 RF2 信号线的侧壁；②为放行已知异常，把整个 C6 诊断跳过；③把本板逐轮 ΔΓ 当成 u_mesh；④网格导入只查了四面体数，没查源文件哈希 | 放行理由不准，可能漏掉新网格问题 | 实体身份一律按 ID 回工程文件查名称和材料；例外只针对具体 fid/bid，其余诊断照读；u_mesh 按两板末两轮交叉组合计算；导入检查必须带源工程和源网格哈希 |
| 2026-11-04 | 反向误判：新板 C3 面数比 2.21 倍超限，但按面积和过孔数归一化后只多 29%；L4 接触残差 1.3×10⁻⁹ mm 被 1×10⁻⁹ mm 的审计阈值卡住 | 若照单修模，会白费工夫 | C3 超限时先按面积、过孔数归一化，并且 C1/C2 都通过，才允许只对该模型 SHA 放宽比例，同时设网格兜底条件；接触残差 ≤ 1 nm 按数值重合处理 |
| 2026-11-03 | 转换后的铜侧壁有约 1 nm 倾斜，Phi 网格拒绝使用 | 同上 | 脚本 C6（读 g3derr） |
| 2026-11-03 | 空气盒每边约 37.5 mm，板子只有 11 mm | 求解量偏大 | 脚本 C7（人工判断） |
| 2026-11-03 | 内存 12 小时不变、没有输出，仍按"不按时间取消"空等 | 浪费 14 小时 | 第 3 步 |
| 2026-11-03 | 把旧板快速路线的误差界和修正量（0.0074、14.29 pH）默认用到别的板。官方板实测约 160 pH，7.32 GHz 的方法误差比容差离散还大 | 门槛计算的谐波部分被拦下，改用全 RLC | 人工：新几何先做同网格全 RLC 对照；执行方技能 U10 |
| 2026-11-03 | 通过接口新建的带边 setup，求解器被悄悄改回 Direct（批准的是 Iterative） | 执行方在提交前发现 | 脚本 C8_solver_type（`--expect-solver Iterative`） |
| 2026-11-03 | 网格身份按整文件哈希判定，导入的同一张网格因字节差异被判为"不同" | 带边停了一轮 | 审批口径：按源网格登记、四面体数、原生统计三项判定 |
| 2026-11-02 | 转换丢失层叠材料字段（Dk、Df、芯板/半固化片类型） | 被前置条件拦下 | 人工：逐层回读对比源值 |
| 2026-11-02 | IPC→EDB 转换丢失阻焊开窗 | 被拦下 | 人工：开窗数量、轮廓、面积回读 |

## 入库规则

- 发现新错误的当天：在上表加一行；同时在执行方技能 `C:\Users\Administrator\.codex\skills\pcb-simulation\SKILL.md` 的硬性预检中加上同一条。
- 能自动检查的，补进 `aedt_preflight_audit.py`，并用出错的那个工程确认脚本报 FAIL。
- 经验同时追加到 `E:\ANSYS_Project\RF\NRF54_FRONTEND_LOCAL_R1\KNOWLEDGE\RF匹配与天线经验库.md`，只追加，不覆盖。
