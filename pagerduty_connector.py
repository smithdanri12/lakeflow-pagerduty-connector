"""
PagerDuty Lakeflow Community Connector

This connector enables ingestion of data from PagerDuty into Databricks using Lakeflow.
Supports multiple resources including incidents, users, services, schedules, and more.
"""

import requests
from typing import Iterator, Optional
from datetime import datetime, timedelta
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    IntegerType,
    TimestampType,
    BooleanType,
    ArrayType,
    MapType,
)


class LakeflowConnect:
    """PagerDuty connector implementation for Lakeflow."""

    # Supported tables/resources
    SUPPORTED_TABLES = [
        "incidents",
        "users",
        "services",
        "schedules",
        "escalation_policies",
        "teams",
        "log_entries",
        "oncalls",
    ]

    # Tables that support incremental sync
    INCREMENTAL_TABLES = ["incidents", "log_entries"]

    def __init__(self, options: dict[str, str]) -> None:
        """
        Initialize the PagerDuty connector.

        Args:
            options: Dictionary containing connection parameters
                - api_token: PagerDuty API token (required)
                - base_url: API base URL (optional, defaults to https://api.pagerduty.com)
        """
        self.api_token = options.get("api_token")
        if not self.api_token:
            raise ValueError("api_token is required in connection options")

        self.base_url = options.get("base_url", "https://api.pagerduty.com")
        self.headers = {
            "Authorization": f"Token token={self.api_token}",
            "Accept": "application/vnd.pagerduty+json;version=2",
            "Content-Type": "application/json",
        }
        self.page_size = 100  # Maximum page size for PagerDuty API

    def _make_request(
        self, endpoint: str, params: Optional[dict] = None
    ) -> dict:
        """
        Make a request to the PagerDuty API.

        Args:
            endpoint: API endpoint (e.g., '/incidents')
            params: Query parameters

        Returns:
            JSON response as dictionary
        """
        url = f"{self.base_url}{endpoint}"
        params = params or {}

        response = requests.get(url, headers=self.headers, params=params)
        response.raise_for_status()
        return response.json()

    def _paginate(
        self, endpoint: str, params: Optional[dict] = None
    ) -> Iterator[dict]:
        """
        Paginate through API results.

        Args:
            endpoint: API endpoint
            params: Query parameters

        Yields:
            Individual records from the API
        """
        params = params or {}
        params["limit"] = self.page_size
        offset = 0
        more = True

        while more:
            params["offset"] = offset
            response = self._make_request(endpoint, params)

            # Determine the key for the resource list
            resource_key = endpoint.strip("/")
            if resource_key in response:
                items = response[resource_key]
            else:
                # Fallback: try to find the list in the response
                items = []
                for key, value in response.items():
                    if isinstance(value, list) and len(value) > 0:
                        items = value
                        break

            for item in items:
                yield item

            # Check if there are more results
            more = response.get("more", False)
            offset += self.page_size

    def list_tables(self) -> list[str]:
        """
        List all supported tables.

        Returns:
            List of table names
        """
        return self.SUPPORTED_TABLES

    def get_table_schema(
        self, table_name: str, table_options: dict[str, str]
    ) -> StructType:
        """
        Get the schema for a specific table.

        Args:
            table_name: Name of the table
            table_options: Additional table-specific options

        Returns:
            Spark StructType schema
        """
        schemas = {
            "incidents": StructType(
                [
                    StructField("id", StringType(), False),
                    StructField("incident_number", IntegerType(), True),
                    StructField("title", StringType(), True),
                    StructField("description", StringType(), True),
                    StructField("status", StringType(), True),
                    StructField("urgency", StringType(), True),
                    StructField("created_at", TimestampType(), True),
                    StructField("updated_at", TimestampType(), True),
                    StructField("service", MapType(StringType(), StringType()), True),
                    StructField(
                        "assignments",
                        ArrayType(MapType(StringType(), StringType())),
                        True,
                    ),
                    StructField(
                        "escalation_policy", MapType(StringType(), StringType()), True
                    ),
                    StructField("priority", MapType(StringType(), StringType()), True),
                    StructField("incident_key", StringType(), True),
                ]
            ),
            "users": StructType(
                [
                    StructField("id", StringType(), False),
                    StructField("name", StringType(), True),
                    StructField("email", StringType(), True),
                    StructField("time_zone", StringType(), True),
                    StructField("role", StringType(), True),
                    StructField("job_title", StringType(), True),
                    StructField(
                        "teams", ArrayType(MapType(StringType(), StringType())), True
                    ),
                    StructField(
                        "contact_methods",
                        ArrayType(MapType(StringType(), StringType())),
                        True,
                    ),
                ]
            ),
            "services": StructType(
                [
                    StructField("id", StringType(), False),
                    StructField("name", StringType(), True),
                    StructField("description", StringType(), True),
                    StructField("status", StringType(), True),
                    StructField("created_at", TimestampType(), True),
                    StructField("updated_at", TimestampType(), True),
                    StructField(
                        "escalation_policy", MapType(StringType(), StringType()), True
                    ),
                    StructField(
                        "teams", ArrayType(MapType(StringType(), StringType())), True
                    ),
                ]
            ),
            "schedules": StructType(
                [
                    StructField("id", StringType(), False),
                    StructField("name", StringType(), True),
                    StructField("time_zone", StringType(), True),
                    StructField("description", StringType(), True),
                    StructField(
                        "escalation_policies",
                        ArrayType(MapType(StringType(), StringType())),
                        True,
                    ),
                    StructField(
                        "users", ArrayType(MapType(StringType(), StringType())), True
                    ),
                ]
            ),
            "escalation_policies": StructType(
                [
                    StructField("id", StringType(), False),
                    StructField("name", StringType(), True),
                    StructField("description", StringType(), True),
                    StructField("num_loops", IntegerType(), True),
                    StructField(
                        "escalation_rules",
                        ArrayType(MapType(StringType(), StringType())),
                        True,
                    ),
                    StructField(
                        "services", ArrayType(MapType(StringType(), StringType())), True
                    ),
                    StructField(
                        "teams", ArrayType(MapType(StringType(), StringType())), True
                    ),
                ]
            ),
            "teams": StructType(
                [
                    StructField("id", StringType(), False),
                    StructField("name", StringType(), True),
                    StructField("description", StringType(), True),
                    StructField("default_role", StringType(), True),
                ]
            ),
            "log_entries": StructType(
                [
                    StructField("id", StringType(), False),
                    StructField("type", StringType(), True),
                    StructField("created_at", TimestampType(), True),
                    StructField("incident", MapType(StringType(), StringType()), True),
                    StructField("user", MapType(StringType(), StringType()), True),
                    StructField("channel", MapType(StringType(), StringType()), True),
                ]
            ),
            "oncalls": StructType(
                [
                    StructField("user", MapType(StringType(), StringType()), True),
                    StructField("schedule", MapType(StringType(), StringType()), True),
                    StructField(
                        "escalation_policy", MapType(StringType(), StringType()), True
                    ),
                    StructField("escalation_level", IntegerType(), True),
                    StructField("start", TimestampType(), True),
                    StructField("end", TimestampType(), True),
                ]
            ),
        }

        if table_name not in schemas:
            raise ValueError(f"Unsupported table: {table_name}")

        return schemas[table_name]

    def read_table_metadata(
        self, table_name: str, table_options: dict[str, str]
    ) -> dict:
        """
        Read metadata for a table.

        Args:
            table_name: Name of the table
            table_options: Additional table-specific options

        Returns:
            Dictionary containing table metadata
        """
        return {
            "table_name": table_name,
            "supports_incremental": table_name in self.INCREMENTAL_TABLES,
            "primary_key": "id" if table_name != "oncalls" else None,
            "incremental_column": "created_at"
            if table_name in self.INCREMENTAL_TABLES
            else None,
        }

    def read_table(
        self, table_name: str, start_offset: dict, table_options: dict[str, str]
    ) -> tuple[Iterator[dict], dict]:
        """
        Read records from a table.

        Args:
            table_name: Name of the table to read
            start_offset: Starting offset for incremental reads
            table_options: Additional table-specific options

        Returns:
            Tuple of (iterator of records, end offset)
        """
        if table_name not in self.SUPPORTED_TABLES:
            raise ValueError(f"Unsupported table: {table_name}")

        endpoint = f"/{table_name}"
        params = {}

        # Handle incremental sync for supported tables
        if table_name in self.INCREMENTAL_TABLES:
            if start_offset and "created_at" in start_offset:
                # Use the last created_at timestamp as the starting point
                params["since"] = start_offset["created_at"]
            else:
                # First sync: get data from the last 30 days
                since_date = datetime.utcnow() - timedelta(days=30)
                params["since"] = since_date.isoformat()

            # Set the end time to now
            until_date = datetime.utcnow()
            params["until"] = until_date.isoformat()
            end_offset = {"created_at": until_date.isoformat()}
        else:
            # For non-incremental tables, use a simple counter
            end_offset = {"batch": (start_offset.get("batch", 0) + 1) if start_offset else 1}

        # Add any additional filters from table_options
        if "status" in table_options:
            params["statuses[]"] = table_options["status"].split(",")

        # Read and return data
        records = self._paginate(endpoint, params)

        return records, end_offset

    def _flatten_nested_objects(self, record: dict) -> dict:
        """
        Flatten nested objects to make them compatible with Spark schema.
        Converts nested objects to JSON strings if needed.

        Args:
            record: Record to flatten

        Returns:
            Flattened record
        """
        flattened = {}
        for key, value in record.items():
            if isinstance(value, dict):
                # Keep as dict for MapType fields
                flattened[key] = value
            elif isinstance(value, list):
                # Keep as list for ArrayType fields
                flattened[key] = value
            else:
                flattened[key] = value
        return flattened

