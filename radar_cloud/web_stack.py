from aws_cdk import (
    core,
    aws_autoscaling as autoscaling,
    aws_ec2 as ec2,
    aws_elasticloadbalancingv2 as elbv2,
    aws_iam as iam,
    aws_s3 as _s3,
)

class WebStack(core.NestedStack):

    def __init__(self, scope: core.Construct, construct_id: str, vpc, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Overall TBD: 
        # -- Logs
        # -- Metrics

        # Creates launch configuration instance profile for the asg
        role = iam.Role(
            self, "InstanceProfile",
            assumed_by=iam.ServicePrincipal("ec2.amazonaws.com"),
            )

        # Adds the SSM policy to allow connection to the instances
        role.add_managed_policy(iam.ManagedPolicy.from_aws_managed_policy_name("AmazonSSMManagedInstanceCore"))

        # Add the user data to install a basic web app using httpd
        file = open("./src/ec2/userdata.sh", "rb").read()
        userdata=ec2.UserData.for_linux()
        userdata.add_commands(str(file,'utf-8'))

        # Create the asg in a private subnet
        # Desired capacity set to 3 to have at least 1 instance per AZ
        # TBD
        # -- health checks based on ALB?
        # -- launch template instead?
        asg = autoscaling.AutoScalingGroup(
            self, "EC2Autoscaling",
            vpc=vpc,
            instance_type=ec2.InstanceType("t2.micro"),
            machine_image=ec2.AmazonLinuxImage(generation=ec2.AmazonLinuxGeneration.AMAZON_LINUX_2),
            vpc_subnets=ec2.SubnetSelection(subnet_type=ec2.SubnetType.PRIVATE),
            role=role,
            desired_capacity=3,
            user_data=userdata,
        )

        # Creates a sg for the asg to restrict access to the web app
        sg_asg = ec2.SecurityGroup(
            self, id="sg_asg",
            vpc=vpc,
            security_group_name="sg_asg"
        )

        # Creates a sg for the application load balancer
        sg_alb = ec2.SecurityGroup(
            self, id="sg_alb",
            vpc=vpc,
            security_group_name="sg_alb"
            )

        # Allows connections from the ALB to the EC2 instances port 8080
        sg_asg.connections.allow_from(sg_alb, ec2.Port.tcp(8080), "Ingress")

        # Adds sg_asg to the autoscaling group
        asg.add_security_group(sg_asg)

        # Creates the application load balancer
        # TBD
        # -- health checks
        lb = elbv2.ApplicationLoadBalancer(
            self, "ALB",
            vpc=vpc,
            security_group=sg_alb,
            internet_facing=True,
            )

        # Creates a listener for the alb port 80
        listener = lb.add_listener("Listener", port=80)

        # Register the asg instances as targets in the alb in port 8080
        listener.add_targets("Target", port=8080, targets=[asg])

        # Adds a rule to allow access to all to the  web app
        listener.connections.allow_default_port_from_any_ipv4("Open to the world")

        # Creates S3 bucket for static content
        # TBD 
        # -- bucket encryption (custom or aws managed)
        # -- replication to another region -> only available when using CfnBucket
        # ---> example: https://github.com/techcoderunner/s3-bucket-cross-region-replication-cdk/blob/master/app/app/s3_bucket_stack.py
        # -- bucket removal_policy (retain or destroy) -> destroy for testing
        s3_bucket = _s3.Bucket(
            self, "S3Bucket",
            block_public_access=_s3.BlockPublicAccess.BLOCK_ALL,
            removal_policy=core.RemovalPolicy.DESTROY,
            )
        
        # Allows access to the bucket from the web app instances
        # TBD:
        # -- restrict bucket access with DENY to only the roles?
        s3_bucket.add_to_resource_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            actions=["s3:*"],
            resources=[
                s3_bucket.bucket_arn,
                s3_bucket.arn_for_objects("*")
                ],
            principals=[iam.ArnPrincipal(role.role_arn)],
            ))

        # Restricts access to the bucket metadata and bucket objects to the web app
        role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[
                s3_bucket.bucket_arn,
                s3_bucket.arn_for_objects("*")
                ],
            actions=["s3:*"],
            ))

        # Exporting values to be required in another stack
        self.sg_asg = sg_asg 
        self.s3_bucket = s3_bucket

        