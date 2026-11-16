# 硬实时快环与慢速数据交接

（2026-11-03 从 embedded-firmware-rules 第 10 节移出，原文未删改。采样、电流环或 PWM 提交有明确时限时读。）

适用于采样、电流环或 PWM 提交有明确时限的固件。项目决定具体快环、频率、优先级和时限；不把某个电机工程的参数推广到所有 MCU 或所有中断，也不要求引入 RTOS、通用锁框架或额外中断。

- **正常慢速路径不得屏蔽快环。** 母线/温度数据发布、通信、遥测和界面服务必须允许关键快环抢占，不能为了复制或合并结构体使用会屏蔽它的全局关中断。Cortex-M 的 `PRIMASK` 会阻挡包括优先级 0 在内的可配置异常；低优先级处理虽然不能抢占正在执行的快环，却能通过屏蔽延迟其下一次进入。核对所有 `__disable_irq()`、PRIMASK/BASEPRI 写入、临界区封装、RTOS 和库调用，不能只比较 NVIC 数字。
- **优先消除多个写入者。** 不同采样源各自拥有结果，例如母线及配套参考电压/比例/时间戳作为一组，NTC 及采样时间作为另一组；不要让主循环和 DMA 为合并显示值反复修改同一份控制快照。需要整组一致的数据一起发布；显示汇总由低速端读取各组已提交结果。
- **先完成数据，再提交可见版本。** 可按实际并发模型采用单写入者双缓冲或其他完整快照交接：写备用副本，完成后按芯片与编译器保证发布索引/版本及必要的内存顺序。必须核对提交原子性、缓冲复用及读者可能被抢占的情况；双缓冲本身不解决多个写入者竞争。
- **快环不等待低速写入者。** 主循环或显示读者可有界重试、延后或丢弃一次观测；快环读取已提交且仍有效的快照，过期/无效按既定保护处理，不无限沿用旧值。不用自旋锁或无界版本重试等待被自己抢占的写入者，否则写入者无法继续完成。普通序列锁并不天然适合高优先级读者打断低优先级写者；采用能保留完整可读副本的交接方式，并证明进度与时限。
- **互斥只覆盖实际冲突者。** 如果仍需串行化低速写入者，可评估只屏蔽相应低优先级中断。Cortex-M4 的 `BASEPRI` 可保留更高优先级异常，但须按实现位数、优先级分组和嵌套语义正确编码与恢复；不能机械地把全部 PRIMASK 替换成 BASEPRI，或把它当作整个设计已正确的证明。
- **数据交接和硬件启停分别论证。** 紧急停机后不得重新启用输出、重启禁止的采样或发布有效状态。删除屏蔽、拆分写入者或改变优先级时，单独核对停止与低速处理在检查、寄存器写入、提交各阶段交错的语义；不能用一个包住复制、计算和外设操作的大临界区代替论证。
- **必需屏蔽有独立依据，验收覆盖最坏交错。** 初始化、已进入安全停止状态或必须全局屏蔽的内存自检等，按实际运行条件单独分析；它们不构成普通慢速数据发布的例外。若快环仍运行，必须给出最大屏蔽时间、允许的执行窗口及保护机制，不能凭“很短”或平均耗时放行。验证写入每个阶段被快环打断、缓冲复用、延迟读取和停机交错，并测量从硬件采样完成到 PWM 提交的完整最坏延迟；GPIO 局部脉宽、主机模型或编译通过不代替实板时序。

方法依据（用于相关并发/时序设计，不代表下列 SDK 的所有路径都没有临界区）：

- [ST AN6179](https://www.st.com/resource/en/application_note/an6179-how-to-integrate-the-stl-firmware-into-a-time-critical-user-application-stmicroelectronics.pdf)，§3、§5，第 4、9–10 页：屏蔽导致电机快环延迟/抖动；必须分析时限，必要时保护控制窗口。该例针对必需的 STL 自检屏蔽，不要求普通数据发布新增 guarding 中断。
- [TI SPRAAX9](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/171/Using-DSP_2D00_BIOS-in-C2800-Applications-with-High-Interrupt-Rates-_2D00_-spraax9.pdf)，§6，第 16–17 页：电机 ISR 与显示任务用不同缓冲区交接。此为经典设计实例，不冒充当前 SDK 源码。
- [Microchip 双电机 FOC 白皮书](https://ww1.microchip.com/downloads/aemDocuments/documents/MCU16/ProductDocuments/SupportingCollateral/Dual_Motor_Control_with_the_dsPIC33CK_White_Paper_DS00003376.pdf)，第 4、6–8 页：两轴 PWM/ADC/FOC 按时间安排，界面和周期任务独立；具体错相和中断方案需适配目标硬件。
- [ST PM0214](https://www.st.com/resource/en/programming_manual/dm00046982-stm32-cortex-m4-mcus-and-mpus-programming-manual-stmicroelectronics.pdf)，第 24–25 页：PRIMASK 与 BASEPRI 的屏蔽语义。
- [Linux 官方序列计数文档](https://docs.kernel.org/locking/seqlock.html)，普通 sequence counter 与 latch sequence counter：写入者被读者打断时的活锁风险，以及保留稳定副本的多版本读写思想；不直接把 Linux API 移植到 MCU。
