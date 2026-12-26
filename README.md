# AMFI Daily NAV Pipeline

This repository runs the daily AMFI mutual-fund NAV update. It fetches the latest NAV file, updates the monthly SQLite database, keeps only the current month's records, checks the database, and uploads the result to Google Drive.

The daily database is named `mf.db`. The Google Drive copy is the intended ongoing storage location. GitHub Releases are retained temporarily as a small recovery/continuity backup while the Drive-based download and dashboard integration are being verified.

## 1. What runs each day

The GitHub Actions workflow is **MF NAV Pipeline**:

1. Fetch the latest NAV text file from AMFI.
2. Place it temporarily in the runner's `data/` folder. The NAV text file is not committed to the repository.
3. Download the previous `mf.db` from the latest GitHub Release so the update continues from the existing database.
4. Insert or update the NAV records from the latest AMFI file.
5. Remove records dated before the first day of the current month (India time).
6. Check SQLite integrity and confirm that NAV records remain.
7. Create a GitHub Release backup.
8. Upload `mf.db` to the configured Google Drive file.
9. Check the output file.

The scheduled run is at **11:00 PM India time every day**. You can also start it manually from **GitHub → Actions → MF NAV Pipeline → Run workflow**.

## 2. Where the data is stored

- **Google Drive:** the ongoing daily `mf.db` file. The upload updates the existing Drive file, so its file ID remains stable.
- **GitHub Releases:** a temporary rolling backup. The cleanup workflow keeps only the three newest releases.
- **GitHub repository:** scripts and workflow configuration only. The downloaded NAV text file and generated database are temporary workflow files and should not be committed.

Do not manually upload `mf.db` or `data/latest_nav.txt` into the repository.

## 3. Database structure

The existing `nav_history` table is preserved:

| Column | Purpose |
|---|---|
| `scheme_code` | AMFI scheme code |
| `amc_name` | Fund house |
| `scheme_category` | Scheme category |
| `isin_div_payout_growth` | ISIN for the payout/growth option |
| `isin_div_reinvestment` | ISIN for the reinvestment option |
| `scheme_name` | Scheme name |
| `nav_value` | NAV value |
| `nav_date` | NAV date in YYYY-MM-DD format |

The primary key is `(scheme_code, nav_date)`. The daily cleanup does not change this schema.

## 4. Important files

| File | What it does |
|---|---|
| `.github/workflows/daily_pipeline.yml` | Runs the daily fetch, database update, checks, backup and Drive upload |
| `.github/workflows/deleteReleases.yml` | Weekly cleanup; keeps only the three newest releases |
| `scripts/fetch_nav.py` | Downloads the latest NAV text file from AMFI |
| `scripts/update_db.py` | Reads the AMFI text file and updates `mf.db` |
| `scripts/retain_current_month.py` | Removes records before the current month, using India time |
| `scripts/upload_to_drive.py` | Uploads and verifies `mf.db` in Google Drive |

## 5. Required GitHub Actions secrets

Open **Repository → Settings → Secrets and variables → Actions**.

These two repository secrets are required:

- `AMFI_DRIVE_UPLOAD_URL`: the Google Apps Script Web App URL.
- `AMFI_DRIVE_UPLOAD_TOKEN`: the private upload token configured in Apps Script.

Keep both values private. Do not paste them into source files, README, workflow logs, or chat.

If either secret is missing or incorrect, the Drive upload will not complete successfully. The pipeline is designed to fail if the upload request or its verification fails.

## 6. How to check a run

1. Open the repository's **Actions** tab.
2. Select **MF NAV Pipeline**.
3. Open the latest run.
4. Confirm that the steps for fetching NAV, updating the database, keeping current-month records, verifying the database, creating the backup, and uploading to Google Drive all succeeded.
5. In the upload step, look for **Google Drive upload successful**, the Drive file ID, and the uploaded size.

A green run is expected only when the upload and verification steps finish successfully.

## 7. Common problems and what to check

### NAV fetch fails
- Open the **Fetch NAV** step in the failed run.
- Check whether the AMFI NAV source is responding.
- Re-run the workflow after the source is available.

### No valid NAV records are inserted
- Open the **Update Database** step.
- Check the AMFI input format and the parser output.
- Do not bypass the validation or publish an empty database.

### Database integrity check fails
- Do not use the failed database.
- Keep the existing Google Drive database and investigate the run logs.
- The GitHub Release backups provide a short-term recovery copy while retained.

### Google Drive upload fails
- Check that both GitHub Actions secrets exist and are current.
- Check that the Apps Script Web App is deployed and that its folder/file settings are correct.
- Do not share the upload token when asking for help.
- Re-run the workflow after correcting the issue.

### The workflow cannot download the previous database
- Check the latest GitHub Release and confirm it contains the `mf.db` asset.
- Do not delete all releases while the pipeline still depends on the latest release to continue the database.

## 8. Release cleanup and GitHub storage

The **Delete Old Releases** workflow runs weekly and can also be started manually.

- It keeps the **three newest releases**, regardless of age.
- Older releases and their matching tags are deleted.
- Use **Run workflow** with `dry_run=true` first to see what would be deleted without deleting anything.
- Use `dry_run=false` to apply the cleanup.
- `keep_latest` can be changed for a manual run, but three is the normal setting.

The three-release limit is intentional: the newest release is used by the next daily run, and the other two provide a short rollback window. Once the Drive-based database download and dashboard have been proven stable, the release backup can be reviewed for removal.

## 9. Safe maintenance rules

- Do not change the `nav_history` table schema without checking the analytics engine first.
- Do not remove the Google Drive database or change its file ID as part of routine cleanup.
- Do not remove the release download step until the pipeline has a verified replacement source for the previous database.
- Do not commit generated `mf.db` files or daily NAV text files to Git.
- When investigating an error, start with the failed step's log in GitHub Actions and use this guide to identify the relevant file.
