# Physics QA Report Export

## What this script does

This script runs the main Physics QA reporting workflow against MOSAIQ SQL Server data.

It:

1. Connects to the configured MOSAIQ database.
2. Queries Physics QA data using the selected `question_id`, `view_id`, and `cutoff_date`.
3. Builds four report sections:
   - overall answer tally
   - monthly answer tally (since cutoff date)
   - form usage summary
   - detailed answer records
4. Exports timestamped output files:
   - 4 CSV files
   - 1 Excel workbook

## Typical use case

Use this when you need the full reporting package for analysis, sharing, or audit-ready exports.

## Input fields in the GUI

- ODBC Driver
- SQL Server
- Database
- Cutoff Date (YYYY-MM-DD)
- Question ID
- View ID
- Output Folder
