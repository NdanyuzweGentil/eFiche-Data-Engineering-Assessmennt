"""
Schedule the ETL pipeline to run periodically
Part 2: Continuous Ingestion
"""

import os
from prefect import serve
from prefect.schedules import IntervalSchedule
from datetime import timedelta
from etl_pipeline import padchest_etl_pipeline

# Schedule pipeline to run every 6 hours
schedule = IntervalSchedule(interval=timedelta(hours=6))

if __name__ == "__main__":
    # Deploy the pipeline with schedule
    padchest_etl_pipeline.serve(
        name="padchest-etl-scheduled",
        schedule=schedule,
        parameters={
            "batch_size": 1000,
            "max_rows": 10000,
            "handle_duplicates": True
        }
    )

