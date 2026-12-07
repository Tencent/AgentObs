# 删除 Agent 应用（DeleteAgentApplication）

> 删除 Agent 可观测应用，可选择是否删除应用关联的数据主题。

## 输入参数

| 参数 | 必选 | 类型 | 说明 |
|---|---|---|---|
| `Action` | 是 | String | 固定 `DeleteAgentApplication` |
| `Version` | 是 | String | 固定 `2020-10-16` |
| `Region` | 是 | String | 地域，如 `ap-guangzhou` |
| `ApplicationId` | 是 | String | 应用 ID |
| `DeleteTopics` | 否 | Boolean | 是否删除关联主题；默认 `false`（不删除），`true` 删除 |

## 输出参数

| 参数 | 类型 | 说明 |
|---|---|---|
| `RequestId` | String | 唯一请求 ID |

## 请求示例

```json
{
    "ApplicationId": "<ApplicationId>",
    "DeleteTopics": false
}
```

## 响应示例

```json
{
    "Response": {
        "RequestId": "<RequestId>"
    }
}
```

## Python SDK 示例

```python
from tencentcloud.cls.v20201016 import models

req = models.DeleteAgentApplicationRequest()
req.ApplicationId = "<ApplicationId>"
req.DeleteTopics = False

resp = client.DeleteAgentApplication(req)
print(resp.RequestId)
```

## 错误码

| 错误码 | 描述 |
|---|---|
| `FailedOperation` | 操作失败 |
| `FailedOperation.Timeout` | 操作超时 |
| `InternalError` | 内部错误 |
| `InvalidParameter` | 参数错误 |
| `MissingParameter` | 缺少参数错误 |
| `OperationDenied` | 操作被拒绝 |
| `OperationDenied.AccountDestroy` | 账户已销毁 |
| `OperationDenied.AccountIsolate` | 账户欠费 |
| `OperationDenied.AccountNotExists` | 账户不存在 |
| `UnsupportedOperation` | 操作不支持 |

官网参考：[删除 Agent 应用](https://cloud.tencent.com/document/product/614/134209)。
