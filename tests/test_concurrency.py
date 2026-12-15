
from concurrent.futures import ThreadPoolExecutor
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import URL

from app.database import Base
from app.models import Driver, Truck, Order, Assignment
from app.services.routing import route_order


def test_two_orders_do_not_share_resources(tmp_path):

    db_path = tmp_path / "concurrency.db"

    engine = create_engine(
        URL.create("sqlite", database=str(db_path)),
        connect_args={
            "check_same_thread": False,
            "timeout": 30
        }
    )

    Base.metadata.create_all(bind=engine)

    TestSession = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    db = TestSession()

    try:
        # Create one driver
        db.add(Driver(
            driver_id="D_TEST",
            name="Test Driver",
            licence_class="LMV",
            hazmat_certified=False,
            depot="DEL",
            hours_driven_today=0,
            on_duty=True,
            rating=4.5
        ))

        # Create one truck
        db.add(Truck(
            truck_id="T_TEST",
            type="Regular",
            capacity_kg=1000,
            capacity_m3=10,
            gvw_kg=5000,
            refrigerated=False,
            hazmat_approved=False,
            depot="DEL",
            status="available"
        ))

        # Create two orders
        for order_id in ["O_TEST", "O_TEST_2"]:
            db.add(Order(
                order_id=order_id,
                customer="Test Customer",
                pickup_lat=28.6139,
                pickup_lon=77.2090,
                drop_lat=28.7000,
                drop_lon=77.3000,
                weight_kg=100,
                volume_m3=1,
                temp_controlled=False,
                hazmat=False,
                priority="standard"
            ))

        db.commit()

    finally:
        db.close()

    def route(order_id):
        session = TestSession()
        try:
            return route_order(session, order_id)
        finally:
            session.close()

    try:
        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(
                route,
                ["O_TEST", "O_TEST_2"]
            ))

        assigned = [
            result for result in results
            if result.get("status") == "assigned"
        ]

        assert len(assigned) == 1

        session = TestSession()
        try:
            assignments = session.query(Assignment).filter_by(
                status="assigned"
            ).all()

            assert len(assignments) == 1
        finally:
            session.close()

    finally:
        engine.dispose()
