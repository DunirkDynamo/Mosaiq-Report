# Tally Subsequent Treatment Types (8. Phys QA)

## What this script does

This script tallies answers to the Physics QA question used to classify
**subsequent treatment types** for patients who have **subsequent radiation
courses**.

It:

1. Connects to the configured MOSAIQ database.
2. Queries answer data using the fixed question ID `60189` and view ID `53352`.
3. Builds three report sections focused on treatment-type tallying:
   - overall answer tally, including a total and each type's percentage of that total
   - monthly answer tally
   - detailed answer records
4. Exports three timestamped CSV files.

All three outputs include records from the start date through the end date,
inclusive. The start date defaults to July 1, 2026, and the end date to today.
Existing saved cutoff dates become the start date.

Overall percentages are rounded to two decimal places. If there are no answers,
the total is zero and its percentage is left blank.

## Typical use case

Use this when you need counts and trends of subsequent treatment types for
patients with subsequent courses.

## Input fields in the GUI

- ODBC Driver
- SQL Server
- Database
- Start Date (YYYY-MM-DD)
- End Date (YYYY-MM-DD)
- Output Folder
