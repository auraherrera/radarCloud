from aws_cdk import (
    core,
    aws_ecs as ecs,
    aws_ecs_patterns as ecs_patterns
)

class AppStack(core.Stack):

    def __init__(self, scope: core.Construct, construct_id: str, vpc, web_asg_sg, rds, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Creates an ECS Cluster
        # TBD:
        # -- enable_fargate_capacity_providers (FARGATE or FARGATE_SPOT) -> investigate
        cluster = ecs.Cluster(
            self, "ECSCluster",
            container_insights=True,
            vpc=vpc,
            enable_fargate_capacity_providers=True
        )

        # Creates a task definition
        # TBD:
        # -- test the compatibility
        fargate_task_definition = ecs.FargateTaskDefinition(
            self, "TaskDef",
            memory_limit_mi_b=512,
            cpu=256,
            network_mode=ecs.NetworkMode.AWS_VPC,
            compatibility=ecs.Compatibility.FARGATE
        )

        # Creates a container with an image from DockerHub
        # TBD:
        # -- ECR image instead?
        container = fargate_task_definition.add_container("WebContainer",
            # Use an image from DockerHub
            image=ecs.ContainerImage.from_registry("amazon/amazon-ecs-sample")
        )

        # Creates a service
        # TBD:
        # -- Associate a load balancer
        # -- circuit breaker to automatically rollback unhealthy service deployments
        service = ecs.FargateService(self, "Service",
            cluster=cluster,
            task_definition=fargate_task_definition,
            desired_count=5,
            circuit_breaker={"rollback": True}
        )

        # Creates task autoscaling
        # TBD:
        # -- define which metric to use for scaling
        scaling = service.auto_scale_task_count(max_capacity=10)
        scaling.scale_on_cpu_utilization("CpuScaling",
            target_utilization_percent=50
        )