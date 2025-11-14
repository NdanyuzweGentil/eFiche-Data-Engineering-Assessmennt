@echo off
REM Installation script for Windows with better error handling

echo ============================================================
echo Installing Python Dependencies
echo ============================================================

echo.
echo Step 1: Upgrading pip...
python.exe -m pip install --upgrade pip

echo.
echo Step 2: Installing build tools (if needed)...
python.exe -m pip install --upgrade setuptools wheel

echo.
echo Step 3: Installing dependencies (this may take a few minutes)...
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

echo.
echo ============================================================
echo Installation complete!
echo ============================================================
echo.
echo Verifying installation...
python.exe -c "import psycopg2, pandas, numpy, faker, prefect; print('✓ All core packages installed successfully!')"

pause

