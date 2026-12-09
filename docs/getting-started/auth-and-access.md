# 鉴权与权限

> 说明各接入方式的凭证选择（API Key、SecretId/SecretKey、匿名写入、STS 临时密钥）、所需 CAM 权限、网络 Endpoint 与常见配置错误。适合回答「这个场景该用什么凭证、权限怎么配」。API Key 的创建与管理接口见 [`../api/api-key.md`](../api/api-key.md)。

## 核心结论

1. **API Key（`CLS_API_KEY`）是推荐凭证**：onesuite-pilot、Python 探针、全部框架 SDK、DSH 插件、Pi SDK 与 Langfuse SDK 都支持，且优先级高于 SecretId/SecretKey。onesuite-pilot、DSH 与 Pi 还可改用**匿名写入（UIN）**；Langfuse SDK 还支持 **STS 临时密钥**。
2. 上报所需最小权限为目标日志主题的 `cls:pushLog`；建议使用只授权该主题的 CAM 子账号密钥，不用主账号密钥。
3. 匿名写入依赖日志主题开启「匿名上传」，开启后任何持有 UIN 的客户端都能写入该主题，只在可信网络使用。
4. 各接入方式的地域/内网变量名不统一，照抄其他 SDK 的变量名是最常见的配置错误。

## 1. 鉴权矩阵

| 接入对象 | SecretId/SecretKey | API Key | 匿名写入（UIN） | STS 临时密钥 | 默认 |
|---|---|---|---|---|---|
| Agent 工具（onesuite-pilot） | ✅ | ✅ | ✅ | ❌ | API Key |
| DeepSeek Harness | ✅ | ✅ | ✅ | ❌ | API Key |
| Python 探针 | ✅ | ✅ | ❌ | ❌ | API Key |
| AgentScope（Python/Java） | ✅ | ✅ | ❌ | ❌ | API Key |
| OpenAI Agents SDK | ✅ | ✅ | ❌ | ❌ | API Key |
| LangChain / LangGraph | ✅ | ✅ | ❌ | ❌ | API Key |
| Spring AI | ✅ | ✅ | ❌ | ❌ | API Key |
| Eino | ✅ | ✅ | ❌ | ❌ | API Key |
| Pi SDK | ✅ | ✅ | ✅ | ❌ | API Key |
| Langfuse SDK | ✅ | ✅ | ❌ | ✅ | API Key |

## 2. 凭证变量名对照

| 接入方式 | API Key | SecretId | SecretKey | UIN | Token |
|---|---|---|---|---|---|
| onesuite-pilot 安装参数 | `--cls-api-key` / `-ClsApiKey` | `--cls-secret-id` / `-ClsSecretId` | `--cls-secret-key` / `-ClsSecretKey` | `--cls-uin` / `-ClsUin` | 无 |
| DSH 插件 | `CLS_API_KEY` | `CLS_SECRET_ID` | `CLS_SECRET_KEY` | `CLS_UIN` | 无 |
| Pi SDK | `CLS_API_KEY` | `CLS_SECRET_ID` | `CLS_SECRET_KEY` | `CLS_UIN` | 无 |
| Python 探针 | `CLS_API_KEY` | `CLS_SECRET_ID` | `CLS_SECRET_KEY` | 无 | 无 |
| AgentScope / OpenAI / LangChain / Spring AI | `CLS_API_KEY` | `CLS_SECRET_ID` | `CLS_SECRET_KEY` | 无 | 无 |
| Eino | `CLS_API_KEY` | `TENCENTCLOUD_SECRET_ID` | `TENCENTCLOUD_SECRET_KEY` | 无 | 无 |
| Langfuse SDK | `CLS_API_KEY` | `TENCENTCLOUD_SECRET_ID` | `TENCENTCLOUD_SECRET_KEY` | 无 | `TENCENTCLOUD_TOKEN` |

同一个进程里同时存在 `CLS_API_KEY` 与 SecretId/SecretKey 时，SDK 使用 API Key，不再读取密钥。

## 3. CAM 权限

所有接入方式写入日志主题都只需要 `cls:pushLog`。建议创建子账号，只授权目标主题：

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

