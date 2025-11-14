"""
Synthetic Data Generation Script for eFiche EHR
Generates realistic synthetic patient data for testing and development
"""

import psycopg2
from psycopg2.extras import execute_batch
import random
from datetime import datetime, timedelta
from faker import Faker
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv is optional

fake = Faker()

# Configuration
NUM_PATIENTS = 5000
NUM_FACILITIES = 50
ENCOUNTERS_PER_PATIENT_MIN = 1
ENCOUNTERS_PER_PATIENT_MAX = 10
PROCEDURES_PER_ENCOUNTER_MIN = 1
PROCEDURES_PER_ENCOUNTER_MAX = 3
REPORTS_PER_ENCOUNTER_PROBABILITY = 0.8  # 80% of encounters have reports

# Medical data
MODALITIES = ['X-Ray', 'CT', 'MRI', 'Ultrasound', 'Mammography', 'Fluoroscopy', 'DEXA']
PROJECTIONS = ['PA', 'AP', 'Lateral', 'Oblique', 'Axial', 'Coronal', 'Sagittal', 'None']
SEX_OPTIONS = ['M', 'F', 'Other']
LOCATIONS = ['Urban', 'Suburban', 'Rural']

# Common diagnoses (simplified ICD-10 codes)
DIAGNOSES_DATA = [
    ('J18.9', 'Pneumonia, unspecified organism', 'Respiratory'),
    ('I50.9', 'Heart failure, unspecified', 'Cardiovascular'),
    ('E11.9', 'Type 2 diabetes mellitus without complications', 'Endocrine'),
    ('I10', 'Essential hypertension', 'Cardiovascular'),
    ('J44.1', 'Chronic obstructive pulmonary disease with acute exacerbation', 'Respiratory'),
    ('N18.6', 'End stage renal disease', 'Renal'),
    ('K59.00', 'Constipation, unspecified', 'Gastrointestinal'),
    ('M79.3', 'Panniculitis, unspecified', 'Musculoskeletal'),
    ('R06.02', 'Shortness of breath', 'Symptoms'),
    ('R50.9', 'Fever, unspecified', 'Symptoms'),
    ('J96.00', 'Acute respiratory failure, unspecified', 'Respiratory'),
    ('E78.5', 'Hyperlipidemia, unspecified', 'Metabolic'),
    ('M25.561', 'Pain in right knee', 'Musculoskeletal'),
    ('R51', 'Headache', 'Symptoms'),
    ('K21.9', 'Gastro-esophageal reflux disease without esophagitis', 'Gastrointestinal'),
]

# Sample report templates
REPORT_TEMPLATES = [
    "Chest X-ray shows {finding}. No acute cardiopulmonary process. Clinical correlation recommended.",
    "CT scan of the {body_part} demonstrates {finding}. Follow-up recommended in 3 months.",
    "MRI reveals {finding}. No evidence of acute abnormality. Routine follow-up advised.",
    "Ultrasound examination shows {finding}. Findings are consistent with clinical presentation.",
    "Radiology report: {finding}. Impression: {diagnosis}. Recommend clinical correlation.",
]

FINDINGS = [
    "mild cardiomegaly",
    "clear lung fields",
    "small pleural effusion",
    "mild atelectasis",
    "normal cardiac silhouette",
    "no acute findings",
    "chronic changes",
    "stable compared to prior",
]

BODY_PARTS = ["chest", "abdomen", "pelvis", "head", "spine", "extremities"]


def get_db_connection():
    """Get database connection from environment variables"""
    return psycopg2.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        port=os.getenv('DB_PORT', '5433'),
        database=os.getenv('DB_NAME', 'efiche'),
        user=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD', 'postgres')
    )


def create_facilities(conn, num_facilities):
    """Create synthetic facilities"""
    print(f"Creating {num_facilities} facilities...")
    cur = conn.cursor()
    
    facilities = []
    for i in range(num_facilities):
        facilities.append((
            fake.company() + " Hospital",
            random.choice(['Hospital', 'Clinic', 'Medical Center', 'Health Center']),
            fake.city() + ", " + fake.state_abbr()
        ))
    
    execute_batch(
        cur,
        "INSERT INTO facilities (facility_name, facility_type, location) VALUES (%s, %s, %s)",
        facilities
    )
    conn.commit()
    cur.close()
    print(f"Created {num_facilities} facilities")


def create_patients(conn, num_patients):
    """Create synthetic patients"""
    print(f"Creating {num_patients} patients...")
    cur = conn.cursor()
    
    patients = []
    for i in range(num_patients):
        patients.append((
            random.randint(0, 100),
            random.choice(SEX_OPTIONS),
            random.choice(LOCATIONS)
        ))
    
    execute_batch(
        cur,
        "INSERT INTO patients (age, sex, location) VALUES (%s, %s, %s)",
        patients
    )
    conn.commit()
    cur.close()
    print(f"Created {num_patients} patients")


def create_diagnoses(conn):
    """Create diagnosis codes"""
    print("Creating diagnoses...")
    cur = conn.cursor()
    
    diagnoses = []
    for code, description, category in DIAGNOSES_DATA:
        diagnoses.append((code, description, category))
    
    execute_batch(
        cur,
        "INSERT INTO diagnoses (code, description, category) VALUES (%s, %s, %s) ON CONFLICT (code) DO NOTHING",
        diagnoses
    )
    conn.commit()
    cur.close()
    print(f"Created {len(DIAGNOSES_DATA)} diagnoses")


