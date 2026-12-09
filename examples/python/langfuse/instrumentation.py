"""Langfuse + OTel OTLP/HTTP 直传 Agent 可观测。"""
import base64
import os
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from langfuse import Langfuse


def _is_set(value) -> bool:
    return bool(value) and not value.startswith("<")


api_key = os.environ.get("CLS_API_KEY")
secret_id = os.environ.get("TENCENTCLOUD_SECRET_ID")
secret_key = os.environ.get("TENCENTCLOUD_SECRET_KEY")
token = os.environ.get("TENCENTCLOUD_TOKEN")
missing = [name for name in ("CLS_DEFAULT_REGION", "CLS_TOPIC_ID") if not _is_set(os.environ.get(name))]
if not _is_set(api_key) and not (_is_set(secret_id) and _is_set(secret_key)):
    missing.append("CLS_API_KEY（或 TENCENTCLOUD_SECRET_ID + TENCENTCLOUD_SECRET_KEY）")
if missing:
    raise SystemExit("缺少环境变量: " + ", ".join(missing) + "，请先配置后再运行。")

region = os.environ["CLS_DEFAULT_REGION"]
endpoint = f"https://{region}.cls.tencentcs.com/v1/traces"

# 凭证优先级：API Key > 云 API 长期密钥 > STS 临时密钥
headers = {"topic_id": os.environ["CLS_TOPIC_ID"]}
if _is_set(api_key):
    headers["x-cls-apikey"] = api_key
else:
    auth_text = f"{secret_id}#{token}:{secret_key}" if token else f"{secret_id}:{secret_key}"
    headers["Authorization"] = "Basic " + base64.b64encode(auth_text.encode()).decode()

resource = Resource.create({"service.name": os.environ.get("SERVICE_NAME", "langfuse-demo")})
provider = TracerProvider(resource=resource)
exporter = OTLPSpanExporter(
    endpoint=endpoint,
    headers=headers,
)
provider.add_span_processor(BatchSpanProcessor(exporter))

langfuse = Langfuse(tracer_provider=provider)
