
# Order Routing API

A Python-based logistics order routing service that automatically selects the best available driver and truck for delivery orders.

## Tech Stack

- Python 3.11
- FastAPI
- SQLite
- SQLAlchemy
- Pandas
- Pydantic
- Pytest

## Features

- Automatic driver and truck selection.
- Eight hard routing rules.
- Haversine distance calculation.
- Driver and truck capacity validation.
- Temperature-controlled and hazardous material support.
- Priority-based batch routing.
- Assignment tracking.
- Assignment cancellation.
- Delivery completion.
- Duplicate request handling.
- SQLite persistence.

## Project Structure

```text
order_routing_api/
├── app/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── init_db.py
│   ├── routers/
│   └── services/
├── data/
├── docs/
├── tests/
├── requirements.txt
└── README.md
```

## Setup Instructions

### 1. Clone the repository

```bash
git clone <your-private-repository-url>
cd order_routing_api
```

### 2. Create and activate virtual environment

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Generate sample data

```bash
python scripts/generate_sample_data.py
```

### 5. Initialize database

```bash
python -m app.init_db
```

### 6. Start API

```bash
uvicorn app.main:app --reload
```

Swagger documentation: http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Health check |
| GET | /drivers/ | List drivers |
| GET | /trucks/ | List trucks |
| POST | /orders/route | Route one order |
| POST | /orders/route-batch | Route multiple orders |
| GET | /assignments/ | List assignments |
| GET | /assignments/{order_id} | Get assignment |
| DELETE | /assignments/{order_id} | Cancel assignment |
| POST | /assignments/{order_id}/complete | Complete delivery |

## Routing Rules

An assignment is accepted only when all eight rules pass:

1. Truck is available and driver is on duty.
2. Truck has sufficient weight and volume capacity.
3. Temperature-controlled orders require refrigerated trucks.
4. Hazmat orders require an approved truck and certified driver.
5. Trucks above 7,500 kg GVW require an HMV licence.
6. Driver and truck must belong to the same depot.
7. Driver must not exceed nine hours of daily driving.
8. Pickup must be within 100 km of the depot.

## Distance Calculation

Haversine formula is used to calculate straight-line distances.

Estimated trip hours:

```text
(depot_to_pickup + pickup_to_drop) / 40 + 0.5
```

## Scoring Strategy

Eligible pairs are ranked using the following priorities:

1. Avoid using hazmat-certified drivers unnecessarily.
2. Avoid using hazmat-approved trucks unnecessarily.
3. For express orders, prefer higher-rated drivers.
4. For standard orders, preserve higher-rated drivers for express orders where possible.
5. Prefer trucks with less excess capacity.
6. Prefer drivers with fewer hours already driven.

The lowest scoring pair is selected.

## Reliability and Error Handling

- Repeated requests with the same order ID and identical data reuse the existing order.
- Reusing an order ID with different data returns HTTP 409 Conflict.
- Existing assignments are returned instead of creating duplicate assignments.
- SQLite write transactions use `BEGIN IMMEDIATE` to serialize routing operations and protect resource allocation.
- Pydantic validates incoming order data, including coordinates, positive weight and volume, and priority values.
- Invalid API input is rejected with validation errors.
- Orders that cannot satisfy all routing rules are returned as not assigned, with blocking reasons.

## Assumptions

- Depot coordinates use approximate city-centre coordinates.
- Average driving speed is 40 km/h.
- Handling time is 30 minutes.
- Maximum daily driving time is nine hours.
- Invalid orders are rejected.
- Duplicate order IDs are not imported as separate orders.
- Original CSV files are not modified.
- SQLite stores assignments persistently.
- Batch orders are processed with express orders first, followed by larger orders.

## Data Quality

The supplied CSV files contain:

- 30 drivers.
- 32 trucks.
- 30 order rows.

Duplicate and invalid order records are excluded during import, leaving 27 valid orders.

## Running Tests

```bash
pytest -v
```

## Future Improvements

- Use a production database such as PostgreSQL.
- Add authentication and authorization.
- Integrate real road-distance and traffic APIs.
- Add structured logging and monitoring.
- Improve concurrent processing for multiple API workers.
