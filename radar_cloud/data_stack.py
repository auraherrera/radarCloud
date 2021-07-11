from aws_cdk import (
    core,
    aws_ec2 as ec2,
    aws_rds as rds,
    aws_logs as logs,
)

class DataStack(core.NestedStack):

    def __init__(self, scope: core.Construct, construct_id: str, vpc, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Overall TBD: 
        # -- Logs
        # -- Metrics

        # Creates an RDS Amazon Aurora DB Cluster
        # TBD: 
        # -- removal_policy set by default to snapshot, setting to destroy for testing
        # -- deletion_protection set by default to false but setting it explicitly, it should be true unless different requirement
        # -- to define credentials myself
        # -- storeage encryption is enabled by default
        # -- to consider multi user?
        # -- backups - left default which is retention for automated backups of 1 day
        # -- cloudwatch logs
        # -- instances set up to 3 to have replicas on each AZ
        # -- cluster read replica? --> not supported but can be achieved with CfnDBCluster
        # ---> https://github.com/aws/aws-cdk/issues/6052
        aurora_db = rds.DatabaseCluster(
            self, "Database",
            engine=rds.DatabaseClusterEngine.aurora_mysql(version=rds.AuroraMysqlEngineVersion.VER_2_08_1),
            credentials=rds.Credentials.from_generated_secret("radardbadmin"), 
            removal_policy=core.RemovalPolicy.DESTROY,
            deletion_protection=False,
            instance_props={
                "instance_type": ec2.InstanceType.of(ec2.InstanceClass.BURSTABLE2, ec2.InstanceSize.SMALL),
                "vpc_subnets": {
                    "subnet_type": ec2.SubnetType.ISOLATED
                },
                "vpc": vpc
            },
            cloudwatch_logs_exports=["error", "general", "slowquery", "audit"],
            cloudwatch_logs_retention=logs.RetentionDays.ONE_MONTH,
            instances=3 
        )

        # Enables the rotation of the secret for the admin password
        # Nested stack for a serverless rotation lambda and its role
        # TBD:
        # -- to consider multi user rotation?
        aurora_db.add_rotation_single_user()

        # Creates metrics for the cluster
        # TBD:
        # -- check what resources are being created for metrics

        # - CPU utilization: Average CPU utilization over 5 minutes
        cpu_utilization = aurora_db.metric_cpu_utilization()

        # Exporting values to be required in another stack
        self.rds = aurora_db


        