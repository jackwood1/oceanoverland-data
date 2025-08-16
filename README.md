# OceanOverland Animal Questions Database & API

A complete infrastructure for managing animal trivia questions for oceanoverland.com, built with **AWS CDK (Python)**, DynamoDB, API Gateway, and Lambda.

## 🏗️ Architecture

- **DynamoDB Table**: Stores animal questions with efficient querying via Global Secondary Indexes
- **Lambda Function**: Python-based handler for all CRUD operations
- **API Gateway**: RESTful API endpoints with CORS support
- **Web Interface**: Beautiful, responsive UI for managing questions

## 📋 Features

- ✅ Create, Read, Update, Delete animal questions
- ✅ Categorize questions (Marine Life, Terrestrial Animals, Birds, etc.)
- ✅ Difficulty levels (Easy, Medium, Hard)
- ✅ Rich metadata (explanations, tags, timestamps)
- ✅ Efficient querying by category and difficulty
- ✅ Modern, responsive web interface
- ✅ CORS-enabled API for cross-origin requests
- ✅ **Python-based Lambda functions** for better AWS integration

## 🚀 Quick Start

### Prerequisites

1. **AWS CLI** installed and configured
2. **Python 3.8+** installed
3. **pip3** package manager
4. **AWS CDK** installed globally
5. **AWS Account** with appropriate permissions

### Installation

1. **Clone and setup Python environment:**
   ```bash
   git clone <your-repo>
   cd oceanoverland-data
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Install Lambda dependencies:**
   ```bash
   cd lambda/animal-questions
   pip install -r requirements.txt -t .
   cd ../..
   ```

3. **Bootstrap CDK (first time only):**
   ```bash
   cdk bootstrap
   ```

4. **Deploy the infrastructure:**
   ```bash
   cdk deploy
   ```

5. **Update the web interface:**
   - Open `web/index.html`
   - Replace `YOUR_API_GATEWAY_URL` with the actual API Gateway URL from the CDK output

## 🐍 Python Benefits

- **Better AWS Integration**: Native boto3 support for DynamoDB operations
- **Lambda Performance**: Python 3.11 runtime for optimal performance
- **Type Hints**: Full type annotations for better code quality
- **Error Handling**: Comprehensive exception handling with boto3
- **Development Experience**: Excellent IDE support and debugging

## 🗄️ Database Schema

### DynamoDB Table: `oceanoverland-animal-questions`

| Attribute | Type | Description |
|-----------|------|-------------|
| `id` | String (Partition Key) | Unique question identifier |
| `category` | String (Sort Key) | Question category |
| `question` | String | The question text |
| `answer` | String | The answer text |
| `difficulty` | String | Difficulty level (easy/medium/hard) |
| `explanation` | String | Optional explanation |
| `tags` | List<String> | Array of tags |
| `created_at` | String | ISO timestamp of creation |
| `updated_at` | String | ISO timestamp of last update |
| `ttl` | Number | TTL for automatic cleanup |

### Global Secondary Indexes

1. **CategoryIndex**: Query by category, sorted by creation time
2. **DifficultyIndex**: Query by difficulty, sorted by category

## 🔌 API Endpoints

### Base URL
```
https://{api-id}.execute-api.{region}.amazonaws.com/prod
```

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/questions` | Get all questions |
| `POST` | `/questions` | Create new question |
| `GET` | `/questions/{id}` | Get specific question |
| `PUT` | `/questions/{id}` | Update question |
| `DELETE` | `/questions/{id}` | Delete question |
| `GET` | `/questions/category/{category}` | Get questions by category |
| `GET` | `/questions/difficulty/{difficulty}` | Get questions by difficulty |

### Request/Response Examples

#### Create Question
```bash
POST /questions
Content-Type: application/json

{
  "category": "marine",
  "question": "What is the largest species of shark?",
  "answer": "Whale shark",
  "difficulty": "easy",
  "explanation": "The whale shark can grow up to 40 feet long.",
  "tags": ["ocean", "shark", "size"]
}
```

