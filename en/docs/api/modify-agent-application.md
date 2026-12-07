# Modify Agent Application (ModifyAgentApplication)

> Renames an Agent observability application.

## Input parameters

| Parameter | Required | Type | Description |
|---|---|---|---|
| `Action` | Yes | String | Fixed `ModifyAgentApplication` |
| `Version` | Yes | String | Fixed `2020-10-16` |
| `Region` | Yes | String | Region, e.g. `ap-guangzhou` |
| `ApplicationId` | Yes | String | Application ID |
| `ApplicationName` | Yes | String | New name. Non-empty, no `|`, max 64 chars |

## Request example

```json
{
    "ApplicationId": "<ApplicationId>",
    "ApplicationName": "<NewApplicationName>"
}
```

## Python SDK example

```python
from tencentcloud.cls.v20201016 import models

req = models.ModifyAgentApplicationRequest()
req.ApplicationId = "<ApplicationId>"
req.ApplicationName = "<NewApplicationName>"

resp = client.ModifyAgentApplication(req)
print(resp.RequestId)
```

Official reference: [Modify Agent application](https://cloud.tencent.com/document/product/614/134207).
