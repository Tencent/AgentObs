# Delete Agent Application (DeleteAgentApplication)

> Deletes an Agent observability application and optionally its associated topics.

## Input parameters

| Parameter | Required | Type | Description |
|---|---|---|---|
| `Action` | Yes | String | Fixed `DeleteAgentApplication` |
| `Version` | Yes | String | Fixed `2020-10-16` |
| `Region` | Yes | String | Region, e.g. `ap-guangzhou` |
| `ApplicationId` | Yes | String | Application ID |
| `DeleteTopics` | No | Boolean | Delete associated topics; default `false` |

## Request example

```json
{
    "ApplicationId": "<ApplicationId>",
    "DeleteTopics": false
}
```

## Python SDK example

```python
from tencentcloud.cls.v20201016 import models

req = models.DeleteAgentApplicationRequest()
req.ApplicationId = "<ApplicationId>"
req.DeleteTopics = False

resp = client.DeleteAgentApplication(req)
print(resp.RequestId)
```

Official reference: [Delete Agent application](https://cloud.tencent.com/document/product/614/134209).
