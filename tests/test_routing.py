
import pytest

from app.models import Driver, Truck, Order, Assignment
from app.services.routing import route_order


@pytest.mark.parametrize(
    "change, expected_rule",
    [
        ("truck_status", "Rule 1"),
        ("driver_duty", "Rule 1"),
        ("weight", "Rule 2"),
        ("volume", "Rule 2"),
        ("refrigeration", "Rule 3"),
        ("hazmat_truck", "Rule 4"),
        ("hazmat_driver", "Rule 4"),
        ("licence", "Rule 5"),
        ("depot", "Rule 6"),
        ("hours", "Rule 7"),
        ("pickup_distance", "Rule 8")
    ]
)
def test_routing_rules(db, change, expected_rule):

    driver = db.query(Driver).first()
    truck = db.query(Truck).first()
    order = db.query(Order).first()

    if change == "truck_status":
        truck.status = "maintenance"

    elif change == "driver_duty":
        driver.on_duty = False

    elif change == "weight":
        order.weight_kg = 6000

    elif change == "volume":
        order.volume_m3 = 25

    elif change == "refrigeration":
        order.temp_controlled = True
        truck.refrigerated = False

    elif change == "hazmat_truck":
        order.hazmat = True
        truck.hazmat_approved = False

    elif change == "hazmat_driver":
        order.hazmat = True
        driver.hazmat_certified = False

    elif change == "licence":
        truck.gvw_kg = 8000
        driver.licence_class = "LMV"

    elif change == "depot":
        truck.depot = "BOM"

    elif change == "hours":
        driver.hours_driven_today = 8.6

    elif change == "pickup_distance":
        order.pickup_lat = 29.6139

    db.commit()

    result = route_order(db, order.order_id)

    assert result["status"] == "not_assigned"

    blocked_rules = [
        item["rule"] for item in result["blocked_by"]
    ]

    assert expected_rule in blocked_rules


def test_successful_routing(db):

    result = route_order(db, "O_TEST")

    assert result["status"] == "assigned"
    assert result["driver_id"] == "D001"
    assert result["truck_id"] == "T001"
    assert result["estimated_hours"] > 0
    assert result["distance_km"] > 0


def test_repeated_routing(db):

    first = route_order(db, "O_TEST")
    second = route_order(db, "O_TEST")

    assert first["driver_id"] == second["driver_id"]
    assert first["truck_id"] == second["truck_id"]

    assert db.query(Assignment).count() == 1


def test_assigned_driver_cannot_be_reused(db):

    first = route_order(db, "O_TEST")

    # Add another order at the same depot
    second_order = Order(
        order_id="O_TEST_2",
        customer="Second Customer",
        pickup_lat=28.6139,
        pickup_lon=77.2090,
        drop_lat=28.7000,
        drop_lon=77.3000,
        weight_kg=100,
        volume_m3=1,
        temp_controlled=False,
        hazmat=False,
        priority="standard"
    )

    db.add(second_order)
    db.commit()

    result = route_order(db, "O_TEST_2")

    assert result["status"] == "not_assigned"

def test_cancel_assignment(db):
    from app.routers.assignments import cancel_assignment

    route_order(db, "O_TEST")

    result = cancel_assignment("O_TEST", db)

    assignment = db.query(Assignment).filter_by(
        order_id="O_TEST"
    ).first()

    assert assignment.status == "cancelled"
    assert result["message"] == "Assignment cancelled successfully"


def test_complete_assignment(db):
    from app.routers.assignments import complete_assignment

    route_order(db, "O_TEST")

    driver = db.query(Driver).filter_by(
        driver_id="D001"
    ).first()

    old_hours = driver.hours_driven_today

    result = complete_assignment("O_TEST", db)

    db.refresh(driver)

    assignment = db.query(Assignment).filter_by(
        order_id="O_TEST"
    ).first()

    assert assignment.status == "completed"
    assert driver.hours_driven_today > old_hours
    assert result["status"] == "completed"


def test_complete_twice_does_not_add_hours_twice(db):
    from app.routers.assignments import complete_assignment

    route_order(db, "O_TEST")

    driver = db.query(Driver).filter_by(
        driver_id="D001"
    ).first()

    complete_assignment("O_TEST", db)

    first_hours = driver.hours_driven_today

    complete_assignment("O_TEST", db)

    db.refresh(driver)

    assert driver.hours_driven_today == first_hours
