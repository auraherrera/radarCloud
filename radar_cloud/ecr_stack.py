from aws_cdk import (
    core,
    aws_ecr as ecr,
    aws_ecr_assets as ecr_assets,
    aws_iam as iam,
)

# from avishayil_cdk import (
#     ecr_deployment as ecrdeploy
# )

class EcrStack(core.NestedStack):

    def __init__(self, scope: core.Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Creates an ECR repo for a container image
        single_task_ecr_repo = ecr.Repository(
            self, "ECRSingleTaskRepository",
            removal_policy=core.RemovalPolicy.DESTROY,
            repository_name="radarcloudrequest"
        )

        # Defines the max image age to 1 day for test
        single_task_ecr_repo.add_lifecycle_rule(max_image_age=core.Duration.days(1))

        # Creates an ECR repo for a container image
        scaled_service_ecr_repo = ecr.Repository(
            self, "ECRScaledServiceRepository",
            removal_policy=core.RemovalPolicy.DESTROY,
            repository_name="radarcloudservice"
        )

        # Defines the max image age to 1 day for test
        scaled_service_ecr_repo.add_lifecycle_rule(max_image_age=core.Duration.days(1))

        # Gets CoolAdmin role just for testing purposes to grant permissionst to the ECR repo 
        role = iam.Role.from_role_arn(
            self, "Role", 
            "arn:aws:iam::963786823724:user/CoolAdmin",
            mutable=False
        )

        # Grants CoolAdmin pull and push permissionst to the ECR repos
        # This is required to locally push a docker image to test the task definition
        single_task_ecr_repo.grant_pull_push(role)
        scaled_service_ecr_repo.grant_pull_push(role)

        single_task_container_image = ecr_assets.DockerImageAsset(
            self, "SingleTaskContainerImage",
            directory=("./docker"),
            file="Dockerfile_single"
        )

        scaled_service_container_image = ecr_assets.DockerImageAsset(
            self, "ScaledServiceContainerImage",
            directory=("./docker"),
            file="Dockerfile_service"
        )

        # ecrdeploy.ECRDeployment(self, "DeploySingleDockerImage",
        #     src=ecrdeploy.DockerImageName(single_task_container_image.image_uri),
        #     dest=ecrdeploy.DockerImageName(single_task_ecr_repo.repository_uri_for_tag("latest"))
        # )

        # ecrdeploy.ECRDeployment(self, "DeployServiceDockerImage",
        #     src=ecrdeploy.DockerImageName(scaled_service_container_image.image_uri),
        #     dest=ecrdeploy.DockerImageName(scaled_service_ecr_repo.repository_uri_for_tag("latest"))
        # )

        self.single_task_ecr_repo = single_task_ecr_repo
        self.single_task_container_image = single_task_container_image
        self.scaled_service_ecr_repo = scaled_service_ecr_repo
        self.scaled_service_container_image = scaled_service_container_image