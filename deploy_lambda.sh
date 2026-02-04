#!/bin/bash
# AWS Lambda Deployment Script for WBC Ticket Monitor

set -e

echo "=================================="
echo "WBC Ticket Monitor - Lambda Deploy"
echo "=================================="
echo ""

# Check if DISCORD_WEBHOOK_URL is set
if [ -z "$DISCORD_WEBHOOK_URL" ]; then
    echo "⚠️  Warning: DISCORD_WEBHOOK_URL environment variable is not set"
    echo "   You'll need to set it in AWS Lambda console after deployment"
    echo ""
fi

# Clean up old package
echo "Cleaning up old deployment package..."
rm -rf lambda_package lambda_package.zip

# Create deployment directory
echo "Creating deployment package..."
mkdir -p lambda_package

# Copy source code
echo "Copying source code..."
cp -r src lambda_package/
cp lambda_function.py lambda_package/
cp config.yaml lambda_package/

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt -t lambda_package/ --quiet

# Create ZIP file
echo "Creating ZIP archive..."
cd lambda_package
zip -r ../lambda_package.zip . -q
cd ..

# Get package size
SIZE=$(du -h lambda_package.zip | cut -f1)
echo ""
echo "✓ Deployment package created: lambda_package.zip ($SIZE)"
echo ""
echo "Next steps:"
echo "1. Go to AWS Lambda Console: https://console.aws.amazon.com/lambda/"
echo "2. Create a new function (or update existing):"
echo "   - Name: wbc-ticket-monitor"
echo "   - Runtime: Python 3.11"
echo "   - Architecture: x86_64"
echo "3. Upload lambda_package.zip"
echo "4. Set handler to: lambda_function.lambda_handler"
echo "5. Add environment variable:"
echo "   - Key: DISCORD_WEBHOOK_URL"
echo "   - Value: <your webhook URL>"
echo "6. Configure:"
echo "   - Memory: 256 MB"
echo "   - Timeout: 1 minute"
echo "7. Add EventBridge trigger:"
echo "   - Schedule: rate(1 minute)"
echo ""
echo "For detailed instructions, see README.md"
echo ""
