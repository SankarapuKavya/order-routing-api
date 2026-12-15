
from fastapi.testclient import TestClient

from app.main import app
from app.database import get_db

from app.models import Driver, Truck, Order


def test_api(db):

    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    client = TestClient(app)

    try:
        # Health endpoint
        response = client.get("/health")
        assert response.status_code == 200

        # List drivers
        response = client.get("/drivers/")
        assert response.status_code == 200

        # List trucks
        response = client.get("/trucks/")
        assert response.status_code == 200

        # Route an order
        order = {
            "order_id": "O_API",
            "customer": "API Customer",
            "pickup_lat": 28.6139,
            "pickup_lon": 77.2090,
            "drop_lat": 28.7000,
            "drop_lon": 77.3000,
            "weight_kg": 100,
            "volume_m3": 1,
            "temp_controlled": False,
            "hazmat": False,
            "priority": "standard"
        }

        response = client.post("/orders/route", json=order)
        assert response.status_code == 200
        assert response.json()["status"] == "assigned"

        # Retry the same request
        response = client.post("/orders/route", json=order)
        assert response.status_code == 200
        assert response.json()["status"] == "assigned"

        # Check assignment
        response = client.get("/assignments/O_API")
        assert response.status_code == 200

        # Cancel assignment
        response = client.delete("/assignments/O_API")
        assert response.status_code == 200

        # Check that it is cancelled
        response = client.get("/assignments/O_API")
        assert response.json()["status"] == "cancelled"

        # Test invalid weight
        order["order_id"] = "O_BAD"
        order["weight_kg"] = 0

        response = client.post("/orders/route", json=order)
        assert response.status_code == 422

    finally:
        app.dependency_overrides.clear()
