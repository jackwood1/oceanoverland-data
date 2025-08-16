"""
Test file for the Lambda function logic
Run with: python -m pytest test_lambda.py
"""

import pytest
import json
from unittest.mock import Mock, patch
from lambda.animal-questions.index import (
    lambda_handler,
    create_question,
    get_all_questions,
    get_question_by_id,
    get_questions_by_category,
    get_questions_by_difficulty,
    update_question,
    delete_question
)


class TestLambdaFunction:
    """Test cases for the Lambda function"""
    
    def test_create_question_success(self):
        """Test successful question creation"""
        event = {
            'httpMethod': 'POST',
            'body': json.dumps({
                'category': 'marine',
                'question': 'What is the largest shark?',
                'answer': 'Whale shark',
                'difficulty': 'easy',
                'explanation': 'The whale shark is the largest fish species.',
                'tags': ['ocean', 'shark', 'size']
            })
        }
        
        with patch('lambda.animal-questions.index.table') as mock_table:
            mock_table.put_item.return_value = None
            
            result = lambda_handler(event, {})
            
            assert result['statusCode'] == 200
            assert 'Question created successfully' in result['body']
    
    def test_get_all_questions_success(self):
        """Test successful retrieval of all questions"""
        event = {
            'httpMethod': 'GET',
            'path': '/questions'
        }
        
        with patch('lambda.animal-questions.index.table') as mock_table:
            mock_table.scan.return_value = {
                'Items': [
                    {'id': 'q1', 'category': 'marine', 'question': 'Test?'},
                    {'id': 'q2', 'category': 'terrestrial', 'question': 'Test2?'}
                ],
                'Count': 2
            }
            
            result = lambda_handler(event, {})
            
            assert result['statusCode'] == 200
            data = json.loads(result['body'])
            assert data['count'] == 2
            assert len(data['questions']) == 2
    
    def test_get_questions_by_category_success(self):
        """Test successful retrieval of questions by category"""
        event = {
            'httpMethod': 'GET',
            'path': '/questions/category/marine',
            'pathParameters': {'category': 'marine'}
        }
        
        with patch('lambda.animal-questions.index.table') as mock_table:
            mock_table.query.return_value = {
                'Items': [
                    {'id': 'q1', 'category': 'marine', 'question': 'Marine question?'}
                ],
                'Count': 1
            }
            
            result = lambda_handler(event, {})
            
            assert result['statusCode'] == 200
            data = json.loads(result['body'])
            assert data['count'] == 1
            assert data['category'] == 'marine'
    
    def test_unsupported_method(self):
        """Test handling of unsupported HTTP methods"""
        event = {
            'httpMethod': 'PATCH',
            'path': '/questions'
        }
        
        result = lambda_handler(event, {})
        
        assert result['statusCode'] == 500
        data = json.loads(result['body'])
        assert 'Unsupported HTTP method' in data['error']
    
    def test_create_question_validation(self):
        """Test question creation with missing required fields"""
        event = {
            'httpMethod': 'POST',
            'body': json.dumps({
                'category': 'marine',
                # Missing question and answer
                'difficulty': 'easy'
            })
        }
        
        with patch('lambda.animal-questions.index.table') as mock_table:
            mock_table.put_item.side_effect = Exception('Validation error')
            
            result = lambda_handler(event, {})
            
            assert result['statusCode'] == 500


if __name__ == '__main__':
    pytest.main([__file__])
