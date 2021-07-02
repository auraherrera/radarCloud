from aws_cdk import (
    core,
)

from radar_cloud.network_stack import NetworkStack
from radar_cloud.web_stack import WebStack

class RadarCloudStack(core.Stack):

    def __init__(self, scope: core.Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        props = {'namespace': 'NetworkStack '}
        network_stack = NetworkStack(self, "NetworkStack", props)

        web_stack = WebStack(self, "WebStack", network_stack.outputs)
        web_stack.add_dependency(network_stack)