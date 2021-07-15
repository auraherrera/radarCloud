#!/usr/bin/env python3
import os

from aws_cdk import core

from radar_cloud.network_stack import NetworkStack
from radar_cloud.radar_cloud_stack import RadarCloudStack

app = core.App()

# OVERALL TBD
# -- Connection between web and app stack
# -- Connection between app and db stack
# -- Tagging approach
# -- Backup and recovery for the db -> AWS Backup?
# -- Replication for the db
# -- Replication for the s3
# -- Monitoring and logging in all the stacks
# -- Additional resources (?) -> Another ELB, Route53?

# IRELAND
env_EUW1 = core.Environment(account="<ACCOUNT_NUMBER>", region="eu-west-1")

# Creates the Network stack
network_ie_stack = NetworkStack(app, "RadarCloudNetworkStackEUW1", env=env_EUW1)
core.Tags.of(network_ie_stack).add("Environment", "radarCloudTest")

# Creates the RadarCloud App stack
radarcloud_ie_stack = RadarCloudStack(app, "RadarCloudStackEUW1", vpc=network_ie_stack.vpc, env=env_EUW1)
radarcloud_ie_stack.add_dependency(network_ie_stack)

# # Creates another iteration of the RadarCloud App stack
# another_radarcloud_ie_stack = RadarCloudStack(app, "AnotherRadarCloudStackEUW1", vpc=network_ie_stack.vpc, env=env_EUW1)
# another_radarcloud_ie_stack.add_dependency(network_ie_stack)

# # Possible DR

# # LONDON
# env_EUW2 = core.Environment(account="963786823724", region="eu-west-2")

# # Creates the Network stack
# network_gb_stack = NetworkStack(app, "RadarCloudNetworkStackEUW2", env=env_EUW2)

# # Creates the RadarCloud App stack
# radarcloud_gb_stack = RadarCloudStack(app, "RadarCloudStackEUW2", vpc=network_gb_stack.vpc, env=env_EUW2)
# radarcloud_gb_stack.add_dependency(network_gb_stack)

app.synth()
