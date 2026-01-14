import os
import pandas as pd
import json
from datetime import datetime


# Paths

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(BASE_DIR, "data", "raw_data.csv")
SCHEMA_FILE = os.path.join(BASE_DIR, "schema.json")
VALID_PARQUET = os.path.join(BASE_DIR, "data", "valid.parquet")
INVALID_CSV = os.path.join(BASE_DIR, "data", "invalid_rows.csv")
REPORT_JSON = os.path.join(BASE_DIR, "report.json")


# Load CSV 

df = pd.read_csv(CSV_FILE, encoding='ISO-8859-1')  # no chardet needed


# Load Schema

with open(SCHEMA_FILE, 'r') as f:
    schema = json.load(f)


# Helper functions

def parse_value(value, dtype, fmt=None):
    if value == "" or pd.isna(value):
        return None, None
    try:
        if dtype == "int":
            return int(value), None
        elif dtype == "float":
            return float(value), None
        elif dtype == "string":
            return str(value), None
        elif dtype == "datetime":
            return datetime.strptime(value, fmt), None
    except Exception as e:
        return None, str(e)
    return value, None

def check_constraints(value, constraints):
    if value is None or not constraints:
        return None
    if "min" in constraints and value < constraints["min"]:
        return f"value {value} < min {constraints['min']}"
    if "max" in constraints and value > constraints["max"]:
        return f"value {value} > max {constraints['max']}"
    if "not_equal" in constraints and value == constraints["not_equal"]:
        return f"value {value} == disallowed {constraints['not_equal']}"
    return None


# Validate rows

valid_rows = []
invalid_rows = []

for _, row in df.iterrows():
    row_errors = []
    parsed_row = {}
    
    for col in schema["columns"]:
        col_name = col["name"]
        col_type = col["type"]
        nullable = col.get("nullable", True)
        constraints = col.get("constraints")
        fmt = col.get("format")
        
        raw_value = row.get(col_name)
        value, type_error = parse_value(raw_value, col_type, fmt)
        
        if type_error:
            row_errors.append(f"{col_name}: {type_error}")
        
        # Nullable check
        if value is None and not nullable:
            row_errors.append(f"{col_name}: null in non-nullable column")
        
        # Constraint check
        constraint_error = check_constraints(value, constraints)
        if constraint_error:
            row_errors.append(f"{col_name}: {constraint_error}")
        
        parsed_row[col_name] = value
    
    if row_errors:
        parsed_row["error_reasons"] = "; ".join(row_errors)
        invalid_rows.append(parsed_row)
    else:
        valid_rows.append(parsed_row)


# Write valid rows to Parquet

valid_df = pd.DataFrame(valid_rows)
valid_df.to_parquet(VALID_PARQUET, engine='pyarrow', index=False, compression='snappy')


# Write invalid rows to CSV

invalid_df = pd.DataFrame(invalid_rows)
invalid_df.to_csv(INVALID_CSV, index=False)


# Generate report.json

report = {
    "file": os.path.basename(CSV_FILE),
    "total_rows": len(df),
    "valid_rows": len(valid_rows),
    "invalid_rows": len(invalid_rows),
    "errors_by_column": {},
    "timestamp": datetime.now().isoformat(),
    "schema_version": schema.get("schema_version", "1.0")
}

for col in schema["columns"]:
    col_name = col["name"]
    report["errors_by_column"][col_name] = sum(
        col_name in r.get("error_reasons", "") for r in invalid_rows
    )

with open(REPORT_JSON, 'w') as f:
    json.dump(report, f, indent=4)

print(f"Validation complete: {len(valid_rows)} valid rows, {len(invalid_rows)} invalid rows")
print("Errors by column:", report["errors_by_column"])
