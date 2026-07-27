---
name: component-selection-rules
description: 元器件 / 物料选型与采购规则集。Use when 选型 / sourcing / picking parts, checking Digikey / Mouser / LCSC / Octopart / 立创 / 嘉立创, lifecycle status (Active / NRND / Obsolete / EOL / LTB), 二供 / second source, 批量价 / pricing / MOQ / lead time / SPQ, 法规认证 (CE / FCC / UL / RoHS / REACH / CCC / 各国无线电频段), datasheet version / Datecode / preliminary. 处理 BOM / 物料清单 / 替代料对比时触发。
---

# 元器件选型 / 采购规则

进入元器件选型 / BOM 整理 / 市场调研场景时，先遵守输出规则，再遵守下面 7 条。

## 0. 调研输出必须表格化，可读性第一

只要任务属于调研、选型、BOM 对比、方案比较或供应链分析，默认使用表格承载关键信息。

必须优先给读者能直接决策的表格：

- **方案对比表**：方案、关键器件、成本、优点、风险、建议。
- **BOM / 价格表**：料号、厂商、封装、库存、1k / 5k / 10k 价格、MOQ、SPQ、交期。
- **二供表**：主选、二供、差异、切换代价。
- **法规 / 认证表**：目标市场、适用标准、影响、必须动作。
- **验证计划表**：测试项、条件、通过标准、记录数据。

表格之后再写短结论、推荐路线和风险说明。不要只写散文式调研；可读性第一。

## 1. AI 训练数据严重滞后，必须实时查

库存、价格、生命周期、新料号都**可能过期 6-12 个月以上**。

任何选型结论必须用 WebFetch 实时查：

- **原厂官网**（最权威，但有些原厂网站很难用）
- **Digikey** / **Mouser**（欧美大库存分销商）
- **LCSC** / **立创商城** / **嘉立创**（中国本土，国内交期短）
- **Octopart**（跨平台聚合，对比方便）

不接受"我记得 xxx 是 yyy"的答复。

## 2. 不能凭"上次见过它在用"作为依据

AI 容易推荐**经典选型**——其中**相当一部分已经 NRND / EOL**。每个候选料号必须**现场查 lifecycle status**：

- Active：可量产
- NRND（Not Recommended for New Designs）：还卖但不推荐新设计
- Obsolete / EOL：停产
- LTB（Last Time Buy）：最后采购窗口

经典选型如：
- TI LM358（极常见，但有些品号已 NRND）
- Atmel ATmega328（已被 Microchip 部分料号转 NRND）
- 老款 STM32F103（部分已 EOL，被 STM32F1x2 / G0 替代）

每次推荐都要**实查不要记忆**。

## 3. 价格必须看实际批量价

不要看 1 pcs 价格——单片价是营销价，**真实成本是批量价**。必查：

- **1 k pcs 价**（小批量原型）
- **5 k / 10 k pcs 价**（量产典型）
- **MOQ**（Minimum Order Quantity，最小订购量）
- **Lead Time**（交期，几周到几个月）
- **SPQ**（Standard Pack Quantity，最小包装单位，如 3000 pcs/盘）

特别注意：
- **MOQ > 你需要量** = 这个料号买不到（如某些芯片 MOQ 10k 起，你只要 100 pcs 就没法做）
- **Lead Time > 你项目周期** = 等不来（高端 SoC 经常 20-52 周交期）

## 4. 任何关键料必须有二供（second source）

给完主选必须主动列出：

- 至少 **1 个二供**（不同原厂）
- **电气差异点**（哪些参数不一致，影响什么）
- 二供切换的代价（是否要改 PCB、改固件、改测试程序）

**只有一家能做的料**（单一来源）必须**显式警告**：
- 该料断供时整个产品停产
- 议价能力为零
- 建议设计时保留二供 footprint 备选

二供原则同样适用于：连接器、晶振、变压器（这些常被忽略，但是单源风险一样大）。

## 5. 法规 / 认证按目标市场强制确认

AI 容易假设"全球通用"——**不接受**。必须按**销售市场**单独核对：

- **CE**：欧盟必须
- **FCC**：北美必须（无线设备 FCC ID 强制）
- **UL**：北美安规
- **RoHS / REACH**：欧盟环境法规
- **CCC**：中国强制认证
- **无线电频段**：各国不同（如 915 MHz 在美/澳合法、欧/中不合法）
- **能效标准**：DOE Level VI（北美）/ ErP（欧盟）

**最容易翻车的**：无线频段。Wi-Fi 5 GHz 子频段、Sub-1G LoRa 频段、Bluetooth 信道在不同国家分配不同。

## 6. Datasheet 版本 / Datecode 必读

AI 引用的可能是 **preliminary / Rev A 旧版**，关键参数和最新 Rev 不同。

每次引用 datasheet 必须：

- 明示 **版本号**（Rev A / B / C 或 Issue 1 / 2 / 3）
- 明示 **发布日期**（datecode）
- 遇到 **preliminary / advance information** 字样必须**显式标**——这种文档参数随时改

特别注意：
- 新发布芯片前 6 个月的 datasheet 经常是 preliminary
- 量产后 datasheet 才转 production release
- 同一料号 Rev A → Rev B 改了什么必须查 errata sheet

## 7. 原厂 FAE 响应速度比 datasheet 完整度更重要

选型阶段建议**主动发一封技术问题邮件试试响应**。

- 24 小时内回复 + 实质性回答 = 优秀（如 TI / ADI）
- 一周内回复 + 转给代理商 = 一般（部分国产芯片厂）
- 一周不回 / 让你"看 datasheet" = 信号差（量产后遇到问题没人管你）

FAE 响应速度直接影响：
- 量产时 errata 修复速度
- 出新问题时是否能拿到工程样品
- 长期合作的灵活度

**AI 默认不会建议这步**——但实战中这一封邮件能省后续几个月的扯皮时间。

---

**版本**：2026-05-13，从 ~/.claude/CLAUDE.md 附录 D.4 抽出独立 skill
