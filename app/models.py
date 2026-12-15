
from sqlalchemy import Column, String, Integer, Float, Boolean, ForeignKey, DateTime
from sqlalchemy.sql import func

from app.database import Base


# Driver table
class Driver(Base):
    __tablename__ = "drivers"

    driver_id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    licence_class = Column(String, nullable=False)
    hazmat_certified = Column(Boolean, nullable=False)
    depot = Column(String, nullable=False)
    hours_driven_today = Column(Float, nullable=False)
    on_duty = Column(Boolean, nullable=False)
    rating = Column(Float, nullable=False)


# Truck table
class Truck(Base):
    __tablename__ = "trucks"

    truck_id = Column(String, primary_key=True)
    type = Column(String, nullable=False)
    capacity_kg = Column(Integer, nullable=False)
    capacity_m3 = Column(Float, nullable=False)
    gvw_kg = Column(Integer, nullable=False)
    refrigerated = Column(Boolean, nullable=False)
    hazmat_approved = Column(Boolean, nullable=False)
    depot = Column(String, nullable=False)
    status = Column(String, nullable=False)


# Order table
class Order(Base):
    __tablename__ = "orders"

    order_id = Column(String, primary_key=True)
    customer = Column(String, nullable=False)
    pickup_lat = Column(Float, nullable=False)
    pickup_lon = Column(Float, nullable=False)
    drop_lat = Column(Float, nullable=False)
    drop_lon = Column(Float, nullable=False)
    weight_kg = Column(Integer, nullable=False)
    volume_m3 = Column(Float, nullable=False)
    temp_controlled = Column(Boolean, nullable=False)
    hazmat = Column(Boolean, nullable=False)
    priority = Column(String, nullable=False)


# Assignment table
class Assignment(Base):
    __tablename__ = "assignments"

    order_id = Column(String, ForeignKey("orders.order_id"), primary_key=True)
    driver_id = Column(String, ForeignKey("drivers.driver_id"), nullable=False)
    truck_id = Column(String, ForeignKey("trucks.truck_id"), nullable=False)
    distance_km = Column(Float, nullable=False)
    estimated_hours = Column(Float, nullable=False)
    reason = Column(String, nullable=False)
    status = Column(String, default="assigned", nullable=False)
    created_at = Column(DateTime, server_default=func.now())
