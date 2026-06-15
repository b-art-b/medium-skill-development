import sys
import json
from datetime import datetime, timedelta
from snowflake.snowpark import Session


def detect_schema_drift(session: Session, schema_name: str, baseline_date: str = None) -> dict:
    if not baseline_date:
        baseline_date = (datetime.utcnow() - timedelta(days=7)).strftime("%Y-%m-%d")

    db, schema = schema_name.split(".") if "." in schema_name else (None, schema_name)

    results = {
        "schema": schema_name,
        "baseline_date": baseline_date,
        "tables_checked": 0,
        "changes": [],
        "breaking_changes": []
    }

    current_query = f"""
        SELECT TABLE_NAME, COLUMN_NAME, DATA_TYPE, IS_NULLABLE, ORDINAL_POSITION
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA = '{schema}'
        {"AND TABLE_CATALOG = '" + db + "'" if db else ""}
        ORDER BY TABLE_NAME, ORDINAL_POSITION
    """
    current_cols = session.sql(current_query).collect()

    history_query = f"""
        SELECT DISTINCT TABLE_NAME, COLUMN_NAME, DATA_TYPE, IS_NULLABLE
        FROM SNOWFLAKE.ACCOUNT_USAGE.COLUMNS
        WHERE TABLE_SCHEMA = '{schema}'
        {"AND TABLE_CATALOG = '" + db + "'" if db else ""}
        AND DELETED IS NULL
        AND CREATED < '{baseline_date}'
    """
    try:
        historical_cols = session.sql(history_query).collect()
    except Exception:
        historical_cols = []

    current_set = {(r["TABLE_NAME"], r["COLUMN_NAME"]): r for r in current_cols}
    historical_set = {(r["TABLE_NAME"], r["COLUMN_NAME"]): r for r in historical_cols}

    tables = set(r["TABLE_NAME"] for r in current_cols)
    results["tables_checked"] = len(tables)

    for key, hist in historical_set.items():
        if key not in current_set:
            change = {
                "table": key[0],
                "column": key[1],
                "type": "REMOVED",
                "breaking": True,
                "detail": f"Column {key[1]} was removed"
            }
            results["changes"].append(change)
            results["breaking_changes"].append(change)

    for key, curr in current_set.items():
        if key not in historical_set:
            change = {
                "table": key[0],
                "column": key[1],
                "type": "ADDED",
                "breaking": False,
                "detail": f"Column {key[1]} ({curr['DATA_TYPE']}) was added"
            }
            results["changes"].append(change)
        else:
            hist = historical_set[key]
            if curr["DATA_TYPE"] != hist["DATA_TYPE"]:
                change = {
                    "table": key[0],
                    "column": key[1],
                    "type": "TYPE_CHANGED",
                    "breaking": True,
                    "detail": f"Type changed from {hist['DATA_TYPE']} to {curr['DATA_TYPE']}"
                }
                results["changes"].append(change)
                results["breaking_changes"].append(change)

    return results


if __name__ == "__main__":
    schema = sys.argv[1] if len(sys.argv) > 1 else "UNKNOWN"
    baseline = sys.argv[2] if len(sys.argv) > 2 else None
    session = Session.builder.getOrCreate()
    result = detect_schema_drift(session, schema, baseline)
    print(json.dumps(result, indent=2))
