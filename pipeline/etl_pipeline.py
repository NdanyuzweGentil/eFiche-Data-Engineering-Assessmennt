"""
ETL Pipeline for PadChest Dataset Ingestion
Part 2: Continuous Data Ingestion
"""

import os
import sys
import psycopg2
from psycopg2.extras import execute_batch, execute_values
import pandas as pd
from datetime import datetime
from prefect import flow, task, get_run_logger
import hashlib
from typing import List, Dict, Optional
import time

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datasets import load_dataset
import random


def get_db_connection():
    """Get database connection"""
    return psycopg2.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        port=os.getenv('DB_PORT', '5433'),
        database=os.getenv('DB_NAME', 'efiche'),
        user=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD', 'postgres')
    )


def generate_hash_id(text: str) -> str:
    """Generate a deterministic hash ID from text"""
    return hashlib.md5(text.encode()).hexdigest()[:16]


@task(name="extract_padchest_data")
def extract_padchest_data(batch_size: int = 1000, max_rows: int = 10000) -> pd.DataFrame:
    """
    Extract data from PadChest dataset on HuggingFace
    Returns a DataFrame with the dataset
    """
    logger = get_run_logger()
    logger.info(f"Loading PadChest dataset (max {max_rows} rows)...")
    
    try:
        # Load dataset from HuggingFace
        # Note: This may take some time on first run
        dataset = load_dataset("MedHK23/IMT-CXR", split="classification", streaming=True)
        
        rows = []
        count = 0
        
        for item in dataset:
            if count >= max_rows:
                break
            
            # Extract relevant fields
            row = {
                'image_id': str(item.get('image_id', '')),
                'age': item.get('age', None),
                'sex': item.get('sex', None),
                'study_date': item.get('study_date', None),
                'modality': item.get('modality', 'X-Ray'),
                'projection': item.get('projection', None),
                'report': item.get('report', ''),
                'labels': item.get('labels', []),
            }
            
            rows.append(row)
            count += 1
            
            if count % 1000 == 0:
                logger.info(f"Loaded {count} rows...")
        
        df = pd.DataFrame(rows)
        logger.info(f"Extracted {len(df)} rows from PadChest dataset")
        return df
        
    except Exception as e:
        logger.error(f"Error loading dataset: {e}")
        # Fallback: return empty DataFrame with expected structure
        logger.warning("Returning empty DataFrame due to error")
        return pd.DataFrame(columns=[
            'image_id', 'age', 'sex', 'study_date', 'modality', 
            'projection', 'report', 'labels'
        ])


@task(name="transform_padchest_data")
def transform_padchest_data(df: pd.DataFrame) -> Dict[str, List]:
    """
    Transform PadChest data to match eFiche schema
    Returns dictionary with transformed data for each table
    """
    logger = get_run_logger()
    logger.info("Transforming data to match eFiche schema...")
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Get existing patient IDs for random matching
    cur.execute("SELECT patient_id FROM patients ORDER BY RANDOM() LIMIT 1000")
    existing_patient_ids = [row[0] for row in cur.fetchall()]
    
    # Get facility IDs
    cur.execute("SELECT facility_id FROM facilities")
    facility_ids = [row[0] for row in cur.fetchall()]
    
    # Get or create diagnosis mappings
    diagnosis_map = {}
    cur.execute("SELECT diagnosis_id, code, description FROM diagnoses")
    for diag_id, code, desc in cur.fetchall():
        diagnosis_map[code.lower()] = diag_id
    
    cur.close()
    conn.close()
    
    # Transform data
    transformed = {
        'encounters': [],
        'procedures': [],
        'reports': [],
        'encounter_diagnoses': []
    }
    
    encounter_id_start = None
    
    for idx, row in df.iterrows():
        # Skip rows with missing critical data
        if pd.isna(row.get('image_id')) or not row.get('image_id'):
            continue
        
        # Generate deterministic encounter ID from image_id
        image_hash = generate_hash_id(str(row['image_id']))
        
        # Check if this encounter already exists
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT encounter_id FROM encounters WHERE encounter_id = %s",
            (int(image_hash, 16) % 2147483647,)
        )
        existing = cur.fetchone()
        cur.close()
        conn.close()
        
        if existing:
            # Skip duplicates
            continue
        
        # Match to existing patient (or create new one if needed)
        if existing_patient_ids:
            patient_id = random.choice(existing_patient_ids)
        else:
            # Create a new patient if none exist
            patient_id = None  # Will be handled in load step
        
        # Parse study date
        encounter_date = None
        if row.get('study_date'):
            try:
                if isinstance(row['study_date'], str):
                    encounter_date = pd.to_datetime(row['study_date']).date()
                else:
                    encounter_date = row['study_date']
            except:
                encounter_date = datetime.now().date()
        else:
            encounter_date = datetime.now().date()
        
        # Create encounter
        facility_id = random.choice(facility_ids) if facility_ids else 1
        encounter_id = int(image_hash, 16) % 2147483647  # PostgreSQL INTEGER max
        
        # Store encounter_id as first element for consistency
        transformed['encounters'].append((
            encounter_id,
            patient_id,
            facility_id,
            encounter_date,
            'Imaging Study'
        ))
        
        # Create procedure
        modality = str(row.get('modality', 'X-Ray'))[:100]
        projection = str(row.get('projection', ''))[:100] if row.get('projection') else None
        
        transformed['procedures'].append((
            encounter_id,
            modality,
            projection,
            'Diagnostic',
            datetime.combine(encounter_date, datetime.min.time())
        ))
        
        # Create report
        report_text = str(row.get('report', ''))
        if report_text and len(report_text) > 10:  # Only if meaningful content
            transformed['reports'].append((
                encounter_id,
                report_text[:50000],  # Limit text size
                'en',
                'radiology'
            ))
        
        # Map diagnoses from labels
        labels = row.get('labels', [])
        if isinstance(labels, list) and labels:
            for label in labels[:3]:  # Max 3 diagnoses per encounter
                label_lower = str(label).lower()
                # Try to find matching diagnosis
                diag_id = diagnosis_map.get(label_lower)
                if diag_id:
                    transformed['encounter_diagnoses'].append((
                        encounter_id,
                        diag_id,
                        False  # Not primary
                    ))
    
    logger.info(f"Transformed data: {len(transformed['encounters'])} encounters, "
                f"{len(transformed['procedures'])} procedures, "
                f"{len(transformed['reports'])} reports")
    
    return transformed


