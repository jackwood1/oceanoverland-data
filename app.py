#!/usr/bin/env python3
"""
OceanOverland Animal Questions - CDK App
Main entry point for the CDK application
"""

import os
from aws_cdk import App, Environment
from oceanoverland_data_stack import OceanOverlandDataStack

app = App()

# Create the main stack
OceanOverlandDataStack(
    app, 
    "OceanOverlandDataStack",
    env=Environment(
        account=os.getenv('CDK_DEFAULT_ACCOUNT'),
        region=os.getenv('CDK_DEFAULT_REGION')
    ),
    description="DynamoDB database and API for oceanoverland.com animal questions"
)

app.synth()
