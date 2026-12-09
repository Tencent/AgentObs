# Authentication and permissions

> Explains credential choices per integration method (API Key, SecretId/SecretKey, anonymous upload, STS temporary credentials), required CAM permissions, network Endpoints, and common configuration errors. Intended to answer "which credential should this scenario use, and how should permissions be configured?" APIs for creating and managing API Keys: [`../api/api-key.md`](../api/api-key.md).

## Key takeaways

1. **API Key (`CLS_API_KEY`) is the recommended credential**: onesuite-pilot, the Python agent, every framework SDK, the DSH plugin, the Pi SDK and the Langfuse SDK all support it, and it takes precedence over SecretId/SecretKey. onesuite-pilot, DSH and Pi can also use **anonymous upload (UIN)**; the Langfuse SDK supports **STS temporary credentials**.
2. The minimum permission required to report is `cls:pushLog` on the target log topic; use a CAM sub-account key authorized only on that topic, not a root-account key.
3. Anonymous upload requires the log topic to have "anonymous upload" enabled; once enabled, any client holding the UIN can write to the topic. Use only on trusted networks.
4. Region/private-network variable names are not unified across methods; copying another SDK's variable names is the most common configuration error.

## 1. Authentication matrix

| Integration target | SecretId/SecretKey | API Key | Anonymous upload (UIN) | STS temporary | Default |
|---|---|---|---|---|---|
| Agent tools (onesuite-pilot) | ✅ | ✅ | ✅ | ❌ | API Key |
| DeepSeek Harness | ✅ | ✅ | ✅ | ❌ | API Key |
| Python agent | ✅ | ✅ | ❌ | ❌ | API Key |
| AgentScope (Python/Java) | ✅ | ✅ | ❌ | ❌ | API Key |
| OpenAI Agents SDK | ✅ | ✅ | ❌ | ❌ | API Key |
| LangChain / LangGraph | ✅ | ✅ | ❌ | ❌ | API Key |
| Spring AI | ✅ | ✅ | ❌ | ❌ | API Key |
| Eino | ✅ | ✅ | ❌ | ❌ | API Key |
| Pi SDK | ✅ | ✅ | ✅ | ❌ | API Key |
| Langfuse SDK | ✅ | ✅ | ❌ | ✅ | API Key |

## 2. Credential variable names

| Method | API Key | SecretId | SecretKey | UIN | Token |
|---|---|---|---|---|---|
| onesuite-pilot install args | `--cls-api-key` / `-ClsApiKey` | `--cls-secret-id` / `-ClsSecretId` | `--cls-secret-key` / `-ClsSecretKey` | `--cls-uin` / `-ClsUin` | none |
| DSH plugin | `CLS_API_KEY` | `CLS_SECRET_ID` | `CLS_SECRET_KEY` | `CLS_UIN` | none |
| Pi SDK | `CLS_API_KEY` | `CLS_SECRET_ID` | `CLS_SECRET_KEY` | `CLS_UIN` | none |
| Python agent | `CLS_API_KEY` | `CLS_SECRET_ID` | `CLS_SECRET_KEY` | none | none |
| AgentScope / OpenAI / LangChain / Spring AI | `CLS_API_KEY` | `CLS_SECRET_ID` | `CLS_SECRET_KEY` | none | none |
| Eino | `CLS_API_KEY` | `TENCENTCLOUD_SECRET_ID` | `TENCENTCLOUD_SECRET_KEY` | none | none |
| Langfuse SDK | `CLS_API_KEY` | `TENCENTCLOUD_SECRET_ID` | `TENCENTCLOUD_SECRET_KEY` | none | `TENCENTCLOUD_TOKEN` |

When `CLS_API_KEY` and SecretId/SecretKey are both present in a process, the SDK uses the API Key and ignores the key pair.

## 3. CAM permissions

All integration methods need only `cls:pushLog` to write to the log topic. Create a sub-account authorized only on the target topic:

