# Agent 应用 API

> Agent 应用管理相关云 API：创建、查询、修改、删除 Agent 可观测应用。域名 `cls.tencentcloudapi.com`，版本 `2020-10-16`，默认接口请求频率限制 20 次/秒。

## 核心结论

1. 应用是 Agent 可观测里唯一需要显式创建的资源；创建时通过 `AccessType` 区分 `Agent` 与 `Langfuse` 两种接入类型。
2. 四个应用接口覆盖完整生命周期：创建 → 查询列表 → 修改名称 → 删除；另有 5 个 API Key 接口用于创建和管理上报凭证，见 [`api-key.md`](api-key.md)。
3. 所有接口都使用云 API 3.0 公共参数与签名；推荐用 API Explorer 生成各语言 SDK 调用示例。
4. 示例中的凭证、地域、日志集 ID、应用 ID 均为占位符，请替换为真实值。
5. 删除应用时默认保留关联的数据主题，只有显式传 `DeleteTopics: true` 才删除关联主题。

## 接口清单

| 接口 | Action | 说明 | 文档 |
|---|---|---|---|
| 创建 Agent 应用 | `CreateAgentApplication` | 创建 Agent/Langfuse 应用并返回应用 ID 与主题列表 | [`create-agent-application.md`](create-agent-application.md) |
| 获取 Agent 应用列表 | `DescribeAgentApplications` | 按名称/ID/接入类型过滤并分页查询 | [`describe-agent-applications.md`](describe-agent-applications.md) |
| 修改 Agent 应用 | `ModifyAgentApplication` | 修改应用名称 | [`modify-agent-application.md`](modify-agent-application.md) |
| 删除 Agent 应用 | `DeleteAgentApplication` | 删除应用，可选删除关联主题 | [`delete-agent-application.md`](delete-agent-application.md) |
| 创建 / 查询 / 启停 / 删除 API Key | `CreateApiKey` · `DescribeApiKeys` · `DescribeApiKey` · `ModifyApiKeyStatus` · `DeleteApiKey` | 管理应用的上报凭证 | [`api-key.md`](api-key.md) |

## 通用请求说明

所有接口都需要以下公共参数：

| 参数 | 说明 |
|---|---|
| `Action` | 接口动作名，见上表 |
| `Version` | 固定 `2020-10-16` |
| `Region` | 地域，如 `ap-guangzhou` |
| 鉴权 | 请求头携带腾讯云 API 密钥签名（TC3-HMAC-SHA256），由 SDK 自动完成 |

## Python SDK 通用写法

```bash
pip install tencentcloud-sdk-python
```

```python
import os
from tencentcloud.common import credential
from tencentcloud.common.profile.client_profile import ClientProfile
from tencentcloud.common.profile.http_profile import HttpProfile
from tencentcloud.cls.v20201016 import cls_client

cred = credential.Credential(
    os.environ["TENCENTCLOUD_SECRET_ID"],
    os.environ["TENCENTCLOUD_SECRET_KEY"],
)
http_profile = HttpProfile()
http_profile.endpoint = "cls.tencentcloudapi.com"
client_profile = ClientProfile()
client_profile.httpProfile = http_profile

client = cls_client.ClsClient(cred, "ap-guangzhou", client_profile)
```

> SDK 方法名与字段名以线上 API Explorer 生成代码为准；本页示例基于当前接口定义，若 SDK 版本未包含新接口，请升级 SDK 或改用通用签名调用。

## 可运行示例

完整生命周期示例见 [`examples/python/agent-application`](../../examples/python/agent-application)。

一键准备接入凭证（地域、Trace 主题 ID、API Key）见 [`examples/python/agent-application/get_credentials.py`](../../examples/python/agent-application/get_credentials.py)。
