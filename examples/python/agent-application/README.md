# Agent 应用 API 示例（Python）

> 状态：可运行，但依赖当前 `tencentcloud-sdk-python` 是否已包含 Agent 应用接口；缺方法时按下方说明升级 SDK 或改用 API Explorer 生成代码。

演示通过云 API 3.0 完成 Agent 可观测应用的完整生命周期：创建 → 查询 → 修改名称 → 删除。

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
