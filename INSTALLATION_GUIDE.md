# Installation Guide - Windows

## Issue: Package Installation Errors

If you're getting errors like "NumPy requires GCC >= 8.4" or build failures, this guide will help.

## Solution 1: Use Pre-built Wheels (Recommended)

The issue is that pip is trying to build packages from source. We'll use pre-built wheels instead.

### Step 1: Upgrade pip and build tools

```powershell
python.exe -m pip install --upgrade pip
python.exe -m pip install --upgrade setuptools wheel
```

### Step 2: Install packages one by one (using wheels)

```powershell
python.exe -m pip install psycopg2-binary
python.exe -m pip install faker
python.exe -m pip install numpy
python.exe -m pip install pandas
python.exe -m pip install datasets
python.exe -m pip install huggingface-hub
python.exe -m pip install prefect
python.exe -m pip install python-dotenv
python.exe -m pip install matplotlib
python.exe -m pip install seaborn
```

### Step 3: Verify installation

```powershell
python.exe -c "import psycopg2, pandas, numpy, faker, prefect; print('All packages installed!')"
```

---

## Solution 2: Use Automated Script

Run the provided installation script:

```powershell
.\scripts\install_requirements.bat
```

---

## Solution 3: Install with Specific Versions (If above fails)

If you still have issues, try installing specific versions that have Windows wheels:

```powershell
python.exe -m pip install --upgrade pip setuptools wheel

python.exe -m pip install psycopg2-binary==2.9.9
python.exe -m pip install faker==20.1.0
python.exe -m pip install "numpy<2.0"  # Use NumPy 1.x which has better Windows support
python.exe -m pip install "pandas<2.2"  # Use pandas 2.1.x
python.exe -m pip install datasets==2.16.1
python.exe -m pip install huggingface-hub==0.20.1
python.exe -m pip install prefect==2.14.21
python.exe -m pip install python-dotenv==1.0.0
python.exe -m pip install matplotlib==3.8.2
python.exe -m pip install seaborn==0.13.0
```

---

## Solution 4: Use Conda (Alternative)

If pip continues to fail, use Conda instead:

### Install Miniconda

1. Download from: https://docs.conda.io/en/latest/miniconda.html
2. Install Miniconda

### Create environment and install packages

```powershell
conda create -n efiche python=3.11
conda activate efiche
conda install -c conda-forge psycopg2 pandas numpy matplotlib seaborn
pip install faker datasets huggingface-hub prefect python-dotenv
```

---

## Common Issues and Fixes

### Issue: "ERROR: Could not find a version that satisfies the requirement"

**Fix:**

```powershell
python.exe -m pip install --upgrade pip
python.exe -m pip cache purge
```

### Issue: "NumPy requires GCC >= 8.4"

**Fix:** Install NumPy from pre-built wheel:

```powershell
python.exe -m pip install numpy --only-binary :all:
```

### Issue: "Microsoft Visual C++ 14.0 or greater is required"

**Fix:** Install Visual C++ Build Tools:

1. Download: https://visualstudio.microsoft.com/visual-cpp-build-tools/
2. Install "C++ build tools" workload
3. Restart and try again

### Issue: Packages install but import fails

**Fix:** Verify Python version compatibility:

```powershell
python --version
```

Should be Python 3.11 or 3.12. If using 3.13+, some packages may not be compatible yet.

---

## Minimal Installation (For Testing)

If you just want to test the database schema and skip the ETL pipeline:

```powershell
python.exe -m pip install psycopg2-binary faker
```

This installs only the essential packages for:

- Database connection (psycopg2-binary)
- Synthetic data generation (faker)

You can skip:

- pandas, numpy (only needed for ETL pipeline)
- datasets, huggingface-hub (only needed for PadChest ingestion)
- prefect (only needed for scheduled ETL)
- matplotlib, seaborn (only needed for visualizations)

---

## Verification

After installation, verify everything works:

```powershell
python.exe -c "import psycopg2; print('✓ psycopg2')"
python.exe -c "import pandas; print('✓ pandas')"
python.exe -c "import numpy; print('✓ numpy')"
python.exe -c "import faker; print('✓ faker')"
python.exe -c "import prefect; print('✓ prefect')"
```

All should print without errors.

---

## Next Steps

Once packages are installed:

1. **Generate synthetic data:**

   ```powershell
   python scripts/generate_synthetic_data.py
   ```

2. **Populate data warehouse:**

   ```powershell
   python dwh/populate_dwh.py
   ```

3. **Run tests:**
   ```powershell
   python scripts/setup_and_test.py
   ```

---

## Still Having Issues?

1. **Check Python version:**

   ```powershell
   python --version
   ```

   Should be 3.11 or 3.12

2. **Check pip version:**

   ```powershell
   pip --version
   ```

   Should be 24.0 or newer

3. **Try clean install:**

   ```powershell
   # Remove virtual environment
   deactivate
   rmdir /s venv

   # Create new one
   python -m venv venv
   venv\Scripts\activate

   # Upgrade pip first
   python.exe -m pip install --upgrade pip

   # Then install packages
   python.exe -m pip install psycopg2-binary faker pandas numpy datasets huggingface-hub prefect python-dotenv matplotlib seaborn
   ```

4. **Use pre-built wheels only:**
   ```powershell
   python.exe -m pip install --only-binary :all: -r scripts/requirements.txt
   ```
