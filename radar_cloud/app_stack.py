from aws_cdk import (
    core,
    aws_ec2 as ec2,
    aws_ecs as ecs,
    aws_logs as logs,
)

class AppStack(core.Stack):

    def __init__(self, scope: core.Construct, construct_id: str, vpc, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # ECS service linked role has to be created 
        # (it seems it was created by the CDK/CFN after the stack initially failed) -> to investigate

        # Creates an ECS Fargate Cluster
        # TBD:
        # -- enable_fargate_capacity_providers (FARGATE or FARGATE_SPOT) -> interrumptions or not?
        cluster = ecs.Cluster(
            self, "ECSCluster",
            container_insights=True,
            vpc=vpc,
            enable_fargate_capacity_providers=True
        )

        # Creates a task definition
        # TBD:
        # -- test the compatibility
        # -- logging with awslogs logDriver?
        fargate_task_definition = ecs.FargateTaskDefinition(
            self, "TaskDefinition",
            memory_limit_mib=512,
            cpu=256,
        )

        # Creates a container with an image from DockerHub
        # TBD:
        # -- ECR image instead of DockerHub?
        container = fargate_task_definition.add_container("ECSClusterContainer",
            image=ecs.ContainerImage.from_registry("alpine"),
            command=["/bin/sh -c \"echo 'I am a happy task running'\""],
            logging=ecs.LogDrivers.aws_logs(
                stream_prefix="/ecs/radarCloudCluster",
                log_retention=logs.RetentionDays.ONE_DAY
                )
        )

        # Creates a service
        # TBD:
        # -- Associate a load balancer
        # -- circuit breaker to automatically rollback unhealthy service deployments
        # service = ecs.FargateService(self, "Service",
        #     cluster=cluster,
        #     task_definition=fargate_task_definition,
        #     desired_count=5,
        #     circuit_breaker={"rollback": True}
        # )

        # Creates task autoscaling
        # TBD:
        # -- define which metric to use for scaling
        # scaling = service.auto_scale_task_count(max_capacity=10)
        # scaling.scale_on_cpu_utilization("CpuScaling",
        #     target_utilization_percent=50
        # )