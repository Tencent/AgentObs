"""Agent 应用 API 生命周期示例。

流程：创建 → 查询 → 修改名称 → 删除（默认保留关联主题）。
凭证从环境变量读取，示例不包含任何真实密钥。
"""

import os
import sys

from tencentcloud.common import credential
from tencentcloud.common.exception.tencent_cloud_sdk_exception import TencentCloudSDKException
from tencentcloud.common.profile.client_profile import ClientProfile
from tencentcloud.common.profile.http_profile import HttpProfile
from tencentcloud.cls.v20201016 import cls_client, models


def build_client():
    secret_id = os.environ.get("TENCENTCLOUD_SECRET_ID")
    secret_key = os.environ.get("TENCENTCLOUD_SECRET_KEY")
    region = os.environ.get("TENCENTCLOUD_REGION", "ap-guangzhou")
    if not secret_id or not secret_key:
        raise RuntimeError("请先配置 TENCENTCLOUD_SECRET_ID / TENCENTCLOUD_SECRET_KEY")

    cred = credential.Credential(secret_id, secret_key)
    http_profile = HttpProfile()
    http_profile.endpoint = "cls.tencentcloudapi.com"
    client_profile = ClientProfile()
    client_profile.httpProfile = http_profile
    return cls_client.ClsClient(cred, region, client_profile)


def create_application(client, name, logset_id):
    req = models.CreateAgentApplicationRequest()
    req.ApplicationName = name
    req.AccessType = "Agent"
    if logset_id:
        req.LogsetId = logset_id
    return client.CreateAgentApplication(req)


def describe_application(client, application_id):
    req = models.DescribeAgentApplicationsRequest()
    req.Filters = [models.Filter()]
    req.Filters[0].Key = "applicationId"
    req.Filters[0].Values = [application_id]
    return client.DescribeAgentApplications(req)


def modify_application(client, application_id, new_name):
    req = models.ModifyAgentApplicationRequest()
    req.ApplicationId = application_id
    req.ApplicationName = new_name
    return client.ModifyAgentApplication(req)


def delete_application(client, application_id, delete_topics=False):
    req = models.DeleteAgentApplicationRequest()
    req.ApplicationId = application_id
    req.DeleteTopics = delete_topics
    return client.DeleteAgentApplication(req)


def main():
    client = build_client()
    name = os.environ.get("AGENTOBS_APPLICATION_NAME", "agentobs-demo")
    logset_id = os.environ.get("AGENTOBS_LOG_SET_ID", "")

    try:
        created = create_application(client, name, logset_id)
        application_id = created.ApplicationId
        print(f"[created] ApplicationId={application_id}")
        for topic in created.LogTopics:
            print(f"  topic flag={topic.Flag} topicId={topic.TopicId}")

        listed = describe_application(client, application_id)
        print(f"[described] total={listed.Total}")
        for info in listed.Infos:
            print(f"  {info.ApplicationId} {info.ApplicationName} {info.AccessType}")

        new_name = f"{name}-updated"
        modified = modify_application(client, application_id, new_name)
        print(f"[modified] RequestId={modified.RequestId}")

        deleted = delete_application(client, application_id, delete_topics=False)
        print(f"[deleted] RequestId={deleted.RequestId}")
    except TencentCloudSDKException as exc:
        print(f"调用失败: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