@task(name="load_to_database")
def load_to_database(transformed_data: Dict[str, List], handle_duplicates: bool = True):
    """
    Load transformed data into PostgreSQL
    Handles duplicates gracefully
    """
    logger = get_run_logger()
    logger.info("Loading data into database...")
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # Load encounters
        if transformed_data['encounters']:
            logger.info(f"Loading {len(transformed_data['encounters'])} encounters...")
            
            # First, ensure all patients exist (create if needed)
            encounter_id_map = {}  # Map original encounter_id to actual inserted encounter_id
            
            for enc in transformed_data['encounters']:
                encounter_id, patient_id, facility_id, encounter_date, encounter_type = enc
                
                if patient_id is None:
                    # Create a new patient
                    cur.execute(
                        "INSERT INTO patients (age, sex, location) VALUES (%s, %s, %s) RETURNING patient_id",
                        (random.randint(20, 80), random.choice(['M', 'F']), 'Unknown')
                    )
                    patient_id = cur.fetchone()[0]
                    conn.commit()
                
                # Insert encounter with duplicate handling
                try:
                    cur.execute(
                        """INSERT INTO encounters (encounter_id, patient_id, facility_id, encounter_date, encounter_type)
                           VALUES (%s, %s, %s, %s, %s)
                           ON CONFLICT (encounter_id) DO NOTHING
                           RETURNING encounter_id""",
                        (encounter_id, patient_id, facility_id, encounter_date, encounter_type)
                    )
                    result = cur.fetchone()
                    if result:
                        actual_encounter_id = result[0]
                        encounter_id_map[encounter_id] = actual_encounter_id
                    else:
                        # Encounter already exists, get its ID
                        cur.execute(
                            "SELECT encounter_id FROM encounters WHERE encounter_id = %s",
                            (encounter_id,)
                        )
                        existing = cur.fetchone()
                        if existing:
                            encounter_id_map[encounter_id] = existing[0]
                except psycopg2.IntegrityError as e:
                    if handle_duplicates:
                        # Try to get existing encounter_id
                        cur.execute(
                            "SELECT encounter_id FROM encounters WHERE encounter_id = %s",
                            (encounter_id,)
                        )
                        existing = cur.fetchone()
                        if existing:
                            encounter_id_map[encounter_id] = existing[0]
                        continue  # Skip duplicate
                    else:
                        raise
            
            # Update procedure and report encounter_ids to use actual inserted IDs
            if encounter_id_map:
                for i, proc in enumerate(transformed_data['procedures']):
                    orig_enc_id = proc[0]
                    if orig_enc_id in encounter_id_map:
                        transformed_data['procedures'][i] = (encounter_id_map[orig_enc_id],) + proc[1:]
                
                for i, rep in enumerate(transformed_data['reports']):
                    orig_enc_id = rep[0]
                    if orig_enc_id in encounter_id_map:
                        transformed_data['reports'][i] = (encounter_id_map[orig_enc_id],) + rep[1:]
                
                for i, ed in enumerate(transformed_data['encounter_diagnoses']):
                    orig_enc_id = ed[0]
                    if orig_enc_id in encounter_id_map:
                        transformed_data['encounter_diagnoses'][i] = (encounter_id_map[orig_enc_id],) + ed[1:]
        
        conn.commit()
        
        # Load procedures
        if transformed_data['procedures']:
            logger.info(f"Loading {len(transformed_data['procedures'])} procedures...")
            execute_batch(
                cur,
                """INSERT INTO procedures (encounter_id, modality, projection, procedure_type, study_date)
                   VALUES (%s, %s, %s, %s, %s)
                   ON CONFLICT DO NOTHING""",
                transformed_data['procedures']
            )
            conn.commit()
        
        # Load reports
        if transformed_data['reports']:
            logger.info(f"Loading {len(transformed_data['reports'])} reports...")
            execute_batch(
                cur,
                """INSERT INTO reports (encounter_id, text, language, report_type)
                   VALUES (%s, %s, %s, %s)
                   ON CONFLICT DO NOTHING""",
                transformed_data['reports']
            )
            conn.commit()
        
        # Load encounter-diagnosis links
        if transformed_data['encounter_diagnoses']:
            logger.info(f"Loading {len(transformed_data['encounter_diagnoses'])} diagnosis links...")
            execute_batch(
                cur,
                """INSERT INTO encounter_diagnoses (encounter_id, diagnosis_id, primary_diagnosis)
                   VALUES (%s, %s, %s)
                   ON CONFLICT (encounter_id, diagnosis_id) DO NOTHING""",
                transformed_data['encounter_diagnoses']
            )
            conn.commit()
        
        logger.info("Data loaded successfully")
        
    except Exception as e:
        logger.error(f"Error loading data: {e}")
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


