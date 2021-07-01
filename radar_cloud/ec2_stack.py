from aws_cdk.aws_ec2 import SubnetType
from aws_cdk import (
    core,
    aws_ec2 as ec2,
    aws_autoscaling as autoscaling,
)

class EC2Stack(core.NestedStack):

    def __init__(self, scope: core.Construct, construct_id: str, props, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        asg = autoscaling.AutoScalingGroup(
            self, "EC2Autoscaling",
            vpc=props['vpc'],
            instance_type=ec2.InstanceType.of(
                ec2.InstanceClass.STANDARD3, ec2.InstanceSize.NANO
            ),
            machine_image=ec2.AmazonLinuxImage(
                generation=ec2.AmazonLinuxGeneration.AMAZON_LINUX_2
                ),
            key_name="aura",
            vpc_subnets=ec2.SubnetSelection(subnet_type=SubnetType.PRIVATE),
        )
       