from aws_cdk import (
    core,
    aws_ec2 as ec2,
)

from radar_cloud.network_stack import NetworkStack

class RadarCloudStack(core.Stack):

    def __init__(self, scope: core.Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        props = {'namespace': 'NetworkStack '}
        network_stack = NetworkStack(self, "NetworkStack", props)