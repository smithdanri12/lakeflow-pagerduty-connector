"""
Pipeline specification for PagerDuty connector.

This module defines the configuration schema for the PagerDuty ingestion pipeline.
"""

from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class TableConfiguration(BaseModel):
    """Configuration for individual table ingestion."""

    scd_type: Literal["SCD_TYPE_1", "SCD_TYPE_2", "APPEND_ONLY"] = Field(
        default="SCD_TYPE_1",
        description="Slowly Changing Dimension type for the table",
    )

    # PagerDuty-specific options
    status_filter: Optional[str] = Field(
        default=None,
        description="Filter incidents by status (comma-separated: triggered,acknowledged,resolved)",
    )

    lookback_days: Optional[int] = Field(
        default=30,
        description="Number of days to look back for initial sync (for incremental tables)",
    )


class IngestionObject(BaseModel):
    """Specification for a single object (table) to ingest."""

    type: Literal["table"] = Field(
        default="table", description="Type of object to ingest"
    )

    source_table: str = Field(
        ...,
        description="Name of the source table in PagerDuty (e.g., 'incidents', 'users')",
    )

    destination_catalog: Optional[str] = Field(
        default=None,
        description="Destination catalog in Unity Catalog. If not set, uses pipeline default.",
    )

    destination_schema: Optional[str] = Field(
        default=None,
        description="Destination schema in Unity Catalog. If not set, uses pipeline default.",
    )

    destination_table: Optional[str] = Field(
        default=None,
        description="Destination table name. If not set, uses source_table name.",
    )

    table_configuration: TableConfiguration = Field(
        default_factory=TableConfiguration,
        description="Table-specific configuration",
    )


class PagerDutyPipelineSpec(BaseModel):
    """
    Complete pipeline specification for PagerDuty ingestion.

    Example:
        {
            "connection_name": "pagerduty_connection",
            "objects": [
                {
                    "type": "table",
                    "source_table": "incidents",
                    "destination_catalog": "main",
                    "destination_schema": "pagerduty",
                    "destination_table": "incidents",
                    "table_configuration": {
                        "scd_type": "SCD_TYPE_2",
                        "status_filter": "triggered,acknowledged"
                    }
                },
                {
                    "type": "table",
                    "source_table": "users",
                    "table_configuration": {
                        "scd_type": "SCD_TYPE_1"
                    }
                }
            ]
        }
    """

    connection_name: str = Field(
        ...,
        description="Name of the Unity Catalog connection containing PagerDuty credentials",
    )

    objects: List[IngestionObject] = Field(
        ...,
        description="List of tables/objects to ingest from PagerDuty",
        min_items=1,
    )

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "connection_name": "pagerduty_connection",
                "objects": [
                    {
                        "type": "table",
                        "source_table": "incidents",
                        "destination_catalog": "main",
                        "destination_schema": "pagerduty",
                        "destination_table": "incidents",
                        "table_configuration": {
                            "scd_type": "SCD_TYPE_2",
                            "status_filter": "triggered,acknowledged",
                        },
                    },
                    {
                        "type": "table",
                        "source_table": "users",
                        "table_configuration": {"scd_type": "SCD_TYPE_1"},
                    },
                ],
            }
        }

