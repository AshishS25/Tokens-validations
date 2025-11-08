# Token Metrics Validation

A comprehensive system for comparing token counting metrics across different AI providers (Ollama, Together.ai) with Langfuse observability integration.

## Overview

This project helps you validate and compare token counting accuracy across:
- **Ollama** (local llama2:7b) - Ground Truth
- **Together.ai** (hosted llama2:7b) - Comparison
- **Langfuse** - Observability and tracking

The system generates ~600-word responses and analyzes token count deviations to determine if providers report higher or lower token counts than the ground truth.

## Features

- ✅ Direct token comparison between Ollama and Together.ai
- ✅ Automatic Langfuse tracking and observability
- ✅ Statistical analysis of token deviations
- ✅ Comprehensive visualizations and plots
- ✅ CSV export for further analysis
- ✅ Support for multiple test runs
- ✅ Ground truth validation using local Ollama

## Prerequisites

### 1. Ollama Setup

Install and run Ollama locally:

```bash
# Install Ollama (see https://ollama.ai)
# For macOS/Linux:
curl https://ollama.ai/install.sh | sh

# Pull the llama2:7b model
ollama pull llama2:7b

# Start Ollama server (if not already running)
ollama serve
```

### 2. Together.ai API Key

Sign up at [Together.ai](https://api.together.xyz) and get your API key.

### 3. Langfuse Setup (Optional)

If you want observability tracking:
1. Sign up at [Langfuse](https://langfuse.com)
2. Create a project and get your public/secret keys

## Installation

1. Clone this repository:
```bash
git clone https://github.com/AshishS25/Tokens-validations.git
cd Tokens-validations
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env and add your API keys
```

## Usage

### Quick Start

Run a single comparison test:

```bash
python compare_tokens.py
```

### Run Multiple Tests

For better statistical analysis, run multiple tests:

```bash
python compare_tokens.py --runs 5
```

### Custom Prompt

Use your own prompt:

```bash
python compare_tokens.py --prompt "Write a detailed analysis of quantum computing in 600 words."
```

### Disable Langfuse Tracking

If you don't want Langfuse tracking:

```bash
python compare_tokens.py --no-langfuse
```

### All Options

```bash
python compare_tokens.py \
  --prompt "Your custom prompt" \
  --runs 10 \
  --output-dir custom_results \
  --no-langfuse
```

## Analyzing Results

### 1. Statistical Analysis

Analyze all results and generate statistics:

```bash
python analyze_results.py
```

Export to CSV for Excel/spreadsheet analysis:

```bash
python analyze_results.py --export-csv
```

### 2. Visualizations

Generate all visualization plots:

```bash
python visualize_deviations.py
```

This creates four plots:
- **Token Comparison**: Side-by-side bar charts of token counts
- **Deviation Trends**: Line plots showing deviations over multiple runs
- **Distribution**: Histograms of deviation percentages
- **Word Count vs Tokens**: Correlation scatter plots

Plots are saved to the `plots/` directory by default.

## Output Structure

```
Tokens-validations/
├── results/                    # JSON results files
│   ├── run_1.json
│   ├── run_2.json
│   ├── comparison_results_TIMESTAMP.json
│   ├── analysis_summary.json
│   └── metrics_export.csv
├── plots/                      # Visualization plots
│   ├── token_comparison.png
│   ├── deviation_trends.png
│   ├── deviation_distribution.png
│   └── word_count_vs_tokens.png
└── ...
```

## Understanding Results

### Metrics Tracked

For each test run, the following metrics are collected:

- **Prompt Tokens**: Number of tokens in the input prompt
- **Completion Tokens**: Number of tokens in the generated response
- **Total Tokens**: Sum of prompt + completion tokens
- **Word Count**: Number of words in the generated response

### Deviation Analysis

The system calculates:
- **Absolute Difference**: `Together.ai tokens - Ollama tokens`
- **Percentage Difference**: `(Difference / Ollama tokens) × 100`
- **Higher/Lower Flag**: Whether Together.ai reports more or fewer tokens

### Example Output

```
DEVIATION ANALYSIS
============================================================

prompt_tokens:
  Ground Truth (Ollama): 150
  Together.ai: 155
  Difference: +5 (+3.33%)
  ⚠️  Together.ai reports HIGHER token count

completion_tokens:
  Ground Truth (Ollama): 620
  Together.ai: 635
  Difference: +15 (+2.42%)
  ⚠️  Together.ai reports HIGHER token count

total_tokens:
  Ground Truth (Ollama): 770
  Together.ai: 790
  Difference: +20 (+2.60%)
  ⚠️  Together.ai reports HIGHER token count
```

## Individual Scripts

### ollama_client.py

Client for interacting with local Ollama API:

```python
from ollama_client import OllamaClient

client = OllamaClient()
result = client.generate("Write about AI")
print(result['metrics'])
```

### together_client.py

Client for Together.ai API:

```python
from together_client import TogetherClient

client = TogetherClient(api_key="your_key")
result = client.generate("Write about AI")
print(result['metrics'])
```

### langfuse_tracker.py

Langfuse observability integration:

```python
from langfuse_tracker import LangfuseTracker

tracker = LangfuseTracker()
trace_id = tracker.track_generation(
    provider="ollama",
    model="llama2:7b",
    prompt="Test",
    response="Response",
    metrics={"prompt_tokens": 10, "completion_tokens": 50}
)
```

## Key Findings

Based on testing, you can determine:

1. **Are Together.ai metrics higher than ground truth?**
   - Check the deviation analysis in results
   - Look for consistent positive percentage differences

2. **Deviation patterns in Langfuse**
   - View traces in Langfuse dashboard
   - Compare token counts across multiple runs

3. **Statistical significance**
   - Use the analysis script to get mean, median, std dev
   - Multiple runs help establish patterns

## Troubleshooting

### Ollama Connection Error

```
Error: Ollama is not running or llama2:7b model is not available
```

**Solution**: Ensure Ollama is running and model is pulled:
```bash
ollama serve
ollama pull llama2:7b
```

### Together.ai API Error

```
Error: Together.ai API key required
```

**Solution**: Set your API key in `.env`:
```
TOGETHER_API_KEY=your_actual_key_here
```

### Langfuse Not Available

```
Warning: Langfuse not initialized
```

**Solution**: Either set Langfuse credentials in `.env` or disable with `--no-langfuse`

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

MIT License - See LICENSE file for details

## Support

For issues and questions:
- Open an issue on GitHub
- Check the troubleshooting section above
- Review the example outputs in `results/` directory

## Acknowledgments

- Ollama for local LLM inference
- Together.ai for hosted LLM API
- Langfuse for observability platform
