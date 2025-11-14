-- ============================================
-- eFiche Analytics Queries
-- Part 3: Data Warehouse & Analytics Layer
-- ============================================

-- ============================================
-- 1. Number of Encounters per Month
-- ============================================

SELECT 
    dt.year,
    dt.month,
    dt.month_name,
    COUNT(DISTINCT fe.encounter_id) AS encounter_count,
    COUNT(DISTINCT fe.patient_key) AS unique_patients
FROM fact_encounters fe
INNER JOIN dim_time dt ON fe.date_key = dt.date_key
GROUP BY dt.year, dt.month, dt.month_name
ORDER BY dt.year DESC, dt.month DESC;

-- ============================================
-- 2. Most Frequent Diagnoses per Age Group
-- ============================================

SELECT 
    dp.age_group,
    ddi.code AS diagnosis_code,
    ddi.description AS diagnosis_description,
    ddi.category,
    COUNT(DISTINCT fe.encounter_id) AS encounter_count,
    COUNT(DISTINCT fe.patient_key) AS patient_count,
    ROUND(COUNT(DISTINCT fe.encounter_id) * 100.0 / SUM(COUNT(DISTINCT fe.encounter_id)) OVER (PARTITION BY dp.age_group), 2) AS percentage
FROM fact_encounters fe
INNER JOIN dim_patient dp ON fe.patient_key = dp.patient_key
INNER JOIN dim_diagnosis ddi ON fe.diagnosis_key = ddi.diagnosis_key
WHERE dp.age_group IS NOT NULL
GROUP BY dp.age_group, ddi.code, ddi.description, ddi.category
ORDER BY dp.age_group, encounter_count DESC;

-- ============================================
-- 3. Average Studies per Patient
-- ============================================

SELECT 
    COUNT(DISTINCT fe.encounter_id) * 1.0 / NULLIF(COUNT(DISTINCT fe.patient_key), 0) AS avg_encounters_per_patient,
    SUM(fe.procedure_count) * 1.0 / NULLIF(COUNT(DISTINCT fe.patient_key), 0) AS avg_procedures_per_patient,
    SUM(fe.report_count) * 1.0 / NULLIF(COUNT(DISTINCT fe.patient_key), 0) AS avg_reports_per_patient
FROM fact_encounters fe;

-- Detailed breakdown by patient
SELECT 
    dp.patient_id,
    dp.age_group,
    dp.sex,
    COUNT(DISTINCT fe.encounter_id) AS total_encounters,
    SUM(fe.procedure_count) AS total_procedures,
    SUM(fe.report_count) AS total_reports
FROM fact_encounters fe
INNER JOIN dim_patient dp ON fe.patient_key = dp.patient_key
GROUP BY dp.patient_id, dp.age_group, dp.sex
ORDER BY total_encounters DESC
LIMIT 20;

-- ============================================
-- 4. Top Diagnosis Clusters (by Category)
-- ============================================

SELECT 
    ddi.category,
    COUNT(DISTINCT fe.encounter_id) AS encounter_count,
    COUNT(DISTINCT fe.patient_key) AS patient_count,
    COUNT(DISTINCT ddi.diagnosis_key) AS unique_diagnoses,
    ROUND(AVG(fe.diagnosis_count), 2) AS avg_diagnoses_per_encounter
FROM fact_encounters fe
INNER JOIN dim_diagnosis ddi ON fe.diagnosis_key = ddi.diagnosis_key
WHERE ddi.category IS NOT NULL
GROUP BY ddi.category
ORDER BY encounter_count DESC;

-- ============================================
-- 5. Procedure Modality Distribution
-- ============================================

SELECT 
    dpr.modality,
    COUNT(DISTINCT fe.encounter_id) AS encounter_count,
    COUNT(DISTINCT fe.patient_key) AS patient_count,
    ROUND(COUNT(DISTINCT fe.encounter_id) * 100.0 / SUM(COUNT(DISTINCT fe.encounter_id)) OVER (), 2) AS percentage
