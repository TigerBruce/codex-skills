---
name: embedded-firmware-rules
description: 嵌入式 / 固件 / MCU 开发规则集。Use when working with embedded firmware, microcontroller code (STM32 / Nordic nRF / Cortex-M / ESP32), 中断 / ISR / DMA / 外设初始化 / Flash 写入 / volatile / D-Cache / 中断上下文判断 / RTOS 任务优先级 / Zephyr / NCS, 或处理 .c / .h / .ioc / prj.conf / overlay 文件时触发。
---

# 嵌入式 / 固件开发规则

进入嵌入式 / MCU 语境时遵守下面 7 条。**血泪经验，违反任一条都可能砖板 / 静默故障 / 难调 race condition**。

## 1. 不能凭函数名 / 文件名 / 前缀推测执行上下文

看到 `TIMx_Callback` / `xxxISR` / `xxx_Handler` / `asyncWorker` 等命名 **不等于在 ISR / 异步上下文里跑**——必须 grep 函数所有调用点，读完整调用链才能确定执行上下文。

**典型踩坑**：把"主循环里同步触发"的代码错判为"定时器 ISR 周期调用"，下游所有并发 / 临界区 / volatile 分析全错。

## 2. ISR 上下文代码必须排除阻塞操作

在 ISR / 中断上下文里建议代码前，**先 grep 确认目标函数是否在 ISR 内被调用**。如果是 ISR 上下文，**绝不允许**出现：

- 阻塞调用（`while(!flag)` 长等待 / 信号量同步等待 / 锁竞争）
- `printf` / `puts` / 任何标准输出（用 RTT / SEGGER / 缓冲后异步发）
- `malloc` / `free` / 动态内存（用静态池）
- 浮点运算（除非已确认 lazy stacking 开启且 ISR 有 FPU 上下文保存）
- 长循环（任何 > 10 us 的逻辑都该挪到 main / task）

## 3. 跨上下文共享变量必须 volatile

主循环 ↔ ISR、任务 ↔ 任务、CPU ↔ DMA 之间共享的变量必须声明 `volatile`。

修改读改写共享变量代码前，**确认是否需要**：
- 临界区（关中断 / `__disable_irq()` / RTOS API）
- 原子操作（`atomic_*` / `__LDREXW/__STREXW`）
- Memory barrier（`__DMB()` / `__DSB()` / `__ISB()`）

## 4. 外设初始化顺序必须按原厂 datasheet / HAL 推荐顺序

不能凭"应该差不多"调换顺序。标准顺序：**时钟使能 → 复位 → 引脚复用 → 中断配置 → 启动外设**。

顺序错会有**静默故障**——板子貌似在跑，但某些参数没初始化好，跑久了或某种边缘条件下崩。

## 5. D-Cache MCU 上 DMA buffer 必须考虑 cache 一致性

Cortex-M7 / Cortex-A 等带 D-Cache 的 MCU 上，DMA buffer 必须做 cache 维护：

- CPU 写 → DMA 读：`SCB_CleanDCache_by_Addr(buf, size)` 在 DMA 启动前
- DMA 写 → CPU 读：`SCB_InvalidateDCache_by_Addr(buf, size)` 在 DMA 完成后
- 或 MPU 配 DMA 区域为 non-cacheable

给 DMA 相关代码前**先问当前 MCU 是否开启 D-Cache**。不带 D-Cache 的 MCU（如 STM32G4 / F4 / Cortex-M3/M4 无 cache 版本）跳过这条。

## 6. Flash / Option Byte / 写保护操作必须查参考手册具体写流程

不允许凭印象写 Flash——**会砖**。必查清楚：

- 解锁顺序（key 1 → key 2 的具体值和顺序）
- 忙等待标志（`FLASH_SR_BSY`）
- 写完后读回校验
- Option Byte 修改后是否需要重启
- 写保护扇区是否预先解除

## 7. RTOS 任务优先级 / 栈大小不能拍脑袋

给 RTOS 建议前：

- 先问当前系统的**优先级表**（哪些任务用了哪些 priority）
- 问栈使用情况，至少标"待用 `uxTaskGetStackHighWaterMark()` 实测"
- 不允许凭"差不多 1024 字节"给栈大小——FreeRTOS / Zephyr / ThreadX 等 RTOS 栈算法不同

---

**版本**：2026-05-13，从 ~/.claude/CLAUDE.md 附录 D.1 抽出独立 skill
