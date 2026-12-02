# NetPulse: Hands-on 7

This separate copy extends Hands-on 6 with read-only SQLite device and alert analytics. It preserves registration, filters, the inventory dashboard and existing data. The earlier project folders and databases are not modified.

## Backend

From this directory, using Python 3.11 or newer:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/seed_devices.py
python scripts/seed_devices.py
python -m pytest -q
python -m uvicorn app.main:app --reload
```

The seed inserts the 15 demo devices only when their name and IP address are both absent. It does not update or delete existing records. Devices receive UUID string IDs, as this backend requires IDs to be supplied. The SQLite database is local and is not committed; when starting with an existing NetPulse database, copy it into this directory before seeding. Swagger is at http://127.0.0.1:8000/docs.

`GET /devices` returns a list and supports `status`, `device_type`, `search` (case-insensitive name match), `limit` (1-100), and `offset` (0 or greater). Results are sorted by device ID. Without pagination arguments all matches are returned; an offset without a limit uses a page size of 10.

`POST /devices` requires `device_id`, `name`, `device_type`, and `ip_address`. IDs use letters, numbers, underscores, or hyphens; names and types must not be blank, and IP addresses must be valid IPv4 or IPv6 addresses. `status` defaults to `online`. Duplicate IDs return 409, and invalid input returns 422.

`GET /analytics/devices` returns device totals, online/offline counts per device type, all-alert totals, alert counts per device (including zero), devices with more than one alert, and the latest alert per device. The overall alert count includes any alert whose device no longer exists; device-specific results only include existing devices. For timestamp ties, the greatest alert ID is the latest.

The queries use `devices(device_id, name, device_type, status)` and `alerts(id, device_id, message, timestamp)`. The left join preserves devices with no alerts, the inner join and `HAVING COUNT(*) > 1` find repeat alerts, and a correlated subquery selects each device's most recent alert. SQLite's `EXPLAIN QUERY PLAN` uses the existing `ix_alerts_device_id` index for the join, so no additional index was added.

## Demo Alerts And Backups

From the project directory, after seeding demo devices:

```bash
python scripts/seed_alerts.py
python scripts/seed_alerts.py
```

Each run backs up `netpulse.db` to a new file under `backups/` before writing. The first run inserts up to four explicitly marked alerts for existing demo devices, including two for the core router; later runs skip the same messages. The script prints the backup path and inserted IDs. The backup directory and SQLite database are not committed. To remove only these marked alerts, run `python scripts/seed_alerts.py --cleanup`; it also creates a backup first. Never run cleanup to restore a whole database: to restore a backup, stop the backend and manually replace the local database with the chosen backup after preserving any newer data.

The included evidence records the two seed runs, successful test and build results, dashboard, and Swagger analytics response. Screenshots reflect the local demonstration database; database contents are not included in the repository or source archive.

## Dashboard

In a second terminal, with the backend running:

```bash
cd frontend
npm install
npm run build
npm run dev
```

Open the Vite URL printed in the terminal. The development server proxies `/devices` to FastAPI on port 8000. The counts and inventory come from the API, not sample data in the frontend. Summary counts always reflect the full inventory, even when search and filters are active.

If port 8000 is occupied, start the backend with `python -m uvicorn app.main:app --port 8002` and start Vite with `VITE_API_PROXY_TARGET=http://127.0.0.1:8002 npm run dev -- --port 5175`.