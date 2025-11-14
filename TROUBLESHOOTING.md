# Troubleshooting Guide

## Docker Desktop Not Running

### Error Message
```
unable to get image 'postgres:15-alpine': error during connect: Get "http://%2F%2F.%2Fpipe%2FdockerDesktopLinuxEngine/v1.51/images/postgres:15-alpine/json": open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.
```

### Solution

**Step 1: Check if Docker Desktop is Running**

1. Look for Docker Desktop icon in the system tray (bottom-right corner)
2. If you see a Docker icon, right-click it and select "Open Docker Desktop"
3. If you don't see the icon, Docker Desktop is not running

**Step 2: Start Docker Desktop**

1. Open Docker Desktop from the Start menu
2. Wait for Docker Desktop to fully start (you'll see "Docker Desktop is running" in the system tray)
3. This may take 1-2 minutes on first startup

**Step 3: Verify Docker is Running**

Open PowerShell and run:
```powershell
docker ps
```

**Expected**: Should show container list (may be empty) without errors

If you get an error, Docker Desktop is still starting. Wait a bit longer and try again.

**Step 4: Try Starting PostgreSQL Again**

```powershell
docker-compose up -d postgres
```

---

## Alternative: Use Local PostgreSQL (Without Docker)

If Docker Desktop is not available or you prefer not to use it:

### Option 1: Install PostgreSQL Locally

1. **Download PostgreSQL:**
   - Go to https://www.postgresql.org/download/windows/
   - Download and install PostgreSQL 15 or later
   - Remember the password you set for the `postgres` user

2. **Create Database:**
   ```powershell
   # Open Command Prompt or PowerShell
   psql -U postgres
   # Enter your password when prompted
   ```
   
   Then in psql:
   ```sql
   CREATE DATABASE efiche;
   \q
   ```

3. **Run Schema Scripts:**
   ```powershell
   psql -U postgres -d efiche -f schema/ddl.sql
   psql -U postgres -d efiche -f dwh/dwh_schema.sql
   ```

4. **Update .env File:**
   ```env
   DB_HOST=localhost
   DB_PORT=5433
   DB_NAME=efiche
   DB_USER=postgres
   DB_PASSWORD=your_postgres_password_here
   ```

5. **Continue with Python Setup:**
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   pip install -r scripts/requirements.txt
   python scripts/generate_synthetic_data.py
   ```

### Option 2: Use PostgreSQL in WSL2 (Windows Subsystem for Linux)

If you have WSL2 installed:

```bash
# In WSL2 terminal
sudo apt update
sudo apt install postgresql postgresql-contrib

# Start PostgreSQL
sudo service postgresql start

# Create database
sudo -u postgres createdb efiche

# Run schema
sudo -u postgres psql -d efiche -f schema/ddl.sql
```

---

## Common Docker Issues

### Issue: "Docker daemon is not running"

**Solution:**
1. Open Docker Desktop
2. Wait for it to fully start
3. Check system tray for Docker icon
4. Try `docker ps` command to verify

### Issue: "Port 5433 is already in use"

**Solution:**
1. Check what's using the port:
   ```powershell
   netstat -ano | findstr :5433
   ```
2. Either:
   - Stop the other PostgreSQL instance
   - Or change the port in docker-compose.yml:
     ```yaml
     ports:
       - "5433:5432"  # Use 5433 instead
     ```
   - Update .env file: `DB_PORT=5433`

### Issue: "Permission denied" errors

**Solution:**
1. Ensure Docker Desktop is running with administrator privileges
2. Or run PowerShell as Administrator

### Issue: Docker Desktop won't start

**Solutions:**
1. Restart your computer
2. Check Windows features:
   - Enable "Virtual Machine Platform"
   - Enable "Windows Subsystem for Linux"
   - Enable "Hyper-V" (if available)
3. Update Docker Desktop to the latest version
4. Check Docker Desktop logs:
   - Open Docker Desktop
   - Go to Settings > Troubleshoot
   - Click "Restart Docker Desktop"

---

## Verification Steps

After fixing Docker issues, verify everything works:

```powershell
# 1. Check Docker is running
docker ps

# 2. Start PostgreSQL
docker-compose up -d postgres

# 3. Wait 10 seconds, then check container
docker-compose ps

# 4. Test database connection
docker exec -it efiche_postgres psql -U postgres -d efiche -c "SELECT version();"
```

**Expected Output:**
- `docker ps`: Shows running containers
- `docker-compose ps`: Shows `efiche_postgres` as "Up"
- Last command: Shows PostgreSQL version

---

## Still Having Issues?

1. **Check Docker Desktop Version:**
   ```powershell
   docker --version
   docker-compose --version
   ```
   Update to latest versions if needed.

2. **Check System Requirements:**
   - Windows 10 64-bit: Pro, Enterprise, or Education (Build 19041 or higher)
   - OR Windows 11 64-bit
   - WSL 2 feature enabled
   - Virtualization enabled in BIOS

3. **Restart Everything:**
   ```powershell
   # Stop all containers
   docker-compose down
   
   # Restart Docker Desktop
   # (Right-click Docker icon > Restart Docker Desktop)
   
   # Try again
   docker-compose up -d postgres
   ```

4. **Use Local PostgreSQL Instead:**
   - Follow "Alternative: Use Local PostgreSQL" section above
   - This doesn't require Docker at all

---

## Quick Reference

**Docker Commands:**
```powershell
# Start PostgreSQL
docker-compose up -d postgres

# Stop PostgreSQL
docker-compose down

# View logs
docker-compose logs postgres

# Check status
docker-compose ps

# Access database
docker exec -it efiche_postgres psql -U postgres -d efiche
```

**Local PostgreSQL Commands:**
```powershell
# Connect to database
psql -U postgres -d efiche

# Run SQL file
psql -U postgres -d efiche -f schema/ddl.sql
```

