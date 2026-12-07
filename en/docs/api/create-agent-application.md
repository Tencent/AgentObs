# Create Agent Application (CreateAgentApplication)

> Creates an Agent observability application. With `AccessType=Agent`, the system creates the associated data topic with unified tags; with `Langfuse`, it creates a Langfuse-type application.

## Input parameters

| Parameter | Required | Type | Description |
|---|---|---|---|
| `Action` | Yes | String | Fixed `CreateAgentApplication` |
| `Version` | Yes | String | Fixed `2020-10-16` |
| `Region` | Yes | String | Region, e.g. `ap-guangzhou` |
| `ApplicationName` | Yes | String | Application name. Non-empty, no `|`, max 64 chars |
| `AccessType` | Yes | String | `Agent` or `Langfuse` |
| `LogsetId` | No | String | Logset ID |
| `Tags.N` | No | Array of Tag | Tags bound to the created topics and logset |

## Output parameters

| Parameter | Type | Description |
|---|---|---|
| `ApplicationId` | String | Application ID |
| `LogTopics` | Array of AgentTopicInfo | Data topics |
| `MetricsTopics` | Array of AgentTopicInfo | Metric topics |
| `RequestId` | String | Unique request ID |

## Request example

```json
{
    "ApplicationName": "<ApplicationName>",
    "AccessType": "Agent",
    "LogsetId": "<LogsetId>"
}
```

## Python SDK example

```python
from tencentcloud.cls.v20201016 import models

req = models.CreateAgentApplicationRequest()
req.ApplicationName = "<ApplicationName>"
req.AccessType = "Agent"
req.LogsetId = "<LogsetId>"

resp = client.CreateAgentApplication(req)
print(resp.ApplicationId)
```

Official reference: [Create Agent application](https://cloud.tencent.com/document/product/614/134210).
