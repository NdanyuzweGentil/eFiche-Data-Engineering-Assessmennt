@echo off
REM Quick Setup Script for Windows

echo ============================================================
echo eFiche Data Engineering Assessment - Quick Setup
echo ============================================================

REM Check if Docker is installed
where docker >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo Error: Docker is not installed. Please install Docker Desktop first.
    exit /b 1
)

REM Check if Docker Compose is installed
where docker-compose >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo Error: Docker Compose is not installed. Please install Docker Compose first.
    exit /b 1
)

REM Start PostgreSQL
echo.
echo Step 1: Starting PostgreSQL container...
docker-compose up -d postgres

REM Wait for database to be ready
echo Waiting for database to be ready...
timeout /t 10 /nobreak >nul

REM Check if Python is installed
where python >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo Error: Python is not installed. Please install Python 3.11+ first.
    exit /b 1
)

REM Create virtual environment
echo.
echo Step 2: Setting up Python environment...
if not exist "venv" (
    python -m venv venv
)

call venv\Scripts\activate.bat

REM Install dependencies
echo Installing Python dependencies...
pip install -q -r scripts/requirements.txt

REM Create .env file if it doesn't exist
if not exist ".env" (
    echo.
    echo Step 3: Creating .env file...
    copy env.example .env
    echo .env file created with default values
)

REM Generate synthetic data
echo.
echo Step 4: Generating synthetic data...
python scripts/generate_synthetic_data.py

REM Populate data warehouse
echo.
echo Step 5: Populating data warehouse...
python dwh/populate_dwh.py

REM Run tests
echo.
echo Step 6: Running tests...
python scripts/setup_and_test.py

echo.
echo ============================================================
echo Setup complete!
echo ============================================================
echo.
echo Next steps:
echo 1. Review the README.md for detailed documentation
echo 2. Run analytics queries: psql -U postgres -d efiche -f dwh/analytics_queries.sql
echo 3. Generate visualizations: python scripts/visualization.py
echo 4. Run ETL pipeline: python pipeline/run_pipeline_once.py
echo.

pause

