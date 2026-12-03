# NetPulse: Hands-on 6

This separate copy extends Hands-on 5 with device registration and server-side inventory search and filters. It preserves the FastAPI application, SQLite data, seed script, and React dashboard. The Hands-on 5 folder and its database are not modified.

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

## Dashboard

In a second terminal, with the backend running:

```bash
cd frontend
npm install
npm run build
npm run dev
```

Open the Vite URL printed in the terminal. The development server proxies `/devices` to FastAPI on port 8000. The counts and inventory come from the API, not sample data in the frontend. Summary counts always reflect the full inventory, even when search and filters are active.

If port 8000 is occupied, start the backend with `python -m uvicorn app.main:app --port 8001` and start Vite with `VITE_API_PROXY_TARGET=http://127.0.0.1:8001 npm run dev -- --port 5174`.