def create_encounters_and_related(conn):
    """Create encounters, procedures, reports, and link diagnoses"""
    print("Creating encounters and related data...")
    cur = conn.cursor()
    
    # Get all patient IDs
    cur.execute("SELECT patient_id FROM patients ORDER BY patient_id")
    patient_ids = [row[0] for row in cur.fetchall()]
    
    # Get all facility IDs
    cur.execute("SELECT facility_id FROM facilities ORDER BY facility_id")
    facility_ids = [row[0] for row in cur.fetchall()]
    
    # Get all diagnosis IDs
    cur.execute("SELECT diagnosis_id, code FROM diagnoses ORDER BY diagnosis_id")
    diagnosis_data = cur.fetchall()
    diagnosis_ids = [row[0] for row in diagnosis_data]
    
    encounters = []
    procedures = []
    reports = []
    encounter_diagnoses_list = []
    
    encounter_id_counter = 1
    
    # Generate encounters for each patient
    for patient_id in patient_ids:
        num_encounters = random.randint(ENCOUNTERS_PER_PATIENT_MIN, ENCOUNTERS_PER_PATIENT_MAX)
        
        # Generate encounters over the past 2 years
        start_date = datetime.now() - timedelta(days=730)
        
        for _ in range(num_encounters):
            # Random encounter date
            days_offset = random.randint(0, 730)
            encounter_date = (start_date + timedelta(days=days_offset)).date()
            
            facility_id = random.choice(facility_ids)
            encounter_type = random.choice(['Emergency', 'Outpatient', 'Inpatient', 'Follow-up'])
            
            encounters.append((
                patient_id,
                facility_id,
                encounter_date,
                encounter_type
            ))
            
            # Create procedures for this encounter
            num_procedures = random.randint(PROCEDURES_PER_ENCOUNTER_MIN, PROCEDURES_PER_ENCOUNTER_MAX)
            for _ in range(num_procedures):
                modality = random.choice(MODALITIES)
                projection = random.choice(PROJECTIONS) if modality in ['X-Ray', 'Mammography'] else None
                study_date = encounter_date + timedelta(hours=random.randint(0, 8))
                
                procedures.append((
                    encounter_id_counter,
                    modality,
                    projection,
                    random.choice(['Diagnostic', 'Screening', 'Follow-up']),
                    datetime.combine(study_date, datetime.min.time())
                ))
            
            # Create report for most encounters
            if random.random() < REPORTS_PER_ENCOUNTER_PROBABILITY:
                finding = random.choice(FINDINGS)
                body_part = random.choice(BODY_PARTS)
                diagnosis = random.choice([d[1] for d in DIAGNOSES_DATA])
                report_text = random.choice(REPORT_TEMPLATES).format(
                    finding=finding,
                    body_part=body_part,
                    diagnosis=diagnosis
                )
                
                reports.append((
                    encounter_id_counter,
                    report_text,
                    random.choice(['en', 'es', 'fr']),
                    'radiology'
                ))
            
            # Link 1-3 diagnoses to encounter
            num_diagnoses = random.randint(1, 3)
            selected_diagnoses = random.sample(diagnosis_ids, min(num_diagnoses, len(diagnosis_ids)))
            for idx, diag_id in enumerate(selected_diagnoses):
                encounter_diagnoses_list.append((
                    encounter_id_counter,
                    diag_id,
                    idx == 0  # First is primary
                ))
            
            encounter_id_counter += 1
    
    # Batch insert encounters
    print(f"Inserting {len(encounters)} encounters...")
    execute_batch(
        cur,
        "INSERT INTO encounters (patient_id, facility_id, encounter_date, encounter_type) VALUES (%s, %s, %s, %s)",
        encounters
    )
    conn.commit()
    
    # Batch insert procedures
    print(f"Inserting {len(procedures)} procedures...")
    execute_batch(
        cur,
        "INSERT INTO procedures (encounter_id, modality, projection, procedure_type, study_date) VALUES (%s, %s, %s, %s, %s)",
        procedures
    )
    conn.commit()
    
    # Batch insert reports
    print(f"Inserting {len(reports)} reports...")
    execute_batch(
        cur,
        "INSERT INTO reports (encounter_id, text, language, report_type) VALUES (%s, %s, %s, %s)",
        reports
    )
    conn.commit()
    
    # Batch insert encounter-diagnosis links
    print(f"Inserting {len(encounter_diagnoses_list)} encounter-diagnosis links...")
    execute_batch(
        cur,
        "INSERT INTO encounter_diagnoses (encounter_id, diagnosis_id, primary_diagnosis) VALUES (%s, %s, %s)",
        encounter_diagnoses_list
    )
    conn.commit()
    
    cur.close()
    print("Completed creating encounters and related data")


def main():
    """Main function to generate all synthetic data"""
    print("=" * 60)
    print("eFiche Synthetic Data Generation")
    print("=" * 60)
    
    try:
        conn = get_db_connection()
        print("Connected to database successfully")
        
        # Create facilities
        create_facilities(conn, NUM_FACILITIES)
        
        # Create patients
        create_patients(conn, NUM_PATIENTS)
        
        # Create diagnoses
        create_diagnoses(conn)
        
        # Create encounters and related data
        create_encounters_and_related(conn)
        
        # Print summary
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM patients")
        num_patients = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM encounters")
        num_encounters = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM procedures")
        num_procedures = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM reports")
        num_reports = cur.fetchone()[0]
        cur.close()
        
        print("\n" + "=" * 60)
        print("Data Generation Summary")
        print("=" * 60)
        print(f"Patients: {num_patients}")
        print(f"Encounters: {num_encounters}")
        print(f"Procedures: {num_procedures}")
        print(f"Reports: {num_reports}")
        print("=" * 60)
        
        conn.close()
        print("\nSynthetic data generation completed successfully!")
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

