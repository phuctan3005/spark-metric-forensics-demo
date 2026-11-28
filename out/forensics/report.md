# 指标取证报告

分析编号：her-hack-astron-8-bounty-radar

## 结论先行

数据质量闸门为 **PASS**。指标 funded\_listing\_rate 从 0.4104397568823739721129781909188416 变为 0.2252010723860589812332439678284182，变化 -0.1852386844963149908797342230904234。

当前输入中的最大已计算效应来自 region / global\_stripe，效应 -0.2169318610124107396654294374084154。它可能包含结构变化或数据缺口，不等同于该分群自身表现恶化，更不等同于因果。

## 口径与范围

- 指标类型：rate
- 数据粒度：\["date", "channel", "region"\]
- 基准期：2026-10-01 至 2026-10-28
- 对比期：2026-10-29 至 2026-11-25
- 分析维度：\["channel", "region"\]

## 可复现口径

- 数据文件：bounty\_funnel.csv
- 数据 SHA-256：945eff0bc187048777f99da96ac880148b99abbafa02ad9b869e0e74813f487f
- 配置文件：config.json
- 配置文件 SHA-256：29bcc1b10ad76a66ccdd8fac684a2a5321656527db719834aa3fd0894cdc7ab5
- 规范化配置 SHA-256：055d87824b9e8c2e38f391144d9b14dfc1ca81d4611b626bff693b1be9af3c8f
- 文件格式：csv；编码/工作表：utf-8-sig
- 行数流转：读取 168 → 过滤后 168 → 基准期 84 / 对比期 84
- 完整过滤条件：\[\]
- 指标公式：SUM(funded\_listings) / SUM(total\_listings)
- 时间列与时区：date / date-only/no-timezone
- 日历与覆盖阈值：{"holidays": \[\], "mode": "natural\_days"} / {"block\_below": 0.6, "max\_contiguous\_gap": 3, "pass\_at\_or\_above": 0.9}
- 引擎版本：metric-forensics/2.0

## 数据可信度

闸门：**PASS**

未发现会改变当前分析结论的质量问题。

### 已执行检查

| 检查 | 状态 | 证据 |
|---|---|---|
| input\_structure | pass | {"columns": 5, "headers\_nonempty\_unique": true, "rows": 168} |
| period\_presence | pass | {"baseline\_rows": 84, "comparison\_rows": 84} |
| date\_parse | pass | {"future": 0, "invalid": 0, "total": 168} |
| unique\_key | pass | {"duplicate\_rows": 0, "fields": \["date", "channel", "region"\]} |
| declared\_grain | pass | {"duplicate\_rows": 0, "fields": \["date", "channel", "region"\]} |
| metric\_numeric\_fields | pass | \[{"extreme\_iqr3": 0, "field": "funded\_listings", "invalid": 0, "lower\_bound": "-34", "missing": 0, "negative": 0, "negative\_policy": "forbid", "upper\_bound": "57"}, {"extreme\_iqr3": 0, "field": "total\_listings", "invalid": 0, "lower\_bound": "-43", "missing": 0, "negative": 0, "negative\_policy": "forbid", "upper\_bound": "104"}\] |
| zero\_denominator | pass | {"zero\_rows": 0} |
| configured\_period\_coverage | pass | {"baseline": {"coverage\_ratio": "1", "expected\_days": 28, "max\_contiguous\_gap": 0, "missing\_days": \[\], "missing\_days\_total": 0, "observed\_days": 28, "period": "baseline", "rows": 84}, "calendar": {"holidays": \[\], "mode": "natural\_days"}, "comparison": {"coverage\_ratio": "1", "expected\_days": 28, "max\_contiguous\_gap": 0, "missing\_days": \[\], "missing\_days\_total": 0, "observed\_days": 28, "period": "comparison", "rows": 84}, "thresholds": {"block\_below": "0.6", "max\_contiguous\_gap": 3, "pass\_at\_or\_above": "0.9"}} |
| category\_stability | pass | \[{"appeared": \[\], "baseline\_categories": 3, "comparison\_categories": 3, "dimension": "channel", "disappeared": \[\]}, {"appeared": \[\], "baseline\_categories": 2, "comparison\_categories": 2, "dimension": "region", "disappeared": \[\]}\] |
| segment\_time\_coverage | pass | \[{"dimension": "channel", "gaps": \[\], "groups\_checked": 3}, {"dimension": "region", "gaps": \[\], "groups\_checked": 2}\] |
| untrusted\_text\_and\_privacy | pass | {"formula\_risk\_cells": 0, "pii\_types": {}, "prompt\_injection\_cells": 0} |

## 异常值敏感性

以下排除结果只用于验证结论是否被极端记录支配，不代表这些记录应该删除。

| 场景 | 基准期 | 对比期 | 变化 |
|---|---:|---:|---:|
| 保留全部记录 | 0.4104397568823739721129781909188416 | 0.2252010723860589812332439678284182 | -0.1852386844963149908797342230904234 |
| 暂不计入已标记极端记录 | 0.4104397568823739721129781909188416 | 0.2252010723860589812332439678284182 | -0.1852386844963149908797342230904234 |
- IQR×3标记行数：0；方向是否变化：False；绝对变化影响：0；相对变化影响：0
- 解释：IQR×3标记结果仅用于敏感性验证，不代表异常记录应被删除；extreme\_count=0表示已执行检查且未标记极端记录。

## 用户陈述与数据一致性

| 陈述ID | 对象 | 声称方向 | 数据方向 | 一致 |
|---|---|---|---|---|
| U-001 | channel=agent\_marketplaces | decrease | increase | False |
| U-002 | channel=docs\_microtasks | decrease | increase | False |

