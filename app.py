#!/usr/bin/env python3
import os

from aws_cdk import core

from radar_cloud.network_stack import NetworkStack
from radar_cloud.radar_cloud_stack import RadarCloudStack

# Defined the environments and regions
env_EUW1 = core.Environment(account="963786823724", region="eu-west-1")
#env_EUW2 = core.Environment(account="963786823724", region="eu-west-2")

app = core.App()

# Creates the network stack
network_stack = NetworkStack(app, "RadarCloudNetworkStackEUW1", env=env_EUW1)

# Creates the RadarCloud app stack
rc_ie_stack = RadarCloudStack(app, "RadarCloudStackEUW1", vpc=network_stack.vpc, env=env_EUW1)
rc_ie_stack.add_dependency(network_stack)

# Possible DR
#rc_gb_stack = RadarCloudStack(app, "RadarCloudStackEUW2", vpc=vpc, env=env_EUW2)
#rc_gb_stack.add_dependency(network_stack)

app.synth()
