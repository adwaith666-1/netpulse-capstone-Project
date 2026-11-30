# NetPulse: Network Monitoring Architecture

A small FastAPI modular monolith demonstrating layered responsibilities and in-memory device monitoring. It does not ping real equipment and is not a production monitoring platform.

## Run

Python 3.11 or newer is recommended.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for Swagger UI. Run the service tests from the project root:

```bash
python -m pytest -q
```

## API

The API exposes `POST /devices`, `GET /devices`, `GET /devices/{device_id}`, `PATCH /devices/{device_id}/status`, `GET /alerts`, and `GET /health`. Device types are `router`, `switch`, or `server`; status is `online` or `offline`. IP addresses must be valid IPv4 addresses. Invalid input returns 422, duplicate IDs return 409, and missing IDs return 404.

Device and alert data are stored in memory and reset when the application restarts. An alert is created only when an existing device transitions from online to offline; starting offline or repeating the same offline update creates no alert.

## Architecture

- `app/routes/devices.py` defines HTTP endpoints, response schemas, and maps domain exceptions to HTTP errors.
- `app/services/device_service.py` owns registration, lookup, and transition business rules.
- `app/repositories/device_repository.py` owns in-memory dictionaries/lists and returns copies.
- `app/events.py` creates UTC offline alerts and persists them only through the repository method.
- `app/models.py` validates request and response data, including IPv4 addresses.

These layers form one deployable modular monolith. Later, the repository implementation can be replaced with database storage while keeping service business rules independent of HTTP and storage details. FastAPI builds `/openapi.json` from the registered routes and their Pydantic request/response models; Swagger UI at `/docs` renders that contract.
