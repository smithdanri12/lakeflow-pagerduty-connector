# PagerDuty Community Connector

## Overview

The PagerDuty Community Connector enables seamless ingestion of incident management data from PagerDuty into Databricks using Lakeflow. This connector supports multiple PagerDuty resources including incidents, users, services, schedules, escalation policies, teams, log entries, and on-call information.

## Features

- **Multiple Resource Support**: Ingest 8 different PagerDuty resources
- **Incremental Sync**: Efficient incremental updates for incidents and log entries
- **Flexible Configuration**: Support for SCD Type 1, Type 2, and Append-Only modes
- **Rate Limit Handling**: Built-in pagination and rate limit management
- **Unity Catalog Integration**: Secure credential management via UC connections

## Supported Tables

| Table Name | Description | Incremental Support |
|------------|-------------|---------------------|
| `incidents` | Incidents and their details | ✅ Yes |
| `users` | User accounts and profiles | ❌ No (Full snapshot) |
| `services` | Services that can have incidents | ❌ No (Full snapshot) |
| `schedules` | On-call schedules | ❌ No (Full snapshot) |
| `escalation_policies` | Escalation policy definitions | ❌ No (Full snapshot) |
| `teams` | Team information | ❌ No (Full snapshot) |
| `log_entries` | Incident log entries and events | ✅ Yes |
| `oncalls` | Current on-call assignments | ❌ No (Snapshot) |

## Prerequisites

1. **PagerDuty Account**: Active PagerDuty account with API access
2. **API Token**: REST API token with read permissions
3. **Databricks Workspace**: Databricks workspace with Unity Catalog enabled
4. **Permissions**: Ability to create UC connections and SDP pipelines

## Setup Instructions

### Step 1: Generate PagerDuty API Token

