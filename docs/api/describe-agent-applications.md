# 获取 Agent 应用列表（DescribeAgentApplications）

> 按名称、应用 ID、接入类型过滤并分页查询 Agent 可观测应用列表。

## 输入参数

| 参数 | 必选 | 类型 | 说明 |
|---|---|---|---|
| `Action` | 是 | String | 固定 `DescribeAgentApplications` |
| `Version` | 是 | String | 固定 `2020-10-16` |
| `Region` | 是 | String | 地域，如 `ap-guangzhou` |
| `Filters.N` | 否 | Array of Filter | 过滤项，上限 10 个；`Values` 上限 10 个 |
| `Offset` | 否 | Integer | 分页偏移量，默认 0 |
| `Limit` | 否 | Integer | 单页条数，默认 20，最大 100 |

`Filters` 支持的 `Key`：

| Key | 类型 | 说明 |
|---|---|---|
| `applicationName` | String | 按应用名称模糊匹配 |
| `applicationId` | String | 按应用 ID 精确过滤 |
| `accessType` | String | 按接入类型过滤，如 `Langfuse` |

## 输出参数

| 参数 | 类型 | 说明 |
|---|---|---|
| `Infos` | Array of AgentApplicationInfo | 应用列表 |
| `Total` | Integer | 符合条件的总数 |
| `RequestId` | String | 唯一请求 ID |

## 请求示例

```json
{
    "Filters": [
        {
            "Key": "accessType",
            "Values": ["Langfuse"]
        }
    ],
    "Offset": 0,
    "Limit": 5
}
```

## 响应示例

```json
{
    "Response": {
        "Infos": [
            {
                "AccessType": "Langfuse",
                "ApplicationId": "<ApplicationId>",
                "ApplicationName": "<ApplicationName>",
                "CreateTime": 1782740118,
                "LogTopics": [
                    {
                        "Flag": "trace",
                        "TopicId": "<TopicId>"
                    }
                ],
                "MetricsTopics": [],
                "Region": "<Region>",
                "UpdateTime": 1783309827
            }
        ],
        "Total": 3,
        "RequestId": "<RequestId>"
    }
}
```

## Python SDK 示例

```python
from tencentcloud.cls.v20201016 import models

req = models.DescribeAgentApplicationsRequest()
req.Offset = 0
req.Limit = 20

resp = client.DescribeAgentApplications(req)
for info in resp.Infos:
    print(info.ApplicationId, info.ApplicationName, info.AccessType)
```

## 错误码

| 错误码 | 描述 |
|---|---|
| `FailedOperation.TagQpsLimit` | 请求标签服务限频 |
| `InternalError` | 内部错误 |
| `InvalidParameter` | 参数错误 |
| `MissingParameter` | 缺少参数错误 |
| `OperationDenied` | 操作被拒绝 |
| `OperationDenied.ACLFailed` | ACL 校验失败 |
| `OperationDenied.AccountDestroy` | 账户已销毁 |
| `OperationDenied.AccountIsolate` | 账户欠费 |
| `OperationDenied.AccountNotExists` | 账户不存在 |
| `ResourceNotFound.ClusterNotFound` | 集群 ID 不存在 |

官网参考：[获取 Agent 应用列表](https://cloud.tencent.com/document/product/614/134208)。
