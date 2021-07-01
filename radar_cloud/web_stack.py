from aws_cdk.aws_ec2 import SubnetType
from aws_cdk import (
    core,
    aws_autoscaling as autoscaling,
    aws_ec2 as ec2,
    aws_elasticloadbalancingv2 as elbv2,
    aws_iam as iam,
)

class WebStack(core.NestedStack):

    def __init__(self, scope: core.Construct, construct_id: str, props, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Creates launch configuration instance profile for the asg
        role = iam.Role(
            self, "InstanceProfile",
            assumed_by=iam.ServicePrincipal("ec2.amazonaws.com"),
            )

        # Adds the SSM policy
        role.add_managed_policy(iam.ManagedPolicy.from_aws_managed_policy_name("AmazonSSMManagedInstanceCore"))

        # Create the asg in a private subnet
        asg = autoscaling.AutoScalingGroup(
            self, "EC2Autoscaling",
            vpc=props['vpc'],
            instance_type=ec2.InstanceType("t2.micro"),
            machine_image=ec2.AmazonLinuxImage(
                generation=ec2.AmazonLinuxGeneration.AMAZON_LINUX_2,
                ),
            vpc_subnets=ec2.SubnetSelection(subnet_type=SubnetType.PRIVATE),
            role=role,
        )

        # Creates a sg for the asg to restrict access
        sg_asg = ec2.SecurityGroup(
            self, id="sg_asg",
            vpc=props['vpc'],
            security_group_name="sg_asg"
        )

        # Creates a sg for the application load balancer
        sg_alb = ec2.SecurityGroup(
            self, id="sg_alb",
            vpc=props['vpc'],
            security_group_name="sg_alb"
            )

        # Allows connections from the ALB to the EC2 instances port 8080
        sg_asg.connections.allow_from(sg_alb, ec2.Port.tcp(8080), "Ingress")

        # Adds sg_asg to the autoscaling group
        asg.add_security_group(sg_asg)

        # Creates the application load balancer
        lb = elbv2.ApplicationLoadBalancer(
            self, "ALB",
            vpc=props['vpc'],
            security_group=sg_alb,
            internet_facing=True,
            )

        # Creates a listener for the alb port 80
        listener = lb.add_listener("Listener", port=80)

        # Register the asg instances as targets in the alb in port 8080
        listener.add_targets("Target", port=8080, targets=[asg])

        # Adds a rule to allow access to all to the app
        listener.connections.allow_default_port_from_any_ipv4("Open to the world")
       