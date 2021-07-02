from aws_cdk import (
    core,
    aws_ec2 as ec2
)

class NetworkStack(core.NestedStack):

    def __init__(self, scope: core.Construct, construct_id: str, props, **kwargs) -> None:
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

        self.output_props = props.copy()
        self.output_props['vpc'] = vpc
        self.output_props['public_subnets'] = vpc.public_subnets
        self.output_props['private_subnets'] = vpc.private_subnets
        self.output_props['isolated_subnets'] = vpc.isolated_subnets
    
    @property
    def outputs(self):
        return self.output_props