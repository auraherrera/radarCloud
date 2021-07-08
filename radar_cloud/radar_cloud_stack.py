from aws_cdk import (
    core,
    aws_backup as backup
)

from radar_cloud.web_stack import WebStack
from radar_cloud.app_stack import AppStack
from radar_cloud.data_stack import DataStack

class RadarCloudStack(core.Stack):

    def __init__(self, scope: core.Construct, construct_id: str, vpc, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Creates the Web tier
        # -- ASG, EC2 SG, ELB, S3
        web_stack = WebStack(self, "WebStack", vpc)

        # Creates tags for web stack resources
        core.Tags.of(web_stack).add("Environment", "radarCloudTest")

        # Creates the App tier
        # -- ECS
        # app_stack = AppStack(self, "AppStack", vpc)

        # Creates tags for app stack resources
        # core.Tags.of(app_stack).add("Environment", "radarCloudTest")

        # Creates the Data tier
        # -- RDS
        # data_stack = DataStack(self, "DataStack", vpc)

        # Creates tags for data stack resources
        # core.Tags.of(data_stack).add("Environment", "radarCloudTest")
        
        # Creates a backup plan and backups for the resources with the tag
        backup_plan = backup.BackupPlan.daily_weekly_monthly5_year_retention(self, "Plan")
        backup_plan.add_selection("Selection",
            resources=[
                backup.BackupResource.from_tag("Environment", "radarCloudTest"),
            ]
        )

