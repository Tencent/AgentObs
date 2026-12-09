# API Key 管理（CreateApiKey 等）

> API Key 是数据上报的推荐凭证，绑定到某个 Agent 应用。本页汇总 5 个 API Key 接口：创建、查询列表、查询详情、启用/禁用、删除。

## 核心结论

1. API Key 按应用创建：所有接口都必须传 `ApplicationId`；返回的 API Key 以 `cls_ik_` 开头。
2. 获取 API Key 的方式是调用 `CreateApiKey`，可在 [API Explorer](https://console.cloud.tencent.com/api/explorer?Product=cls&Version=2020-10-16&Action=CreateApiKey) 在线调用，或用云 API SDK（Python `tencentcloud-sdk-python>=3.1.223` 已包含）。
3. 只有 `CreateApiKey` 的返回值是完整明文；列表与详情接口返回掩码，**创建后请立即保存**。
4. 调用这些管理接口需要云 API 密钥（SecretId/SecretKey）；拿到 API Key 后，业务进程只需要 API Key 即可上报。
5. 一键准备接入凭证（查找或创建应用 → 取 Trace 主题 → 创建 API Key）见 [`examples/python/agent-application/get_credentials.py`](../../examples/python/agent-application/get_credentials.py)。

## 接口清单

| 接口 | Action | 必选参数（除公共参数） | 可选参数 | 主要返回 |
|---|---|---|---|---|
| 创建 API Key | `CreateApiKey` | `ApplicationId` | `ApiKeyName`（最长 128 字符） | `ApiKey`（完整明文） |
| 获取 API Key 列表 | `DescribeApiKeys` | `ApplicationId` | `Offset`（默认 0）、`Limit`（默认 20，最大 100） | `ApiKeys`（掩码）、`TotalCount` |
| 获取 API Key 详情 | `DescribeApiKey` | `ApplicationId`、`ApiKeyId` | — | `ApiKeyId`、`ApiKeyName`、`Status`、`ApiKey`（掩码）、`LastUsedTime` 等 |
| 修改 API Key 状态 | `ModifyApiKeyStatus` | `ApplicationId`、`ApiKeyId`、`Status`（1 启用，0 禁用） | — | `RequestId` |
| 删除 API Key | `DeleteApiKey` | `ApplicationId`、`ApiKeyId` | — | `RequestId` |

公共参数：`Version` 固定 `2020-10-16`，`Region` 为应用所在地域，域名 `cls.tencentcloudapi.com`。

## 列表项字段（ApiKeyListItem）

| 字段 | 类型 | 说明 |
|---|---|---|
| `ApiKeyId` | String | API Key ID，用于详情、启停、删除 |
| `ApplicationId` | String | 所属应用 ID |
| `ApiKeyName` | String | 名称 |
| `Status` | Integer | 1 启用，0 禁用 |
| `ApiKey` | String | 掩码后的 API Key |
| `SubUin` | Integer | 创建者子账号 UIN |
| `Region` | String | 地域 |
| `LastUsedTime` / `CreateTime` / `UpdateTime` | Integer | Unix 时间戳（秒） |

## 请求与响应示例

创建：

```json
{
    "ApplicationId": "<ApplicationId>",
    "ApiKeyName": "demo-key"
}
```

```json
{
    "Response": {
        "ApiKey": "<ApiKey>",
        "RequestId": "<RequestId>"
    }
}
```

查询列表：

```json
{
    "ApplicationId": "<ApplicationId>",
    "Offset": 0,
    "Limit": 20
}
```

```json
{
    "Response": {
        "TotalCount": 1,
        "ApiKeys": [
            {
                "ApiKeyId": "<ApiKeyId>",
                "ApplicationId": "<ApplicationId>",
                "ApiKeyName": "demo-key",
                "Status": 1,
                "ApiKey": "cls_ik_****",
                "Region": "ap-guangzhou",
                "LastUsedTime": 1710000000,
                "CreateTime": 1710000000,
                "UpdateTime": 1710000000
            }
        ],
        "RequestId": "<RequestId>"
    }
}
```

## Python SDK 示例

`client` 的构造见 [`README.md`](README.md)。

```python
from tencentcloud.cls.v20201016 import models

# 创建：返回值是唯一一次可见的完整 API Key
req = models.CreateApiKeyRequest()
req.ApplicationId = "<ApplicationId>"
req.ApiKeyName = "agentobs-ingest"
api_key = client.CreateApiKey(req).ApiKey

# 列表
req = models.DescribeApiKeysRequest()
req.ApplicationId = "<ApplicationId>"
for item in client.DescribeApiKeys(req).ApiKeys:
    print(item.ApiKeyId, item.ApiKeyName, item.Status, item.LastUsedTime)

# 禁用（泄露时先禁用，确认无影响后再删除）
req = models.ModifyApiKeyStatusRequest()
req.ApplicationId = "<ApplicationId>"
req.ApiKeyId = "<ApiKeyId>"
req.Status = 0
client.ModifyApiKeyStatus(req)

# 删除
req = models.DeleteApiKeyRequest()
req.ApplicationId = "<ApplicationId>"
req.ApiKeyId = "<ApiKeyId>"
client.DeleteApiKey(req)
```

## 使用建议

- 每个应用、每个环境（开发/测试/生产）各建一个 API Key，用 `ApiKeyName` 区分，便于按 `LastUsedTime` 判断是否仍在使用。
- 怀疑泄露时先 `ModifyApiKeyStatus` 禁用，新建 Key 替换后再 `DeleteApiKey`。
- API Key 只放在环境变量或密钥管理系统中，不要写入代码仓库、对话或日志。
