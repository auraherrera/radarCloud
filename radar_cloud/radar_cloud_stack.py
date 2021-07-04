from aws_cdk import (
    core,
)

from radar_cloud.web_stack import WebStack
from radar_cloud.app_stack import AppStack
from radar_cloud.data_stack import DataStack

class RadarCloudStack(core.Stack):

    def __init__(self, scope: core.Construct, construct_id: str, vpc, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Creates the Web tier
        # -- ASG, EC2 SG, ELB, S3
        web_stack = WebStack(self, "WebStack", vpc)

        # Creates the App tier
        # -- ECS
        # app_stack = AppStack(self, vpc, web_stack.sg_asg)

        # Creates the Data tier
        # -- RDS
        # data_stack = DataStack(self, "DataStack", vpc)