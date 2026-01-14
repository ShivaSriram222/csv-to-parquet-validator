CSV → Parquet Pipeline with Schema Validation
Project Overview

This project implements a production-ready data ingestion pipeline that:

Reads a raw CSV file

Validates each row against a predefined schema

Splits the data into valid and invalid rows

Writes valid rows to Parquet for downstream ML/analytics

Writes invalid rows to CSV for debugging

Generates a JSON report summarizing validation results

This ensures data quality, prevents bad data from entering ML pipelines, and creates reproducible workflows.

Project Structure
my_project/
├── data/
│   └── raw_data.csv           # Input CSV
├── schema.json                # Schema definition
├── convert.py                 # Main pipeline
├── validate.py                # Optional script to test validation
├── valid.parquet              # Output: validated clean data
├── invalid_rows.csv           # Output: rows that failed validation
├── report.json                # Output: validation summary
└── README.md                  # This file

Schema Definition

Schema is defined in schema.json

Includes:

Column Name	Type	Nullable	Constraints / Rules
Column1	string	false	must exist
Column2	int	false	≥ 0
Column3	float	true	optional
Column4	datetime	false	must parse YYYY-MM-DD format

Customize schema.json for each new dataset.

How to Run

Install dependencies:

pip install pandas pyarrow


Place your CSV file in the data/ folder.

Define your schema in schema.json.

Run the pipeline:

python convert.py


Check outputs:

valid.parquet → clean data ready for ML

invalid_rows.csv → rows that failed validation

report.json → summary of row counts and errors

Output Example (report.json)
{
    "file": "raw_data.csv",
    "total_rows": 541909,
    "valid_rows": 406829,
    "invalid_rows": 135080,
    "errors_by_column": {
        "InvoiceNo": 0,
        "StockCode": 0,
        "Description": 0,
        "Quantity": 0,
        "InvoiceDate": 0,
        "UnitPrice": 2,
        "CustomerID": 135080,
        "Country": 0
    },
    "timestamp": "2026-01-13T14:23:45.123456",
    "schema_version": "1.0"
}

Key Features

Row-level validation: type, nullability, constraints

Automatic error tracking: logs error reasons for failed rows

Parquet output: columnar, compressed, typed — ready for ML

Reusable schema: easily swap in new datasets

Production-ready: minimal code changes needed for new data

Portfolio Notes

Built a schema-enforced ingestion pipeline that validates raw CSVs, isolates bad rows, and converts valid data into typed Parquet for downstream ML workflows.
Highlights data quality management — a key skill for ML/data engineers.