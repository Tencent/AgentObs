# AgentScope Python 接入示例（骨架）

演示 AgentScope（Python）应用通过 `tencentcloud-agentobs-sdk-agentscope` 一次 `init()` 自动插桩。

## 依赖

```bash
pip install -r requirements.txt
```

## 配置

```bash
export CLS_ENDPOINT=ap-guangzhou.cls.tencentcs.com
export CLS_TOPIC_ID=<TopicId>
export CLS_API_KEY=<ApiKey>             # 推荐；设置后忽略 SecretId/SecretKey
# export CLS_SECRET_ID=<SecretId>
# export CLS_SECRET_KEY=<SecretKey>
```

## 接入代码

见 [`main.py`](main.py)。本目录是接入骨架，`model` / `toolkit` / `Agent` / `UserMsg` 的导入与构造依赖实际 AgentScope 版本，需按业务环境补全后再运行。

## 连通性自检

```bash
python -m tencentcloud_agentobs_sdk_agentscope.cls_config verify
```

完整说明见 [`docs/integrations/agentscope-sdk.md`](../../../docs/integrations/agentscope-sdk.md)。
