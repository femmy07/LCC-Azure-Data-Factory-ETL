# LCC Enterprise Data & Analytics Platform

**Project 07 · Azure Data Factory ETL · Barry Akintade · v1.0.0-rc.1**

An independent portfolio exercise inspired by Liberty Christian Connections. All records and figures are fictional. This is not an official LCC report or a deployed church service. No real membership, giving, pastoral, staff or child records are used. The period 2022–2026 includes simulated dates through 31 December 2026.

## What this demonstrates

How can a reporting team reconcile attendance, programme activity, digital reach and finances without inflating totals when different datasets are joined? This lab validates each source separately, quarantines exceptions, maintains a local relational warehouse and combines independently aggregated annual measures.

The runnable local ETL uses Python and SQLite. A separate Azure Data Factory template publishes the approved CSV exports from ADLS Gen2 into Azure SQL. It does not run the Python code. No Azure account is needed to run the local lab.

![ETL architecture](docs/architecture.png)

## Start on Windows

Extract the ZIP. Install Python 3.10 or newer if needed. Python 3.12 is the workflow target. No additional Python packages are required. Open PowerShell in the folder containing this README.

```powershell
./Run-LCC.ps1 -Test
./Run-LCC.ps1
```

If script execution is restricted, use Python directly. Open the Dashboard.html path printed by the second command in your browser.

```powershell
py -3 -m unittest discover -s tests -v
py -3 etl.py
py -3 delta_demo.py
```

On Linux or macOS substitute python3 for py -3. To preview without installing anything, open [sample/Dashboard.html](sample/Dashboard.html) locally in a browser with JavaScript enabled. Select Ministry activity and choose a year. The dashboard contains only aggregates and loads no remote assets.

## Reconciliation of the included input

| Dataset | Raw | Accepted | Rejected |
| --- | ---: | ---: | ---: |
| Departments | 20 | 20 | 0 |
| Members | 2,000 | 2,000 | 0 |
| Attendance | 50,000 | 49,920 | 80 |
| Finance | 20,000 | 19,980 | 20 |
| Visitors | 5,000 | 4,990 | 10 |
| Workers | 350 | 350 | 0 |
| Digital | 15,000 | 15,000 | 0 |
| Registrations | 8,000 | 8,000 | 0 |
| Assets | 500 | 500 | 0 |
| **Total** | **100,870** | **100,760** | **110** |

The 110 rejected rows comprise 50 repeated attendance keys, 30 unmatched member references, 20 negative amounts and 10 calendar errors. The 200 normalised digital categories count once in accepted rows. The acceptance rate is 99.89%. The figures describe data processing, not ministry effectiveness.

## Reproduce and extend

- Run the launcher twice. The first clean load inserts 100,760 records. The next scan should report 100,760 unchanged, no inserts and no updates. Batch output folders are distinct.
- Run python delta_demo.py to update one digital record and add one new record, then replay both. The demo uses a disposable database and leaves your main warehouse unchanged.
- Run python etl.py --source PATH --work NEW_FOLDER for a separate lab. All nine headers are required. For incremental batches use a header-only file for each unchanged table. Supply the same work folder to continue an existing warehouse.
- Run python generate.py only to regenerate the packaged fictional fixtures. It replaces data/raw files. Do not point this project at operational church information.
- Review [data definitions](docs/DATA.md), [operating guide](docs/OPERATIONS.md) and [Azure pilot instructions](docs/AZURE.md).

## Verification

The local suite tests row reconciliation, referential integrity, normalisation, annual metrics, insert/update replay, rollback, schema consistency and ADF mappings. An optional Node.js test exercises the sample dashboard calculations and year selection. The GitHub workflow runs on Windows and Ubuntu without cloud credentials.

Azure deployment and live SQL behaviour have not been tested. The Azure deliverable is a release candidate for sandbox validation. The local processing model is intentionally small and memory-resident.
