---
name: schema-drift-detector
description: Detects schema changes in Snowflake tables and alerts on unexpected column additions, removals, or type changes.
version: 1.0.0
author: skills-hub-team
category: governance
tags: schema, drift, monitoring, alerting
---

# Instructions

When the user asks about schema changes or schema drift detection:

1. Ask for the target schema (fully qualified DB.SCHEMA) if not provided
2. Run `schema_drift_detector.py` with the schema name as argument
3. Report any added, removed, or type-changed columns since the baseline date
4. Flag breaking changes: removed columns or type changes (may break downstream consumers)
5. Flag non-breaking changes: added nullable columns (safe for most consumers)
6. Suggest remediation for each breaking change

## Parameters

| Name | Type | Required | Description |
|------|------|----------|-------------|
| schema_name | string | yes | Fully qualified schema (e.g. DB.SCHEMA) |
| baseline_date | string | no | Compare against this date (default: 7 days ago) |

## Output

Returns JSON with fields: `schema`, `baseline_date`, `tables_checked`, `changes`, `breaking_changes`

## Requires

- IMPORTED PRIVILEGES ON DATABASE SNOWFLAKE
- USAGE on target database and schema
