# NetPulse: Database Integration and Python Runtime

This project extends the Desktop Hands-on 2 baseline with persistent SQLite storage using SQLAlchemy. The original course starter folder was not available in the workspace; the Hands-on 2 API contracts and service behavior are preserved from the local reconstructed baseline.

## Run

Python 3.11 or newer is recommended.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the Swagger UI. The default database is `netpulse.db` in the project working directory. It persists across server restarts and is excluded from Git. Run tests and the demos from the project root:

```bash
python -m pytest -q
python -m examples.async_probe_demo
python -m examples.sqlite_crud_demo
```

## Behavior

The API provides `GET /health`, `POST /devices`, `GET /devices`, `GET /devices/{device_id}`, `PATCH /devices/{device_id}/status`, `GET /alerts`, `GET /devices/summary`, and `GET /devices/{device_id}/probe`. Duplicate registration maps to 409, unknown devices map to 404, and invalid request data maps to 422. No public DELETE endpoint is provided.

The `DeviceRepository` protocol keeps the service independent of storage. The SQLite implementation uses one request-scoped SQLAlchemy session; its dependency commits after successful requests, rolls back on errors, and always closes the session. Device status and an offline alert are staged in the same transaction, and an alert is created only on an online-to-offline transition. Repeating the offline update adds no duplicate alert. The probe is a deterministic async simulation and does not change device state or alerts.

The CRUD demonstration uses a temporary SQLite database and deletes only its sample row. Automated database tests each use isolated temporary SQLite files and never touch the persistent `netpulse.db`.

## Runtime model

Uvicorn is the ASGI server and FastAPI is the ASGI application. ASGI supports async endpoints such as the simulated probe; its synchronous SQLAlchemy existence check runs in FastAPI's worker thread pool so it does not block the async event loop. This differs from the older synchronous WSGI interface, which does not directly provide ASGI's async request handling.
