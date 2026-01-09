"""
Example Usage of PagerDuty Connector

This file demonstrates how to use the PagerDuty connector programmatically.
For production use, configure the connector through the Databricks UI and ingest.py.
"""

from pagerduty_connector import LakeflowConnect
from pipeline_spec import PagerDutyPipelineSpec, IngestionObject, TableConfiguration


def example_basic_usage():
    """Example: Basic connector usage."""
    print("=== Example 1: Basic Connector Usage ===\n")
    
    # Initialize connector
    options = {
        "api_token": "your_api_token_here",
        "base_url": "https://api.pagerduty.com",
    }
    
    connector = LakeflowConnect(options)
    
    # List available tables
    tables = connector.list_tables()
    print(f"Available tables: {tables}\n")
    
    # Get schema for a table
    schema = connector.get_table_schema("incidents", {})
    print(f"Incidents table schema:")
    for field in schema.fields:
        print(f"  - {field.name}: {field.dataType}")
    print()


def example_read_incidents():
    """Example: Reading incidents with incremental sync."""
    print("=== Example 2: Reading Incidents ===\n")
    
    options = {
        "api_token": "your_api_token_here",
    }
    
    connector = LakeflowConnect(options)
    
    # First sync (no offset)
    print("First sync (initial load):")
    records, end_offset = connector.read_table("incidents", {}, {})
    
    record_count = 0
    for record in records:
        record_count += 1
        if record_count <= 3:  # Print first 3 records
            print(f"  Incident {record.get('incident_number')}: {record.get('title')}")
    
    print(f"Total records: {record_count}")
    print(f"End offset: {end_offset}\n")
    
    # Subsequent sync (with offset)
    print("Subsequent sync (incremental):")
    records, new_offset = connector.read_table("incidents", end_offset, {})
    
    new_record_count = 0
    for record in records:
        new_record_count += 1
    
    print(f"New records: {new_record_count}")
    print(f"New offset: {new_offset}\n")


def example_read_users():
    """Example: Reading users (snapshot)."""
    print("=== Example 3: Reading Users ===\n")
    
    options = {
        "api_token": "your_api_token_here",
    }
    
    connector = LakeflowConnect(options)
    
    # Read users (full snapshot)
    records, offset = connector.read_table("users", {}, {})
    
    print("Users:")
    for i, record in enumerate(records, 1):
        print(f"  {i}. {record.get('name')} ({record.get('email')})")
        if i >= 5:  # Limit output
            print("  ...")
            break
    print()


def example_filtered_incidents():
    """Example: Reading filtered incidents."""
    print("=== Example 4: Filtered Incidents ===\n")
    
    options = {
        "api_token": "your_api_token_here",
    }
    
    connector = LakeflowConnect(options)
    
    # Read only triggered and acknowledged incidents
    table_options = {
        "status": "triggered,acknowledged"
    }
    
    records, offset = connector.read_table("incidents", {}, table_options)
    
    print("Active incidents (triggered or acknowledged):")
    for i, record in enumerate(records, 1):
        status = record.get('status')
        title = record.get('title')
        print(f"  {i}. [{status.upper()}] {title}")
        if i >= 10:
            print("  ...")
            break
    print()


def example_pipeline_spec_minimal():
    """Example: Minimal pipeline specification."""
    print("=== Example 5: Minimal Pipeline Spec ===\n")
    
    spec = PagerDutyPipelineSpec(
        connection_name="pagerduty_connection",
        objects=[
            IngestionObject(
                type="table",
                source_table="incidents",
            )
        ],
    )
    
    print("Pipeline specification (minimal):")
    print(f"  Connection: {spec.connection_name}")
    print(f"  Tables: {[obj.source_table for obj in spec.objects]}")
    print()


