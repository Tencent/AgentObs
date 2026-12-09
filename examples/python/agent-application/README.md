# Agent 应用 API 示例（Python）

> 状态：可运行，但依赖当前 `tencentcloud-sdk-python` 是否已包含 Agent 应用接口；缺方法时按下方说明升级 SDK 或改用 API Explorer 生成代码。

包含两个脚本：

| 脚本 | 用途 |
|---|---|
| `get_credentials.py` | **准备接入凭证**：查找或创建应用 → 取 Trace 主题 ID → 创建 API Key → 输出可直接 `export` 的变量 |
| `main.py` | 演示应用完整生命周期：创建 → 查询 → 修改名称 → 删除 |

## 准备接入凭证（get_credentials.py）

```bash
pip install -r requirements.txt
export TENCENTCLOUD_SECRET_ID=<SecretId>
export TENCENTCLOUD_SECRET_KEY=<SecretKey>
export TENCENTCLOUD_REGION=ap-guangzhou
export AGENTOBS_APPLICATION_NAME=my-agent-app   # 按名称查找，不存在则创建；已有应用也可改设 AGENTOBS_APPLICATION_ID
python get_credentials.py > agentobs.env
source agentobs.env
```

输出示例（值为占位）：

```bash
# ApplicationId=<ApplicationId>
export CLS_REGION=ap-guangzhou
export CLS_ENDPOINT=ap-guangzhou.cls.tencentcs.com
export CLS_DEFAULT_REGION=ap-guangzhou
export CLS_TRACE_TOPIC_ID=<TopicId>
export CLS_TOPIC_ID=<TopicId>
export CLS_API_KEY=<ApiKey>
```

- 一次输出覆盖各接入方式的变量名：Python 探针读 `CLS_REGION` / `CLS_TRACE_TOPIC_ID`，框架 SDK 读 `CLS_ENDPOINT` / `CLS_TOPIC_ID`，Eino 与 Langfuse 读 `CLS_DEFAULT_REGION`。
- 每次运行都会新建一个 API Key。`agentobs.env` 含明文 API Key，不要提交到仓库，也不要粘贴到对话中。
- 云 API 密钥只用于调用管理接口；业务进程只需要 API Key。

## 应用生命周期（main.py）

## 依赖

```bash
pip install -r requirements.txt
```

## 配置

```bash
export TENCENTCLOUD_SECRET_ID=<SecretId>
export TENCENTCLOUD_SECRET_KEY=<SecretKey>
export TENCENTCLOUD_REGION=ap-guangzhou
export AGENTOBS_LOG_SET_ID=<LogsetId>
export AGENTOBS_APPLICATION_NAME=agentobs-demo
```

> `LogsetId` 可选：不配置时创建应用不绑定日志集。示例会真实创建、修改并删除应用，请勿在重要环境直接运行。

## 运行

```bash
python main.py
```

脚本会依次执行：

1. `CreateAgentApplication` 创建应用。
2. `DescribeAgentApplications` 按名称查询，确认创建结果。
3. `ModifyAgentApplication` 修改名称。
4. `DeleteAgentApplication` 删除应用（默认不删除关联主题）。

## 说明

- 示例不包含真实密钥，凭证从环境变量读取。
- 若使用中的 SDK 版本尚未包含这些接口，请升级 `tencentcloud-sdk-python`，或参考 [`docs/api/`](../../../docs/api/) 使用通用签名调用。
