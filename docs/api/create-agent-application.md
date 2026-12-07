# 创建 Agent 应用（CreateAgentApplication）

> 创建 Agent 可观测应用。接入类型为 `Agent` 时，系统按统一规范自动创建对应数据主题并打标；为 `Langfuse` 时创建 Langfuse 类型应用。

## 输入参数

| 参数 | 必选 | 类型 | 说明 |
|---|---|---|---|
| `Action` | 是 | String | 固定 `CreateAgentApplication` |
| `Version` | 是 | String | 固定 `2020-10-16` |
| `Region` | 是 | String | 地域，如 `ap-guangzhou` |
| `ApplicationName` | 是 | String | 应用名称。不能为空、不能包含 `|`、不超过 64 字符 |
| `AccessType` | 是 | String | 接入类型：`Agent` 或 `Langfuse` |
| `LogsetId` | 否 | String | 日志集 ID，可先通过日志集列表接口获取 |
| `Tags.N` | 否 | Array of Tag | 同时绑定到应用创建的主题与日志集的标签 |

## 输出参数

| 参数 | 类型 | 说明 |
|---|---|---|
| `ApplicationId` | String | 应用 ID |
| `LogTopics` | Array of AgentTopicInfo | 数据主题列表 |
| `MetricsTopics` | Array of AgentTopicInfo | 指标主题列表 |
| `RequestId` | String | 唯一请求 ID |

## 请求示例

```json
{
    "ApplicationName": "<ApplicationName>",
    "AccessType": "Agent",
    "LogsetId": "<LogsetId>"
}
```

## 响应示例

```json
{
    "Response": {
        "ApplicationId": "<ApplicationId>",
        "LogTopics": [
            {
                "Flag": "trace",
                "TopicId": "<TopicId>"
            }
        ],
        "MetricsTopics": [],
        "RequestId": "<RequestId>"
    }
}
```

## Python SDK 示例

```python
from tencentcloud.cls.v20201016 import models

req = models.CreateAgentApplicationRequest()
req.ApplicationName = "<ApplicationName>"
req.AccessType = "Agent"
req.LogsetId = "<LogsetId>"

resp = client.CreateAgentApplication(req)
print(resp.ApplicationId)
for topic in resp.LogTopics:
    print(topic.Flag, topic.TopicId)
```

## 错误码

| 错误码 | 描述 |
|---|---|
| `FailedOperation` | 操作失败 |
| `FailedOperation.Timeout` | 操作超时 |
| `InternalError` | 内部错误 |
| `InvalidParameter` | 参数错误 |
| `LimitExceeded` | 超过配额限制 |
| `MissingParameter` | 缺少参数错误 |
| `OperationDenied` | 操作被拒绝 |
| `OperationDenied.AccountDestroy` | 账户已销毁 |
| `OperationDenied.AccountIsolate` | 账户欠费 |
| `OperationDenied.AccountNotExists` | 账户不存在 |
| `UnsupportedOperation` | 操作不支持 |

官网参考：[创建 Agent 应用](https://cloud.tencent.com/document/product/614/134210)。
