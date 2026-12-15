# Tally Subsequent Treatment Types (8. Phys QA)

## What this script does

This script tallies answers to the Physics QA question used to classify
**subsequent treatment types** for patients who have **subsequent radiation
courses**.

It:

1. Connects to the configured MOSAIQ database.
2. Queries answer data using the selected `question_id` and `view_id`.
3. Builds three report sections focused on treatment-type tallying:
   - overall answer tally, including a total and each type's percentage of that total
   - monthly answer tally (since cutoff date)
   - detailed answer records (since cutoff date)
4. Exports three timestamped CSV files.

Overall percentages are rounded to two decimal places. If there are no answers,
the total is zero and its percentage is left blank.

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