def example_pipeline_spec_full():
    """Example: Full pipeline specification with all options."""
    print("=== Example 6: Full Pipeline Spec ===\n")
    
    spec = PagerDutyPipelineSpec(
        connection_name="pagerduty_connection",
        objects=[
            # Incidents with SCD Type 2 and filtering
            IngestionObject(
                type="table",
                source_table="incidents",
                destination_catalog="main",
                destination_schema="pagerduty",
                destination_table="incidents",
                table_configuration=TableConfiguration(
                    scd_type="SCD_TYPE_2",
                    status_filter="triggered,acknowledged,resolved",
                    lookback_days=30,
                ),
            ),
            # Users with SCD Type 1
            IngestionObject(
                type="table",
                source_table="users",
                destination_catalog="main",
                destination_schema="pagerduty",
                destination_table="users",
                table_configuration=TableConfiguration(
                    scd_type="SCD_TYPE_1",
                ),
            ),
            # Services
            IngestionObject(
                type="table",
                source_table="services",
                destination_catalog="main",
                destination_schema="pagerduty",
                table_configuration=TableConfiguration(
                    scd_type="SCD_TYPE_1",
                ),
            ),
            # Log entries with append-only
            IngestionObject(
                type="table",
                source_table="log_entries",
                destination_catalog="main",
                destination_schema="pagerduty",
                table_configuration=TableConfiguration(
                    scd_type="APPEND_ONLY",
                    lookback_days=7,
                ),
            ),
        ],
    )
    
    print("Pipeline specification (full):")
    print(f"  Connection: {spec.connection_name}")
    print(f"  Number of tables: {len(spec.objects)}")
    for obj in spec.objects:
        print(f"\n  Table: {obj.source_table}")
        print(f"    Destination: {obj.destination_catalog}.{obj.destination_schema}.{obj.destination_table or obj.source_table}")
        print(f"    SCD Type: {obj.table_configuration.scd_type}")
        if obj.table_configuration.status_filter:
            print(f"    Status Filter: {obj.table_configuration.status_filter}")
        if obj.table_configuration.lookback_days:
            print(f"    Lookback Days: {obj.table_configuration.lookback_days}")
    print()


def example_metadata():
    """Example: Reading table metadata."""
    print("=== Example 7: Table Metadata ===\n")
    
    options = {
        "api_token": "your_api_token_here",
    }
    
    connector = LakeflowConnect(options)
    
    # Get metadata for all tables
    for table in connector.list_tables():
        metadata = connector.read_table_metadata(table, {})
        print(f"{table}:")
        print(f"  Incremental: {metadata['supports_incremental']}")
        print(f"  Primary Key: {metadata['primary_key']}")
        print(f"  Incremental Column: {metadata['incremental_column']}")
        print()


def example_error_handling():
    """Example: Error handling."""
    print("=== Example 8: Error Handling ===\n")
    
    # Missing API token
    try:
        connector = LakeflowConnect({})
    except ValueError as e:
        print(f"Error (missing API token): {e}\n")
    
    # Invalid table
    try:
        options = {"api_token": "test_token"}
        connector = LakeflowConnect(options)
        connector.get_table_schema("invalid_table", {})
    except ValueError as e:
        print(f"Error (invalid table): {e}\n")
    
    # Invalid API token (would fail on actual API call)
    try:
        options = {"api_token": "invalid_token"}
        connector = LakeflowConnect(options)
        # This would fail when making actual API calls
        # records, offset = connector.read_table("incidents", {}, {})
        print("Note: Invalid API token would fail during API calls\n")
    except Exception as e:
        print(f"Error (invalid API token): {e}\n")


def main():
    """Run all examples."""
    print("=" * 60)
    print("PagerDuty Connector - Example Usage")
    print("=" * 60)
    print()
    
    # Note: These examples won't run without a valid API token
    print("NOTE: Replace 'your_api_token_here' with a valid PagerDuty API token")
    print("      to run these examples.\n")
    
    # Uncomment the examples you want to run:
    
    # example_basic_usage()
    # example_read_incidents()
    # example_read_users()
    # example_filtered_incidents()
    example_pipeline_spec_minimal()
    example_pipeline_spec_full()
    example_metadata()
    example_error_handling()
    
    print("=" * 60)
    print("Examples completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()