#### Get Questions by Category
```bash
GET /questions/category/marine
```

Response:
```json
{
  "questions": [...],
  "count": 15,
  "category": "marine"
}
```

## 🌐 Web Interface

The included web interface (`web/index.html`) provides:

- **Question Creation Form**: Easy-to-use form for adding new questions
- **Question Library**: Display all questions with filtering options
- **Category & Difficulty Filters**: Sort and filter questions
- **Real-time API Status**: Monitor API connectivity
- **Responsive Design**: Works on desktop and mobile devices

## 🔧 Configuration

### Environment Variables

The Lambda function uses these environment variables:
- `TABLE_NAME`: DynamoDB table name
- `REGION`: AWS region

### CORS Configuration

API Gateway is configured with CORS enabled for:
- All origins (`*`)
- All HTTP methods
- Common headers

## 📊 Monitoring & Logging

- **CloudWatch Logs**: Lambda function execution logs
- **DynamoDB Metrics**: Table performance and usage metrics
- **API Gateway Metrics**: Request/response statistics

## 🚨 Security Considerations

- **IAM Roles**: Least privilege access for Lambda
- **API Gateway**: No authentication (add as needed for production)
- **DynamoDB**: Encryption at rest enabled
- **CORS**: Configured for development (restrict for production)

## 🧪 Testing

### Local Testing
```bash
# Test the web interface locally
cd web
python3 -m http.server 8000
# Open http://localhost:8000
```

### API Testing
```bash
# Test with curl
curl -X GET "https://your-api-url/questions"
curl -X POST "https://your-api-url/questions" \
  -H "Content-Type: application/json" \
  -d '{"category":"marine","question":"Test?","answer":"Test!"}'
```

### Python Testing
```bash
# Install test dependencies
pip install pytest pytest-cov

# Run tests
pytest

# Run with coverage
pytest --cov=.
```

## 📈 Scaling

- **DynamoDB**: Auto-scaling with on-demand billing
- **Lambda**: Automatic scaling based on request volume
- **API Gateway**: Handles high traffic automatically

## 🗑️ Cleanup

To remove all resources:
```bash
cdk destroy
```

**Warning**: This will delete the DynamoDB table and all data!

## 🔄 Updates & Maintenance

### Update Lambda Code
```bash
cd lambda/animal-questions
pip install -r requirements.txt -t .  # if dependencies changed
cd ../..
cdk deploy
```

### Update Infrastructure
```bash
# Modify oceanoverland_data_stack.py
cdk deploy
```

## 📝 Sample Data

Here are some example questions to get you started:

```json
{
  "category": "marine",
  "question": "What is the fastest swimming fish in the ocean?",
  "answer": "Sailfish",
  "difficulty": "medium",
  "explanation": "Sailfish can reach speeds of up to 68 mph (110 km/h).",
  "tags": ["ocean", "fish", "speed", "marine"]
}
```

```json
{
  "category": "terrestrial",
  "question": "How many hearts does an octopus have?",
  "answer": "Three",
  "difficulty": "hard",
  "explanation": "Octopuses have three hearts: two pump blood to the gills, one to the rest of the body.",
  "tags": ["octopus", "hearts", "anatomy", "marine"]
}
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly with pytest
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🆘 Support

For issues or questions:
1. Check the CloudWatch logs
2. Verify API Gateway configuration
3. Test DynamoDB table access
4. Review IAM permissions

## 🔮 Future Enhancements

- [ ] User authentication and authorization
- [ ] Question approval workflow
- [ ] Advanced search and filtering
- [ ] Question analytics and reporting
- [ ] Mobile app integration
- [ ] Question import/export functionality
- [ ] Multi-language support
- [ ] Question difficulty algorithms
- [ ] Integration with oceanoverland.com CMS
- [ ] **Python-based admin CLI tools**
- [ ] **Automated testing with pytest**
- [ ] **CI/CD pipeline with GitHub Actions**

