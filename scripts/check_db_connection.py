"""
Quick script to check database connection and help troubleshoot
"""

import os
import sys

def check_env_file():
    """Check if .env file exists and show its contents"""
    env_path = '.env'
    if os.path.exists(env_path):
        print("✓ .env file exists")
        print("\nCurrent .env contents:")
        print("-" * 60)
        with open(env_path, 'r') as f:
            for line in f:
                if 'PASSWORD' in line.upper():
                    # Mask password for security
                    parts = line.split('=')
                    if len(parts) == 2:
                        print(f"{parts[0]}=***")
                    else:
                        print(line.strip())
                else:
                    print(line.strip())
        print("-" * 60)
        return True
    else:
        print("✗ .env file does not exist")
        return False

def test_connection():
    """Test database connection"""
    try:
        import psycopg2
        
        host = os.getenv('DB_HOST', 'localhost')
        port = os.getenv('DB_PORT', '5433')
        database = os.getenv('DB_NAME', 'efiche')
        user = os.getenv('DB_USER', 'postgres')
        password = os.getenv('DB_PASSWORD', 'postgres')
        
        print("\nAttempting to connect with:")
        print(f"  Host: {host}")
        print(f"  Port: {port}")
        print(f"  Database: {database}")
        print(f"  User: {user}")
        print(f"  Password: {'***' if password else '(not set)'}")
        print()
        
        conn = psycopg2.connect(
            host=host,
            port=port,
            database=database,
            user=user,
            password=password
        )
        
        cur = conn.cursor()
        cur.execute("SELECT version();")
        version = cur.fetchone()[0]
        print("✓ Connection successful!")
        print(f"  PostgreSQL version: {version[:50]}...")
        
        cur.close()
        conn.close()
        return True
        
    except psycopg2.OperationalError as e:
        print(f"✗ Connection failed: {e}")
        return False
    except ImportError:
        print("✗ psycopg2 not installed. Run: pip install psycopg2-binary")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def check_docker():
    """Check if Docker container is running"""
    import subprocess
    try:
        result = subprocess.run(
            ['docker', 'ps', '--filter', 'name=efiche_postgres', '--format', '{{.Names}}'],
            capture_output=True,
            text=True,
            timeout=5
        )
        if 'efiche_postgres' in result.stdout:
            print("✓ Docker container 'efiche_postgres' is running")
            return True
        else:
            print("✗ Docker container 'efiche_postgres' is not running")
            print("  Try: docker-compose up -d postgres")
            return False
    except FileNotFoundError:
        print("⚠ Docker not found (this is OK if using local PostgreSQL)")
        return None
    except Exception as e:
        print(f"⚠ Could not check Docker: {e}")
        return None

if __name__ == "__main__":
    print("=" * 60)
    print("Database Connection Troubleshooter")
    print("=" * 60)
    
    # Load .env file if it exists
    try:
        from dotenv import load_dotenv
        load_dotenv()
        print("✓ Loaded .env file (if it exists)")
    except ImportError:
        print("⚠ python-dotenv not installed (optional)")
    except Exception as e:
        print(f"⚠ Could not load .env: {e}")
    
    print()
    check_env_file()
    print()
    check_docker()
    print()
    test_connection()
    
    print("\n" + "=" * 60)
    print("Troubleshooting Tips:")
    print("=" * 60)
    print("1. If using Docker: Ensure container is running")
    print("   docker-compose up -d postgres")
    print()
    print("2. If using local PostgreSQL:")
    print("   - Check password matches your PostgreSQL installation")
    print("   - Default password is usually what you set during install")
    print()
    print("3. Create/update .env file with correct credentials:")
    print("   DB_HOST=localhost")
    print("   DB_PORT=5433")
    print("   DB_NAME=efiche")
    print("   DB_USER=postgres")
    print("   DB_PASSWORD=your_actual_password")
    print("=" * 60)

