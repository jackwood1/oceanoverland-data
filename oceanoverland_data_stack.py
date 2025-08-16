"""
OceanOverland Animal Questions - CDK Stack
Defines the infrastructure for the animal questions database and API
"""

import os
from aws_cdk import (
    Stack,
    Duration,
    CfnOutput,
    RemovalPolicy,
    aws_dynamodb as dynamodb,
    aws_lambda as lambda_,
    aws_apigateway as apigateway,
    aws_iam as iam,
)
from constructs import Construct


class OceanOverlandDataStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # DynamoDB table for animal questions
        animal_questions_table = dynamodb.Table(
            self,
            "AnimalQuestionsTable",
            table_name="oceanoverland-animal-questions",
            partition_key=dynamodb.Attribute(
                name="id", 
                type=dynamodb.AttributeType.STRING
            ),
            sort_key=dynamodb.Attribute(
                name="category", 
                type=dynamodb.AttributeType.STRING
            ),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
            removal_policy=RemovalPolicy.DESTROY,  # For development - change to RETAIN for production
            point_in_time_recovery=True,
            time_to_live_attribute="ttl",
        )

        # Add GSI for category-based queries
        animal_questions_table.add_global_secondary_index(
            index_name="CategoryIndex",
            partition_key=dynamodb.Attribute(
                name="category", 
                type=dynamodb.AttributeType.STRING
            ),
            sort_key=dynamodb.Attribute(
                name="created_at", 
                type=dynamodb.AttributeType.STRING
            ),
            projection_type=dynamodb.ProjectionType.ALL,
        )

        # Add GSI for difficulty-based queries
        animal_questions_table.add_global_secondary_index(
            index_name="DifficultyIndex",
            partition_key=dynamodb.Attribute(
                name="difficulty", 
                type=dynamodb.AttributeType.STRING
            ),
            sort_key=dynamodb.Attribute(
                name="category", 
                type=dynamodb.AttributeType.STRING
            ),
            projection_type=dynamodb.ProjectionType.ALL,
        )

        # Lambda function for CRUD operations
        animal_questions_lambda = lambda_.Function(
            self,
            "AnimalQuestionsLambda",
            runtime=lambda_.Runtime.PYTHON_3_11,
            handler="index.lambda_handler",
            code=lambda_.Code.from_asset("lambda/animal_questions"),
            environment={
                "TABLE_NAME": animal_questions_table.table_name,
                "REGION": self.region,
            },
            timeout=Duration.seconds(30),
            memory_size=512,
        )

        # Grant DynamoDB permissions to Lambda
        animal_questions_table.grant_read_write_data(animal_questions_lambda)

        # API Gateway
        api = apigateway.RestApi(
            self,
            "AnimalQuestionsApi",
            rest_api_name="OceanOverland Animal Questions API",
            description="API for managing animal questions for oceanoverland.com",
            default_cors_preflight_options=apigateway.CorsOptions(
                allow_origins=apigateway.Cors.ALL_ORIGINS,
                allow_methods=apigateway.Cors.ALL_METHODS,
                allow_headers=[
                    "Content-Type",
                    "X-Amz-Date",
                    "Authorization",
                    "X-Api-Key"
                ],
            ),
        )

        # API Gateway integration
        integration = apigateway.LambdaIntegration(animal_questions_lambda)

        # API resources and methods
        questions = api.root.add_resource("questions")
        questions.add_method("GET", integration)  # Get all questions
        questions.add_method("POST", integration)  # Create new question

        question = questions.add_resource("{id}")
        question.add_method("GET", integration)  # Get specific question
        question.add_method("PUT", integration)  # Update question
        question.add_method("DELETE", integration)  # Delete question

        category = questions.add_resource("category").add_resource("{category}")
        category.add_method("GET", integration)  # Get questions by category

        difficulty = questions.add_resource("difficulty").add_resource("{difficulty}")
        difficulty.add_method("GET", integration)  # Get questions by difficulty

        # Output the API URL
        CfnOutput(
            self,
            "ApiUrl",
            value=api.url,
            description="API Gateway URL",
            export_name="AnimalQuestionsApiUrl",
        )

        # Output the DynamoDB table name
        CfnOutput(
            self,
            "TableName",
            value=animal_questions_table.table_name,
            description="DynamoDB table name",
            export_name="AnimalQuestionsTableName",
        )
