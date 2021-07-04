from aws_cdk import (
    core,
    aws_ec2 as ec2
)

class NetworkStack(core.Stack):

    def __init__(self, scope: core.Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Creates network resources associated to the vpc
        # including IGW and NATGW
        vpc = ec2.Vpc(
            self, "VPC",
            subnet_configuration=[
                ec2.SubnetConfiguration(name="public",subnet_type=ec2.SubnetType.PUBLIC),
                ec2.SubnetConfiguration(name="private",subnet_type=ec2.SubnetType.PRIVATE),
                ec2.SubnetConfiguration(name="db",subnet_type=ec2.SubnetType.ISOLATED),
                ]
            )
        
        # Exports the vpc id as stack output
        core.CfnOutput(self, 
            "vpc_id", 
            value=vpc.vpc_id
        )

        # Exporting values to be required in another stack
        self.vpc = vpc