FROM fact_encounters fe
INNER JOIN dim_procedure dpr ON fe.procedure_key = dpr.procedure_key
WHERE dpr.modality IS NOT NULL
GROUP BY dpr.modality
ORDER BY encounter_count DESC;

-- ============================================
-- 6. Encounters with Reports vs Without
-- ============================================

SELECT 
    fe.has_report,
    COUNT(DISTINCT fe.encounter_id) AS encounter_count,
    ROUND(COUNT(DISTINCT fe.encounter_id) * 100.0 / SUM(COUNT(DISTINCT fe.encounter_id)) OVER (), 2) AS percentage
FROM fact_encounters fe
GROUP BY fe.has_report;

-- ============================================
-- 7. Patient Encounter Trends Over Time
-- ============================================

SELECT 
    dt.year,
    dt.quarter,
    dt.quarter_name,
    COUNT(DISTINCT fe.encounter_id) AS encounter_count,
    COUNT(DISTINCT fe.patient_key) AS unique_patients,
    ROUND(COUNT(DISTINCT fe.encounter_id) * 1.0 / NULLIF(COUNT(DISTINCT fe.patient_key), 0), 2) AS avg_encounters_per_patient
FROM fact_encounters fe
INNER JOIN dim_time dt ON fe.date_key = dt.date_key
GROUP BY dt.year, dt.quarter, dt.quarter_name
ORDER BY dt.year DESC, dt.quarter DESC;

-- ============================================
-- 8. Top Patients by Encounter Frequency
-- ============================================

SELECT 
    dp.patient_id,
    dp.age_group,
    dp.sex,
    dp.location,
    dp.total_encounters,
    COUNT(DISTINCT fe.encounter_id) AS dwh_encounter_count,
    MIN(dt.full_date) AS first_encounter,
    MAX(dt.full_date) AS last_encounter
FROM fact_encounters fe
INNER JOIN dim_patient dp ON fe.patient_key = dp.patient_key
INNER JOIN dim_time dt ON fe.date_key = dt.date_key
GROUP BY dp.patient_id, dp.age_group, dp.sex, dp.location, dp.total_encounters
ORDER BY dp.total_encounters DESC
LIMIT 10;

-- ============================================
-- 9. Diagnosis Co-occurrence Analysis
-- ============================================

-- This query shows which diagnoses frequently appear together
-- (Note: This is a simplified version; full co-occurrence would require a more complex query)

SELECT 
    ddi1.code AS diagnosis_1_code,
    ddi1.description AS diagnosis_1_desc,
    ddi2.code AS diagnosis_2_code,
    ddi2.description AS diagnosis_2_desc,
    COUNT(DISTINCT fe1.encounter_id) AS co_occurrence_count
FROM fact_encounters fe1
INNER JOIN fact_encounters fe2 ON fe1.encounter_id = fe2.encounter_id
INNER JOIN dim_diagnosis ddi1 ON fe1.diagnosis_key = ddi1.diagnosis_key
INNER JOIN dim_diagnosis ddi2 ON fe2.diagnosis_key = ddi2.diagnosis_key
WHERE ddi1.diagnosis_key < ddi2.diagnosis_key
GROUP BY ddi1.code, ddi1.description, ddi2.code, ddi2.description
HAVING COUNT(DISTINCT fe1.encounter_id) > 5
ORDER BY co_occurrence_count DESC
LIMIT 20;

-- ============================================
-- 10. Facility Performance Metrics
-- ============================================

SELECT 
    fe.facility_id,
    COUNT(DISTINCT fe.encounter_id) AS total_encounters,
    COUNT(DISTINCT fe.patient_key) AS unique_patients,
    ROUND(AVG(fe.procedure_count), 2) AS avg_procedures_per_encounter,
    ROUND(AVG(fe.report_count), 2) AS avg_reports_per_encounter,
    SUM(CASE WHEN fe.has_report THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS report_coverage_pct
FROM fact_encounters fe
WHERE fe.facility_id IS NOT NULL
GROUP BY fe.facility_id
ORDER BY total_encounters DESC;