```json
{
  "version": "2.0",
  "statement": [
    {
      "effect": "allow",
      "action": ["cls:pushLog"],
      "resource": ["qcs::cls:<Region>:uin/<UIN>:topic/<TopicId>"]
    }
  ]
}
```

STS temporary credential policies must also allow `cls:pushLog` on the target topic.

> Permission judgment principle: `UnauthorizedOperation` means the identity is valid but lacks permission; grant the permission rather than resetting the key.

## 4. Anonymous upload (weak UIN authentication)

### 4.1 Mechanism

- The client carries only the UIN, no SecretId/SecretKey; the SDK sets the `x-cls-auth-mode: weak` request header.
- The target log topic must have "anonymous upload" enabled, or writes are rejected.
- The UIN must be the root account UIN, a purely numeric string; in YAML, quote it as `uin: "<UIN>"`.
- Strong and weak authentication are mutually exclusive: configuring an API Key or SecretId/SecretKey ignores the UIN.

### 4.2 Support scope

| Method | Supported |
|---|---|
| onesuite-pilot | ✅ |
| DSH plugin | ✅ |
| Pi SDK | ✅ |
| Python agent, other framework SDKs, Langfuse | ❌ |

### 4.3 Risks

Once anonymous upload is enabled, anyone holding the UIN can write data to the topic; use only on trusted networks. When the install command omits the UIN, the collector skips validation and keeps reporting disabled, showing "success" but never producing data.

## 5. Endpoint and network

| Network | Domain |
|---|---|
| Public (default) | `{region}.cls.tencentcs.com` |
| Private | `{region}.cls.tencentyun.com` |

| Method | Syntax |
|---|---|
| onesuite-pilot | `--cls-endpoint 'ap-guangzhou.cls.tencentcs.com'` (domain only, no scheme) |
| DSH plugin, framework SDKs | `CLS_ENDPOINT=ap-guangzhou.cls.tencentcs.com` |
| Python agent | `CLS_REGION=ap-guangzhou`; private network `CLS_NETWORK=intranet` |
| Eino | `CLS_DEFAULT_REGION=ap-guangzhou`, private network `Intranet: true` in code |
| Langfuse SDK | URL `https://{region}.cls.tencentcs.com/v1/traces`; private network only changes the domain suffix |

The Endpoint region must match the log topic region, otherwise `topic not found` is reported.

## 6. Basic string format

OTLP/HTTP methods (Langfuse SDK, Pi SDK OTLP channel, Eino) send `x-cls-apikey: <ApiKey>` when using an API Key, or HTTP Basic auth when using SecretId/SecretKey or STS; both add a `topic_id` header. Basic plaintext format:

| Credential type | Basic plaintext |
|---|---|
| Long-term key | `<SecretId>:<SecretKey>` |
| STS temporary | `<TmpSecretId>#<Token>:<TmpSecretKey>` |

The Basic string is only Base64-encoded, not encrypted, and must go over HTTPS. After STS temporary credentials expire, reporting fails authentication; the business side must refresh periodically and restart the application.

## 7. Common configuration errors

| Symptom | Cause | Fix |
|---|---|---|
| Eino `NewHandler` returns region/credentials required | Configured wrong variable names such as `CLS_ENDPOINT`, `CLS_SECRET_ID` | Use `CLS_DEFAULT_REGION`, `CLS_TOPIC_ID`, `TENCENTCLOUD_SECRET_ID/KEY` |
| `topic not found` | Endpoint region differs from topic region | Use the topic's actual region |
| Anonymous upload "installed" but no data | Command missing UIN, or topic has anonymous upload disabled | Regenerate the command; enable anonymous upload |
| Python agent reports incomplete config | Missing `CLS_REGION`, `CLS_TRACE_TOPIC_ID`, or no API Key / long-term key | Complete the three environment variables |
| Java app fails to start | Java SDK throws on missing credentials | Configure `CLS_API_KEY` or SecretId/SecretKey (JDK 17+) |
| Export returns 404 | Topic ID does not exist or does not match the region, or the credential is invalid | Check the Trace topic ID and region first, then the API Key / keys |
