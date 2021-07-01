from aws_cdk import (
    core,
)

from radar_cloud.network_stack import NetworkStack
from radar_cloud.ec2_stack import EC2Stack

class RadarCloudStack(core.Stack):

    def __init__(self, scope: core.Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        props = {'namespace': 'NetworkStack '}
        network_stack = NetworkStack(self, "NetworkStack", props)
        ec2_stack = EC2Stack(self, "EC2Stack", network_stack.outputs)