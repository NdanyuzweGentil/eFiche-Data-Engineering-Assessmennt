"""
Run the ETL pipeline once (for testing)
"""

from etl_pipeline import padchest_etl_pipeline

if __name__ == "__main__":
    padchest_etl_pipeline(
        batch_size=1000,
        max_rows=10000,
        handle_duplicates=True
    )

