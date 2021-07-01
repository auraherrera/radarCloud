#!/usr/bin/env python3
import os

from aws_cdk import core as cdk

# For consistency with TypeScript code, `cdk` is the preferred import name for
# the CDK's core module.  The following line also imports it as `core` for use
# with examples from the CDK Developer's Guide, which are in the process of
# being updated to use `cdk`.  You may delete this import if you don't need it.
from aws_cdk import core

from radar_cloud.radar_cloud_stack import RadarCloudStack

env_EUW1 = core.Environment(account="963786823724", region="eu-west-1")
#env_EUW2 = core.Environment(account="963786823724", region="eu-west-2")

app = core.App()
RadarCloudStack(app, "RadarCloudStackIreland", env=env_EUW1)
#RadarCloudStack(app, "RadarCloudStackLondon", env=env_EUW2)

app.synth()
