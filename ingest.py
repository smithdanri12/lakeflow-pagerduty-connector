"""
PagerDuty Ingestion Pipeline

This file defines the ingestion pipeline for PagerDuty data.
Users configure this file to specify which tables to ingest and their destinations.
"""

from pipeline_spec import PagerDutyPipelineSpec

# Pipeline Specification
# Configure the tables you want to ingest from PagerDuty
pipeline_spec = PagerDutyPipelineSpec(
    # Unity Catalog connection name containing PagerDuty API credentials
    connection_name="pagerduty_connection",
    
    # List of objects (tables) to ingest
    objects=[
        # Example 1: Ingest incidents with SCD Type 2 (track history)
        {
            "type": "table",
            "source_table": "incidents",
            "destination_catalog": "main",
            "destination_schema": "pagerduty",
            "destination_table": "incidents",
            "table_configuration": {
                "scd_type": "SCD_TYPE_2",
                "status_filter": "triggered,acknowledged,resolved",
                "lookback_days": 30,
            },
        },
        
        # Example 2: Ingest users with SCD Type 1 (overwrite)
        {
            "type": "table",
            "source_table": "users",
            "destination_catalog": "main",
            "destination_schema": "pagerduty",
            "destination_table": "users",
            "table_configuration": {
                "scd_type": "SCD_TYPE_1",
            },
        },
        
        # Example 3: Ingest services
        {
            "type": "table",
            "source_table": "services",
            "destination_catalog": "main",
            "destination_schema": "pagerduty",
            "destination_table": "services",
            "table_configuration": {
                "scd_type": "SCD_TYPE_1",
            },
        },
        
        # Example 4: Ingest schedules
        {
            "type": "table",
            "source_table": "schedules",
            "destination_catalog": "main",
            "destination_schema": "pagerduty",
            "destination_table": "schedules",
            "table_configuration": {
                "scd_type": "SCD_TYPE_1",
            },
        },
        
        # Example 5: Ingest escalation policies
        {
            "type": "table",
            "source_table": "escalation_policies",
            "destination_catalog": "main",
            "destination_schema": "pagerduty",
            "destination_table": "escalation_policies",
            "table_configuration": {
                "scd_type": "SCD_TYPE_1",
            },
        },
        
        # Example 6: Ingest teams
        {
            "type": "table",
            "source_table": "teams",
            "destination_catalog": "main",
            "destination_schema": "pagerduty",
            "destination_table": "teams",
            "table_configuration": {
                "scd_type": "SCD_TYPE_1",
            },
        },
        
        # Example 7: Ingest log entries with append-only mode
        {
            "type": "table",
            "source_table": "log_entries",
            "destination_catalog": "main",
            "destination_schema": "pagerduty",
            "destination_table": "log_entries",
            "table_configuration": {
                "scd_type": "APPEND_ONLY",
                "lookback_days": 30,
            },
        },
        
        # Example 8: Ingest current oncalls
        {
            "type": "table",
            "source_table": "oncalls",
            "destination_catalog": "main",
            "destination_schema": "pagerduty",
            "destination_table": "oncalls",
            "table_configuration": {
                "scd_type": "SCD_TYPE_1",
            },
        },
    ],
)


# Note: Users should modify the above configuration based on their needs:
# 1. Update connection_name to match your UC connection
# 2. Modify destination_catalog and destination_schema as needed
# 3. Add or remove tables from the objects list
# 4. Adjust table_configuration options (scd_type, filters, etc.)
# 5. For incremental tables (incidents, log_entries), adjust lookback_days

