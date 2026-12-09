# AgentScope Java 接入示例（骨架）

> 状态：骨架。`model` / `toolkit` 目前为占位，需按实际 AgentScope 版本补全后才能产生数据。

演示 AgentScope Java 2.x 应用通过 `tencentcloud-agentobs-sdk-agentscope-java` 挂载 Tracing 中间件，自动采集 Agent 执行链路。

## 依赖

```xml
<dependency>
    <groupId>com.tencentcloudapi.observability</groupId>
    <artifactId>tencentcloud-agentobs-sdk-agentscope-java</artifactId>
    <version>0.0.4</version>
</dependency>
```

> 本目录是接入骨架：AgentScope 的 model / toolkit 构造依赖业务环境，请按实际版本补全后再运行。完整说明见 [`docs/integrations/agentscope-sdk.md`](../../../docs/integrations/agentscope-sdk.md)。

## 配置

```bash
export CLS_ENDPOINT=ap-guangzhou.cls.tencentcs.com
export CLS_TOPIC_ID=<TopicId>
export CLS_API_KEY=<ApiKey>             # 推荐；设置后忽略 SecretId/SecretKey
# export CLS_SECRET_ID=<SecretId>
# export CLS_SECRET_KEY=<SecretKey>
```

## 接入代码

见 [`src/main/java/com/example/agentobs/AgentScopeExample.java`](src/main/java/com/example/agentobs/AgentScopeExample.java)。
