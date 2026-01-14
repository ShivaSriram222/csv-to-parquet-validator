# validate.py - Column-level checks, Row-level checks, Outputs (valid df, invalid df and errors in the columns which is included in report.json)


import csv
import json
import pandas as pd
from datetime import datetime


# Helper functions

def parse_value(value, dtype, fmt=None):
    # By default, we set fmt=None so that for non-datetime columns, the argument is ignored.
   
    if value == "" or value is None:
        return None, None  # will handle nullable later
    
    try:
        if dtype == "int":
            return int(value), None
        elif dtype == "float":
            return float(value), None
        elif dtype == "string":
            return str(value), None
        elif dtype == "datetime":
            return datetime.strptime(value, fmt), None
        else:
            return value, f"Unknown type {dtype}"
    except Exception as e:
        return None, f"Type conversion error: {e}"

def check_constraints(value, constraints):
    #Check column-level constraints like min, max, not_equal

    if value is None:
        return None  # skip if null
    
    if constraints is None:
        return None
    
    if "min" in constraints and value < constraints["min"]:
        return f"value {value} < min {constraints['min']}"
    if "max" in constraints and value > constraints["max"]:
        return f"value {value} > max {constraints['max']}"
    if "not_equal" in constraints and value == constraints["not_equal"]:
        return f"value {value} == forbidden {constraints['not_equal']}"
    
    return None


# Load schema


with open('schema.json', 'r') as f:
    schema = json.load(f)

columns_schema = schema['columns']
required_cols = [col['name'] for col in columns_schema if not col['nullable']]

# Load CSV

csv_file = '/Users/shivasriram/Desktop/csv_to_parquet/data/raw_data.csv'
df = pd.read_csv(csv_file, encoding='ISO-8859-1')


# Column-level checks


csv_columns = df.columns.tolist()
missing_cols = set(required_cols) - set(csv_columns)
if missing_cols:
    raise Exception(f"Missing required columns: {missing_cols}")

# Optional: warn if extra columns
extra_cols = set(csv_columns) - set([col['name'] for col in columns_schema])
if extra_cols:
    print(f"Warning: Extra columns detected: {extra_cols}")


# Row-level validation


valid_rows = []
invalid_rows = []

errors_by_column = {col['name']: 0 for col in columns_schema}

for idx, row in df.iterrows():
    row_errors = []
    
    for col in columns_schema:
        col_name = col['name']
        col_type = col['type']
        nullable = col['nullable']
        constraints = col.get('constraints', None)
        fmt = col.get('format', None)
        
        raw_value = row.get(col_name, None)
        
        # Null check
        if (raw_value == "" or pd.isna(raw_value)) and not nullable:
            row_errors.append(f"{col_name}: null in non-nullable")
            errors_by_column[col_name] += 1
            continue
        
        # Type & parse check
        value, type_error = parse_value(raw_value, col_type, fmt)
        if type_error:
            row_errors.append(f"{col_name}: {type_error}")
            errors_by_column[col_name] += 1
            continue
        
        # Constraint check
        constraint_error = check_constraints(value, constraints)
        if constraint_error:
            row_errors.append(f"{col_name}: {constraint_error}")
            errors_by_column[col_name] += 1
    
    if row_errors:
        row_dict = row.to_dict()
        row_dict['error_reasons'] = row_errors
        invalid_rows.append(row_dict)
    else:
        valid_rows.append(row.to_dict())


# Convert to DataFrames


valid_df = pd.DataFrame(valid_rows)
invalid_df = pd.DataFrame(invalid_rows)

print(f"Validation complete: {len(valid_df)} valid rows, {len(invalid_df)} invalid rows")
print("Errors by column:", errors_by_column)

