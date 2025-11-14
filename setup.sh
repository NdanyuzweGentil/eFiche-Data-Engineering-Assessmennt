#!/bin/bash
# Quick Setup Script for Linux/Mac

echo "============================================================"
echo "eFiche Data Engineering Assessment - Quick Setup"
echo "============================================================"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "Error: Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "Error: Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Start PostgreSQL
echo ""
echo "Step 1: Starting PostgreSQL container..."
docker-compose up -d postgres

# Wait for database to be ready
echo "Waiting for database to be ready..."
sleep 10

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.11+ first."
    exit 1
fi

# Create virtual environment
echo ""
echo "Step 2: Setting up Python environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install -q -r scripts/requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo ""
    echo "Step 3: Creating .env file..."
    cp env.example .env
    echo ".env file created with default values"
fi

# Generate synthetic data
echo ""
echo "Step 4: Generating synthetic data..."
python scripts/generate_synthetic_data.py

# Populate data warehouse
echo ""
echo "Step 5: Populating data warehouse..."
python dwh/populate_dwh.py

# Run tests
echo ""
echo "Step 6: Running tests..."
python scripts/setup_and_test.py

echo ""
echo "============================================================"
echo "Setup complete!"
echo "============================================================"
echo ""
echo "Next steps:"
echo "1. Review the README.md for detailed documentation"
echo "2. Run analytics queries: psql -U postgres -d efiche -f dwh/analytics_queries.sql"
echo "3. Generate visualizations: python scripts/visualization.py"
echo "4. Run ETL pipeline: python pipeline/run_pipeline_once.py"
echo ""