## 贡献分解

### channel

对账：True；残差：-0.0000000000000000000000000000000001；总体方向：decrease；全部非零可比分群是否与总体反向：True；可能辛普森方向反转：True

**结构反转提醒**：总体方向与所有非零可比分群方向相反，应优先检查分群权重变化；这不构成业务因果证明。

| 分组 | 基准期 | 对比期 | 结构效应 | 表现效应 | 总效应 |
|---|---:|---:|---:|---:|---:|
| docs\_microtasks | 0.5504915102770330652368185880250223 | 0.6010733452593917710196779964221825 | -0.1344761630533948086702243930355474 | 0.01432956145069460933115211369118422 | -0.1201466016027001993390722793443632 |
| github\_bounties | 0.4504021447721179624664879356568365 | 0.5008944543828264758497316636851521 | -0.1110894588047402034463036927929509 | 0.01430419939502966311994653472889892 | -0.09678525940971054032635715806405198 |
| agent\_marketplaces | 0.05008944543828264758497316636851521 | 0.0625279142474318892362661902635105 | 0.02630221016372435195285142199568978 | 0.0053909663523713968328437923223021 | 0.03169317651609574878569521431799188 |

### region

对账：True；残差：0.0000000000000000000000000000000001；总体方向：decrease；全部非零可比分群是否与总体反向：True；可能辛普森方向反转：True

**结构反转提醒**：总体方向与所有非零可比分群方向相反，应优先检查分群权重变化；这不构成业务因果证明。

| 分组 | 基准期 | 对比期 | 结构效应 | 表现效应 | 总效应 |
|---|---:|---:|---:|---:|---:|
| global\_stripe | 0.5004468275245755138516532618409294 | 0.5509838998211091234347048300536673 | -0.2455656218581350121165280858284985 | 0.02863376084572427245109864842008314 | -0.2169318610124107396654294374084154 |
| crypto\_usdc | 0.05008944543828264758497316636851521 | 0.0625279142474318892362661902635105 | 0.02630221016372435195285142199568978 | 0.0053909663523713968328437923223021 | 0.03169317651609574878569521431799188 |

## 证据账本

证据等级只允许：`verified_fact`、`supported_association`、`business_hypothesis`、`insufficient_evidence`；不得使用A/B/C或其他自定义等级替代。

- **C-U01 · verified\_fact · high**：用户陈述的channel=agent\_marketplaces变化方向与输入数据不一致；后续分析以输入数据计算结果为准。
  - 证据：\["U-001"\]
  - 限制：无
  - 下一步：核对问题描述、源系统字段和该分群两期数据，确认陈述或数据哪一侧需要修正。
- **C-U02 · verified\_fact · high**：用户陈述的channel=docs\_microtasks变化方向与输入数据不一致；后续分析以输入数据计算结果为准。
  - 证据：\["U-002"\]
  - 限制：无
  - 下一步：核对问题描述、源系统字段和该分群两期数据，确认陈述或数据哪一侧需要修正。
- **C-001 · verified\_fact · high**：指标从0.4104397568823739721129781909188416变为0.2252010723860589812332439678284182，变化-0.1852386844963149908797342230904234。
  - 证据：\["M-001"\]
  - 限制：无
  - 下一步：持续监控同口径指标；若质量闸门为LIMITED，先修复所列问题后复算。
- **C-S01 · supported\_association · medium**：维度channel存在整体方向与可比分群方向反转的可能，结构变化需要单独解释。
  - 证据：\["D-001"\]
  - 限制：\["方向反转不证明业务因果"\]
  - 下一步：检查分群权重变化及口径映射。
- **C-S02 · supported\_association · medium**：维度region存在整体方向与可比分群方向反转的可能，结构变化需要单独解释。
  - 证据：\["D-002"\]
  - 限制：\["方向反转不证明业务因果"\]
  - 下一步：检查分群权重变化及口径映射。
- **C-002 · supported\_association · high**：当前输入中，region=global\_stripe是绝对效应最大的已计算分群，效应为-0.2169318610124107396654294374084154；该效应可能包含结构变化，不能表述为该分群自身表现恶化。
  - 证据：\["D-002"\]
  - 限制：\["计算效应和贡献度不是因果证据"\]
  - 下一步：先排除覆盖与重复问题，再结合库存、发布、履约或营销数据验证业务机制。
- **C-003 · insufficient\_evidence · high**：当前单表两期观察数据不足以证明业务因果机制；贡献、结构效应和时间先后只能形成事实或关联证据。
  - 证据：\["M-001", "D-002"\]
  - 限制：\["缺少随机化或准实验设计、外部机制数据与反事实证据"\]
  - 下一步：围绕候选机制补充可检验数据，并在可能时使用实验或准实验设计。

## 行动卡

- **A-001**（关联 C-002）：围绕region=global\_stripe补充可解释业务机制的数据，并验证最小干预。
  - 影响范围：region=global\_stripe
  - 负责人：业务分析负责人；验证指标：funded\_listing\_rate；周期：下一完整业务周期
  - 复验标准：在分群自身表现不恶化的前提下，降低不利结构效应并改善总体指标
  - 前提/风险：先确认数据覆盖和口径稳定 / 仅凭贡献度直接行动可能误判因果
  - 停止条件：新增证据不支持该假设或护栏指标恶化
  - 通过后恢复：形成经验证的业务机制解释和可控干预方案

## 限制

- 贡献度和时间先后不能单独证明因果。
- 本报告只覆盖配置中的单表、单指标、两个时期和指定维度。
- 合成演示数据不得描述为真实企业数据。
