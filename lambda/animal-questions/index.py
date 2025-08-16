"""
OceanOverland Animal Questions - Lambda Function
Handles all CRUD operations for animal questions
"""

import json
import os
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List

import boto3
from botocore.exceptions import ClientError

# Initialize DynamoDB client
dynamodb = boto3.resource('dynamodb')
table_name = os.environ['TABLE_NAME']
region = os.environ['REGION']
table = dynamodb.Table(table_name)


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Main Lambda handler function
    """
    print(f"Event: {json.dumps(event, indent=2)}")
    
    http_method = event['httpMethod']
    path = event['path']
    path_parameters = event.get('pathParameters', {})
    
    try:
        result = None
        
        if http_method == 'GET':
            if path_parameters.get('id'):
                # Get specific question by ID
                result = get_question_by_id(
                    path_parameters['id'], 
                    path_parameters.get('category', '')
                )
            elif '/category/' in path:
                # Get questions by category
                result = get_questions_by_category(path_parameters['category'])
            elif '/difficulty/' in path:
                # Get questions by difficulty
                result = get_questions_by_difficulty(path_parameters['difficulty'])
            else:
                # Get all questions
                result = get_all_questions()
                
        elif http_method == 'POST':
            # Create new question
            body = json.loads(event['body'])
            result = create_question(body)
            
        elif http_method == 'PUT':
            # Update existing question
            body = json.loads(event['body'])
            result = update_question(
                path_parameters['id'], 
                path_parameters.get('category', ''), 
                body
            )
            
        elif http_method == 'DELETE':
            # Delete question
            result = delete_question(
                path_parameters['id'], 
                path_parameters.get('category', '')
            )
            
        else:
            raise ValueError(f"Unsupported HTTP method: {http_method}")
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key',
                'Access-Control-Allow-Methods': 'GET,POST,PUT,DELETE,OPTIONS'
            },
            'body': json.dumps(result, default=str)
        }
        
    except Exception as error:
        print(f"Error: {error}")
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key',
                'Access-Control-Allow-Methods': 'GET,POST,PUT,DELETE,OPTIONS'
            },
            'body': json.dumps({
                'error': str(error)
            })
        }


def get_all_questions() -> Dict[str, Any]:
    """Get all questions from the table"""
    try:
        response = table.scan()
        return {
            'questions': response.get('Items', []),
            'count': response.get('Count', 0)
        }
    except ClientError as e:
        print(f"Error getting all questions: {e}")
        raise


def get_question_by_id(question_id: str, category: str) -> Dict[str, Any]:
    """Get a specific question by ID and category"""
    try:
        response = table.get_item(
            Key={
                'id': question_id,
                'category': category
            }
        )
        
        if 'Item' not in response:
            raise ValueError('Question not found')
            
        return response['Item']
    except ClientError as e:
        print(f"Error getting question by ID: {e}")
        raise


def get_questions_by_category(category: str) -> Dict[str, Any]:
    """Get questions by category using GSI"""
    try:
        response = table.query(
            IndexName='CategoryIndex',
            KeyConditionExpression='#category = :category',
            ExpressionAttributeNames={
                '#category': 'category'
            },
            ExpressionAttributeValues={
                ':category': category
            },
            ScanIndexForward=False  # Sort by created_at descending
        )
        
        return {
            'questions': response.get('Items', []),
            'count': response.get('Count', 0),
            'category': category
        }
    except ClientError as e:
        print(f"Error getting questions by category: {e}")
        raise


def get_questions_by_difficulty(difficulty: str) -> Dict[str, Any]:
    """Get questions by difficulty using GSI"""
    try:
        response = table.query(
            IndexName='DifficultyIndex',
            KeyConditionExpression='#difficulty = :difficulty',
            ExpressionAttributeNames={
                '#difficulty': 'difficulty'
            },
            ExpressionAttributeValues={
                ':difficulty': difficulty
            },
            ScanIndexForward=False
        )
        
        return {
            'questions': response.get('Items', []),
            'count': response.get('Count', 0),
            'difficulty': difficulty
        }
    except ClientError as e:
        print(f"Error getting questions by difficulty: {e}")
        raise


def create_question(question_data: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new question"""
    try:
        timestamp = datetime.now(timezone.utc).isoformat()
        question_id = f"q_{int(datetime.now().timestamp())}_{str(uuid.uuid4())[:8]}"
        
        item = {
            'id': question_id,
            'category': question_data['category'],
            'question': question_data['question'],
            'answer': question_data['answer'],
            'difficulty': question_data.get('difficulty', 'medium'),
            'explanation': question_data.get('explanation', ''),
            'tags': question_data.get('tags', []),
            'created_at': timestamp,
            'updated_at': timestamp,
            'ttl': int(datetime.now().timestamp()) + (365 * 24 * 60 * 60)  # 1 year TTL
        }
        
        table.put_item(Item=item)
        
        return {
            'message': 'Question created successfully',
            'question': item
        }
    except ClientError as e:
        print(f"Error creating question: {e}")
        raise


def update_question(question_id: str, category: str, update_data: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing question"""
    try:
        timestamp = datetime.now(timezone.utc).isoformat()
        
        update_expression = 'SET updated_at = :updated_at'
        expression_attribute_values = {
            ':updated_at': timestamp
        }
        expression_attribute_names = {}
        
        # Build update expression dynamically
        fields_to_update = ['question', 'answer', 'difficulty', 'explanation', 'tags']
        for field in fields_to_update:
            if field in update_data:
                update_expression += f', #{field} = :{field}'
                expression_attribute_names[f'#{field}'] = field
                expression_attribute_values[f':{field}'] = update_data[field]
        
        response = table.update_item(
            Key={
                'id': question_id,
                'category': category
            },
            UpdateExpression=update_expression,
            ExpressionAttributeNames=expression_attribute_names,
            ExpressionAttributeValues=expression_attribute_values,
            ReturnValues='ALL_NEW'
        )
        
        return {
            'message': 'Question updated successfully',
            'question': response['Attributes']
        }
    except ClientError as e:
        print(f"Error updating question: {e}")
        raise


def delete_question(question_id: str, category: str) -> Dict[str, Any]:
    """Delete a question"""
    try:
        table.delete_item(
            Key={
                'id': question_id,
                'category': category
            }
        )
        
        return {
            'message': 'Question deleted successfully',
            'id': question_id,
            'category': category
        }
    except ClientError as e:
        print(f"Error deleting question: {e}")
        raise
