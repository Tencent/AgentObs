// Command eino 演示用 Eino SDK 把 CloudWeGo Eino 的 ADK Agent 接入 Agent 可观测。
//
// 为便于离线运行，示例内置一个返回固定回答的桩模型；接入真实模型时，
// 只需把 NewChatModelAgent 的 Model 换成任意 model.BaseModel[*schema.Message] 实现。
package main

import (
	"context"
	"errors"
	"log"
	"os"
	"time"

	"github.com/cloudwego/eino/adk"
	"github.com/cloudwego/eino/components/model"
	"github.com/cloudwego/eino/schema"

	agentobs "github.com/TencentCloud/tencentcloud-agentobs-sdk-eino-go"
)

// echoModel 是一个最小可用桩模型，避免示例依赖外部模型服务。
type echoModel struct{}

func (echoModel) Generate(_ context.Context, input []*schema.Message, _ ...model.Option) (*schema.Message, error) {
	last := "你好"
	if n := len(input); n > 0 && input[n-1] != nil && input[n-1].Content != "" {
		last = input[n-1].Content
	}
	return schema.AssistantMessage("echo: "+last, nil), nil
}

func (echoModel) Stream(context.Context, []*schema.Message, ...model.Option) (*schema.StreamReader[*schema.Message], error) {
	return nil, errors.New("stream 未实现，示例使用非流式 Generate")
}

func requireEnv(name string) string {
	value := os.Getenv(name)
	if value == "" || value[0] == '<' {
		log.Fatalf("缺少环境变量 %s（AgentObs 上报必需），请先配置后再运行。", name)
	}
	return value
}

func main() {
	// 凭证二选一：CLS_API_KEY，或 TENCENTCLOUD_SECRET_ID + TENCENTCLOUD_SECRET_KEY。
	// 地域与主题来自 CLS_DEFAULT_REGION / CLS_TOPIC_ID；这里提前校验，给出明确提示。
	if os.Getenv("CLS_API_KEY") == "" {
		requireEnv("TENCENTCLOUD_SECRET_ID")
		requireEnv("TENCENTCLOUD_SECRET_KEY")
	}
	requireEnv("CLS_DEFAULT_REGION")
	requireEnv("CLS_TOPIC_ID")

	ctx := context.Background()
	handler, err := agentobs.NewHandler(ctx, &agentobs.Config{
		ServiceName: os.Getenv("SERVICE_NAME"),
		Environment: os.Getenv("DEPLOYMENT_ENVIRONMENT"),
	})
	if err != nil {
		log.Fatal(err)
	}
	defer func() {
		shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
		defer cancel()
		_ = handler.Shutdown(shutdownCtx)
	}()

	agent, err := adk.NewChatModelAgent(ctx, &adk.ChatModelAgentConfig{
		Name:        "assistant",
		Description: "echo demo agent",
		Instruction: "你是一个演示助手，直接复述用户输入。",
		Model:       echoModel{},
	})
	if err != nil {
		log.Fatal(err)
	}
	runner := adk.NewRunner(ctx, adk.RunnerConfig{Agent: agent})

	traceCtx := handler.StartTrace(ctx,
		agentobs.WithSessionID(os.Getenv("SESSION_ID")),
		agentobs.WithUserID(os.Getenv("USER_ID")),
		agentobs.WithEntryType("cli"),
	)
	events := runner.Query(traceCtx, "你好，请复述这句话", adk.WithCallbacks(handler))
	for {
		event, ok := events.Next()
		if !ok {
			break
		}
		if event.Err != nil {
			log.Printf("agent error: %v", event.Err)
			continue
		}
		if event.Output != nil && event.Output.MessageOutput != nil {
			if msg, err := event.Output.MessageOutput.GetMessage(); err == nil {
				log.Printf("output: %s", msg.Content)
			}
		}
	}
	handler.EndTrace(traceCtx, "")
}
