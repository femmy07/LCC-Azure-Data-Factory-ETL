# Local operation and troubleshooting

## Inspect a run

The output root contains warehouse.db and timestamped run folders. Only a folder with SUCCESS is eligible for downstream use. Wait for the process to exit successfully and reconcile the counts. Ignore failed or incomplete folders. A crash after commit and before the marker can leave a committed database without publishable output. Replay and use a full curated snapshot in that case.

| File | Meaning |
| --- | --- |
| audit.csv | Input, rejected, normalised, inserted, updated, unchanged and stored rows per table |
| quarantine.csv | Source table, logical CSV record number, reason and original fields as JSON |
| run.json | Batch identifier, totals and reason counts |
| curated | All current warehouse records, sorted by ID |
| changes | Only inserted and updated rows from this run |
| annual.csv | Annual measures with currency in pence |
| Dashboard.html | Browser view, currency in GBP |

Quality measures describe the incoming batch. Activity measures describe the whole retained database. On a replay, rejects are recorded again in the new batch folder. The warehouse does not accumulate rejected rows. The shared input is scanned every time unless delta files are supplied. Only changed rows are written. This is key-based incremental loading without a watermark.

## Failure handling

- Missing file or header mismatch — compare the nine input headers with generate.py. A malformed file aborts the transaction. A bad individual row goes to quarantine.
- Correct rejected data upstream. For example, confirm a missing reference before assigning a member ID. Do not invent operational data. Submit the corrected rows as a new batch with the original keys.
- A member correction that would invalidate existing activity aborts the whole local transaction. Resolve contradictory dates and recheck the approved input before retrying.
- For a clean rehearsal choose a new work directory. For rollback, stop all writers before taking a verified offline database copy. Restore to a separate folder and compare counts. Do not delete the original to reset the demo.
- The labs assume trusted fictional data. Quarantine, logs and exports can carry input values. Keep them out of public repositories. No real data processing approval, retention policy or production access controls are implied.
