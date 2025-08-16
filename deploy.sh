#!/bin/bash

# OceanOverland Animal Questions - Python CDK Deployment Script
# This script automates the deployment of the infrastructure

set -e  # Exit on any error

echo "🐾 OceanOverland Animal Questions - Python CDK Deployment Script"
echo "=============================================================="
echo ""

# Check if AWS CLI is installed and configured
if ! command -v aws &> /dev/null; then
    echo "❌ AWS CLI is not installed. Please install it first."
    echo "   Visit: https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html"
    exit 1
fi

# Check if AWS credentials are configured
if ! aws sts get-caller-identity &> /dev/null; then
    echo "❌ AWS credentials are not configured. Please run 'aws configure' first."
    exit 1
fi

echo "✅ AWS CLI is configured"
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or later."
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d'.' -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d'.' -f2)

if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 8 ]); then
    echo "❌ Python version $PYTHON_VERSION is too old. Please install Python 3.8 or later."
    exit 1
fi

echo "✅ Python $PYTHON_VERSION is installed"
echo ""

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip3."
    exit 1
fi

echo "✅ pip3 is installed"
echo ""

# Check if CDK is installed
if ! command -v cdk &> /dev/null; then
    echo "❌ AWS CDK is not installed. Installing it now..."
    pip3 install aws-cdk
    echo "✅ AWS CDK installed"
else
    echo "✅ AWS CDK is installed"
fi
echo ""

# Create and activate virtual environment
echo "🐍 Setting up Python virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
source venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Install project dependencies
echo "📦 Installing project dependencies..."
pip install -r requirements.txt
echo "✅ Dependencies installed"
echo ""

# Install Lambda dependencies
echo "📦 Installing Lambda function dependencies..."
cd lambda/animal-questions
pip install -r requirements.txt -t .
cd ../..
echo "✅ Lambda dependencies installed"
echo ""

# Check if CDK is bootstrapped
echo "🔍 Checking CDK bootstrap status..."
if ! cdk list &> /dev/null; then
    echo "⚠️  CDK is not bootstrapped. Bootstrapping now..."
    echo "   This will create the necessary resources in your AWS account."
    echo "   You only need to do this once per AWS account/region."
    echo ""
    read -p "Continue with bootstrap? (y/N): " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        cdk bootstrap
        echo "✅ CDK bootstrapped successfully"
    else
        echo "❌ Deployment cancelled"
        exit 1
    fi
else
    echo "✅ CDK is already bootstrapped"
fi
echo ""

# Deploy the infrastructure
echo "🚀 Deploying infrastructure..."
echo "   This will create:"
echo "   - DynamoDB table for animal questions"
echo "   - Lambda function for CRUD operations"
echo "   - API Gateway for REST API"
echo "   - IAM roles and policies"
echo ""

read -p "Continue with deployment? (y/N): " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    cdk deploy --require-approval never
    echo ""
    echo "🎉 Deployment completed successfully!"
    echo ""
    
    # Get the outputs
    echo "📋 Deployment Outputs:"
    echo "======================"
    cdk list
    echo ""
    
    # Show the API URL
    echo "🔗 Next Steps:"
    echo "1. Update the web interface with your API Gateway URL"
    echo "2. Open web/index.html in your browser"
    echo "3. Replace 'YOUR_API_GATEWAY_URL' with the actual URL from the CDK output"
    echo ""
    echo "🌐 You can also test the API directly using the endpoints documented in README.md"
    
else
    echo "❌ Deployment cancelled"
    exit 1
fi

# Deactivate virtual environment
deactivate
echo ""
echo "✨ Deployment script completed!"
