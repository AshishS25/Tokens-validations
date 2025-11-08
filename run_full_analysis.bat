@echo off
REM Full Analysis Pipeline Script for Windows
REM Runs comparison, analysis, and visualization in one go

echo ==========================================
echo Token Metrics Validation - Full Analysis
echo ==========================================

REM Check if virtual environment exists
if not exist "venv\" (
    echo Virtual environment not found. Please run: python -m venv venv
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Check if dependencies are installed
python -c "import requests, langfuse, matplotlib" 2>nul
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
)

REM Parse arguments
set RUNS=%1
if "%RUNS%"=="" set RUNS=3

echo.
echo Configuration:
echo   Number of runs: %RUNS%
echo.

REM Step 1: Run comparison tests
echo ==========================================
echo Step 1: Running comparison tests...
echo ==========================================

python compare_tokens.py --runs %RUNS%

if errorlevel 1 (
    echo Comparison failed. Please check your configuration.
    exit /b 1
)

REM Step 2: Analyze results
echo.
echo ==========================================
echo Step 2: Analyzing results...
echo ==========================================

python analyze_results.py --export-csv

if errorlevel 1 (
    echo Analysis failed.
    exit /b 1
)

REM Step 3: Generate visualizations
echo.
echo ==========================================
echo Step 3: Generating visualizations...
echo ==========================================

python visualize_deviations.py

if errorlevel 1 (
    echo Visualization failed.
    exit /b 1
)

REM Summary
echo.
echo ==========================================
echo Full Analysis Complete!
echo ==========================================
echo.
echo Results available in:
echo   results\       - JSON and CSV data
echo   plots\         - Visualization graphs
echo.
echo Next steps:
echo   1. Review plots\ directory for visualizations
echo   2. Check results\analysis_summary.json for statistics
echo   3. Open results\metrics_export.csv in Excel
echo.

pause
