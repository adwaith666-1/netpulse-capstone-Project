# NetPulse: Python Backend Fundamentals

This project implements the documented Hands-on 2 NetPulse behavior. The Hands-on 1 source project was not available in the workspace, so this folder reconstructs its documented endpoints and business rules before adding the Hands-on 2 repository contract, service summary, domain errors, simulated async probe, and tests.

## Run

Python 3.11 or newer is recommended.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the Swagger UI. Run tests and the asynchronous timing demo from the project root:

```bash
python -m pytest -q
python -m examples.async_probe_demo
```

## Behavior

The API provides `GET /health`, `POST /devices`, `GET /devices`, `GET /devices/{device_id}`, `PATCH /devices/{device_id}/status`, `GET /alerts`, `GET /devices/summary`, and `GET /devices/{device_id}/probe`. Duplicate registration maps to 409, unknown devices map to 404, and invalid request data maps to 422.

The `DeviceRepository` protocol separates the service from its in-memory dictionary/list implementation. Device status changes create an alert only for an online-to-offline transition; repeating the same offline update does not add another alert. The probe is a deterministic async simulation and does not change device state or alerts.

Storage is in memory only. Device and alert records reset whenever the application process restarts. This exercise intentionally adds no SQL, SQLite, ORM, migrations, external monitoring calls, or HTTP client dependency.
