package com.example.agentobs;

import com.tencentcloudapi.observability.agentscope.ClsObservability;
import io.agentscope.core.ReActAgent;
import io.agentscope.core.agent.RuntimeContext;
import io.agentscope.core.message.Msg;
import io.agentscope.core.middleware.MiddlewareBase;

public class AgentScopeExample {

    public static void main(String[] args) {
        ClsObservability obs = ClsObservability.install();

        // model 与 toolkit 按实际 AgentScope 版本和业务环境构造
        Object model = null;
        Object toolkit = null;

        ReActAgent agent = ReActAgent.builder()
                .name("assistant")
                .sysPrompt("You are a helpful assistant.")
                .model(model)
                .toolkit(toolkit)
                .middleware((MiddlewareBase) obs.newTracingMiddleware())
                .build();

        RuntimeContext ctx = RuntimeContext.builder()
                .sessionId("session-1234")
                .userId("user-5678")
                .build();

        Msg reply = agent.call("北京天气怎么样？", ctx).block();
        System.out.println(reply);

        obs.flush();
        obs.shutdown();
    }
}
