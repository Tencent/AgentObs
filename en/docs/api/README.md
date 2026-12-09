# Agent Application API

> Cloud API for managing Agent observability applications. Endpoint `cls.tencentcloudapi.com`, version `2020-10-16`, default rate limit 20 requests/second.

## Key conclusions

1. An application is the only explicitly created resource; `AccessType` distinguishes `Agent` and `Langfuse` integration types.
2. Four application APIs cover the full lifecycle: create → list → rename → delete; five more API Key APIs create and manage ingestion credentials, see [`api-key.md`](api-key.md).
3. All APIs use Cloud API 3.0 common parameters and signing; use API Explorer to generate SDK examples per language.
4. Credentials, regions, logset IDs, and application IDs in examples are placeholders.
5. Deletion keeps associated topics by default; pass `DeleteTopics: true` to delete them.

## API list

| API | Action | Description | Doc |
|---|---|---|---|
| Create Agent application | `CreateAgentApplication` | Create an Agent/Langfuse application and return the application ID and topic list | [`create-agent-application.md`](create-agent-application.md) |
| Describe Agent applications | `DescribeAgentApplications` | Filter by name/ID/access type and paginate | [`describe-agent-applications.md`](describe-agent-applications.md) |
| Modify Agent application | `ModifyAgentApplication` | Rename an application | [`modify-agent-application.md`](modify-agent-application.md) |
| Delete Agent application | `DeleteAgentApplication` | Delete an application, optionally delete associated topics | [`delete-agent-application.md`](delete-agent-application.md) |
| Create / list / describe / enable-disable / delete API Key | `CreateApiKey` · `DescribeApiKeys` · `DescribeApiKey` · `ModifyApiKeyStatus` · `DeleteApiKey` | Manage the application's ingestion credentials | [`api-key.md`](api-key.md) |

## Common request parameters

| Parameter | Description |
|---|---|
| `Action` | API action name |
| `Version` | Fixed `2020-10-16` |
| `Region` | Region, e.g. `ap-guangzhou` |
| Auth | Signed in the request headers (TC3-HMAC-SHA256), handled by SDKs |

## Python SDK pattern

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

> SDK method and field names follow the API Explorer generated code; upgrade the SDK if a new API is missing.

Runnable lifecycle example: [`examples/python/agent-application`](../../../examples/python/agent-application).

Prepare ingestion credentials (region, Trace topic ID, API Key) in one step: [`examples/python/agent-application/get_credentials.py`](../../../examples/python/agent-application/get_credentials.py).
