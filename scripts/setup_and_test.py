"""
Setup and Test Script
Verifies the entire setup is working correctly
"""

import psycopg2
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def get_db_connection():
    """Get database connection"""
    return psycopg2.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        port=os.getenv('DB_PORT', '5433'),
        database=os.getenv('DB_NAME', 'efiche'),
        user=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD', 'postgres')
    )


def test_connection():
    """Test database connection"""
    print("Testing database connection...")
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT version();")
        version = cur.fetchone()[0]
        print(f"[OK] Connected to PostgreSQL: {version[:50]}...")
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"[ERROR] Connection failed: {e}")
        return False


def test_schema():
    """Test if schema tables exist"""
    print("\nTesting schema...")
    required_tables = [
        'patients', 'encounters', 'procedures', 'diagnoses', 
        'reports', 'facilities', 'encounter_diagnoses'
    ]
    
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        for table in required_tables:
            cur.execute(f"""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = '{table}'
                );
            """)
            exists = cur.fetchone()[0]
            if exists:
                cur.execute(f"SELECT COUNT(*) FROM {table};")
                count = cur.fetchone()[0]
                print(f"[OK] Table '{table}' exists ({count} rows)")
            else:
                print(f"[ERROR] Table '{table}' does not exist")
                return False
        
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"[ERROR] Schema test failed: {e}")
        return False


def test_dwh():
    """Test if data warehouse tables exist"""
    print("\nTesting data warehouse...")
    dwh_tables = [
        'dim_patient', 'dim_procedure', 'dim_diagnosis', 
        'dim_time', 'fact_encounters'
    ]
    
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        for table in dwh_tables:
            cur.execute(f"""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = '{table}'
                );
            """)
            exists = cur.fetchone()[0]
            if exists:
                cur.execute(f"SELECT COUNT(*) FROM {table};")
                count = cur.fetchone()[0]
                print(f"[OK] Table '{table}' exists ({count} rows)")
            else:
                print(f"[ERROR] Table '{table}' does not exist")
                return False
        
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"[ERROR] DWH test failed: {e}")
        return False


def test_data_counts():
    """Test data counts"""
    print("\nTesting data counts...")
    
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        queries = {
            'Patients': "SELECT COUNT(*) FROM patients",
            'Encounters': "SELECT COUNT(*) FROM encounters",
            'Procedures': "SELECT COUNT(*) FROM procedures",
            'Reports': "SELECT COUNT(*) FROM reports",
            'Fact Encounters': "SELECT COUNT(*) FROM fact_encounters"
        }
        
        for name, query in queries.items():
            try:
                cur.execute(query)
                count = cur.fetchone()[0]
                print(f"[OK] {name}: {count}")
            except Exception as e:
                print(f"[ERROR] {name}: Error - {e}")
        
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"[ERROR] Data count test failed: {e}")
        return False


def test_analytics():
    """Test analytics queries"""
    print("\nTesting analytics queries...")
    
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Test a simple analytics query
        cur.execute("""
            SELECT COUNT(*) 
            FROM fact_encounters fe
            INNER JOIN dim_time dt ON fe.date_key = dt.date_key
            WHERE dt.year = EXTRACT(YEAR FROM CURRENT_DATE)
        """)
        count = cur.fetchone()[0]
        print(f"[OK] Analytics query executed successfully (encounters this year: {count})")
        
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"[ERROR] Analytics test failed: {e}")
        return False


def main():
    """Run all tests"""
    print("=" * 60)
    print("eFiche Setup and Test Script")
    print("=" * 60)
    
    tests = [
        ("Database Connection", test_connection),
        ("Schema Tables", test_schema),
        ("Data Warehouse", test_dwh),
        ("Data Counts", test_data_counts),
        ("Analytics Queries", test_analytics),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"[ERROR] {name} test crashed: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    for name, result in results:
        status = "[OK] PASS" if result else "[ERROR] FAIL"
        print(f"{status}: {name}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n[OK] All tests passed! Setup is complete.")
    else:
        print("\n[ERROR] Some tests failed. Please check the errors above.")
        print("\nNext steps:")
        print("1. Ensure PostgreSQL is running")
        print("2. Run schema/ddl.sql to create tables")
        print("3. Run scripts/generate_synthetic_data.py to populate data")
        print("4. Run dwh/populate_dwh.py to populate data warehouse")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())