STS 临时密钥的策略同样需要允许目标主题的 `cls:pushLog`。

> 权限判定原则：`UnauthorizedOperation` 表示身份有效但权限不足，应补授权而非重置密钥。

## 4. 匿名上传（UIN 弱鉴权）

### 4.1 机制

- 客户端只带 UIN，不带 SecretId/SecretKey；SDK 设置 `x-cls-auth-mode: weak` 请求头。
- 目标日志主题必须开启「匿名上传」，否则写入被拒。
- UIN 必须是主账号 UIN，纯数字字符串；YAML 中需加引号写成 `uin: "<UIN>"`。
- 强鉴权与弱鉴权互斥：配置了 API Key 或 SecretId/SecretKey 就忽略 UIN。

### 4.2 支持范围

| 接入方式 | 是否支持 |
|---|---|
| onesuite-pilot | ✅ |
| DSH 插件 | ✅ |
| Pi SDK | ✅ |
| Python 探针、其他框架 SDK、Langfuse | ❌ |

### 4.3 风险

开启匿名上传后，任何持有 UIN 的人都能向该主题写数据，只在可信网络中使用。安装命令漏写 UIN 时，采集端会跳过校验、上报保持禁用，界面显示成功但永远没有数据。

## 5. Endpoint 与网络

| 网络 | 域名 |
|---|---|
| 外网（默认） | `{region}.cls.tencentcs.com` |
| 内网 | `{region}.cls.tencentyun.com` |

| 接入方式 | 写法 |
|---|---|
| onesuite-pilot | `--cls-endpoint 'ap-guangzhou.cls.tencentcs.com'`（只写域名，不带协议） |
| DSH 插件、框架 SDK | `CLS_ENDPOINT=ap-guangzhou.cls.tencentcs.com` |
| Python 探针 | `CLS_REGION=ap-guangzhou`；云内网设 `CLS_NETWORK=intranet` |
| Eino | `CLS_DEFAULT_REGION=ap-guangzhou`，内网在代码中设 `Intranet: true` |
| Langfuse SDK | URL 为 `https://{region}.cls.tencentcs.com/v1/traces`，内网只替换域名后缀 |

Endpoint 地域必须与日志主题地域一致，否则报 `topic not found`。

## 6. Basic 串格式

走 OTLP/HTTP 的接入方式（Langfuse SDK、Pi SDK 的 OTLP 通道、Eino）使用 API Key 时请求头带 `x-cls-apikey: <ApiKey>`；使用 SecretId/SecretKey 或 STS 时带 HTTP Basic 鉴权。两种方式都另加 `topic_id` 头。Basic 明文格式：

| 凭证类型 | Basic 明文 |
|---|---|
| 长期密钥 | `<SecretId>:<SecretKey>` |
| STS 临时密钥 | `<TmpSecretId>#<Token>:<TmpSecretKey>` |

Basic 串只做 Base64 编码，不加密，必须走 HTTPS。STS 临时密钥过期后上报会鉴权失败，业务侧需定期刷新并重启应用。

## 7. 常见配置错误

| 现象 | 原因 | 处理 |
|---|---|---|
| Eino `NewHandler` 返回 region/credentials required | 配了 `CLS_ENDPOINT`、`CLS_SECRET_ID` 等错误变量名 | 改用 `CLS_DEFAULT_REGION`、`CLS_TOPIC_ID`、`TENCENTCLOUD_SECRET_ID/KEY` |
| `topic not found` | Endpoint 地域与主题地域不一致 | 按主题实际地域填写 |
| 匿名写入安装成功但无数据 | 命令缺 UIN，或主题未开启匿名上传 | 重新生成命令；开启匿名上传 |
| Python 探针提示配置不完整 | 缺 `CLS_REGION`、`CLS_TRACE_TOPIC_ID`，或没有 API Key / 长期密钥 | 补齐三项环境变量 |
| Java 应用启动异常 | Java SDK 缺凭证直接抛异常 | 配置 `CLS_API_KEY` 或 SecretId/SecretKey（JDK 17+） |
| 上报返回 404 | 主题 ID 不存在、与地域不匹配，或凭证无效 | 先核对 Trace 主题 ID 与地域，再核对 API Key / 密钥 |