@task(name="track_ingestion")
def track_ingestion(rows_processed: int, status: str = "success"):
    """Track ingestion metadata"""
    logger = get_run_logger()
    logger.info(f"Ingestion tracked: {rows_processed} rows, status: {status}")
    
    # Could store in a metadata table
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # Create ingestion log table if it doesn't exist
        cur.execute("""
            CREATE TABLE IF NOT EXISTS ingestion_log (
                log_id SERIAL PRIMARY KEY,
                ingestion_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                rows_processed INTEGER,
                status VARCHAR(50),
                source VARCHAR(100) DEFAULT 'PadChest'
            )
        """)
        
        cur.execute(
            "INSERT INTO ingestion_log (rows_processed, status) VALUES (%s, %s)",
            (rows_processed, status)
        )
        conn.commit()
    except Exception as e:
        logger.warning(f"Could not log ingestion: {e}")
    finally:
        cur.close()
        conn.close()


@flow(name="padchest_etl_pipeline", log_prints=True)
def padchest_etl_pipeline(
    batch_size: int = 1000,
    max_rows: int = 10000,
    handle_duplicates: bool = True
):
    """
    Main ETL pipeline flow
    Extracts, transforms, and loads PadChest data
    """
    logger = get_run_logger()
    logger.info("=" * 60)
    logger.info("Starting PadChest ETL Pipeline")
    logger.info("=" * 60)
    
    start_time = time.time()
    
    try:
        # Extract
        df = extract_padchest_data(batch_size=batch_size, max_rows=max_rows)
        
        if df.empty:
            logger.warning("No data extracted. Pipeline completed with no new data.")
            track_ingestion(0, "no_data")
            return
        
        # Transform
        transformed_data = transform_padchest_data(df)
        
        # Load
        load_to_database(transformed_data, handle_duplicates=handle_duplicates)
        
        # Track
        rows_processed = len(transformed_data['encounters'])
        track_ingestion(rows_processed, "success")
        
        elapsed_time = time.time() - start_time
        logger.info("=" * 60)
        logger.info(f"ETL Pipeline completed successfully in {elapsed_time:.2f} seconds")
        logger.info(f"Processed {rows_processed} encounters")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        track_ingestion(0, f"error: {str(e)}")
        raise


if __name__ == "__main__":
    # Run the pipeline
    padchest_etl_pipeline(
        batch_size=1000,
        max_rows=10000,
        handle_duplicates=True
    )

