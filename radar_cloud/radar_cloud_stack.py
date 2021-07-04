from aws_cdk import (
    core,
)

from radar_cloud.web_stack import WebStack
from radar_cloud.data_stack import DataStack

class RadarCloudStack(core.Stack):

    def __init__(self, scope: core.Construct, construct_id: str, vpc, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        web_stack = WebStack(self, "WebStack", vpc)
        
        # data_stack = DataStack(self, "DataStack", vpc)