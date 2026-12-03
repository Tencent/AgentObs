"""Langfuse + OTel OTLP/HTTP 直传 Agent 可观测。"""
import base64
import os
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from langfuse import Langfuse

region = os.environ["CLS_DEFAULT_REGION"]
endpoint = f"https://{region}.cls.tencentcs.com/v1/traces"

auth = base64.b64encode(
    f'{os.environ["TENCENTCLOUD_SECRET_ID"]}:{os.environ["TENCENTCLOUD_SECRET_KEY"]}'.encode()
).decode()

resource = Resource.create({"service.name": os.environ.get("SERVICE_NAME", "langfuse-demo")})
provider = TracerProvider(resource=resource)
exporter = OTLPSpanExporter(
    endpoint=endpoint,
    headers={"Authorization": f"Basic {auth}", "topic_id": os.environ["CLS_TOPIC_ID"]},
)
provider.add_span_processor(BatchSpanProcessor(exporter))

langfuse = Langfuse(tracer_provider=provider)
