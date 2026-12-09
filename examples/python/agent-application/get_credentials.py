"""准备接入所需的三个值：地域、Trace 主题 ID、API Key。

流程：按应用 ID 或应用名称查找 Agent 应用（找不到且给了名称时创建）→
取 Trace 主题 ID → 调用 CreateApiKey 创建 API Key → 打印可直接 export 的变量。

需要云 API 密钥（TENCENTCLOUD_SECRET_ID / TENCENTCLOUD_SECRET_KEY）才能调用管理接口；
生成的 API Key 只用于数据上报。输出包含 API Key 明文，请只在本地终端运行，
不要把输出粘贴到对话、日志或仓库中。
"""

import os
import sys

from tencentcloud.common import credential
from tencentcloud.common.exception.tencent_cloud_sdk_exception import TencentCloudSDKException
from tencentcloud.common.profile.client_profile import ClientProfile
from tencentcloud.common.profile.http_profile import HttpProfile
from tencentcloud.cls.v20201016 import cls_client, models


def build_client(region):
    secret_id = os.environ.get("TENCENTCLOUD_SECRET_ID")
    secret_key = os.environ.get("TENCENTCLOUD_SECRET_KEY")
    if not secret_id or not secret_key:
        raise RuntimeError("请先配置 TENCENTCLOUD_SECRET_ID / TENCENTCLOUD_SECRET_KEY")
    http_profile = HttpProfile()
    http_profile.endpoint = "cls.tencentcloudapi.com"
    client_profile = ClientProfile()
    client_profile.httpProfile = http_profile
    return cls_client.ClsClient(credential.Credential(secret_id, secret_key), region, client_profile)


def find_application(client, key, value):
    req = models.DescribeAgentApplicationsRequest()
    flt = models.Filter()
    flt.Key = key
    flt.Values = [value]
    req.Filters = [flt]
    resp = client.DescribeAgentApplications(req)
    for info in resp.Infos or []:
        if key == "applicationId" or info.ApplicationName == value:
            return info.ApplicationId, info.LogTopics or []
    return None, []


def create_application(client, name):
    req = models.CreateAgentApplicationRequest()
    req.ApplicationName = name
    req.AccessType = "Agent"
    resp = client.CreateAgentApplication(req)
    return resp.ApplicationId, resp.LogTopics or []


def create_api_key(client, application_id, key_name):
    req = models.CreateApiKeyRequest()
    req.ApplicationId = application_id
    req.ApiKeyName = key_name
    return client.CreateApiKey(req).ApiKey


def main():
    region = os.environ.get("TENCENTCLOUD_REGION", "ap-guangzhou")
    application_id = os.environ.get("AGENTOBS_APPLICATION_ID", "")
    name = os.environ.get("AGENTOBS_APPLICATION_NAME", "")
    if not application_id and not name:
        print("请设置 AGENTOBS_APPLICATION_ID（已有应用）或 AGENTOBS_APPLICATION_NAME（按名称查找，不存在则创建）", file=sys.stderr)
        return 2

    try:
        client = build_client(region)
        if application_id:
            application_id, topics = find_application(client, "applicationId", application_id)
            if not application_id:
                print("未找到该应用 ID，请确认地域是否正确", file=sys.stderr)
                return 1
        else:
            application_id, topics = find_application(client, "applicationName", name)
            if not application_id:
                application_id, topics = create_application(client, name)
                print(f"# 已创建应用 {name}", file=sys.stderr)

        trace_topic = next((t.TopicId for t in topics if t.Flag == "trace"), None)
        if not trace_topic:
            print(f"应用 {application_id} 没有 trace 主题，请在控制台检查应用状态", file=sys.stderr)
            return 1

        api_key = create_api_key(client, application_id, os.environ.get("AGENTOBS_API_KEY_NAME", "agentobs-ingest"))
    except (TencentCloudSDKException, RuntimeError) as exc:
        print(f"调用失败: {exc}", file=sys.stderr)
        return 1

    print(f"# ApplicationId={application_id}")
    print(f"export CLS_REGION={region}")
    print(f"export CLS_ENDPOINT={region}.cls.tencentcs.com")
    print(f"export CLS_DEFAULT_REGION={region}")
    print(f"export CLS_TRACE_TOPIC_ID={trace_topic}")
    print(f"export CLS_TOPIC_ID={trace_topic}")
    print(f"export CLS_API_KEY={api_key}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
