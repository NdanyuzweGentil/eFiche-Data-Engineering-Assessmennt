# eFiche Data Engineering Assessment

**Role:** Senior Data Engineer (Clinical Decision Support)

This repository contains a complete implementation of a data engineering solution for eFiche's EHR system, including data modeling, ETL pipelines, and analytics.

## 📋 Table of Contents

- [Overview](#overview)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Quick Start Guide](#quick-start-guide)
- [Detailed Setup Instructions](#detailed-setup-instructions)
- [Part 1: Data Modeling](#part-1-data-modeling)
- [Part 2: Data Pipeline](#part-2-data-pipeline)
- [Part 3: Data Warehouse](#part-3-data-warehouse)
- [Running the Project](#running-the-project)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)

## 🎯 Overview

This project implements:

1. **Data Modeling**: PostgreSQL schema for patient encounters, procedures, diagnoses, and reports
2. **ETL Pipeline**: Continuous ingestion from PadChest dataset (HuggingFace)
3. **Data Warehouse**: Star schema optimized for analytics
4. **Analytics**: Pre-built queries and visualizations

## 📁 Project Structure

```
.
├── schema/
│   ├── ddl.sql              # Main database schema
│   └── rationale.md         # Schema design rationale
├── scripts/
│   ├── generate_synthetic_data.py  # Synthetic data generation
│   ├── visualization.py           # Analytics visualizations
│   └── requirements.txt           # Python dependencies
├── pipeline/
│   ├── etl_pipeline.py      # Main ETL pipeline
│   ├── schedule_pipeline.py # Scheduled pipeline
│   └── run_pipeline_once.py # One-time pipeline run
├── dwh/
│   ├── dwh_schema.sql       # Data warehouse schema
│   ├── populate_dwh.py      # DWH population script
│   └── analytics_queries.sql # Analytics queries
├── docker-compose.yml        # Docker setup
├── Dockerfile               # Pipeline container
├── env.example              # Environment variables template
└── README.md                # This file
```

## 🔧 Prerequisites

Before starting, ensure you have:

- **Docker** and **Docker Compose** installed
- **Python 3.11+** (if running without Docker)
- **PostgreSQL 15+** (if not using Docker)
- **Git** for cloning the repository

### System Requirements

- **RAM**: Minimum 4GB (8GB recommended)
- **Disk Space**: ~5GB for database and dependencies
- **Internet**: Required for downloading datasets

## 🚀 Quick Start Guide

### Option 1: Docker (Recommended)

1. **Clone and navigate to the project:**

   ```bash
   cd "C:\Users\Gentil N\Documents\Gentil\Job Application\2025\Efiche Africa\Technical Assessment"
   ```

2. **Start PostgreSQL database:**

   ```bash
   docker-compose up -d postgres
   ```

3. **Wait for database to be ready** (about 10-15 seconds):

   ```bash
   docker-compose ps
   ```

4. **Set up Python environment:**

   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   pip install -r scripts/requirements.txt
   ```

5. **Create environment file:**

   ```bash
   copy env.example .env
   ```

6. **Generate synthetic data:**

   ```bash
   python scripts/generate_synthetic_data.py
   ```

7. **Populate data warehouse:**

   ```bash
   python dwh/populate_dwh.py
   ```

8. **Run analytics queries:**

   ```bash
   # Copy SQL file to container
   docker cp dwh/analytics_queries.sql efiche_postgres:/tmp/analytics_queries.sql

   # Run analytics queries
   docker exec efiche_postgres psql -U postgres -d efiche -f /tmp/analytics_queries.sql

   # Or use pgAdmin at http://localhost:5050
   ```

### Option 2: Local PostgreSQL

1. **Install PostgreSQL** and create database:

   ```sql
   CREATE DATABASE efiche;
   ```

2. **Run schema scripts:**

   ```bash
   psql -U postgres -d efiche -f schema/ddl.sql
   psql -U postgres -d efiche -f dwh/dwh_schema.sql
   ```

3. **Follow steps 4-8 from Option 1**

## 📖 Detailed Setup Instructions

### Step 1: Database Setup

#### Using Docker (Recommended)

```bash
# Start PostgreSQL container
docker-compose up -d postgres

# Check if it's running
docker-compose ps

# View logs
docker-compose logs postgres
```

The database will be available at:

- **Host**: `localhost`
- **Port**: `5433`
- **Database**: `efiche`
- **Username**: `postgres`
- **Password**: `postgres`

#### Using Local PostgreSQL

1. Install PostgreSQL from https://www.postgresql.org/download/
2. Create database:
   ```bash
   createdb efiche
   ```
3. Run schema:
   ```bash
   psql -U postgres -d efiche -f schema/ddl.sql
   psql -U postgres -d efiche -f dwh/dwh_schema.sql
   ```

### Step 2: Python Environment Setup

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r scripts/requirements.txt
```

### Step 3: Environment Configuration

```bash
# Copy example environment file
copy env.example .env  # Windows
# or
cp env.example .env    # Linux/Mac

# Edit .env file with your database credentials if needed
```

Default values (for Docker setup):

```
DB_HOST=localhost
DB_PORT=5433
DB_NAME=efiche
DB_USER=postgres
DB_PASSWORD=postgres
```

### Step 4: Generate Synthetic Data

```bash
python scripts/generate_synthetic_data.py
```

This will create:

- 50 facilities
- 5,000 patients
- ~15,000-25,000 encounters
- Procedures, reports, and diagnoses

**Expected output:**

```
============================================================
eFiche Synthetic Data Generation
============================================================
Connected to database successfully
Creating 50 facilities...
Created 50 facilities
Creating 5000 patients...
Created 5000 patients
Creating 15 diagnoses...
Created 15 diagnoses
Creating encounters and related data...
Inserting 15234 encounters...
Inserting 28456 procedures...
Inserting 12189 reports...
Completed creating encounters and related data

============================================================
Data Generation Summary
============================================================
Patients: 5000
Encounters: 15234
Procedures: 28456
Reports: 12189
============================================================
```

### Step 5: Populate Data Warehouse

```bash
python dwh/populate_dwh.py
```

This populates the star schema dimensions and fact tables.

**Expected output:**

```
============================================================
Populating Data Warehouse
============================================================
Connected to database
Populating dim_patient...
dim_patient populated
Populating dim_procedure...
dim_procedure populated
Populating dim_diagnosis...
dim_diagnosis populated
Populating fact_encounters...
fact_encounters populated
dim_patient: 5000 rows
dim_procedure: 28456 rows
dim_diagnosis: 15 rows
fact_encounters: 15234 rows

Data warehouse population completed!
```

### Step 6: Run ETL Pipeline (PadChest Dataset)

```bash
# Run pipeline once
python pipeline/run_pipeline_once.py

# Or schedule it (requires Prefect server)
prefect server start  # In one terminal
python pipeline/schedule_pipeline.py  # In another terminal
```

**Note**: The PadChest dataset download may take time on first run.

## 📊 Part 1: Data Modeling

### Schema Overview

The schema includes:

- **patients**: Demographics (age, sex, location)
- **encounters**: Patient visits to facilities
- **procedures**: Imaging studies and medical procedures
- **diagnoses**: Medical conditions (ICD codes)
- **reports**: Clinical reports with text/audio embedding support
- **facilities**: Healthcare facilities

### Key Features

- ✅ Foreign key relationships
- ✅ Optimized indexes for scalability
- ✅ Support for vector embeddings (text/audio)
- ✅ Audit timestamps
- ✅ Normalized design (3NF)

### View Schema

```bash
# Using psql
psql -U postgres -d efiche -c "\d+ patients"
psql -U postgres -d efiche -c "\d+ encounters"
```

Or use pgAdmin at `http://localhost:5050` (if using Docker).

### Design Rationale

See `schema/rationale.md` for detailed design decisions.

## 🔄 Part 2: Data Pipeline

### Pipeline Architecture

The ETL pipeline:

1. **Extract**: Fetches data from PadChest dataset (HuggingFace)
2. **Transform**: Maps to eFiche schema, handles data types
3. **Load**: Inserts into PostgreSQL with duplicate handling
4. **Track**: Logs ingestion metadata

### Incremental Loading

- Uses deterministic hashing for encounter IDs
- `ON CONFLICT DO NOTHING` for duplicate handling
- Tracks ingestion in `ingestion_log` table
- Can run periodically (every 6 hours by default)

### Running the Pipeline

```bash
# One-time run
python pipeline/run_pipeline_once.py

# With Prefect (scheduled)
prefect server start
python pipeline/schedule_pipeline.py
```

### Pipeline Logs

Check `ingestion_log` table:

```sql
SELECT * FROM ingestion_log ORDER BY ingestion_date DESC LIMIT 10;
```

## 📈 Part 3: Data Warehouse

### Star Schema

- **fact_encounters**: Central fact table
- **dim_patient**: Patient dimension with age groups
- **dim_procedure**: Procedure dimension
- **dim_diagnosis**: Diagnosis dimension
- **dim_time**: Time dimension for temporal analysis

### Analytics Queries

Run queries from `dwh/analytics_queries.sql`:

**Using Docker:**

```bash
# Copy SQL file to container
docker cp dwh/analytics_queries.sql efiche_postgres:/tmp/analytics_queries.sql

# Run analytics queries
docker exec efiche_postgres psql -U postgres -d efiche -f /tmp/analytics_queries.sql
```

**Using Local PostgreSQL:**

```bash
psql -U postgres -d efiche -f dwh/analytics_queries.sql
```

### Key Metrics

1. **Encounters per month**
2. **Most frequent diagnoses by age group**
3. **Average studies per patient**
4. **Top diagnosis clusters**
5. **Procedure modality distribution**

### Visualizations

Generate visualizations:

```bash
python scripts/visualization.py
```

Outputs saved to `visualizations/`:

- `encounters_per_month.png`
- `diagnoses_by_age_group.png`
- `modality_distribution.png`
- `patient_stats.png`

## 🧪 Testing

### Verify Database Connection

```python
python -c "import psycopg2; conn = psycopg2.connect(host='localhost', port=5433, database='efiche', user='postgres', password='postgres'); print('Connected!')"
```

### Check Data Counts

```sql
SELECT
    (SELECT COUNT(*) FROM patients) AS patients,
    (SELECT COUNT(*) FROM encounters) AS encounters,
    (SELECT COUNT(*) FROM procedures) AS procedures,
    (SELECT COUNT(*) FROM reports) AS reports,
    (SELECT COUNT(*) FROM fact_encounters) AS fact_encounters;
```

### Test Analytics Queries

**Using Docker:**

```bash
# Run a sample query
docker exec efiche_postgres psql -U postgres -d efiche -c "SELECT COUNT(*) FROM fact_encounters;"
```

**Using Local PostgreSQL:**

```bash
# Run a sample query
psql -U postgres -d efiche -c "SELECT COUNT(*) FROM fact_encounters;"
```

## 🔍 Troubleshooting

### Database Connection Issues

**Problem**: Cannot connect to database

**Solutions**:

1. Check if PostgreSQL is running:
   ```bash
   docker-compose ps
   ```
2. Verify credentials in `.env` file
3. Check firewall settings
4. Ensure port 5433 is not in use

### Pipeline Fails to Download Dataset

**Problem**: HuggingFace dataset download fails

**Solutions**:

1. Check internet connection
2. Install `datasets` library: `pip install datasets`
3. Try running with smaller `max_rows` parameter
4. Check HuggingFace API status

### Out of Memory

**Problem**: Script runs out of memory

**Solutions**:

1. Reduce `NUM_PATIENTS` in `generate_synthetic_data.py`
2. Reduce `max_rows` in pipeline
3. Use batch processing

### Missing Dependencies

**Problem**: Import errors

**Solutions**:

```bash
pip install -r scripts/requirements.txt --upgrade
```

### Docker Issues

**Problem**: Docker container won't start

**Solutions**:

1. Check Docker is running: `docker ps`
2. Check port conflicts: `netstat -an | findstr 5433`
3. Remove old containers: `docker-compose down -v`
4. Restart: `docker-compose up -d postgres`

## 📝 Additional Notes

### Performance Optimization

- Indexes are created automatically in `ddl.sql`
- Consider partitioning `encounters` table by date for very large datasets
- Use connection pooling for production

### Future Enhancements

- Add full-text search on reports
- Implement vector similarity search with pgvector
- Add data quality checks
- Implement change data capture (CDC)

### Database Access

**pgAdmin** (if using Docker):

- URL: http://localhost:5050
- Email: admin@efiche.com
- Password: admin

Add server:

- Host: `postgres` (from Docker network) or `localhost`
- Port: `5433`
- Database: `efiche`
- Username: `postgres`
- Password: `postgres`

## 📞 Support

For issues or questions:

1. Check this README
2. Review error logs
3. Verify all prerequisites are met
4. Check database connectivity

## ✅ Verification Checklist

Before submission, verify:

- [ ] Database schema created successfully
- [ ] Synthetic data generated (5,000+ patients)
- [ ] Data warehouse populated
- [ ] Analytics queries return results
- [ ] ETL pipeline can run (even if dataset download fails)
- [ ] Docker setup works (if using)
- [ ] All scripts execute without errors

## 🎓 Summary

This project demonstrates:

1. **Data Modeling**: Scalable, normalized schema with embedding support
2. **ETL Engineering**: Robust pipeline with error handling and incremental loading
3. **Data Warehousing**: Star schema optimized for analytics
4. **Analytics**: Pre-built queries and visualizations
5. **DevOps**: Docker setup for reproducibility

---

**Thank you for reviewing this assessment!**
