# Date Diagnostics Export

## What this script does

This script runs date-field diagnostics for the selected MOSAIQ question/view pairing.

It:

1. Connects to the configured MOSAIQ database.
2. Queries date completeness and date ranges across key `ObsReq` fields.
3. Pulls a recent sample of detailed records (based on `sample_size`).
4. Exports timestamped output files:
   - summary CSV
   - details CSV

## Typical use case

Use this when validating which date fields are populated and how they vary over records before deeper report design or troubleshooting.

## Input fields in the GUI

- ODBC Driver
- SQL Server
- Database
- Question ID
- View ID
- Sample Size
- Output Folder
