# RF 匹配与天线经验库

本文件是长期积累的资料来源和调试经验，跨项目通用。每条资料都注明来源、核查日期和可信度。新查到的资料按同样格式追加，不要覆盖旧条目；结论被推翻时，在原条目下写「已更正」并注明原因。

可信度分级：
- **A**：官方文档或标准原文，已打开核实。
- **B**：厂商工程师公开答复，或官方文档的搜索摘要（未读全文）。
- **C**：第三方资料，或本文作者自己推导、尚未核实。

---

## 一、资料来源

### 芯片厂商：匹配怎么调、看什么

| # | 来源 | 要点 | 可信度 | 核查日期 |
|---|---|---|---|---|
| S1 | [Nordic DevZone：nRF54L15 RF match](https://devzone.nordicsemi.com/f/nordic-q-a/127674/nrf54l15-rf-match) | Nordic 工程师答复：在 J1 测到的不是 50 Ω 不代表有问题；**匹配要靠测输出功率和谐波来调**，不要追某个阻抗 | B（已打开页面核实） | 2026-11-01 |
| S2 | [Nordic DevZone：nRF54L15 Design Verification](https://devzone.nordicsemi.com/f/nordic-q-a/126808/nrf54l15-design-verification/560261) | 设计审查：匹配网络里某个电容的地只接底层，这样才能正确抑制谐波；地离匹配网络更近，对谐波屏蔽更好 | B（搜索摘要） | 2026-11-01 |
| S3 | [Nordic DevZone：nRF54L15 PCB Antenna Design](https://devzone.nordicsemi.com/f/nordic-q-a/125253/nrf54l15-pcb-antenna-design/553006) | 天线在一块板上接近 50 Ω，换一块板就不一样了。先用参考值，再在实板上测量调整 | B（搜索摘要） | 2026-11-01 |
| S4 | [Nordic nWP_026 网络分析仪白皮书](https://docs.nordicsemi.com/bundle/nwp_026/page/WP/nwp_026/nWP_026_network_analyzer.html) | Nordic 官方的 VNA 测量方法白皮书，DevZone 多次引用 | C（未打开全文） | 2026-11-01 |
| S5 | [Nordic DevZone：nRF54L15 impedance matching network（QFAA）](https://devzone.nordicsemi.com/f/nordic-q-a/117328/nrf54l15-impedance-matching-network) | 区分芯片参考匹配网络和额外的天线调谐网络（本工程交接文档已引用）。讨论的是 QFAA 封装，不能替换 CAAA 料值 | B | 2026-10-31 |
| S6 | [Silicon Labs AN930.3：Series 3 2.4 GHz 匹配指南](https://www.silabs.com/documents/public/application-notes/AN930.3_Series3_2.4_GHz_Matching_Guide.pdf) | PA 端口的终端阻抗决定送出功率和谐波含量；厂商已给出最佳终端阻抗，可直接作为匹配设计的起点。参考设计用 4 件 LC 同时做匹配和滤波 | B（搜索摘要；WebFetch 返回 403，需浏览器下载） | 2026-11-01 |
| S7 | [Silicon Labs AN933.1：Series 1 最少器件](https://www.silabs.com/documents/public/application-notes/an933.1-efr32-series-1-minimal-bom.pdf) | 用尽量少的器件做匹配。超过 +10 dBm 时推荐 4 件 LC 梯形网络。射频性能强烈依赖 PCB 布局 | B（搜索摘要） | 2026-11-01 |
| S8 | [Silicon Labs AN933.3：Series 3 最少器件](https://www.silabs.com/documents/public/application-notes/an933.3-efr32-series-3-minimal-bom.pdf) | 同上，Series 3 版本 | B（搜索摘要） | 2026-11-01 |

### 天线和测试：怎么评价

| # | 来源 | 要点 | 可信度 | 核查日期 |
|---|---|---|---|---|
| S9 | [TI AN058 天线选型指南（SWRA161）](https://ti.com/lit/swra161) | VSWR 1.5（回波损耗 14 dB）算良好匹配；VSWR 超过 2（9.5 dB）就应复查匹配网络 | B（搜索摘要） | 2026-11-01 |
| S10 | [TI DN031（SWRA328）](https://ti.com/lit/pdf/swra328) | 匹配正确时 TRP 效率才好；天线单独成板和装进评估板时，效率不一样 | B（搜索摘要） | 2026-11-01 |
| S11 | [TI SWRA730 可调 PCB 天线](https://www.ti.com/lit/swra730) | 地平面的几何形状会改变天线阻抗；可以用匹配网络补偿外壳和附近物体造成的失谐 | B（搜索摘要） | 2026-11-01 |
| S12 | [Ignion NN02-101 可穿戴应用笔记（镜像）](https://static.dajiqun.com/product-medias/rf-antennas/ignion/NN02-101/14544286-22899734.pdf) | 2023-10 版。地平面评估，以及人体对匹配网络、VSWR 和总效率的影响。参考板 80×40 mm，净空 5×5 mm；其他尺寸靠改匹配网络适配 | C（WebFetch 连接断开，未读到数值） | 2026-11-01 |
| S13 | [AT&T IoT 辐射性能要求](https://iotdevices.att.com/\Uploaded_Docs\radiated_performance_requirements_20190722125907252.pdf) | 腕戴设备用手腕模型测，其他穿戴设备用人体模型测。数值是蜂窝网的，不适用于 BLE | B | 2026-11-01 |
| S14 | [SGS：CTIA 3.8.1 加入蓝牙 OTA（Marktpuls）](https://www.marktpuls.ch/artikel/permalink/320343) | CTIA 测试规范 3.8.1 加入蓝牙 OTA 方法（资料性附录） | B | 2026-11-01 |
| S15 | [R&S TS8991 OTA 系统手册](https://scdn.rohde-schwarz.com/ur/pws/dl_downloads/dl_common_library/dl_brochures_and_datasheets/pdf_1/TS8991_bro_en_5213-8796-12_v0200.pdf) | OTA 系统按 CTIA 方法测 TRP 和 TIS | B | 2026-11-01 |

### 法规与芯片规格（2026-11-01 由子 agent 核查）

| # | 来源 | 要点 | 可信度 |
|---|---|---|---|
| S16 | [47 CFR 15.209（Cornell LII 镜像）](https://www.law.cornell.edu/cfr/text/47/15.209) | 960 MHz 以上：3 m 处 500 µV/m = 54.0 dBµV/m；1000 MHz 以上用平均值检波。换算 EIRP 约 −41.2 dBm（推导）。74 dBµV/m 峰值限值来自 15.35 的 20 dB 峰均比，未核实原文 | A |
| S17 | [47 CFR 15.205（Cornell LII 镜像）](https://www.law.cornell.edu/cfr/text/47/15.205) | 受限频段包括 4.5–5.15 GHz 和 7.25–7.75 GHz，所以 2.44 GHz 的二次、三次谐波都落在受限频段内 | A |
| S18 | [TI SWRA670A（转载 EN 300 328 限值表）](https://www.ti.com/document-viewer/lit/html/SWRA670A/GUID-6FFBF339-7EA7-45EF-9DF6-D756B36940CE) | EN 300 328 发射杂散：1 GHz 以上 −30 dBm / 1 MHz。ETSI 原文未核实 | B |
| S19 | [nRF54L15 数据手册：关键特性](https://docs.nordicsemi.com/r/bundle/ps_nrf54l15/page/keyfeatures_html5.html) | HFXO 32 MHz（已核实）。最大发射功率 +8 dBm（CSP）、BLE 1M 灵敏度约 −96 dBm，这两项来自产品页摘要，未在数据手册中核实；第三方资料写 −98 dBm。TX 电流未核实 | A / B |
| S20 | [Mouser：Ignion NANO mXTEND](https://www.mouser.ca/new/ignion/ignion-nano-mxtend) | 产品级平均效率因占板尺寸和版本不同，约在 >55–70%。人体失谐的数值未找到 | B |
| S21 | [Silicon Labs AN930.1](https://www.silabs.com/documents/public/application-notes/an930.1-efr32-series-1.pdf) | 原文摘要：RF 端口终端阻抗决定主要射频参数。器件容差和器件数量的建议未核实 | B |
| — | [CTIA 测试规范入口](https://ctiacertification.org/test-plans/) | OTA 测量不确定度在 CTIA 01.70 文档里，需要填表才能下载，**未核实**。评分卡 v2 的平手阈值 1 dB 是建议值，应以实验室报告给出的不确定度为准 | 未核实 |

### 前级简化调研引用的资料（2026-11-01，来自 `SIMPLIFY_STUDY/01_报告/` 第 9 节）

| # | 来源 | 要点 | 可信度 |
|---|---|---|---|
| S22 | [DevZone 126169：nRF54L ANT 引脚阻抗](https://devzone.nordicsemi.com/f/nordic-q-a/126169/nrf54l-family-rf-pin-ant-output-input-impedance/557196) | Nordic 不公开 nRF54 的 ANT 引脚阻抗；ANT 输出不是 50 Ω；官方值是在谐波衰减等指标之间人工折中的结果 | B |
| S23 | [DevZone 128382：nRF54L15 天线选择](https://devzone.nordicsemi.com/f/nordic-q-a/128382/antenna-chosen-for-nrf54l15/567614) | 匹配/滤波电路既要把 ANT 引脚匹配到 50 Ω，也要滤除谐波；元件值和布局都要跟随参考设计 | B |
| S24 | [DevZone 127632：参考设计入门问题](https://devzone.nordicsemi.com/f/nordic-q-a/127632/nrf54l15-reference-design-onboarding-questions/564310) | NRESET 上的 RC（1 kΩ + 3.9 pF）用来抑制从 ANT 相邻引脚耦合过来的 2 次谐波 | B |
| S25 | [DevZone 121540：RF 部分布局](https://devzone.nordicsemi.com/f/nordic-q-a/121540/nrf54l15-layout-for-rf-part) | 框内器件全部属于匹配网络，所有功率等级都必须贴；天线调谐器件另加（回复者身份未标注） | B / C |
| S26 | [Nordic nRF54L15 参考布局页面](https://www.nordicsemi.com/Products/nRF54L15/Reference-layout) | 官方参考布局下载入口 | A |
| S27 | [Mouser：LQW15AN 系列规格书](https://www.mouser.com/pdfDocs/DS_LQW15AN_80.pdf) | 0402 绕线电感规格 | B |
| S28 | [Digi-Key：LQP03HQ4N7H02D](https://www.digikey.com/en/products/detail/murata-electronics/LQP03HQ4N7H02D/6098743)、[Octopart：LQP15MN4N7B02D](https://octopart.com/part/murata/LQP15MN4N7B02D) | 分销商页面的 Q 值；LQP15MN（0402 薄膜）Q 较低，不建议用来提效率。未在 murata.com 核实 | C |
| 本机 | nRF54L15 PS v1.0（`E:/ANSYS_Project/RF/HFSS全机经验与结果_不含原始工程_20261028/原始资料/04_HFSS交接与ODB制造建模/0765_nRF54L15_nRF54L10_nRF54L05_Datasheet_v1.0.pdf`） | 第 891–893 页：CAAA 参考匹配网络及 BOM 容差；第 905 页：CSP 最大 +8 dBm，802.15.4 模式 2/3 次谐波典型值 −63/−68 dBm；第 2 页：片内有 balun | A |

### 50 Ω 参考点（2026-11-02，由同事交接 `D:\ANSYS_Work\RF仿真交接_20261102` 提供，子 agent 打开原页面核实）

| # | 来源 | 要点 | 可信度 |
|---|---|---|---|
| S29 | [DevZone 128369：Regarding matching network nRF54L15](https://devzone.nordicsemi.com/f/nordic-q-a/128369/regarding-matching-network-nrf54l15)（Bendik Heiskel，Verified Answer） | 原文："Since the ANT pin isn't 50 Ohm the 50 Ohm reference point is at the end of the matching network"。匹配网络内部走线不需要 50 Ω，线宽按焊盘宽度选（芯片焊盘 0.2 mm、0201 焊盘 0.27 mm）。较薄的板 "may need to be tweaked"；先用参考原理图的值，"must be determined by measuring the RF performance of the board once produced"。芯片内部模型 Nordic 不提供，事先仿真不容易。提问者的板厚是 1 mm（参考板 1.6 mm） | A（官方已验证答复） |
| S30 | [DevZone 128091：nRF54L15 RF matching circuit](https://devzone.nordicsemi.com/f/nordic-q-a/128091/nrf54l15-rf-matching-circuit)（Ketil Aas-Johansen） | "The matching network is low pass filter."；"For S22, you should see close to 50 ohm when the radio in in TX mode."（原文 S22 与欧姆混写，指参考网络在 TX 状态下从网络末端回看接近 50 Ω，不能据此给无芯片模型的被动网络定指标） | B |
| S31 | [Nordic Academy：Hardware layout and design](https://academy.nordicsemi.com/courses/nrf54l-series-express-course/lessons/lesson-1-architecture-overview/topic/hardware-layout-and-design/) | SoC 和天线都应匹配到 50 Ω 参考点；基材、层数、传输线长度等与参考布局不同时，"tuning the values of the components is necessary" | A |
| S32 | [Nordic CAAA 参考布局 0.7 下载](https://nsscprodmedia.blob.core.windows.net/prod/software-and-other-downloads/reference-layouts/nrf54l15/nrf54l15_caaa-reference-layout-0_7.zip) | 参考板 8 层、铜加介质约 1.55 mm；0.7 版更新 L2/L3/L4，0.5 版在匹配网络下方加挖空（同事交接读数） | A |
| S33 | [嘉立创工艺能力](https://www.jlc.com/portal/vtechnology.html)、[嘉立创 HDI 指引](https://www.jlc.com/portal/server_guide_51763.html) | 公开线宽公差 ±20%；小于 1 mm 板厚公差 ±0.1 mm；HDI 阻抗 ≥50 Ω 时 ±10%。这是公开能力，不是本订单的保证 | B |

### 本工程内部资料（不是外部来源）

- Ignion 两块参考板 40×5 mm 和 40×20 mm，2.4–2.5 GHz 最低总效率分别为 71.5% 和 54.3%（图像读数，见 `EXPERT_HANDOFF/完整工程交接.md` 第 6 节）。
- nRF54L15 CSP 负载牵引：2.44 GHz、+8 dBm 条件下最佳负载约 33.65−j3.63 Ω（同上，第 9 节；原报告有保密标记）。

---

- **（2026-11-03 调研）Nordic 对 nRF54L15 匹配的公开说法**（来自 DevZone 员工回复，不是规格书；规格书 RF 章节和参考版图 PDF 这次没有直接打开）：
  - 不公开 ANT 引脚阻抗（nRF52 公开过，nRF54 没有）。50 Ω 参考点在 L4/C11 之后。
  - 参考值是在官方板上手工调出来的，是谐波抑制、输出功率和接收灵敏度之间的折中；数据手册的指标就是这样调出来的结果。没有给出最佳负载的数值。
  - 参考值只是起点，换板厚要重新调，调试应测输出功率和谐波。
  - 原理图 V0.4（2024-12-12）把料值标为"初步"；v0.7 改了 L2/L3/L4，v0.5 增加了匹配网络下方的开窗。
  - 来源：DevZone 126169、127674、128369、118543、127617；nordicsemi.com/Products/nRF54L15/Reference-layout。
  - 没有找到：Nordic 的最佳负载、功率随负载变化的数据、谐波实测；模组厂公开的 nRF54L15 负载牵引（目前唯一的是移远报告）；勘误。
  - 推论：官方板 Z_ref 偏离移远 Zopt（F1g ≈ 0.44），与"有意折中"一致，但"初步"二字也不排除没有完全优化。最终以本板实测的输出功率加谐波为准。

- **（2026-11-03 调研）大厂对匹配网络下方开窗的指导**：Nordic（nRF52 通用 PCB 指南 2016，已不维护）、TI SWRA640H、Silicon Labs AN928.x、乐鑫 ESP32 硬件设计指南。
  - **共识**：
    - 射频路径和芯片接地焊盘下方要有完整的地，射频线下方不走线；
    - 器件接地端和射频路径旁边要密打地过孔；
    - 照抄参考设计版图，换了层叠要重新调料值，并实测基波和谐波。
  - **分歧**：
    - 匹配网络下方内层要不要挖空，各厂说法不一。Nordic 建议在射频路径正下方的内层开禁布区，以减小寄生电容；乐鑫要求 L2 整层是地；Silicon Labs Series 2 和 Series 3 的接地做法也相反。
  - **没有找到**：任何厂家给出"焊盘外扩多少"这类开窗数字，也没有找到 0201/01005 焊盘到地的间距规定。
  - **结论**：以具体参考设计的实际几何为准。本项目就是官方 CAAA 0.7 板，见 Q7 提取。
- **（2026-11-04 调研）CPWG 间距与蚀刻公差**：
  - 已核实原文的芯片厂资料（Nordic nRF52 指南、乐鑫 ESP32-C3 指南）都不给具体间距，只说按自己的层叠计算。
  - u-blox 的"≥2 倍线宽"、Silicon Labs AN1341 的"≥1 倍线宽"只看到摘要。这类规则针对的是参考地很近的微带线，不适用于参考地很深、以共面结构为主的情况。
  - 嘉立创：线宽公差 ±20%；阻抗管控标准 ±10%；典型蚀刻因子 2.5–4（1 oz 单边侧蚀约 12 µm）；多层板外层最小线距 3.5 mil。
  - 用在本项目：顶层间距由 0.15 改为 0.25 mm，见 `QUEUE_Q5F_FINAL_BOARD_20261103/GAP_STUDY/`。
- **（2026-11-05 调研）猫项圈天线的体模与材料**（都没有读到数值，仅作线索）：
  - **组织参数**：以 IT'IS 组织参数数据库为准（https://itis.swiss/virtual-population/tissue-properties/database/dielectric-properties ）。网页由脚本动态计算，要用浏览器输入 2.45 GHz 读取。Gabriel 1996（Phys Med Biol 41:2271）是原始来源。
  - **物种差异**：Stuchly 1982（Phys Med Biol 27:7）在活体上测过猫和大鼠的组织（0.1–10 GHz）。摘要说物种差别很小，和含水量相关，所以可以用人体组织参数代替猫的组织（只读到摘要）。
  - **猫毛**：没有找到测过毛发电参数的资料，按空气间隙处理，厚度实测。
  - **颈围**：普通成年猫 21–26 cm，大型品种 26–31 cm（Cheshire & Wain 尺码指南）；佩戴松紧以一到两指为准。
  - **体模做法**：SPEAG 有分层犬颈体模（皮肤、肌肉、塑料壳，0.3–3 GHz，尺寸未公开）。Giddens 2011（LAPC）报告体模可使环形天线效率下降 88%。没有找到 2.4 GHz 猫项圈的效率数据，也没有免费的猫电磁模型。实际做法是用圆柱或椭圆柱分层颈部体模。
  - **外壳塑料**：三菱 PC 各牌号在 2.45 GHz 的 εr 为 4.7–8、tanδ 为 0.006–0.026（厂商数据，属高介电牌号）。普通 ABS、TPU、硅胶没有找到 2.4 GHz 数据，要拿到实际材料的数据表或实测。

## 二、经验（调试和评价方法）

1. **评价匹配要从上往下拆**。先用链路预算定系统指标：使用状态下最差信道的 TRP 和 TIS。再分配到传导功率、前级损耗、天线效率、失谐余量。S11、负载、效率这些是调试用的中间量，验收只认传导测试、OTA 和现场测试。（来源：S1、S13–S15；归纳）
2. **前级匹配不追 50 Ω**。PA 要的是负载牵引最佳点。RF1 对 50 Ω 的 S11，以及 50 Ω 参考的 S21，都不能用来评价前级。（来源：S1、S6）
3. **能换算成 dB 的指标直接相加，不要加权**。负载偏离、损耗、失配、天线效率、失谐都是辐射功率的 dB 变化，1 dB 就是 1 dB。只有不能换算成 dB 的项（灵敏度劣化、电流、器件数、谐波余量）才需要权重。（第一性原理，评分卡 v2 采用）
4. **不要重复计分**。S11 失配和匹配网络损耗都已包含在总效率里；带内一致性由负载和损耗算出。这些只作诊断，不进总分。
5. **差值小于测量不确定度就判平手**。平手时，选器件更少、对容差更不敏感的方案。
6. **评分卡要用实测来验证**。用 3–5 个方案先打分再实测，比较两边排名是否一致；不一致就修改权重和阈值。权重在 ±50% 内变动排名就翻转，说明证据不足，需要补数据。
7. **接收侧不能漏**。nRF54L15 的 HFXO 是 32 MHz，2400 MHz 正好是它的第 75 次谐波，2432、2464 MHz 等也落在 BLE 信道上。小型穿戴设备要查自干扰（desense）。（HFXO 32 MHz 已在 S19 核实；谐波落点是推导，是否真的造成灵敏度劣化要实测）
8. **谐波的传导值和辐射值不同**。芯片和板子会直接辐射谐波，最终要以暗室辐射杂散预扫为准。
9. **佩戴会让天线失谐**。用户实测，频率会往低处移（本项目反馈：2.85 GHz 移到约 2.4 GHz）。匹配目标应该是使用状态下的最差值，不是裸板。

10. **（2026-11-01 评审纠正）在 RF4 外加理想匹配算出的带宽，不是原网络重新调值后的上限。**由含匹配网络的复合电抗斜率算出的 Q，也不是天线本体 Q。没有正式推导，不要写「Bode–Fano 上限」。
11. **（评审纠正）负载牵引代理模型 P/Pmax = 1 − |Γ′|² 只能用于筛选。**它的预测不是已获得的输出功率收益，真实收益由传导测量确认。
12. **（评审纠正）dB 分项只有在同一参考面、同一频率、同一负载和容差状态下才能相加。**不同项目各自的最坏值相加，最多是注明假设的预算，不是真实最坏值。没有可信 PA 功率模型时，不要输出绝对 TRP。
13. **（评审纠正）器件数按贴装数计：0 Ω 跳线也是贴装器件。**只有改 PCB 去掉焊盘才算真正减件。
14. **（评审纠正）谐波衰减目标只是暂定的设计目标，不是合规结论。**TRP、峰值 EIRP、传导谐波是不同的量，不能互相替代。

15. **（2026-11-01，v3.1）「直接」证据不等于可信。**每条结果都要记来源类型、验证状态、适用范围、原始文件；失效或未验证模型的输出只能用于诊断。电路初筛和代理模型永远不能标「通过」。
16. **（v3.1）方向图变化不改变总效率。**单端口下：总效率 = (1 − |S11|²) × 辐射效率。总效率下降，就查失配和辐射效率；总效率差不多、但朝向相关的链路变差，就查方向图、极化和传播条件。不要把方向图并进总效率的拆分。
17. **（v3.1）比较两个方案时，用差值的不确定度 U_Δ，并处理相关性。**不能给各方案各填一个不确定度再比；小样本时 k = 2 不代表 95% 覆盖率；只有一对板时，板间差异无法统计估计。
18. **（v3.1）门槛要先于结果冻结。**没有门槛的项目只报数值；用事后定出的门槛判断同一批数据，必须标为「事后分析」，需要独立验证的结论要用没参与定标的数据。
19. **（v3.1）RF1 保存完整复阻抗。**相对最佳点的 |Γ| 只是派生量，真实等功率轮廓不一定是以最佳点为中心的圆。
20. **（v3.1）工作可以并行，不等于结论可以验收。**几何（裁切）一改，旧几何上的结果不能自动继承。

21. **（2026-11-02）「RF4 匹配到 50 Ω」要拆成两个方向。**①从 RF4 往天线看：天线加后级匹配在使用状态、全带内应接近 50+j0 Ω。②芯片侧：前级网络的任务是在 RF4 接 50 Ω 时，让芯片看到正确的负载；不是让被动前级的两端口 S11/S22 都对 50 Ω 最优，ANT 引脚本身也不是 50 Ω。（来源 S29–S31）
22. **（2026-11-02）先核对实装料号再测量。**本板网表的 Value 和料号字段互相矛盾（例如 C3/C4 写 0.5 pF、料号却是 1.2 pF；L3 写 6.2 nH、料号却是 8.7 nH）。不先确认实际焊的是哪个料，所有仿真和实测的 A/B 归属都可能张冠李戴。

23. **（2026-11-02）没有 PA 模型时，用「参考等效」代替「找最优负载」。**数据手册的性能是在官方参考板上测得的。只要本板在相同终端（RF4 接 50 Ω）下让芯片看到的负载，和官方参考板（同料值）一致，带内和谐波都一致，芯片的工作条件就和官方实测时相近。两块板要用同一套建模方法比较，这样建模误差大部分会抵消。Nordic CAAA 0.7 参考 BOM：C6/C9 1.2 pF（GJM0335C1H1R2WB01D）、L2/L3 4.7 nH（LQP03HQ4N7H02）、L4 2.0 nH（LQP03HQ2N0B02），C5 3.9 pF 不贴。
24. **（2026-11-02）匹配网络下方开窗不是降损耗的手段。**本板 PCB 相关损耗（铜加介质）只占接受功率约 1.5%，约 0.06 dB；器件损耗约 7.6% 才是大头。开窗改变的是焊盘对地电容（等于改了元件值）、谐波屏蔽和耦合。官方开窗，是为了让焊盘寄生和它的元件值配合（官方表层到地只有 0.08 mm）。几何调整要一次只改一个因素，看芯片负载、谐波和损耗。

25. **（2026-11-02，v3.5）接近纯电抗的阻抗，不要用复数参考的反射系数比较。**Γ_ref = (Z1 − Z_ref)/(Z1 + Z_ref*) 的分母实部是两个小电阻之和，电抗差一点点，|Γ| 就接近 1（例：1+j20 对比 1+j20.5，|Γ_ref| ≈ 0.24，但 50 Ω 下相位只差约 1°）。谐波端改用固定 50 Ω 参考下的史密斯图距离 |ΔΓ50| 加相位差。
26. **（v3.5）跨几何比较时，网格误差不会抵消。**两个不同模型对比时，要报告最后两轮的变化，网格不确定度要小于门槛的约 1/3 才下结论。同一几何只改元件值时，网格误差大部分抵消。

31. **（2026-11-03，专家用 Q6c 的数据离线统计）两个串联电感要不要取同值。** 在 Q6c 已搜索的 80,495 组中，满足 H2 ≥ 34.1 dB、H3（扣除误差后）≥ 46.3 dB 的有 21,575 组。带内最坏总代价的最优值：
    - 不加限制：0.678 dB（L2/L3 = 3.5/6.8 nH）；
    - **限定 L2 = L3（本板 L4 = L5）：1.310 dB**，最优为 5.6/1.0/5.6/1.0/1.0，多付出约 0.63 dB；
    - 限定 C6 = C9（本板 C3 = C4）：0.701 dB，几乎不损失，D2 就属于这一类。

    结论：两个电容取同值几乎不吃亏；两个电感强行取同值，在谐波约束下代价明显。前一个电感取小值、后一个取大值更好。以上限于官方几何和已搜索的集合。

30. **（2026-11-03，Q6b）nRF54L15 五器件前级网络在官方几何上的三方取舍。** 带内功率（F1p + 网络损耗）、二次谐波衰减 H2、三次谐波衰减 H3，三项没有找到全优的点：
    - 官方 A：带内约 1.34 dB，H2 35.8 dB，H3 47.3 dB；
    - B1：带内约 0.54 dB，H3 51.9 dB，H2 最弱只有 19.8 dB；
    - 带内最优的一批（C6 1.3 pF、L3 5.6 nH、C9 1.1 pF 一带）：带内约 0.5 dB，H2 达标，H3 只有约 40 dB；
    - C2：H2、H3 都达标，带内约 0.91 dB。

    官方值把 H3 放在很高的位置。选择应以实测的 H2、H3 传导电平相对法规限值的余量为依据，余量大的那一项拿去换功率。

    **更正（Q6c）**：Q6b 只核对了排名前几组，所以没有找到三项都不差的点。用校准过的快速模型（H3 误差 ≤ 0.61 dB，且一律偏高）加 H3 预筛以后，找到了 D2（4.0 nH / 1.0 pF / 6.8 nH / 1.0 pF / 3.0 nH）：中心总代价 0.56 dB（A 为 1.35 dB），H2 最弱 36.5 dB（预测），H3 48.1 dB（直接解）。教训：快速模型不能直接用于某个约束时，先用已有的直接解校准它，再拿来预筛，不要按排名逐个去试。三次谐波的取舍：H3 要求从 47 dB 提到 49 dB，带内代价约增加 0.3 dB。

30. **（2026-11-03，新板版图定型）照抄参考版图之前，先分清哪些是射频设计，哪些是布线造成的；判断时看电路节点，不看单个焊盘。**
    - 电长度很短的一段铜（ANT 焊球、引出线、首个电感输入焊盘，总长约 0.7 mm，约 0.01 个波长）是同一个节点，只有它的总对地电容有意义。之前的建议"输入焊盘下留 L2 地"和"ANT 下挖 L2"作用在同一个节点上，方向相反，互相抵消。
    - 官方 ANT 区 L2/L3 的空洞是芯片扇出布线造成的；官方内层挖空画的对象约 0.5 mm，铺铜避让后实际是 0.8 mm。判断官方版图要看最终的铜，并问"这一处是不是布线留下的"。
    - 内层挖空的规则（二维场计算，零铜厚相对值）：挖空 ≥ 线宽 + 2×顶层间距 + 2×0.10 mm 时，内层地只使电容多约 3.5%；挖空和顶层地边齐平时多约 12%，比顶层地边窄 0.10 mm 时多约 23%。
    - 顶层间距 0.15 mm 的理由是证据链（截面和节点电容基本等于官方，官方的实测可以搬过来），不是稳健性：0.15 和 0.25 的间距对蚀刻的敏感度相近。
    - 电感本体周围的铜不在厂商 S 参数模型里，仿真看不到这部分影响；所以本体旁的顶层地要拉成直线，让环境接近厂商测试条件。
    - Ignion NN02-101 应用笔记要求匹配网络放在地平面区域、不要放净空区。如果放在净空区或地缺口里，天线侧必须做整板电磁仿真，不能把匹配元件当理想集总元件。

29. **（2026-11-03，Q6）挑匹配料值时，要同时看"负载离最佳点多远"和"网络自身损耗"，两个谐波都要约束。**
    - 只看 F1p 挑出的 C2，网络损耗多了约 0.5 dB，把功率收益抵掉了一半以上；只约束二次谐波挑出的 C1，三次谐波衰减少了 8.8 dB。
    - 用户的 B1 在官方板上二次谐波最弱衰减只有 19.8 dB，比官方值少约 14 dB。
    - 官方板中心频点器件损耗分解（A 组）：L3 约 32%、L2 约 24%、C6 约 12%，PCB 约 18%；所有器件 ESR 减半，约能省 0.17 dB。
    - 灵敏度：两个并联电容对带内阻抗最敏感，每 0.1 pF 约变化 5–10 Ω。

28. **（2026-11-03）快速路线（器件改端口加外部加载）的系统误差强烈依赖几何。** 官方参考板（8 层，1.55 mm）上，混合模型带内电抗比同网格全 RLC 低约 2.4 Ω，相当于约 160 pH；旧本板（1.2 mm）只有 14.29 pH。7.32 GHz 的方法误差，比 32 个容差角点的全部离散还大。旧板的误差界和修正量不能搬到任何新几何；每块新板都要重新做同网格验证。谐波门槛这类"差值很小"的量，要用全 RLC 直接求解。

27. **（2026-11-03）几何转换保真用纳米级去证明，但离散精度不能也设到纳米级。**官方板转换后，阻焊开窗的圆弧被离散到约 9 nm 误差：单个实体约 3.1 万面，全模型面数是本板模型的 1.65 倍。再加上 32 边过孔（违反用户定的 16 边规则）、约 1 nm 的侧壁倾斜（Phi 网格拒绝使用）、网格方法 Classic 与本板的 Auto 不一致，初网格空转了 14.5 小时。
    - 现在每次划网格前，都用 `aedt_preflight_audit.py` 自动检查。
    - 网格进程内存逐字节不变、并且没有新输出，就是没有进展，CPU 忙不代表在推进。
    - 低级错误的清单见专家技能 `hfss-preflight-review`，以及执行方技能 pcb-simulation 的硬性预检。

- **（2026-11-05）配置审计通过不代表几何正确。** 猫项圈试验板手工重画铜时，把弧形馈线画成直角细线，预检全过，是用户在软件里看出来的。凡重画的铜都要导出后和源 ODB 比轮廓，有意简化必须列白名单；重要模型交付前要让人在软件里看一遍。

## 三、查资料的经验

- 搜索交给低消耗的子 agent（haiku）去做，要求它返回来源 URL 和不超过 15 字的原文引用；主会话只负责判断和写作。
- silabs.com 的 PDF 用 WebFetch 打开会返回 403，需要找镜像，或者请用户用浏览器下载。
- static.dajiqun.com 镜像的 Ignion PDF，WebFetch 会断开连接；可以改用 Mouser 或 Ignion 官网。
- Nordic DevZone 的帖子可以直接用 WebFetch 读取。


## 2026-11-06 布尔残片弄死网格（Q7B R5）

0.39 µm 宽的 RF6 残片让 TAU 和 Classic 都失败，只删它就 8 分钟成网（evidence\S3c1\U）。残片来自减天线接触区：两份几何差几微米，相减留窄条。ValidateDesign、C9、C10、H2 都不查这个。用户规则：加工不出来的东西不进模型，任何材料。门禁脚本 aedt_sliver_check.py。

## 2026-11-07 穿戴天线资料整理（S3k1）

已建立[穿戴天线资料库索引](穿戴天线资料库/索引.md)：11 份原文、7 条仅记录链接。以下为来源已核查的资料结论；本项目尚未据此完成仿真或实测验证。

1. **距离对总效率的影响需要连同重调匹配一起看。** Ignion 手表样机在 2.4–2.5 GHz 的平均总效率：贴紧 15.1%、间隔 3 mm 为 25.0%、6 mm 为 37.0%，自由空间 78.6%。各距离单独重调匹配；评估 PCB 为 30×30×1 mm，不能直接外推到本项目小板和猫颈。来源：[C1，Table 3 / Table 5，pp10–11](穿戴天线资料库/03_小地板与天线增强器/2021_Ignion_RUN_Smartwatch.pdf)，与索引 A4 为同组数据。
2. **小型贴身设备的实测损失可观，但指标必须分开。** 5 款商业 TWS、12 名志愿者的入耳 TRP 平均比自由空间低 3–6 dB；另一助听器样机在 SAM 耳部测得总效率 13.6%。前者是整机发射功率变化，后者是特定样机总效率，均不是行业统一下限。来源：[A1，摘要及测量条件，PDF pp2、4–5](穿戴天线资料库/01_贴身设备实测/2021_Zhekov_Commercial_Earbuds_OTA.pdf)、[A3，PDF p136、Fig.3](穿戴天线资料库/01_贴身设备实测/2016_Ruaro_Hearing_Aid_Antennas_Thesis.pdf)。
3. **AMC 有耳塞尺度实例，收益仍须用同口径效率证明。** Seo 的薄膜 AMC 耳塞在假体条件报告 antenna efficiency=14.9%；原文的 20–30 dB RSSI 改善是特定链路试验，不能当效率提升。0.55 mm 是初始方案 cover 2 厚度，不是最终整机厚度或组织间距；本项目收益待验证。来源：[B1，Table 1、§3.2、Fig.5g，PDF pp6、13](穿戴天线资料库/02_组织吸收与隔离/2022_Seo_On_Film_AMC_Earbuds.pdf)。
4. **天线增强器要连同地板评估。** Ignion FAQ 说明地板参与辐射，比较应使用相同地板；助听器论文也报告分割地板会降低效率。由此推断，本项目改变地桥或接地路径时必须同时比较匹配、辐射与组织吸收，不能仅凭局部电流减小判断成功。来源：[C2，ground-plane 问答](穿戴天线资料库/03_小地板与天线增强器/年份未知_Ignion_Ground_Plane_FAQ.html)、A3（PDF p136）；适用性仍取决于本板电流路径。
5. **GHz 扼流应按工作频段查阻抗，不能按 100 MHz 标称值决定。** Coilcraft 说明 RF choke 需兼顾阻抗频带、自谐振及直流要求；Murata 给出 2 GHz 噪声与 24 MHz 时钟兼容案例。TDK MMZ1005AFZ181VT000 表中 3000 Ω 位于 2.5 GHz，2.44 GHz 精确值查不到；MMZ0603-V 的 GHz 列则是插损，不能混作阻抗。来源：[D3，PDF pp9–11](穿戴天线资料库/04_射频扼流与GHz磁珠/年份未知_Coilcraft_RF_Inductor_Fundamentals.pdf)、[D4，2 GHz 案例](穿戴天线资料库/04_射频扼流与GHz磁珠/年份未知_Murata_LTE_Noise_Filter_Selection.html)、[索引 D1–D2 原厂表 p1](穿戴天线资料库/索引.md)；器件资料不证明装板后总效率会提高。

## 2026-11-11 追加：猫模型与内存踩坑（专家亲自跑 X1–X7）

- 扫描得到的猫皮肤表面不能再做布尔切割（减、交、裁）。一切就会留下 <1 µm 的碎面，TAU 和 Classic 都报 1005，而且不给面号。修碎面（X1）、猫上设 0.02 mm 去特征（X2）都无效。正确做法是猫体不动：只换材料（X3 把 MIC 换成空气），或整体平移（X5）。
- 佩戴距离用整猫刚体平移来改，不要重新裁切。3.0 mm：兜底组 13.62%，S11 −20 dB，比最优只差 0.05 dB。1.96 mm 建不出来：2.4 mm 时 PC 外壳离皮肤已经只有约 0.1 mm，再近就必须压进皮肤。
- 去掉 MIC 板并重调后只多 0.67 dB，猫吸收仍约 74%。MIC 板不是主要损耗。
- 内存主要被电路板和外壳的细节占用，不是猫。距设备 38 mm 以外的组织换成肌肉表面阻抗（2.44 GHz 下 Zs≈50.8+j6.1 Ω），效率只变 0.003 dB，但内存几乎没省。无损猫（σ=0）会爆内存，因为场布满全身。
- 整猫（R7b_Base，20,673 面）无论当实体还是当远区阻抗面都划不出网格，问题在远处的头、腿、尾巴。正在试远区 1 mm 去特征，失败就改用平滑代替体。

---

2026-11-12 追加：以下为专家《整猫两步法：结论、经验、待办》第 2 节原文；据专家记录入库，本次未重跑这些历史案例。来源：[TWO_STEP_SUMMARY_20261112.md](E:/ANSYS_Project/RF/CAT_COLLAR_SIM_R2/evidence/S3m/TWO_STEP_SUMMARY_20261112.md)。本节相对证据路径均相对于 `E:/ANSYS_Project/RF/CAT_COLLAR_SIM_R2/`。

## 2. 经验（要写进经验库和 pcb-simulation 技能）

1. **成网失败的根因有两个，都和器件有关，与猫无关。**
   - 器件周围计算域过大：T1b（X6 只放大空气盒，无猫）TAU 80 分钟失败、Classic 拼接失败。
   - **FE-BI 边界**：N1b（与 N1c 完全相同，只是外边界用 FE-BI）TAU 2 小时 50 分失败；N1c 用辐射边界 TAU 1 小时 15 分成网（244 万四面体，7.5 G）。X9、X9d 失败也都带 FE-BI。
   - 带 µm 级细节的器件：不要放大单一网格域，不要用 FE-BI。
2. **Mesh Fusion 没有把器件单独成网**（F4b：profile 里只有一条 TAU、一条 Classic，"Mesh Fusion Preprocessing 0 s"）。看 profile 里是否有分块网格行，再判断融合是否生效。
3. **近场链接（两步法）的目标模型必须是纯 IE**（Hybrid Modal Network 设计，猫为阻抗体 + `AssignHybridRegion Type IE`，没有 FEM 区）。FEM 目标包住源时，链接按总场空间端口处理，散射体（连 PEC 块）都被忽略；在目标里挖掉源区报 "cavity ID" 错。小模型证据 `evidence/S3m/NFtoy*`、`NFtoyIE*`。
4. 链接跟随源设计的 Edit Sources，但必须先 `ClearLinkedData()`，否则复用缓存。
5. 整猫 IE 求解：HFSS 默认波长加密把 8.8k 三角形加到 52k，hf3d 37 分钟后以代码 100 退出（疑似内存）。`DoLambdaRefine False` 后 3 轮 7.5 分钟、14 G 完成。
6. 审计脚本已能识别 IE 区域（C7 开放边界检查），测试 46 个通过；改审计脚本会让已 prepare 的案例失效（proof.json 绑定哈希），改之前确认没有等待中的案例。
7. 小模型陷阱：真空盒不能设 Solve Inside 为假；PEC 盒不能以 SolveInside 真创建；布尔工具名叫 `hole` 会触发审计的过孔正则；仅 FE-BI 也会把求解器切成 Domain Decomposition。
8. 扫描猫在 HFSS 坐标里是四脚朝上的。出图时整体旋转（只为显示），四个脚尖落在同一地面（`scripts/two_step/stand.py`，脚尖离地 ≤ 7.6 mm）。

## 2026-11-12 更正与补充

本节更正 2026-11-11 追加段落中“问题在远处的头、腿、尾巴”的判断，旧原文按要求保留。以下历史实验与数值均据专家最终记录，本次未启动 AEDT、未重跑或独立复算。读者应据此选择导入和求解路线，不再沿用已被后续对照推翻的根因。

1. **根因更正：器件周围单一计算域过大，以及 FE-BI，分别是已验证的失败触发因素。** T1b 只把 X6 空气盒放大、不放猫，仍 TAU 约 80 min 失败并转 Classic 拼接失败；N1b 用 FE-BI 失败，其他配置相同的 N1c 用 Radiation 成网。不能据带器件的失败认定扫描 NURBS 整猫本身不可用。器件保持小域和 Radiation；本项目后续采用源器件加纯 IE 目标的两步链接。证据：[两步法总结 §2](E:/ANSYS_Project/RF/CAT_COLLAR_SIM_R2/evidence/S3m/TWO_STEP_SUMMARY_20261112.md)、`evidence/S3m/T1b_bigAir`、`N1b_source`、`N1c_source`。
2. **猫体导出与重网格化。** 在导出副本中先删 3D 组件实例，再导出猫 STL，避免组件使 Delete 失败；原扫描文件保留。surface-nets 后每次都查最短边、封闭性、非流形边和连通域；处理棋盘体素，去孤岛后再导入。h8/iso 0.45 曾产生 9 µm 短边，h8c 有 88 三角形孤岛并被导入成两个实体；`x9_keep_largest.py` 留最大壳，仍须复查。证据：专家踩坑记录 Cat geometry；`CAT_COLLAR_SIM_R2/scripts/x8_remesh_cat.py`、`scripts/x9_keep_largest.py`。
3. **先读实际网格器，再解释对照。** 无器件时 Auto 经常选 Classic；X8t/T2/T3 的成功不能代替 TAU 对照。后续 T4/T5 强制 TAU 对猫加空气、猫加颈组织分别约 14 s、18 s 成网。X10 固定 5 µm Model Resolution 仍失败；`SetBodyDefeatureLength -1 -1` 不能证明自动去特征长度随范围缩放。证据：专家踩坑记录 Corrections、T4/T5/X10；`evidence/S3m/X8t4_tau`、`X8t5_noDevice_tau`、`X10_devRes`。
4. **内存变化要对照网格器切换。** X8/X9d/X10 平稳约 60 min 后内存再变化，是 TAU 放弃后 Classic 启动，不能报成 TAU 继续推进。进展判断同时看 profile、资源曲线和输出时间；停止条件仍按 H6，不新增自动提前终止规则。证据：专家踩坑记录 T4/T5/X10；对应 `mesh/resources.jsonl`。
5. **3D 组件和融合限制。** `IncludedCS` 只列实际使用的坐标系，漏列或多列均失败；本案例加密 `NANO_mXTEND1` 不能嵌套进新组件。776 部件融合设计 CopyDesign/Paste 报 0x80020009，不能用复制粘贴迁入宿主。F4b 虽设 `SetDoMeshAssembly`，profile 仍只有一条 TAU、一条 Classic，融合预处理 0 s；须看到分组件网格记录才算生效。证据：专家踩坑记录 Mesh Fusion 与融合设计条目；`evidence/S3m/F3_fusionX8`、`F4_fusionX8_mesh_b`。
6. **近场链接与求解器。** 本两步路线目标必须是纯 IE、无 FEM 区；FEM 目标包围源时，连 PEC 散射体也不能得到预期响应。源 Edit Sources 更新后先 `ClearLinkedData()`，防止旧缓存。FE-BI 或 IE 都会使 setup 切换到 Domain Decomposition，连 FE-BI 单独也会；必须回读并按审批核对 solver。整猫 IE 按已验证配置关闭 `DoLambdaRefine`，收敛仍需检查。证据：两步法总结 §2.3–7；`evidence/S3m/NFtoy2` 至 `NFtoy11`、`NFtoyIE2`、`NFtoyIE3`、`N2_catIE`。
7. **脚本链和输入编码。** 执行 prepare → mesh → review → solve → `s3m_review_solution.py` → `s3m_post.py`；review 生成 `mesh/review.json`。prepare 失败会留下副本，重试用新案例名；改 `proof.json` 绑定的审计脚本会使已准备案例失效，改前先查等待案例。PowerShell 5.1 `Out-File -Encoding utf8` 产生 BOM，使配置 JSON 报 Unexpected UTF-8 BOM；改用 `[IO.File]::WriteAllText` 与 `UTF8Encoding($false)`，写后核字节及解析。证据：专家踩坑记录 Scripts；两步法总结 §2.6。
8. **大工程文本搜索的边界。** 大 `.aedt` 或含加密组件的工程可能搜不到 `Air_Region` 等字段；空搜索结果不能证明没有实体或外部依赖。获准运行 AEDT 时用原生 API 回读；本轮禁止启动 AEDT，无法排除依赖的模型留在待决定清单。检索先限目录和类型，避免全盘内容搜索超时。证据：专家踩坑记录 Scripts 与融合设计条目。
9. **Codex 启动与运行确认。** 项目启动链用 `powershell -NoProfile -ExecutionPolicy Bypass -File ...run_codex.ps1`；PS 5.1 的无 BOM UTF-8 `.ps1` 不嵌中文字面路径，可用匹配唯一文件的 `00_*Codex*.md`。约 1 min 后检查本次 `.err` 增长及阶段状态，再说已运行；脱离终端启动须补完成通知或 `state.json` 观察。证据：专家踩坑记录 Codex launch。
10. **模型身份与报数。** `Final_1p96.aedt` 标签不可信，它与 2.4 mm 基准逐字节相同；历史真实“1.96”尝试是 `Final_1p8.aedt`。报数先核模型哈希、板厚/几何版本、setup、源激励和结果文件，旧板 E1v2 不代替新板 E1。N2 的 `CatIE_pw.csv` 回显源功率，效率取 `CatIE_ff2.csv` 经 `scripts/two_step/ffpower.py` 积分；对外写仿真效率 8.9%，两步法忽略反作用的本例误差仍待验证。证据：专家踩坑记录 Quoting numbers；两步法总结 §1；`evidence/S3m/M4_distance.md`。
11. **内存与显示用途分清。** 无损猫第 2 轮约 106.6 GiB、下一轮预计 128–149 GiB，不能沿用有损约 58 GiB 的预算；X6 替换远组织只变约 0.003 dB 而几乎不省内存，不代表整猫遮挡影响只有此量。展示猫可整体旋转让四脚落地，不能改源仿真姿态或混用显示坐标。证据：`evidence/S3m/M3_mechanism.md`、`X6_farImp`；两步法总结 §2.8。
12. **环境文件不作为日志读取。** `*.env`、`*_env.dump` 可能含令牌，禁止读内容、打印；`runtime_environment.json` 同受 H7 保护。已授权清理网格临时目录时只核路径、元数据和占用，再按精确路径删除。证据：专家踩坑记录 2026-11-11 的 `G3dMesher.env` 事故；项目 AGENTS.md H7。

完整主题化做法见 [Codex 猫项圈踩坑参考](C:/Users/Administrator/.codex/skills/pcb-simulation/references/cat-collar-pitfalls.md)。专家原始记录为 `C:/Users/Administrator/.claude/projects/E--ANSYS-Project-RF-NRF54-FRONTEND-LOCAL-R1/memory/pitfalls-log.md`；本节未写绝对路径的 `evidence/`、`scripts/` 均相对于 `E:/ANSYS_Project/RF/CAT_COLLAR_SIM_R2/`。

## 2026-11-14 天线类型研究与现方案提升清单

用户 11-14 决定不换天线类型，把现有非谐振方案做到极致。完整报告：[REPORT_天线类型研究.md](E:/ANSYS_Project/RF/CAT_COLLAR_SIM_R2/antenna_type_study/REPORT_天线类型研究.md)（第 3 版；第 1、2 版各经 Codex 复查一次，第 3 版按第二次复查意见改写后未再送复查）。本节无新的 HFSS 结果。资料：[穿戴天线资料库索引](穿戴天线资料库/索引.md) 的 06（天线类型对比）、07（TWS 耳机天线）两节。

1. **贴身效率由"带电流的金属离皮肤多远"主导，不由整机体积主导。** 整猫刚体后移 2.4 → 3.0 mm：兜底组 11.42% → 13.62%（+0.77 dB / 0.6 mm，X5）。Ignion 手表实测 0.57–0.73 dB/mm。S3n P1 是"减薄电池 + 后移 0.5 mm"的组合，不能当纯距离斜率，要用 P1/P0。
2. **MIC 板桥上串磁珠必须配合重调。** S3n B2：固定料值 11.06%（S11 −8.95 dB），重调 12.85%；去掉 MIC 板（B1）重调 12.72%。报收益时写清基线：对 N1c 10.95% 是 +0.69 dB，对 M3 最优 11.43% 是 +0.51 dB。
3. **只改匹配的空间约 0.34 dB**（现有几何四端口任意复激励上限 12.37%，现状 12.30%）。这个上限不约束改了结构以后的新模式。
4. **电池加大：外侧让 0.5 mm 基本无变化（P2），靠猫侧等 P3；没有做过电池尺寸扫描。** 加大后要用新几何重算。
5. **"磁场型天线贴身更好"不能直接搬到 2.4 GHz 体表。** 该说法的文献依据是植入天线（源在组织内，Karlsson 2004、Gao 2022）。理想源估算里，平行皮肤的小环在 5–9 mm 处只有 0.4–8%；环面垂直皮肤的磁偶极则不差。计入导体损耗后小环也可落后于偶极子（Liska 2024）。
6. **耳机并非普遍更高，口径不同不能排名。** 助听器壳天线贴耳实测峰值 22%（靠头一侧连续地 + 外侧臂高 2.7 mm），地分割后 13.6%；双馈开放式耳机带均 11.2%；AMC 耳塞 14.9%（口径未说明）。可搬的做法：强场区远离组织、靠皮肤侧的地连续、控制电池和线缆支路电流、按佩戴状态调谐。
7. **理想源半空间估算只看机理。** 脚本 `CAT_COLLAR_SIM_R2/antenna_type_study/halfspace_sources.py`，Codex 独立复算一致。它没有电池、外壳和有限猫体；条带在 5.4 mm 处等于 HFSS 的 12.3% 只是单点拟合。用它给实物类型排收益（如"换 PIFA 0 ± 1 dB"）被复查撤下：换类型的收益未知。
8. **方法教训。** 子代理的网页初查多数只到摘要，三条数字被 Codex 读原文后纠正（仿真被当实测、同时改两个变量）。引用效率必须标总效率/辐射效率、实测/仿真、峰值/带均。组合改动的案例不能当单变量灵敏度。几何距离要带位置和测量方向，不用一个区间概括。
## 2026-11-14 电池 0.5 mm、MIC 磁珠与组合方案（S3n/S3o 结果）

数字据 Codex 交审报告（`CAT_COLLAR_SIM_R2/evidence/S3n/BATTERY_0p5_REPORT.md`、`MIC_FIX_REPORT.md`、`S3o/REPORT_S3o.md`），专家只读审查，未独立重跑。整猫基准 8.89%。

1. **电池让出的 0.5 mm 用来离猫远最好。** 整猫重调：P0（不用）8.75%，P1（离猫远 0.5 mm）9.83%，+0.44 dB。放在天线与电池之间（P2）几乎无收益。
2. **MIC 板代价约 0.5 dB，两桥串磁珠可以拿回。** 整猫重调：B1 去 MIC 10.13%，B2 磁珠 10.91%（+0.89 dB）。磁珠自身吸收约 0.13–0.17 W/1 W，已计入。
3. **组合 C1（离猫远 + 磁珠）整猫 12.01%，+1.31 dB；** 两项收益不能完全相加（同电池对照比线性预测低约 0.6 个百分点）。C1 单点最优匹配 1.0 pF / 2.5 nH / 6.1 nH（Murata 在产），公差敏感度 < 0.07 dB。
4. **P3 变差（约 −1 dB）不是"电池离 MIC 远有害"。** 该挪法同时把电池—FPC 地尾片间隙从约 0.60 mm 压到 0.35 mm，并改了正极镍片路径；MIC 和电池/镍片损耗明显上升。加大电池时不要压缩电池与 FPC 地尾片的间隙。
5. **距离口径**：J1/J2 两顶针沿 Z 到皮肤的平均值，不是外壳最近点。用户 11-15 要求匹配按多距离平均选值（S3p 进行中）。
6. **成网经验**：完整 MIC 用 N1c 小域可正常成网；S3g2 失败首要嫌疑是大空气域（体积约 7.2 倍）+ 器件细节。详细踩坑已写入 pcb-simulation 技能 `references/cat-collar-pitfalls.md` 的 2026-11-14 补充。

## 2026-11-16 器件下方挖地与铺地

据 GF 第 5 轮结论记录，本次 L6 铺地相对挖空，各自重调后系统总效率的三频线性平均差为带猫 −0.13 dB、空气 −0.17 dB；沿用投板值则为 −1.19 dB、−0.90 dB（约 −1 dB）。采用这一补地方案时应重新优化并验证匹配。本次仅整理历史证据，未重新仿真或独立复算。

下表按 C7 / L1 / L3 顺序列出各工况在村田官方候选库内、三频线性平均总效率最高的料值；三频为 2.40 / 2.44 / 2.48 GHz，等权。

| 组别 | 几何与负载 | 最优料值 C7 / L1 / L3 | 重调后三频平均总效率 | 投板值三频平均总效率 |
|---|---|---|---|---|
| B0 | 挖空、近区猫组织 | 1.1 pF / 2.3 nH / 7.1 nH | 19.44% | 18.27% |
| B1 | L6 铺地、近区猫组织 | 1.0 pF / 2.2 nH / 5.9 nH | 18.85% | 13.88% |
| A0 | 挖空、空气 | 0.8 pF / 2.7 nH / 6.9 nH | 70.75% | 70.44% |
| A1 | L6 铺地、空气 | 1.1 pF / 2.2 nH / 6.9 nH | 68.08% | 57.29% |

投板值为 1.2 pF / 2.6 nH / 7.6 nH。两种几何沿用这组值时约 −1 dB 的差距主要来自失配，不能与各自重调后的 −0.13 / −0.17 dB 混用。A1 第 4 轮最优值 0.8 pF / 2.3 nH / 5.9 nH，在第 5 轮同一场解上与新最优仅差约 0.007 个百分点，最优区较平。

四组第 5 轮已达到 ΔS ≤ 0.003：B0/B1/A0/A1 分别为 0.0017564 / 0.0015573 / 0.0014822 / 0.0016422。据第六轮审查，profile 均含新的 Adaptive Pass 5 和正常完成，网格均增长；四轮到五轮的配对效率差变化小于 0.01 dB。ΔS 不能直接换算成效率误差。父代溯源字段仍有缺口，B0r 源工程后续保存造成的哈希差异尚无逐项版本比较，不把数值收敛写成全链路溯源已完成。

适用范围仅为投板版 092648、只补 L6、PCB_ODB 下 x=8.00–11.85 mm、y=7.90–9.25 mm 的延伸方案；L2–L5 和顶层未补。它同时把地边推近天线，离天线增强器焊盘约 1.8 mm。负载是近区猫组织、毛厚 1.5 mm，或空气；没有铺地/挖空的整猫配对，不能推广成所有铺地方式的结论。原规格中的上沿 9.35 mm 为 try1，最终采用 9.25 mm；try1 因约 3.4 µm 碎面被 warning gate 拦下。

证据：`E:/ANSYS_Project/RF/CAT_COLLAR_SIM_R2/evidence/GF/01_GF_结论.md`、`00_GF_spec.md`、`GF_B0r` / `GF_B1r` / `GF_A0r` / `GF_A1r` 下的 `pass5_check.json`、`matching/gf_rankingr.json`，以及 `codex_runs/gf_review6_last.txt`。通用操作见 pcb-simulation 的 `references/cat-collar-pitfalls.md` 同日补充。
