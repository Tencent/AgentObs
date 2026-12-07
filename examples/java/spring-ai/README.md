# Spring AI 接入示例

> 状态：需内部制品库。`pom.xml` 中的 SDK 坐标不在公网 Maven，需替换为公司内部仓库地址后才能构建。

演示在 Spring Boot 应用中通过 `tencentcloud-agentobs-sdk-springai-java` 自动采集 `ChatClient` 调用。

## 依赖

`pom.xml` 中已声明 Spring AI、OpenAI 模型与 Agent 可观测 SDK 依赖；SDK 版本 `1.0.1`，如仓库不可达请替换为公司内部制品库地址。

## 配置

```bash
export CLS_ENDPOINT=ap-guangzhou.cls.tencentcs.com
export CLS_TOPIC_ID=<TopicId>
export CLS_SECRET_ID=<SecretId>
export CLS_SECRET_KEY=<SecretKey>
```

## 运行

```bash
mvn spring-boot:run
```

启动后调用 `POST /chat?prompt=你好`，即可触发一次 ChatClient 调用。
