"""
Populate Data Warehouse from Source Tables
Part 3: Data Warehouse & Analytics Layer
"""

import psycopg2
from psycopg2.extras import execute_batch
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables
try:
    from dotenv import load_dotenv
    # Load from project root (parent of dwh directory)
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    load_dotenv(os.path.join(project_root, '.env'))
except ImportError:
    pass  # python-dotenv is optional


def get_db_connection():
    """Get database connection"""
    # Get values from environment, with explicit type conversion for port
    host = os.getenv('DB_HOST', 'localhost')
    port_str = os.getenv('DB_PORT', '5433')  # Default to 5433 since Docker uses that
    port = int(port_str) if port_str.isdigit() else 5433
    database = os.getenv('DB_NAME', 'efiche')
    user = os.getenv('DB_USER', 'postgres')
    password = os.getenv('DB_PASSWORD', 'postgres')
    
    # Connection info (useful for troubleshooting)
    print(f"Connecting to: {host}:{port}, database: {database}, user: {user}")
    
    return psycopg2.connect(
        host=host,
        port=port,
        database=database,
        user=user,
        password=password
    )


def populate_dim_patient(conn):
    """Populate patient dimension"""
    print("Populating dim_patient...")
    cur = conn.cursor()
    
    cur.execute("""
        INSERT INTO dim_patient (
            patient_id, age, age_group, sex, location,
            first_encounter_date, last_encounter_date, total_encounters
        )
        SELECT 
            p.patient_id,
            p.age,
            CASE 
                WHEN p.age < 19 THEN '0-18'
                WHEN p.age < 36 THEN '19-35'
                WHEN p.age < 51 THEN '36-50'
                WHEN p.age < 66 THEN '51-65'
                ELSE '65+'
            END AS age_group,
            p.sex,
            p.location,
            MIN(e.encounter_date) AS first_encounter_date,
            MAX(e.encounter_date) AS last_encounter_date,
            COUNT(DISTINCT e.encounter_id) AS total_encounters
        FROM patients p
        LEFT JOIN encounters e ON p.patient_id = e.patient_id
        GROUP BY p.patient_id, p.age, p.sex, p.location
        ON CONFLICT DO NOTHING
    """)
    
    conn.commit()
    cur.close()
    print("dim_patient populated")


def populate_dim_procedure(conn):
    """Populate procedure dimension"""
    print("Populating dim_procedure...")
    cur = conn.cursor()
    
    cur.execute("""
        INSERT INTO dim_procedure (
            procedure_id, modality, projection, procedure_type
        )
        SELECT DISTINCT
            procedure_id,
            modality,
            projection,
            procedure_type
        FROM procedures
        ON CONFLICT DO NOTHING
    """)
    
    conn.commit()
    cur.close()
    print("dim_procedure populated")


def populate_dim_diagnosis(conn):
    """Populate diagnosis dimension"""
    print("Populating dim_diagnosis...")
    cur = conn.cursor()
    
    cur.execute("""
        INSERT INTO dim_diagnosis (
            diagnosis_id, code, description, category
        )
        SELECT 
            diagnosis_id,
            code,
            description,
            category
        FROM diagnoses
        ON CONFLICT DO NOTHING
    """)
    
    conn.commit()
    cur.close()
    print("dim_diagnosis populated")


def populate_fact_encounters(conn):
    """Populate fact_encounters"""
    print("Populating fact_encounters...")
    cur = conn.cursor()
    
    # Clear existing fact data
    cur.execute("TRUNCATE TABLE fact_encounters")
    
    # Insert fact records
    # Note: This creates one fact row per encounter-diagnosis-procedure combination
    # For simplicity, we'll create one row per encounter with aggregated metrics
    
    cur.execute("""
        INSERT INTO fact_encounters (
            encounter_id,
            patient_key,
            procedure_key,
            diagnosis_key,
            date_key,
            facility_id,
            encounter_type,
            has_report,
            report_count,
            procedure_count,
            diagnosis_count
        )
        SELECT 
            e.encounter_id,
            dp.patient_key,
            dpr.procedure_key,
            ddi.diagnosis_key,
            dt.date_key,
            e.facility_id,
            e.encounter_type,
            CASE WHEN r.report_id IS NOT NULL THEN TRUE ELSE FALSE END AS has_report,
            COALESCE(report_stats.report_count, 0) AS report_count,
            COALESCE(proc_stats.procedure_count, 0) AS procedure_count,
            COALESCE(diag_stats.diagnosis_count, 0) AS diagnosis_count
        FROM encounters e
        INNER JOIN dim_patient dp ON e.patient_id = dp.patient_id
        INNER JOIN dim_time dt ON dt.full_date = e.encounter_date
        LEFT JOIN (
            SELECT encounter_id, MIN(procedure_id) as first_procedure_id
            FROM procedures
            GROUP BY encounter_id
        ) first_proc ON e.encounter_id = first_proc.encounter_id
        LEFT JOIN dim_procedure dpr ON first_proc.first_procedure_id = dpr.procedure_id
        LEFT JOIN (
            SELECT encounter_id, MIN(diagnosis_id) as primary_diagnosis_id
            FROM encounter_diagnoses
            WHERE primary_diagnosis = TRUE
            GROUP BY encounter_id
        ) primary_diag ON e.encounter_id = primary_diag.encounter_id
        LEFT JOIN dim_diagnosis ddi ON primary_diag.primary_diagnosis_id = ddi.diagnosis_id
        LEFT JOIN reports r ON e.encounter_id = r.encounter_id
        LEFT JOIN (
            SELECT encounter_id, COUNT(*) as report_count
            FROM reports
            GROUP BY encounter_id
        ) report_stats ON e.encounter_id = report_stats.encounter_id
        LEFT JOIN (
            SELECT encounter_id, COUNT(*) as procedure_count
            FROM procedures
            GROUP BY encounter_id
        ) proc_stats ON e.encounter_id = proc_stats.encounter_id
        LEFT JOIN (
            SELECT encounter_id, COUNT(*) as diagnosis_count
            FROM encounter_diagnoses
            GROUP BY encounter_id
        ) diag_stats ON e.encounter_id = diag_stats.encounter_id
        ON CONFLICT DO NOTHING
    """)
    
    conn.commit()
    cur.close()
    print("fact_encounters populated")


def main():
    """Main function to populate all DWH tables"""
    print("=" * 60)
    print("Populating Data Warehouse")
    print("=" * 60)
    
    try:
        conn = get_db_connection()
        print("Connected to database")
        
        populate_dim_patient(conn)
        populate_dim_procedure(conn)
        populate_dim_diagnosis(conn)
        populate_fact_encounters(conn)
        
        # Print summary
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM dim_patient")
        print(f"dim_patient: {cur.fetchone()[0]} rows")
        cur.execute("SELECT COUNT(*) FROM dim_procedure")
        print(f"dim_procedure: {cur.fetchone()[0]} rows")
        cur.execute("SELECT COUNT(*) FROM dim_diagnosis")
        print(f"dim_diagnosis: {cur.fetchone()[0]} rows")
        cur.execute("SELECT COUNT(*) FROM fact_encounters")
        print(f"fact_encounters: {cur.fetchone()[0]} rows")
        cur.close()
        
        conn.close()
        print("\nData warehouse population completed!")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

