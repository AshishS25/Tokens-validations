#!/bin/bash

# Full Analysis Pipeline Script
# Runs comparison, analysis, and visualization in one go

echo "=========================================="
echo "Token Metrics Validation - Full Analysis"
echo "=========================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run: python -m venv venv"
    exit 1
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check if dependencies are installed
python -c "import requests, langfuse, matplotlib" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi

# Parse arguments
RUNS=${1:-3}  # Default to 3 runs if not specified
NO_LANGFUSE=${2:-""}

echo ""
echo "Configuration:"
echo "  Number of runs: $RUNS"
echo "  Langfuse tracking: $([ -z "$NO_LANGFUSE" ] && echo "enabled" || echo "disabled")"
echo ""

# Step 1: Run comparison tests
echo "=========================================="
echo "Step 1: Running comparison tests..."
echo "=========================================="

if [ -z "$NO_LANGFUSE" ]; then
    python compare_tokens.py --runs $RUNS
else
    python compare_tokens.py --runs $RUNS --no-langfuse
fi

if [ $? -ne 0 ]; then
    echo "❌ Comparison failed. Please check your configuration."
    exit 1
fi

# Step 2: Analyze results
echo ""
echo "=========================================="
echo "Step 2: Analyzing results..."
echo "=========================================="

python analyze_results.py --export-csv

if [ $? -ne 0 ]; then
    echo "❌ Analysis failed."
    exit 1
fi

# Step 3: Generate visualizations
echo ""
echo "=========================================="
echo "Step 3: Generating visualizations..."
echo "=========================================="

python visualize_deviations.py

if [ $? -ne 0 ]; then
    echo "❌ Visualization failed."
    exit 1
fi

# Summary
echo ""
echo "=========================================="
echo "✅ Full Analysis Complete!"
echo "=========================================="
echo ""
echo "Results available in:"
echo "  📁 results/       - JSON and CSV data"
echo "  📊 plots/         - Visualization graphs"
echo ""
echo "Next steps:"
echo "  1. Review plots/ directory for visualizations"
echo "  2. Check results/analysis_summary.json for statistics"
echo "  3. Open results/metrics_export.csv in spreadsheet software"
if [ -z "$NO_LANGFUSE" ]; then
    echo "  4. View detailed traces in Langfuse dashboard"
fi
echo ""
