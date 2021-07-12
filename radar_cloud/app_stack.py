from aws_cdk import (
    core,
    aws_ec2 as ec2,
    aws_ecs as ecs,
    aws_ecs_patterns as ecs_patterns,
    aws_iam as iam,
    aws_logs as logs,
)

class AppStack(core.NestedStack):

    def __init__(self, scope: core.Construct, construct_id: str, vpc, single, scaled, s3Bucket, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # ECS service linked role has to be created 
        # (it seems it was created by the CDK/CFN after the stack initially failed) -> to investigate

        role = iam.Role(
            self, "ContainerRole", 
            assumed_by=iam.ServicePrincipal("ecs-tasks.amazonaws.com")
        )

        role.add_to_policy(iam.PolicyStatement(actions=["s3:PutObject"], resources=[s3Bucket.bucket_arn+"/*"]))

        # Creates an ECS Fargate Cluster
        # TBD:
        # -- enable_fargate_capacity_providers (FARGATE or FARGATE_SPOT) -> interrumptions or not?
        single_task_cluster = ecs.Cluster(
            self, "ECSSingleTaskCluster",
            container_insights=True,
            vpc=vpc,
            enable_fargate_capacity_providers=True
        )

        # Creates a task definition
        # TBD:
        # -- test the compatibility
        single_task_definition = ecs.FargateTaskDefinition(
            self, "SingleTaskDefinition",
            memory_limit_mib=512,
            cpu=256,
            execution_role=role,
            task_role=role
        )

        # Creates a container with an image from DockerHub
        # TBD:
        # -- ECR image instead of DockerHub?
        # -- Log retention policy can be changed to more day, setting ONE_DAY for testing purposes
        single_task_container = single_task_definition.add_container("ECSSingleTaskContainer",
            # image=ecs.ContainerImage.from_ecr_repository(
            #     repository=single,
            #     tag="latest"
            #     ),
            image=ecs.ContainerImage.from_docker_image_asset(single),
            logging=ecs.LogDrivers.aws_logs(
                stream_prefix="/ecs/radarCloudSingleTaskCluster",
                log_retention=logs.RetentionDays.ONE_DAY
                )
        )

        # TBD:
        # -- enable_fargate_capacity_providers (FARGATE or FARGATE_SPOT) -> interrumptions or not?
        scaled_service_cluster = ecs.Cluster(
            self, "ECSScaledServiceCluster",
            container_insights=True,
            vpc=vpc,
            enable_fargate_capacity_providers=True
        )

        # Creates a task definition
        # TBD:
        scaled_service_task_definition = ecs.FargateTaskDefinition(
            self, "ScaledServiceTaskDefinition",
            memory_limit_mib=512,
            cpu=256,
        )

        # Creates a container with an image from DockerHub
        # TBD:
        # -- ECR image instead of DockerHub? --> yes
        # -- Log retention policy can be changed to more day, setting ONE_DAY for testing purposes
        scaled_service_task_container = scaled_service_task_definition.add_container("ECSScaledServiceTaskContainer",
            # image=ecs.ContainerImage.from_ecr_repository(
            #     repository=scaled,
            #     tag="latest"
            #     ),
            image=ecs.ContainerImage.from_docker_image_asset(scaled),
            logging=ecs.LogDrivers.aws_logs(
                stream_prefix="/ecs/radarCloudScaledServiceCluster",
                log_retention=logs.RetentionDays.ONE_DAY
                ),
        )

        port_mapping = ecs.PortMapping(container_port=5000)
        scaled_service_task_container.add_port_mappings(port_mapping)

        # Creates a service
        # TBD:
        # -- circuit breaker to automatically rollback unhealthy service deployments
        # -- subnet_type defaults to PRIVATE but setting this explicitly
        scaled_service = ecs_patterns.NetworkLoadBalancedFargateService(self, "ECSScaledService",
            cluster=scaled_service_cluster,
            task_definition=scaled_service_task_definition,
            desired_count=3,
            circuit_breaker={"rollback": True},
        )

        scaled_service.service.connections.security_groups[0].add_ingress_rule(
            peer= ec2.Peer.ipv4(vpc.vpc_cidr_block),
            connection= ec2.Port.tcp(5000)
        )

        # Creates task autoscaling
        # TBD:
        # -- define which metric to use for scaling
        scaling = scaled_service.service.auto_scale_task_count(max_capacity=6)
        scaling.scale_on_cpu_utilization("CpuScaling",
            target_utilization_percent=50,
            scale_in_cooldown=core.Duration.seconds(60),
            scale_out_cooldown=core.Duration.seconds(60),
        )

