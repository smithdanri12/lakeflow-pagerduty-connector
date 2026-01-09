# PagerDuty Connector - Quick Start Guide

Get up and running with the PagerDuty Lakeflow Community Connector in 5 minutes!

## Prerequisites

- ✅ Databricks workspace with Unity Catalog
- ✅ PagerDuty account with API access
- ✅ Permissions to create UC connections and pipelines

## Step 1: Get Your PagerDuty API Token (2 minutes)

1. Log in to [PagerDuty](https://app.pagerduty.com)
2. Go to **Integrations** → **API Access Keys**
3. Click **Create New API Key**
4. Name it: `Databricks Lakeflow Integration`
5. Select **Read-only** access
6. **Copy the token** (you won't see it again!)

## Step 2: Create Unity Catalog Connection

**⚠️ Important**: The UI for community connectors has known issues. **We strongly recommend using the CLI** or waiting for official release.

### Option A: Using CLI (Recommended)

1. Install and configure Databricks CLI:
```bash
pip3 install databricks-cli
databricks configure --token
# Enter workspace URL: https://your-workspace.cloud.databricks.com
# Enter your personal access token (from Settings → Developer → Access tokens)
```

2. Once the connector is approved and in the official repo, you can create connections via CLI

### Option B: Using UI (Has Known Issues)

1. In Databricks, click **Catalog** in left sidebar
2. Click **Connect** button (top right)
3. The UI requires manual configuration of `externalOptionsAllowList` - see hackathon documentation for details

**For Demo**: Focus on showing the code and test results rather than full pipeline deployment

## Step 3: Create Ingestion Pipeline (1 minute)

1. Click **+New** → **Add or upload data**
2. Under **Community Connectors**, select **PagerDuty**
3. Select `pagerduty_connection`
4. Click **Next**
5. Configure:
   - **Pipeline Name**: `pagerduty_ingestion`
   - **Event Log Location**: `main.pagerduty` (or your preferred catalog/schema)
   - **Root Path**: `/Workspace/Shared/connectors/pagerduty`
6. Click **Create Pipeline**

## Step 4: Configure Tables to Ingest (1 minute)

In the SDP editor, open `ingest.py` and update:

```python
pipeline_spec = PagerDutyPipelineSpec(
    connection_name="pagerduty_connection",  # Match your connection name
    objects=[
        {
            "type": "table",
            "source_table": "incidents",  # Start with incidents
            "table_configuration": {
                "scd_type": "SCD_TYPE_2",  # Track changes
            },
        },
    ],
)
```

**Save the file!**

## Step 5: Run the Pipeline (30 seconds)

1. Click **Start** button
2. Watch the pipeline run
3. Check the logs for progress

## Verify Success

After the pipeline completes:

```sql
-- Check ingested data
SELECT * FROM main.pagerduty.incidents LIMIT 10;

-- Count records
SELECT COUNT(*) FROM main.pagerduty.incidents;
```

## Next Steps

### Add More Tables

Update `ingest.py` to include additional tables:

```python
objects=[
    {"type": "table", "source_table": "incidents", ...},
    {"type": "table", "source_table": "users", ...},
    {"type": "table", "source_table": "services", ...},
]
```

### Schedule Regular Syncs

1. In the pipeline UI, click **Schedule**
2. Set frequency:
   - **Incidents**: Every 15-30 minutes (incremental)
   - **Users/Services**: Daily (snapshot)
3. Click **Save**

### Create Dashboards

Build dashboards to analyze your PagerDuty data:

```sql
-- Incidents by status
SELECT status, COUNT(*) as count
FROM main.pagerduty.incidents
GROUP BY status;

-- Incidents by service
SELECT service.name, COUNT(*) as incident_count
FROM main.pagerduty.incidents
GROUP BY service.name
ORDER BY incident_count DESC;

-- Average resolution time
SELECT 
  AVG(DATEDIFF(resolved_at, created_at)) as avg_days_to_resolve
FROM main.pagerduty.incidents
WHERE status = 'resolved';
```

## Common Issues

### ❌ "Connection failed"
- **Fix**: Verify API token is correct and not expired

### ❌ "No data ingested"
- **Fix**: Check that you have incidents in PagerDuty
- **Fix**: Verify `connection_name` matches in `ingest.py`

### ❌ "Permission denied"
- **Fix**: Ensure API token has read permissions
- **Fix**: Check UC catalog/schema permissions

## Getting Help

- 📖 Full documentation: See `README.md`
- 💬 Slack: #2026-community-connector-hackathon
- 🐛 Issues: GitHub repository

## Success! 🎉

You're now ingesting PagerDuty data into Databricks!

**Pro Tips**:
- Start with one table (incidents) to validate setup
- Use SCD_TYPE_2 for incidents to track status changes
- Schedule incremental tables more frequently
- Monitor pipeline runs for errors

---

**Need more details?** Check out the full [README.md](README.md) for advanced configuration options.

