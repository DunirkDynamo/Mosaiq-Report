# Tally Subsequent Treatment Types (8. Phys QA)

## What this script does

This script tallies answers to the Physics QA question used to classify
**subsequent treatment types** for patients who have **subsequent radiation
courses**.

It:

1. Connects to the configured MOSAIQ database.
2. Queries answer data using the selected `question_id`, `view_id`, and `cutoff_date`.
3. Builds four report sections focused on treatment-type tallying:
   - overall answer tally
   - monthly answer tally (since cutoff date)
   - form usage summary
   - detailed answer records
4. Exports timestamped output files:
   - 4 CSV files
   - 1 Excel workbook

## Typical use case

Use this when you need counts and trends of subsequent treatment types for
patients with subsequent courses.

## Input fields in the GUI

- ODBC Driver
- SQL Server
- Database
- Cutoff Date (YYYY-MM-DD)
- Question ID
- View ID
- Output Folder
