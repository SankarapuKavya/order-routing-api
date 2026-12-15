
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import Driver, Truck, Order


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Base.metadata.create_all(bind=engine)

    TestingSession = sessionmaker(
        bind=engine,
        autocommit=False,
        autoflush=False
    )

    session = TestingSession()

    # Sample driver
    driver = Driver(
        driver_id="D001",
        name="Test Driver",
        licence_class="HMV",
        hazmat_certified=True,
        depot="DEL",
        hours_driven_today=0,
        on_duty=True,
        rating=4.8
    )

    # Sample truck
    truck = Truck(
        truck_id="T001",
        type="Heavy",
        capacity_kg=5000,
        capacity_m3=20,
        gvw_kg=7000,
        refrigerated=True,
        hazmat_approved=True,
        depot="DEL",
        status="available"
    )

    # Sample order
    order = Order(
        order_id="O_TEST",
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
    )

    session.add_all([driver, truck, order])
    session.commit()

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
