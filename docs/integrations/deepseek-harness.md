# DeepSeek Harness 接入（DSH 插件）

> 说明如何通过 DSH 原生插件 `tencentcloud-agentobs-sdk-dsh` 把 DeepSeek Harness 的会话、模型调用和工具调用直接上报到日志主题。

## 核心结论

1. DSH 统一走**原生插件直传**：插件在 DSH 进程内监听 session、agent loop、LLM stream 和工具生命周期，生成 `entry → agent → step → chat → tool` 五层 Span，通过 `tencentcloud-cls-sdk-js` 直接写入日志主题。
2. 插件包名为 `tencentcloud-agentobs-sdk-dsh`，兼容 DSH `>=0.1.0-rc.6 <0.2.0`、Node.js ≥18；每个 profile 需分别安装，装完重启 DSH。
3. 鉴权支持 API Key（推荐，`CLS_API_KEY`）、SecretId/SecretKey 和匿名写入（`CLS_UIN`，纯数字），三选一；同时配置时 API Key 优先。
4. 配置不完整时插件列出缺失项并停止采集，但不影响 DSH 启动；日志出现 `[cls-dsh] loaded` 表示加载成功。
5. 不要同时启用 onesuite-pilot 的 `dsh` 采集，否则产生重复 Trace。

## 1. 安装

### 1.1 前提

```bash
npm install -g @deepseek-ai/dsh
```

### 1.2 安装插件

只对实际使用的 profile 安装：

```bash
dsh plugin --profile web add tencentcloud-agentobs-sdk-dsh
dsh plugin --profile headless add tencentcloud-agentobs-sdk-dsh
dsh plugin --profile harness add tencentcloud-agentobs-sdk-dsh
```

| profile | 特点 | 重启方式 |
|---|---|---|
| `web` | 长期运行的 Web 服务（页面默认） | 可协助重启 |
| `headless` | 一次性任务 | 自行重新执行 |
| `harness` | 自定义 profile | 自行重启 |

### 1.3 pnpm 构建脚本被拦截

pnpm v9+ 默认禁止依赖包运行安装脚本，可能报 `ERR_PNPM_IGNORED_BUILDS`。在对应 profile 目录执行一次即可：

```bash
cd ~/.dsh/profiles/web
echo "enable-scripts=true" >> .npmrc
pnpm install
```

## 2. 配置

### 2.1 环境变量

API Key（推荐）或 SecretId/SecretKey：

```bash
export CLS_ENDPOINT='ap-guangzhou.cls.tencentcs.com'
export CLS_TOPIC_ID='<TopicId>'
export CLS_API_KEY='<ApiKey>'
# export CLS_SECRET_ID='<SecretId>'
# export CLS_SECRET_KEY='<SecretKey>'
export CLS_SERVICE_NAME='deepseek-harness'   # 可选
```

匿名写入：

```bash
export CLS_ENDPOINT='ap-guangzhou.cls.tencentcs.com'
export CLS_TOPIC_ID='<TopicId>'
export CLS_UIN='<UIN>'
```

### 2.2 插件配置文件

编辑 `~/.dsh/profiles/<profile>/cordis.patch.yml`，优先级高于环境变量：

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

匿名写入（UIN 必须加引号且为纯数字）：

```yaml
- id: cls-observability
  config:
    enabled: true
    endpoint: "ap-guangzhou.cls.tencentcs.com"
    topicId: "<TopicId>"
    uin: "<UIN>"
    serviceName: "deepseek-harness"
```

配置文件中含凭证时不要提交到代码仓库。

### 2.3 主要配置项

| 配置项 | 环境变量 | 默认值 | 说明 |
|---|---|---|---|
| `endpoint` | `CLS_ENDPOINT` | — | 外网 `{region}.cls.tencentcs.com`，内网 `{region}.cls.tencentyun.com` |
| `topicId` | `CLS_TOPIC_ID` | — | Trace 日志主题 ID |
| `apiKey` | `CLS_API_KEY` | — | 推荐；设置后忽略 SecretId/SecretKey |
| `secretId` / `secretKey` | `CLS_SECRET_ID` / `CLS_SECRET_KEY` | — | 没有 API Key 时使用，两项必须同时存在 |
| `uin` | `CLS_UIN` | — | 弱鉴权，纯数字，与强鉴权二选一 |
| `serviceName` | `CLS_SERVICE_NAME` | `deepseek-harness` | 写入 `service.name` |
| `captureContent` | `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT` | `true` | 关闭后仅保留结构、耗时、token |
| `contentMaxChars` | — | `128000` | 单个内容属性最大字符数 |

## 3. 启动与验证

```bash
dsh --profile web
```

加载成功的日志：

```text
[cls-dsh] loaded; endpoint=ap-guangzhou.cls.tencentcs.com; topic=xxxxxxxx...; content=enabled
```

验证字段：

| 字段 | 期望值 |
|---|---|
| `gen_ai.agent.type` | `deepseek-harness` |
| `service.name` | 配置的服务名，默认 `deepseek-harness` |

## 4. 常见问题

| # | 现象 | 原因 | 处理 |
|---|---|---|---|
| 1 | 装完没数据 | 未重启 DSH | 重启后确认日志有 `[cls-dsh] loaded` |
| 2 | 日志提示 missing | 环境变量没在启动 DSH 的同一终端设置 | 补齐后重启；或改用 `cordis.patch.yml` |
| 3 | `CLS_UIN (must be a digits-only string)` | UIN 含非数字 | 写成带引号的纯数字字符串 |
| 4 | 匿名写入无数据 | 主题未开启匿名上传 | 控制台开启匿名上传 |
| 5 | `ERR_PNPM_IGNORED_BUILDS` | pnpm v9+ 拦截构建脚本 | profile 目录追加 `enable-scripts=true` |
| 6 | 同一会话两份 Trace | onesuite-pilot 的 `dsh` 与插件同时启用 | 停用 onesuite-pilot 中的 `dsh` |
| 7 | 担心内容合规 | 默认采集 prompt/回复/工具参数 | 设 `captureContent: false` |
