#!/usr/bin/env python3
import os

from aws_cdk import core

from radar_cloud.network_stack import NetworkStack
from radar_cloud.radar_cloud_stack import RadarCloudStack

# Defined the environments and regions
env_EUW1 = core.Environment(account="963786823724", region="eu-west-1")
#env_EUW2 = core.Environment(account="963786823724", region="eu-west-2")

app = core.App()

# IRELAND
# Creates the Network stack
network_ie_stack = NetworkStack(app, "RadarCloudNetworkStackEUW1", env=env_EUW1)

# Creates the RadarCloud App stack
radarcloud_ie_stack = RadarCloudStack(app, "RadarCloudStackEUW1", vpc=network_ie_stack.vpc, env=env_EUW1)
radarcloud_ie_stack.add_dependency(network_ie_stack)

# Possible DR

# LONDON
# Creates the Network stack
# network_gb_stack = NetworkStack(app, "RadarCloudNetworkStackEUW2", env=env_EUW2)

# Creates the RadarCloud App stack
#radarcloud_gb_stack = RadarCloudStack(app, "RadarCloudStackEUW2", vpc=network_gb_stack.vpc, env=env_EUW2)
#radarcloud_gb_stack.add_dependency(network_gb_stack)

app.synth()
