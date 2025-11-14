-- ============================================
-- eFiche EHR Data Model
-- Part 1: Data Modeling and Synthetic Data Generation
-- ============================================

-- Drop existing tables if they exist (for clean setup)
DROP TABLE IF EXISTS reports CASCADE;
DROP TABLE IF EXISTS procedures CASCADE;
DROP TABLE IF EXISTS encounter_diagnoses CASCADE;
DROP TABLE IF EXISTS diagnoses CASCADE;
DROP TABLE IF EXISTS encounters CASCADE;
DROP TABLE IF EXISTS patients CASCADE;
DROP TABLE IF EXISTS facilities CASCADE;

-- ============================================
-- Core Tables
-- ============================================

-- Facilities table (supporting encounters)
CREATE TABLE facilities (
    facility_id SERIAL PRIMARY KEY,
    facility_name VARCHAR(255) NOT NULL,
    facility_type VARCHAR(100),
    location VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Patients table
CREATE TABLE patients (
    patient_id SERIAL PRIMARY KEY,
    age INTEGER CHECK (age >= 0 AND age <= 150),
    sex VARCHAR(10) CHECK (sex IN ('M', 'F', 'Other', NULL)),
    location VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Encounters table (visits to facilities)
CREATE TABLE encounters (
    encounter_id SERIAL PRIMARY KEY,
    patient_id INTEGER NOT NULL,
    facility_id INTEGER NOT NULL,
    encounter_date DATE NOT NULL,
    encounter_type VARCHAR(100),
    status VARCHAR(50) DEFAULT 'completed',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE CASCADE,
    FOREIGN KEY (facility_id) REFERENCES facilities(facility_id) ON DELETE RESTRICT
);

-- Procedures table (imaging studies, tests, etc.)
CREATE TABLE procedures (
    procedure_id SERIAL PRIMARY KEY,
    encounter_id INTEGER NOT NULL,
    modality VARCHAR(100) NOT NULL, -- e.g., 'X-Ray', 'CT', 'MRI', 'Ultrasound'
    projection VARCHAR(100), -- e.g., 'PA', 'AP', 'Lateral'
    procedure_type VARCHAR(100),
    study_date TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (encounter_id) REFERENCES encounters(encounter_id) ON DELETE CASCADE
);

-- Diagnoses table (ICD codes, conditions)
CREATE TABLE diagnoses (
    diagnosis_id SERIAL PRIMARY KEY,
    code VARCHAR(50) UNIQUE, -- ICD-10 or other coding system
    description TEXT NOT NULL,
    category VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Many-to-many relationship: Encounters can have multiple diagnoses
CREATE TABLE encounter_diagnoses (
    encounter_id INTEGER NOT NULL,
    diagnosis_id INTEGER NOT NULL,
    primary_diagnosis BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (encounter_id, diagnosis_id),
    FOREIGN KEY (encounter_id) REFERENCES encounters(encounter_id) ON DELETE CASCADE,
    FOREIGN KEY (diagnosis_id) REFERENCES diagnoses(diagnosis_id) ON DELETE RESTRICT
);

-- Reports table (radiology reports, clinical notes)
CREATE TABLE reports (
    report_id SERIAL PRIMARY KEY,
    encounter_id INTEGER NOT NULL,
    text TEXT NOT NULL,
    language VARCHAR(10) DEFAULT 'en',
    report_type VARCHAR(50) DEFAULT 'radiology',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    -- Future support for embeddings (requires pgvector extension)
    -- text_embedding VECTOR(1536), -- Uncomment after: CREATE EXTENSION vector;
    -- audio_embedding VECTOR(768), -- Uncomment after: CREATE EXTENSION vector;
    FOREIGN KEY (encounter_id) REFERENCES encounters(encounter_id) ON DELETE CASCADE
);

-- ============================================
-- Indexes for Performance Optimization
-- ============================================

-- Patient lookups
CREATE INDEX idx_patients_location ON patients(location);
CREATE INDEX idx_patients_age_sex ON patients(age, sex);

-- Encounter lookups (optimized for many encounters per patient)
CREATE INDEX idx_encounters_patient_id ON encounters(patient_id);
CREATE INDEX idx_encounters_facility_id ON encounters(facility_id);
CREATE INDEX idx_encounters_date ON encounters(encounter_date);
CREATE INDEX idx_encounters_patient_date ON encounters(patient_id, encounter_date);

-- Procedure lookups
CREATE INDEX idx_procedures_encounter_id ON procedures(encounter_id);
CREATE INDEX idx_procedures_modality ON procedures(modality);

-- Report lookups
CREATE INDEX idx_reports_encounter_id ON reports(encounter_id);
CREATE INDEX idx_reports_created_at ON reports(created_at);
CREATE INDEX idx_reports_language ON reports(language);

-- Diagnosis lookups
CREATE INDEX idx_diagnoses_code ON diagnoses(code);
CREATE INDEX idx_encounter_diagnoses_encounter ON encounter_diagnoses(encounter_id);
CREATE INDEX idx_encounter_diagnoses_diagnosis ON encounter_diagnoses(diagnosis_id);

-- ============================================
-- Triggers for Updated Timestamps
-- ============================================

CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_patients_updated_at BEFORE UPDATE ON patients
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- Comments for Documentation
-- ============================================

COMMENT ON TABLE patients IS 'Patient demographic information';
COMMENT ON TABLE encounters IS 'Patient visits to healthcare facilities';
COMMENT ON TABLE procedures IS 'Medical procedures and imaging studies performed during encounters';
COMMENT ON TABLE diagnoses IS 'Medical diagnoses and conditions (ICD codes)';
COMMENT ON TABLE reports IS 'Clinical reports including radiology reports with support for text and audio embeddings';
COMMENT ON TABLE encounter_diagnoses IS 'Many-to-many relationship between encounters and diagnoses';

-- COMMENT ON COLUMN reports.text_embedding IS 'Vector embeddings for text similarity search (e.g., OpenAI embeddings)';
-- COMMENT ON COLUMN reports.audio_embedding IS 'Vector embeddings for audio transcription similarity search';

