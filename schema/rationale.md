# Schema Design Rationale

## Design Choices

### 1. **Normalization Strategy**
- **Third Normal Form (3NF)**: The schema is normalized to reduce redundancy and ensure data integrity
- **Separate Facilities Table**: Facilities are normalized to avoid duplication and support multiple facilities
- **Many-to-Many for Diagnoses**: Using `encounter_diagnoses` junction table allows multiple diagnoses per encounter (common in clinical practice)

### 2. **Scalability Optimizations**

#### Indexing Strategy
- **Composite Indexes**: `idx_encounters_patient_date` optimizes queries for patient history over time
- **Foreign Key Indexes**: All foreign keys are indexed to speed up joins
- **Query Pattern Indexes**: Indexes on frequently queried fields (modality, date, location)

#### Partitioning Considerations
- The schema is designed to support table partitioning on `encounter_date` if needed for very large datasets
- Patient table can be partitioned by location for geographic distribution

### 3. **Future-Proofing for Embeddings**

#### Vector Support
- **Text Embeddings**: `text_embedding VECTOR(1536)` supports OpenAI embeddings or similar
- **Audio Embeddings**: `audio_embedding VECTOR(768)` reserved for future audio transcription embeddings
- **Extension Ready**: Uses PostgreSQL's `pgvector` extension (requires installation)

#### Embedding Use Cases
- Semantic search in reports
- Similarity matching for diagnoses
- Audio transcription matching
- Clinical decision support recommendations

### 4. **Data Integrity**

#### Constraints
- **Check Constraints**: Age validation (0-150), sex validation
- **Foreign Keys with CASCADE**: Ensures referential integrity
- **Unique Constraints**: Diagnosis codes are unique
- **NOT NULL**: Critical fields are enforced

#### Audit Trail
- `created_at` timestamps on all tables
- `updated_at` trigger on patients table
- Can be extended to other tables as needed

### 5. **Clinical Realism**

#### Encounter Model
- Supports multiple procedures per encounter
- Multiple diagnoses per encounter (primary/secondary)
- Reports linked to encounters (not procedures) for flexibility

#### Extensibility
- `encounter_type` field for future encounter classifications
- `procedure_type` for procedure categorization
- `category` in diagnoses for grouping

### 6. **Performance Considerations**

#### Query Optimization
- Indexes on all join keys
- Composite indexes for common query patterns
- Separate indexes for filtering vs. joining

#### Storage Efficiency
- Appropriate data types (SERIAL for IDs, VARCHAR with limits)
- TEXT for large report content
- DATE vs TIMESTAMP where appropriate

## Trade-offs

1. **Normalization vs. Denormalization**: Chose normalization for integrity, with indexes for performance
2. **Embeddings Storage**: Storing embeddings in the same table for simplicity; could be separated for very large scale
3. **Timestamp Granularity**: Using TIMESTAMP for procedures/encounters to support precise timing

## Future Enhancements

1. **Table Partitioning**: Partition encounters by date for very large datasets
2. **Materialized Views**: For common analytics queries
3. **Full-Text Search**: Add GIN indexes on report text for full-text search
4. **Audit Logging**: Separate audit table for change tracking
5. **Soft Deletes**: Add `deleted_at` columns for soft delete patterns

