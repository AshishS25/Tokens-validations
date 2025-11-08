#!/bin/bash

# Setup script for Token Metrics Validation

echo "=========================================="
echo "Token Metrics Validation - Setup"
echo "=========================================="

# Check Python version
python3 --version > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "❌ Python 3 is required but not found."
    echo "Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python 3 found"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

if [ $? -ne 0 ]; then
    echo "❌ Failed to create virtual environment."
    exit 1
fi

echo "✓ Virtual environment created"

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies."
    exit 1
fi

echo "✓ Dependencies installed"

# Create .env from example if it doesn't exist
if [ ! -f ".env" ]; then
    echo ""
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✓ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and add your API keys:"
    echo "   - TOGETHER_API_KEY (required)"
    echo "   - LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY (optional)"
else
    echo ""
    echo "✓ .env file already exists"
fi

# Make scripts executable
chmod +x run_full_analysis.sh

echo ""
echo "=========================================="
echo "✅ Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "  1. Edit .env file and add your API keys"
echo "  2. Ensure Ollama is running: ollama serve"
echo "  3. Ensure llama2:7b is installed: ollama pull llama2:7b"
echo "  4. Run a test: python compare_tokens.py --runs 1"
echo "  5. Or run full analysis: ./run_full_analysis.sh 5"
echo ""
