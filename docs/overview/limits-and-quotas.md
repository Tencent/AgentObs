# 使用限制与配额

> 汇总接入与查询时会碰到的频率、分页、体积与保留期限制，并标明哪些是服务端硬限制、哪些只是客户端默认值。

## 怎么读这篇

三类数字，含义完全不同，混用会导致错误的容量评估：

| 类型 | 含义 | 谁执行 |
|---|---|---|
| 服务端限制 | 超过即报错、限流或丢弃 | 服务端 |
| 接口参数限制 | 单次调用的取值范围 | 服务端校验 |
| 客户端默认值 | SDK / 插件侧的截断与缓存参数，可改 | 你的代码 |

本文只写有出处的数值。**没有出处的项在最后一节统一列为「待核实」，不要据此向客户承诺具体数值。**

## 1. 接口调用频率

| 对象 | 限制 | 出处 |
|---|---|---|
| Agent 应用管理 API（Create / Describe / Modify / Delete） | 默认 20 次/秒 | [`docs/api/README.md`](../api/README.md) |

超过频率会返回限流错误。批量管理应用时按 20 次/秒估算，并做退避重试。

## 2. 接口参数限制

### DescribeAgentApplications

| 参数 | 限制 | 出处 |
|---|---|---|
| `Limit` | 默认 20，最大 100 | [`docs/api/describe-agent-applications.md`](../api/describe-agent-applications.md) |
| `Filters.N` | 上限 10 个过滤项 | 同上 |
| `Filters.N.Values.N` | 每个过滤项上限 10 个值 | 同上 |

翻页时用 `Offset + Limit`，`Limit` 不要超过 100；过滤项和值都超过 10 个时要拆成多次请求，不能靠加大 `Limit` 绕过。

## 3. 上报数据的体积与字段

服务端对单条日志的字节上限未在本仓库记录，见「待核实」。以下为**客户端默认值**，超过会被客户端截断或跳过：

| 接入方式 | 参数 | 默认值 | 说明 | 出处 |
|---|---|---|---|---|
| Eino SDK | `MaxAttributeValueLength` | 256 KiB | 单个属性值最大长度 | [`docs/integrations/eino-sdk.md`](../integrations/eino-sdk.md) |
| Eino SDK | `MaxSpanAttributeBytes` | 1,000,000 字节 | 单 Span 属性总量 | 同上 |
| Eino SDK | 上述两项为负数 | 不限制 | 关闭截断 | 同上 |
| DeepSeek Harness 插件 | `contentMaxChars` | 128000 | 单个内容属性最大字符数 | [`docs/integrations/deepseek-harness.md`](../integrations/deepseek-harness.md) |

提示词和工具返回体是最容易触顶的字段。需要完整原文时把这些参数调大；只需要统计口径时保持默认即可，截断不影响 Token 与耗时字段。

## 4. 数据保留周期

Trace 数据存在应用绑定的日志主题里，**保留周期跟随该日志主题所属日志集的配置**，不在 Agent 可观测侧单独设置。

- 查看与调整入口：控制台对应日志集的配置页。
- 关闭某个来源的投递后不再写入新数据，历史数据按原有保存周期保留，见 [`docs/integrations/cloud-gateways.md`](../integrations/cloud-gateways.md)。

本仓库不记录具体天数上限，见「待核实」。

## 5. 权限

写入只需要目标日志主题的 `cls:pushLog`。建议为每个接入方单独创建只授权该主题的 CAM 子账号密钥，不要复用主账号密钥。详见 [`docs/getting-started/auth-and-access.md`](../getting-started/auth-and-access.md)。

## 6. 超过限制时的表现

| 场景 | 表现 | 处理 |
|---|---|---|
| 管理 API 频率超限 | 限流错误 | 退避重试，降低并发 |
| 应用数量或资源超限 | `LimitExceeded` | 清理无用应用，或按控制台提示提升配额 |
| 属性值超过客户端默认值 | 字段被截断 | 调大 SDK 参数 |
| 上报字段超长或类型不符 | 写入失败或字段缺失 | 先用 `scripts/validate-trace.py` 校验结构 |

## 7. 待核实（不要据此承诺数值）

以下项目前没有可引用的出处，回答客户时应说明「以控制台与实际测试为准」，或走工单确认：

- 单条日志的字节上限。
- 单应用 / 单账号的写入 QPS 上限。
- 单账号可创建的 Agent 应用数量上限。
- 单个 Trace 允许的 Span 数量上限。
- 索引字段数与自定义字段数上限。
- 日志集保留周期的可配置范围。
- 数据集与评估相关的容量限制。

补到这些数值时，请同时更新本文与 [`llms.txt`](../../llms.txt) 的速查块，保持两处一致。
