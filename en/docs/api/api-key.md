# API Key management (CreateApiKey and related APIs)

> An API Key is the recommended credential for data ingestion and is bound to one Agent application. This page covers the five API Key APIs: create, list, describe, enable/disable, and delete.

## Key points

1. API Keys are per application: every API requires `ApplicationId`; the returned API Key starts with `cls_ik_`.
2. Get an API Key by calling `CreateApiKey`, either online in [API Explorer](https://console.cloud.tencent.com/api/explorer?Product=cls&Version=2020-10-16&Action=CreateApiKey) or through the cloud API SDK (Python `tencentcloud-sdk-python>=3.1.223` includes it).
3. Only the `CreateApiKey` response contains the full plaintext; list and describe return masked values. **Save the key right after creating it.**
4. Calling these management APIs requires cloud API keys (SecretId/SecretKey). Once you have the API Key, the business process only needs the API Key to report data.
5. To prepare all ingestion credentials in one step (find or create the application → get the Trace topic → create an API Key), see [`examples/python/agent-application/get_credentials.py`](../../../examples/python/agent-application/get_credentials.py).

## API list

| API | Action | Required (besides common parameters) | Optional | Main output |
|---|---|---|---|---|
| Create API Key | `CreateApiKey` | `ApplicationId` | `ApiKeyName` (up to 128 characters) | `ApiKey` (full plaintext) |
| List API Keys | `DescribeApiKeys` | `ApplicationId` | `Offset` (default 0), `Limit` (default 20, max 100) | `ApiKeys` (masked), `TotalCount` |
| Describe API Key | `DescribeApiKey` | `ApplicationId`, `ApiKeyId` | — | `ApiKeyId`, `ApiKeyName`, `Status`, `ApiKey` (masked), `LastUsedTime`, etc. |
| Modify API Key status | `ModifyApiKeyStatus` | `ApplicationId`, `ApiKeyId`, `Status` (1 enabled, 0 disabled) | — | `RequestId` |
| Delete API Key | `DeleteApiKey` | `ApplicationId`, `ApiKeyId` | — | `RequestId` |

Common parameters: `Version` is `2020-10-16`, `Region` is the application's region, endpoint `cls.tencentcloudapi.com`.

## List item fields (ApiKeyListItem)

| Field | Type | Description |
|---|---|---|
| `ApiKeyId` | String | API Key ID, used by describe, enable/disable, and delete |
| `ApplicationId` | String | Owning application ID |
| `ApiKeyName` | String | Name |
| `Status` | Integer | 1 enabled, 0 disabled |
| `ApiKey` | String | Masked API Key |
| `SubUin` | Integer | Sub-account UIN of the creator |
| `Region` | String | Region |
| `LastUsedTime` / `CreateTime` / `UpdateTime` | Integer | Unix timestamp (seconds) |

## Request and response examples

Create:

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

List:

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

## Python SDK example

See [`README.md`](README.md) for how to build `client`.

```python
from tencentcloud.cls.v20201016 import models

# Create: the only time the full API Key is visible
req = models.CreateApiKeyRequest()
req.ApplicationId = "<ApplicationId>"
req.ApiKeyName = "agentobs-ingest"
api_key = client.CreateApiKey(req).ApiKey

# List
req = models.DescribeApiKeysRequest()
req.ApplicationId = "<ApplicationId>"
for item in client.DescribeApiKeys(req).ApiKeys:
    print(item.ApiKeyId, item.ApiKeyName, item.Status, item.LastUsedTime)

# Disable (if leaked, disable first, then delete after confirming no impact)
req = models.ModifyApiKeyStatusRequest()
req.ApplicationId = "<ApplicationId>"
req.ApiKeyId = "<ApiKeyId>"
req.Status = 0
client.ModifyApiKeyStatus(req)

# Delete
req = models.DeleteApiKeyRequest()
req.ApplicationId = "<ApplicationId>"
req.ApiKeyId = "<ApiKeyId>"
client.DeleteApiKey(req)
```

## Recommendations

- Create one API Key per application and per environment (dev/test/prod), named via `ApiKeyName`, so you can use `LastUsedTime` to tell whether it is still in use.
- If a key may have leaked, disable it with `ModifyApiKeyStatus`, roll out a new key, then `DeleteApiKey`.
- Keep API Keys only in environment variables or a secret manager; never commit them or paste them into chats or logs.
