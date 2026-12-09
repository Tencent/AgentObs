# DeepSeek Harness integration (DSH plugin)

> Explains how to use the DSH native plugin `tencentcloud-agentobs-sdk-dsh` to report DeepSeek Harness sessions, model calls, and tool calls directly to the log topic.

## Key takeaways

1. DSH uses **native plugin direct export**: the plugin listens to session, agent loop, LLM stream, and tool lifecycles inside the DSH process, producing `entry → agent → step → chat → tool` five-layer Spans, and writes directly to the log topic via `tencentcloud-cls-sdk-js`.
2. Plugin package name `tencentcloud-agentobs-sdk-dsh`, compatible with DSH `>=0.1.0-rc.6 <0.2.0`, Node.js ≥18; install per profile and restart DSH.
3. Authentication supports API Key (recommended, `CLS_API_KEY`), SecretId/SecretKey, and anonymous upload (`CLS_UIN`, digits only); pick one. When several are set, the API Key wins.
4. On incomplete config, the plugin lists missing items and stops collecting, but does not block DSH startup; the log `[cls-dsh] loaded` indicates success.
5. Do not also enable onesuite-pilot's `dsh` collection, or duplicate Traces arise.

## 1. Installation

### 1.1 Prerequisite

```bash
npm install -g @deepseek-ai/dsh
```

### 1.2 Install the plugin

Install only for profiles actually in use:

```bash
dsh plugin --profile web add tencentcloud-agentobs-sdk-dsh
dsh plugin --profile headless add tencentcloud-agentobs-sdk-dsh
dsh plugin --profile harness add tencentcloud-agentobs-sdk-dsh
```

| profile | Characteristic | Restart method |
|---|---|---|
| `web` | Long-running web service (page default) | Can assist restart |
| `headless` | One-off task | Re-run yourself |
| `harness` | Custom profile | Restart yourself |

### 1.3 pnpm build script blocked

pnpm v9+ blocks dependency install scripts by default and may report `ERR_PNPM_IGNORED_BUILDS`. Run once in the profile directory:

```bash
cd ~/.dsh/profiles/web
echo "enable-scripts=true" >> .npmrc
pnpm install
```

## 2. Configuration

### 2.1 Environment variables

API Key (recommended) or SecretId/SecretKey:

```bash
export CLS_ENDPOINT='ap-guangzhou.cls.tencentcs.com'
export CLS_TOPIC_ID='<TopicId>'
export CLS_API_KEY='<ApiKey>'
# export CLS_SECRET_ID='<SecretId>'
# export CLS_SECRET_KEY='<SecretKey>'
export CLS_SERVICE_NAME='deepseek-harness'   # optional
```

Anonymous upload:

```bash
export CLS_ENDPOINT='ap-guangzhou.cls.tencentcs.com'
export CLS_TOPIC_ID='<TopicId>'
export CLS_UIN='<UIN>'
```

### 2.2 Plugin config file

Edit `~/.dsh/profiles/<profile>/cordis.patch.yml`, with higher priority than environment variables:

```yaml
- id: cls-observability
  config:
    enabled: true
    endpoint: "ap-guangzhou.cls.tencentcs.com"
    topicId: "<TopicId>"
    secretId: "<SecretId>"
    secretKey: "<SecretKey>"
    serviceName: "deepseek-harness"
```

Anonymous upload (UIN must be quoted and digits-only):

```yaml
- id: cls-observability
  config:
    enabled: true
    endpoint: "ap-guangzhou.cls.tencentcs.com"
    topicId: "<TopicId>"
    uin: "<UIN>"
    serviceName: "deepseek-harness"
```

Do not commit config files containing credentials to a code repository.

### 2.3 Main configuration items

| Item | Env var | Default | Description |
|---|---|---|---|
| `endpoint` | `CLS_ENDPOINT` | — | Public `{region}.cls.tencentcs.com`, private `{region}.cls.tencentyun.com` |
| `topicId` | `CLS_TOPIC_ID` | — | Trace log topic ID |
| `apiKey` | `CLS_API_KEY` | — | Recommended; when set, SecretId/SecretKey are ignored |
| `secretId` / `secretKey` | `CLS_SECRET_ID` / `CLS_SECRET_KEY` | — | Used when no API Key is set; both required together |
| `uin` | `CLS_UIN` | — | Weak auth, digits-only, exclusive with strong auth |
| `serviceName` | `CLS_SERVICE_NAME` | `deepseek-harness` | Writes `service.name` |
| `captureContent` | `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT` | `true` | When off, only structure, latency, tokens kept |
| `contentMaxChars` | — | `128000` | Max characters for a single content attribute |

## 3. Start and verify

```bash
dsh --profile web
```

Successful load log:

```text
[cls-dsh] loaded; endpoint=ap-guangzhou.cls.tencentcs.com; topic=xxxxxxxx...; content=enabled
```

Fields to verify:

| Field | Expected value |
|---|---|
| `gen_ai.agent.type` | `deepseek-harness` |
| `service.name` | Configured service name, default `deepseek-harness` |

## 4. FAQ

| # | Symptom | Cause | Fix |
|---|---|---|---|
| 1 | No data after install | DSH not restarted | Restart and confirm `[cls-dsh] loaded` in the log |
| 2 | Log says missing | Env vars not set in the same terminal that starts DSH | Complete and restart, or use `cordis.patch.yml` |
| 3 | `CLS_UIN (must be a digits-only string)` | UIN contains non-digits | Write a quoted digits-only string |
| 4 | Anonymous upload has no data | Topic has anonymous upload disabled | Enable it in the console |
| 5 | `ERR_PNPM_IGNORED_BUILDS` | pnpm v9+ blocks build scripts | Append `enable-scripts=true` in the profile dir |
| 6 | Two traces for one session | onesuite-pilot `dsh` and the plugin both enabled | Disable `dsh` in onesuite-pilot |
| 7 | Content compliance concerns | Default captures prompt/reply/tool args | Set `captureContent: false` |
