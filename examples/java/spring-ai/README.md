# Spring AI 接入示例

> 状态：可运行。依赖均来自 Maven Central，需 JDK 17+ 与 Maven。

演示在 Spring Boot 应用中通过 `tencentcloud-agentobs-sdk-springai-java` 自动采集 `ChatClient` 调用。

## 依赖

`pom.xml` 中已声明 Spring AI、OpenAI 模型与 Agent 可观测 SDK 依赖，SDK 坐标为 `com.tencentcloudapi.observability:tencentcloud-agentobs-sdk-springai-java:1.0.2`（Maven Central）。

## 配置

```bash
export CLS_ENDPOINT=ap-guangzhou.cls.tencentcs.com
export CLS_TOPIC_ID=<TopicId>
export CLS_API_KEY=<ApiKey>          # 推荐；也可改用 CLS_SECRET_ID / CLS_SECRET_KEY

# 模型配置（OpenAI 兼容接口）
export SPRING_AI_OPENAI_API_KEY=<ModelApiKey>
# 可选：使用其他 OpenAI 兼容服务时设置
# export SPRING_AI_OPENAI_BASE_URL=<ModelBaseUrl>
```

## 运行

```bash
mvn spring-boot:run
```

启动后调用 `POST /chat?prompt=你好`，即可触发一次 ChatClient 调用。
