# Describe Agent Applications (DescribeAgentApplications)

> Filters and paginates Agent observability applications by name, ID, or access type.

## Input parameters

| Parameter | Required | Type | Description |
|---|---|---|---|
| `Action` | Yes | String | Fixed `DescribeAgentApplications` |
| `Version` | Yes | String | Fixed `2020-10-16` |
| `Region` | Yes | String | Region, e.g. `ap-guangzhou` |
| `Filters.N` | No | Array of Filter | Max 10 filters, max 10 values each |
| `Offset` | No | Integer | Offset, default 0 |
| `Limit` | No | Integer | Page size, default 20, max 100 |

Supported filter keys: `applicationName` (fuzzy), `applicationId` (exact), `accessType`.

## Output parameters

| Parameter | Type | Description |
|---|---|---|
| `Infos` | Array of AgentApplicationInfo | Applications |
| `Total` | Integer | Total count |
| `RequestId` | String | Unique request ID |

## Request example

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

## Python SDK example

```python
from tencentcloud.cls.v20201016 import models

req = models.DescribeAgentApplicationsRequest()
req.Offset = 0
req.Limit = 20

resp = client.DescribeAgentApplications(req)
for info in resp.Infos:
    print(info.ApplicationId, info.ApplicationName, info.AccessType)
```

Official reference: [Describe Agent applications](https://cloud.tencent.com/document/product/614/134208).
