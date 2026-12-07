// Package main 提供 trpc-agent-go 接入 Agent 可观测的 OTLP/HTTP 直传辅助片段。
// 请在已有 trpc-agent-go 工程内复用；本文件不作为独立可编译模块。
package main

import (
	"context"
	"encoding/base64"
	"fmt"
	"log"
	"os"
	"time"

	otlptracehttp "go.opentelemetry.io/otel/exporters/otlp/otlptrace/otlptracehttp"
	sdktrace "go.opentelemetry.io/otel/sdk/trace"
	atrace "trpc.group/trpc-go/trpc-agent-go/telemetry/trace"
)

func startOTLPExporter(ctx context.Context, topicID string) (func(context.Context) error, error) {
	secretID := os.Getenv("TENCENTCLOUD_SECRET_ID")
	secretKey := os.Getenv("TENCENTCLOUD_SECRET_KEY")
	if topicID == "" || secretID == "" || secretKey == "" {
		return nil, fmt.Errorf("missing topic ID or credentials")
	}
	region := os.Getenv("CLS_REGION")
	if region == "" {
		region = "ap-guangzhou"
	}
	auth := base64.StdEncoding.EncodeToString([]byte(secretID + ":" + secretKey))
	exporter, err := otlptracehttp.New(ctx,
		otlptracehttp.WithEndpoint(region+".cls.tencentcs.com"),
		otlptracehttp.WithURLPath("/v1/traces"),
		otlptracehttp.WithHeaders(map[string]string{
			"Authorization": "Basic " + auth,
			"topic_id":      topicID,
		}),
	)
	if err != nil {
		return nil, err
	}
	processor := sdktrace.NewBatchSpanProcessor(exporter)
	if provider, ok := atrace.TracerProvider.(*sdktrace.TracerProvider); ok && provider != nil {
		provider.RegisterSpanProcessor(processor)
		return provider.Shutdown, nil
	}
	provider := sdktrace.NewTracerProvider(
		sdktrace.WithSampler(sdktrace.AlwaysSample()),
		sdktrace.WithSpanProcessor(processor),
	)
	atrace.TracerProvider = provider
	atrace.Tracer = provider.Tracer("trpc-agent-app")
	return provider.Shutdown, nil
}

func main() {
	ctx := context.Background()
	clean, err := startOTLPExporter(ctx, os.Getenv("CLS_TOPIC_ID"))
	if err != nil {
		log.Printf("OTLP exporter init failed: %v", err)
		return
	}
	defer func() {
		shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
		defer cancel()
		if err := clean(shutdownCtx); err != nil {
			log.Printf("OTLP exporter shutdown failed: %v", err)
		}
	}()

	// 在此处构造并运行 trpc-agent-go Agent，触发一次包含模型或工具调用的请求。
}
