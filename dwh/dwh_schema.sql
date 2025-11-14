-- ============================================
-- eFiche Data Warehouse - Star Schema
-- Part 3: Data Warehouse & Analytics Layer
-- ============================================

-- Drop existing DWH tables if they exist
DROP TABLE IF EXISTS fact_encounters CASCADE;
DROP TABLE IF EXISTS dim_patient CASCADE;
DROP TABLE IF EXISTS dim_procedure CASCADE;
DROP TABLE IF EXISTS dim_diagnosis CASCADE;
DROP TABLE IF EXISTS dim_time CASCADE;

-- ============================================
-- Dimension Tables
-- ============================================

-- Dimension: Patient
CREATE TABLE dim_patient (
    patient_key SERIAL PRIMARY KEY,
    patient_id INTEGER NOT NULL,
    age INTEGER,
    age_group VARCHAR(20), -- e.g., '0-18', '19-35', '36-50', '51-65', '65+'
    sex VARCHAR(10),
    location VARCHAR(255),
    first_encounter_date DATE,
    last_encounter_date DATE,
    total_encounters INTEGER DEFAULT 0,
    valid_from TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    valid_to TIMESTAMP,
    is_current BOOLEAN DEFAULT TRUE
);

-- Dimension: Procedure
CREATE TABLE dim_procedure (
    procedure_key SERIAL PRIMARY KEY,
    procedure_id INTEGER NOT NULL,
    modality VARCHAR(100),
    projection VARCHAR(100),
    procedure_type VARCHAR(100),
    valid_from TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    valid_to TIMESTAMP,
    is_current BOOLEAN DEFAULT TRUE
);

-- Dimension: Diagnosis
CREATE TABLE dim_diagnosis (
    diagnosis_key SERIAL PRIMARY KEY,
    diagnosis_id INTEGER NOT NULL,
    code VARCHAR(50),
    description TEXT,
    category VARCHAR(100),
    valid_from TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    valid_to TIMESTAMP,
    is_current BOOLEAN DEFAULT TRUE
);

-- Dimension: Time
CREATE TABLE dim_time (
    date_key INTEGER PRIMARY KEY,
    full_date DATE NOT NULL,
    day INTEGER,
    month INTEGER,
    quarter INTEGER,
    year INTEGER,
    month_name VARCHAR(20),
    quarter_name VARCHAR(10),
    day_of_week INTEGER,
    day_name VARCHAR(20),
    is_weekend BOOLEAN,
    is_month_end BOOLEAN,
    is_quarter_end BOOLEAN,
    is_year_end BOOLEAN
);

-- ============================================
-- Fact Table
-- ============================================

-- Fact: Encounters
CREATE TABLE fact_encounters (
    encounter_key SERIAL PRIMARY KEY,
    encounter_id INTEGER NOT NULL,
    patient_key INTEGER NOT NULL,
    procedure_key INTEGER,
    diagnosis_key INTEGER,
    date_key INTEGER NOT NULL,
    facility_id INTEGER,
    encounter_type VARCHAR(100),
    has_report BOOLEAN DEFAULT FALSE,
    report_count INTEGER DEFAULT 0,
    procedure_count INTEGER DEFAULT 0,
    diagnosis_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_key) REFERENCES dim_patient(patient_key),
    FOREIGN KEY (procedure_key) REFERENCES dim_procedure(procedure_key),
    FOREIGN KEY (diagnosis_key) REFERENCES dim_diagnosis(diagnosis_key),
    FOREIGN KEY (date_key) REFERENCES dim_time(date_key)
);

-- ============================================
-- Indexes for Performance
-- ============================================

CREATE INDEX idx_fact_encounters_patient ON fact_encounters(patient_key);
CREATE INDEX idx_fact_encounters_date ON fact_encounters(date_key);
CREATE INDEX idx_fact_encounters_diagnosis ON fact_encounters(diagnosis_key);
CREATE INDEX idx_fact_encounters_procedure ON fact_encounters(procedure_key);
CREATE INDEX idx_fact_encounters_facility ON fact_encounters(facility_id);

CREATE INDEX idx_dim_patient_patient_id ON dim_patient(patient_id);
CREATE INDEX idx_dim_patient_age_group ON dim_patient(age_group);
CREATE INDEX idx_dim_diagnosis_code ON dim_diagnosis(code);
CREATE INDEX idx_dim_diagnosis_category ON dim_diagnosis(category);

-- ============================================
-- Populate Time Dimension
-- ============================================

-- Function to populate time dimension
CREATE OR REPLACE FUNCTION populate_time_dimension(start_date DATE, end_date DATE)
RETURNS VOID AS $$
DECLARE
    curr_date DATE;
    date_key_val INTEGER;
BEGIN
    curr_date := start_date;
    
    WHILE curr_date <= end_date LOOP
        date_key_val := TO_CHAR(curr_date, 'YYYYMMDD')::INTEGER;
        
        INSERT INTO dim_time (
            date_key,
            full_date,
            day,
            month,
            quarter,
            year,
            month_name,
            quarter_name,
            day_of_week,
            day_name,
            is_weekend,
            is_month_end,
            is_quarter_end,
            is_year_end
        ) VALUES (
            date_key_val,
            curr_date,
            EXTRACT(DAY FROM curr_date),
            EXTRACT(MONTH FROM curr_date),
            EXTRACT(QUARTER FROM curr_date),
            EXTRACT(YEAR FROM curr_date),
            TO_CHAR(curr_date, 'Month'),
            'Q' || EXTRACT(QUARTER FROM curr_date),
            EXTRACT(DOW FROM curr_date),
            TO_CHAR(curr_date, 'Day'),
            EXTRACT(DOW FROM curr_date) IN (0, 6),
            curr_date = DATE_TRUNC('month', curr_date) + INTERVAL '1 month' - INTERVAL '1 day',
            curr_date = DATE_TRUNC('quarter', curr_date) + INTERVAL '3 months' - INTERVAL '1 day',
            curr_date = DATE_TRUNC('year', curr_date) + INTERVAL '1 year' - INTERVAL '1 day'
        )
        ON CONFLICT (date_key) DO NOTHING;
        
        curr_date := curr_date + INTERVAL '1 day';
    END LOOP;
END;
$$ LANGUAGE plpgsql;

-- Populate time dimension for the past 5 years and next 1 year
SELECT populate_time_dimension('2020-01-01'::DATE, '2026-12-31'::DATE);

