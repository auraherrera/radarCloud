from aws_cdk import (
    core,
    aws_ec2 as ec2,
    aws_rds as rds
)

class DataStack(core.NestedStack):

    def __init__(self, scope: core.Construct, construct_id: str, props, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Overall TBD: 
        # -- Logs
        # -- Metrics

        # Creates an RDS Amazon Aurora DB Cluster
        # TBD: 
        # -- removal_policy set by default to snapshot, setting to destroy for testing
        # -- update_replace_policy? careful when mistakes when updating this
        # -- to define credentials myself
        # -- multi user?
        aurora_db = rds.DatabaseCluster(
            self, "Database",
            engine=rds.DatabaseClusterEngine.aurora_mysql(version=rds.AuroraMysqlEngineVersion.VER_2_08_1),
            credentials=rds.Credentials.from_generated_secret("radardbadmin"), 
            removal_policy=core.RemovalPolicy.DESTROY,
            instance_props={
                "instance_type": ec2.InstanceType.of(ec2.InstanceClass.BURSTABLE2, ec2.InstanceSize.SMALL),
                "vpc_subnets": {
                    "subnet_type": ec2.SubnetType.ISOLATED
                },
                "vpc": props['vpc']
            }
        )

        # Enables the rotation of the secret for the admin password
        # Nested stack for a serverless rotation lambda and its role
        # TBD:
        # -- multi user rotation?
        aurora_db.add_rotation_single_user()

        