1. Log in to your PagerDuty account
2. Navigate to **Integrations** → **API Access Keys**
3. Click **Create New API Key**
4. Provide a description (e.g., "Databricks Lakeflow Integration")
5. Select **Read-only** access level
6. Copy the generated API token (you won't be able to see it again)

### Step 2: Create Unity Catalog Connection

1. In Databricks, navigate to **Data** → **Connections**
2. Click **Create Connection**
3. Select **PagerDuty** as the connection type
4. Provide the following information:
   - **Connection Name**: `pagerduty_connection` (or your preferred name)
   - **API Token**: Paste the API token from Step 1
   - **Base URL** (optional): `https://api.pagerduty.com` (default)
5. Click **Create**

### Step 3: Create Ingestion Pipeline

#### Option A: Using Pre-built Connector

1. On Databricks main page, click **+New** → **Add or upload data**
2. Under **Community Connectors**, select **PagerDuty**
3. Select your UC connection created in Step 2
4. Click **Next**
5. Configure pipeline settings:
   - **Pipeline Name**: e.g., `pagerduty_ingestion`
   - **Event Log Location**: Catalog/schema for SDP event logs (e.g., `main.pagerduty`)
   - **Root Path**: Workspace directory for connector code (e.g., `/Workspace/Shared/connectors/pagerduty`)
6. Click **Create Pipeline**

#### Option B: Using Custom GitHub Repository

1. On Databricks main page, click **+New** → **Add or upload data**
2. Select **+ Add Community Connector**
3. Configure:
   - **Source Name**: `PagerDuty`
   - **GitHub Repository URL**: Your forked repository URL
4. Click **Add Connector**
5. Follow steps 3-6 from Option A

### Step 4: Configure Ingestion Specification

1. In the SDP editor, open `ingest.py`
2. Update the `connection_name` to match your UC connection name
3. Configure the `objects` array to specify which tables to ingest:

```python
pipeline_spec = PagerDutyPipelineSpec(
    connection_name="pagerduty_connection",  # Your UC connection name
    objects=[
        {
            "type": "table",
            "source_table": "incidents",
            "destination_catalog": "main",
            "destination_schema": "pagerduty",
            "destination_table": "incidents",
            "table_configuration": {
                "scd_type": "SCD_TYPE_2",  # Track history
                "status_filter": "triggered,acknowledged,resolved",
                "lookback_days": 30,
            },
        },
        {
            "type": "table",
            "source_table": "users",
            "destination_catalog": "main",
            "destination_schema": "pagerduty",
            "destination_table": "users",
            "table_configuration": {
                "scd_type": "SCD_TYPE_1",  # Overwrite
            },
        },
        # Add more tables as needed
    ],
)
```

4. Save the changes

### Step 5: Run the Pipeline

1. Click **Start** to run the pipeline immediately, or
2. Click **Schedule** to set up a recurring schedule
3. Monitor the pipeline execution in the SDP UI

## Configuration Options

### Pipeline Specification Fields

| Field | Required | Description |
|-------|----------|-------------|
| `connection_name` | Yes | Name of the UC connection |
| `objects` | Yes | Array of tables to ingest |

### Object Configuration Fields

| Field | Required | Description |
|-------|----------|-------------|
| `type` | Yes | Always "table" |
| `source_table` | Yes | PagerDuty table name |
| `destination_catalog` | No | Target catalog (defaults to pipeline setting) |
| `destination_schema` | No | Target schema (defaults to pipeline setting) |
| `destination_table` | No | Target table name (defaults to source_table) |
| `table_configuration` | No | Table-specific settings |

### Table Configuration Options

| Option | Values | Description |
|--------|--------|-------------|
| `scd_type` | `SCD_TYPE_1`, `SCD_TYPE_2`, `APPEND_ONLY` | Change data capture mode |
| `status_filter` | Comma-separated statuses | Filter incidents by status (incidents table only) |
| `lookback_days` | Integer | Days to look back for initial sync (incremental tables) |

### SCD Type Recommendations

- **SCD_TYPE_1** (Overwrite): Use for reference data that doesn't need history
  - Recommended for: `users`, `services`, `schedules`, `escalation_policies`, `teams`, `oncalls`
- **SCD_TYPE_2** (Track History): Use when you need to track changes over time
  - Recommended for: `incidents` (to track status changes)
- **APPEND_ONLY**: Use for immutable event data
  - Recommended for: `log_entries`

## Example Configurations

### Minimal Configuration (Incidents Only)

```python
pipeline_spec = PagerDutyPipelineSpec(
    connection_name="pagerduty_connection",
    objects=[
        {
            "type": "table",
            "source_table": "incidents",
            "table_configuration": {
                "scd_type": "SCD_TYPE_2",
            },
        },
    ],
)
```

### Full Configuration (All Tables)

```python
pipeline_spec = PagerDutyPipelineSpec(
    connection_name="pagerduty_connection",
    objects=[
        {"type": "table", "source_table": "incidents", "table_configuration": {"scd_type": "SCD_TYPE_2"}},
        {"type": "table", "source_table": "users", "table_configuration": {"scd_type": "SCD_TYPE_1"}},
        {"type": "table", "source_table": "services", "table_configuration": {"scd_type": "SCD_TYPE_1"}},
        {"type": "table", "source_table": "schedules", "table_configuration": {"scd_type": "SCD_TYPE_1"}},
        {"type": "table", "source_table": "escalation_policies", "table_configuration": {"scd_type": "SCD_TYPE_1"}},
        {"type": "table", "source_table": "teams", "table_configuration": {"scd_type": "SCD_TYPE_1"}},
        {"type": "table", "source_table": "log_entries", "table_configuration": {"scd_type": "APPEND_ONLY"}},
        {"type": "table", "source_table": "oncalls", "table_configuration": {"scd_type": "SCD_TYPE_1"}},
    ],
)
```

### Filtered Incidents (Active Only)

```python
pipeline_spec = PagerDutyPipelineSpec(
    connection_name="pagerduty_connection",
    objects=[
        {
            "type": "table",
            "source_table": "incidents",
            "table_configuration": {
                "scd_type": "SCD_TYPE_2",
                "status_filter": "triggered,acknowledged",  # Exclude resolved
                "lookback_days": 7,  # Only last 7 days
            },
        },
    ],
)
```

## Data Schema

### Incidents Table

| Column | Type | Description |
|--------|------|-------------|
| `id` | String | Unique incident identifier |
| `incident_number` | Integer | Human-readable incident number |
| `title` | String | Incident title |
| `description` | String | Incident description |
| `status` | String | Current status (triggered, acknowledged, resolved) |
| `urgency` | String | Urgency level (high, low) |
| `created_at` | Timestamp | Creation timestamp |
| `updated_at` | Timestamp | Last update timestamp |
| `service` | Map | Associated service details |
| `assignments` | Array | Assigned users |
| `escalation_policy` | Map | Escalation policy details |
| `priority` | Map | Priority information |
| `incident_key` | String | Incident key |

### Users Table

| Column | Type | Description |
|--------|------|-------------|
| `id` | String | Unique user identifier |
| `name` | String | User's full name |
| `email` | String | User's email address |
| `time_zone` | String | User's timezone |
| `role` | String | User's role |
| `job_title` | String | Job title |
| `teams` | Array | Teams the user belongs to |
| `contact_methods` | Array | Contact methods |

(See full schema documentation for other tables)

## Troubleshooting

### Common Issues

#### 1. Authentication Error (401)

**Problem**: "Unauthorized" error when running pipeline

**Solution**:
- Verify API token is correct and not expired
- Ensure API token has read permissions
- Check that UC connection is properly configured

#### 2. Rate Limit Exceeded (429)

**Problem**: "Too Many Requests" error

**Solution**:
- The connector automatically handles pagination
- If issue persists, reduce the number of concurrent pipelines
- PagerDuty allows 960 requests per minute

#### 3. No Data Returned

**Problem**: Pipeline runs successfully but no data is ingested

**Solution**:
- Check that the source table name is correct
- Verify that data exists in PagerDuty for the specified table
- For incremental tables, check the `lookback_days` setting
- Review the `status_filter` if using incidents table

#### 4. Schema Mismatch

**Problem**: Schema validation errors

**Solution**:
- Ensure you're using the latest version of the connector
- Check that PagerDuty API hasn't changed
- Review the destination table schema in Unity Catalog

### Getting Help

- **GitHub Issues**: Report bugs or request features in the repository
- **Documentation**: Review the [Lakeflow Community Connectors documentation](https://github.com/databrickslabs/lakeflow-community-connectors)
- **Slack**: Join #2026-community-connector-hackathon for support

## API Rate Limits

PagerDuty API has the following limits:
- **Rate Limit**: 960 requests per minute per API key
- **Page Size**: Maximum 100 items per request
- **Pagination**: Offset-based pagination

The connector automatically handles pagination and respects rate limits.

## Best Practices

1. **Start Small**: Begin with a single table (e.g., incidents) to validate the setup
2. **Use Incremental Sync**: For incidents and log_entries, leverage incremental sync to reduce API calls
3. **Schedule Appropriately**: 
   - Incremental tables: Every 15-30 minutes
   - Snapshot tables: Daily or weekly
4. **Monitor Pipeline**: Set up alerts for pipeline failures
5. **Optimize Filters**: Use status_filter to reduce data volume if needed
6. **Test in Development**: Always test configuration changes in a dev environment first

## Performance Considerations

- **Initial Sync**: First run may take longer depending on data volume
- **Incremental Sync**: Subsequent runs are faster for incidents and log_entries
- **Pagination**: Large datasets are automatically paginated
- **Parallel Execution**: Multiple tables can be ingested in parallel

## Security

- **API Token**: Stored securely in Unity Catalog connection
- **Encryption**: Data encrypted in transit and at rest
- **Access Control**: Leverage Unity Catalog's access controls
- **Audit**: All pipeline runs are logged in SDP event logs

## License

This connector is part of the Databricks Labs Lakeflow Community Connectors project.

## Contributing

Contributions are welcome! Please submit pull requests to the main repository.

## Changelog

### Version 1.0.0 (Initial Release)
- Support for 8 PagerDuty resources
- Incremental sync for incidents and log entries
- SCD Type 1, Type 2, and Append-Only modes
- Configurable filters and options
- Comprehensive documentation

## 📊 Dashboard Preview

![PagerDuty Incident Intelligence Dashboard](dashboard-screenshot.png)

## ✨ Key Features

- **8 Data Sources**: incidents, users, services, schedules, escalation_policies, teams, log_entries, oncalls
- **Incremental Sync**: Efficient data loading with checkpoint support
- **150+ Incidents**: Real PagerDuty data ingestion
- **Real-time Analytics**: Live dashboard with multiple visualization types
- **Delta Lake Integration**: Optimized storage and queries

## 🚀 Live Demo

- [View Dashboard] https://e2-dogfood.staging.cloud.databricks.com/dashboardsv3/01f0ed6c3cd7181f82d6da6012ea28f1/published?o=6051921418418893
- [View Workspace] https://e2-dogfood.staging.cloud.databricks.com/browse/folders/3782812667577888?o=6051921418418893
