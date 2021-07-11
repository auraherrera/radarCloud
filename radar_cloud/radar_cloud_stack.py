from aws_cdk import (
    core,
    aws_backup as backup
)

from radar_cloud.web_stack import WebStack
from radar_cloud.ecr_stack import EcrStack
from radar_cloud.app_stack import AppStack
from radar_cloud.data_stack import DataStack

class RadarCloudStack(core.Stack):

    def __init__(self, scope: core.Construct, construct_id: str, vpc, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # # Creates the Web tier
        # # -- ASG, EC2 SG, ELB, S3
        # web_stack = WebStack(self, "WebStack", vpc)

        # # Creates tags for web stack resources
        # core.Tags.of(web_stack).add("Environment", "radarCloudTest")

        # # Creates the ECR stack
        # # -- ECR
        # ecr_stack = EcrStack(self, "ECRStack")

        # # Creates tags for app stack resources
        # core.Tags.of(ecr_stack).add("Environment", "radarCloudTest")

        # single_task_ecr_repo = ecr_stack.single_task_ecr_repo
        # scaled_service_ecr_repo = ecr_stack.scaled_service_ecr_repo

        # single_task_ecr_repo = ecr_stack.single_task_ecr_repo
        # scaled_service_ecr_repo = ecr_stack.scaled_service_ecr_repo

        # # Creates the App tier
        # # -- ECS
        # app_stack = AppStack(self, "AppStack", vpc, single_task_ecr_repo, scaled_service_ecr_repo)
        # app_stack.add_dependency(ecr_stack)

        # # Creates tags for app stack resources
        # core.Tags.of(app_stack).add("Environment", "radarCloudTest")

        # Creates the Data tier
        # -- RDS
        data_stack = DataStack(self, "DataStack", vpc)

        # Creates tags for data stack resources
        core.Tags.of(data_stack).add("Environment", "radarCloudTest")
        
        # # Creates a backup vault
        # # TBD
        # # -- Add an encryption key?
        # # -- Created explicitly to set the removal_policy to destroy for testing purposes
        # backup_vault = backup.BackupVault(
        #     self, "BackupVault",
        #     removal_policy=core.RemovalPolicy.DESTROY,
        #     )

        # # Creates a backup plan and backups for the resources with the tag
        # backup_plan= backup.BackupPlan.daily_weekly_monthly5_year_retention(self, "Plan", backup_vault)
        
        # # Adds a tag criteria for the selection resources to be backed up
        # backup_plan.add_selection("Selection",
        #     resources=[
        #         backup.BackupResource.from_tag("Environment", "radarCloudTest"),
        #     ]
        # )

