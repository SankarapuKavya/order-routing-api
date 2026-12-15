
import pandas as pd
from pathlib import Path

from app.database import Base, engine, SessionLocal
from app.models import Driver, Truck, Order, Assignment


# Find the project data folder
DATA_FOLDER = Path(__file__).resolve().parent.parent / "data"


# Create database tables
Base.metadata.create_all(bind=engine)


def load_data():

    db = SessionLocal()

    try:
        # Read CSV files
        drivers = pd.read_csv(DATA_FOLDER / "drivers.csv")
        trucks = pd.read_csv(DATA_FOLDER / "trucks.csv")
        orders = pd.read_csv(DATA_FOLDER / "orders.csv")

        # Import drivers
        for row in drivers.to_dict(orient="records"):
            if not db.query(Driver).filter_by(
                driver_id=row["driver_id"]
            ).first():

                db.add(Driver(**row))

        # Import trucks
        for row in trucks.to_dict(orient="records"):
            if not db.query(Truck).filter_by(
                truck_id=row["truck_id"]
            ).first():

                db.add(Truck(**row))

        # Find duplicate order IDs
        duplicate_ids = orders[
            orders.duplicated(subset="order_id", keep=False)
        ]["order_id"].tolist()

        # Import valid orders
        for row in orders.to_dict(orient="records"):

            # Skip duplicate IDs
            if row["order_id"] in duplicate_ids:
                print("Skipped duplicate order:", row["order_id"])
                continue
            # Validate required fields
            required_fields = [
                "order_id", "customer",
                "pickup_lat", "pickup_lon",
                "drop_lat", "drop_lon",
                "weight_kg", "volume_m3",
                "temp_controlled", "hazmat", "priority"
            ]

            if any(pd.isna(row[field]) for field in required_fields):
                print("Skipped incomplete order:", row["order_id"])
                continue

            # Validate coordinates
            if not (-90 <= row["pickup_lat"] <= 90 and
                    -180 <= row["pickup_lon"] <= 180 and
                    -90 <= row["drop_lat"] <= 90 and
                    -180 <= row["drop_lon"] <= 180):
                print("Skipped invalid coordinates:", row["order_id"])
                continue

            # Reject zero or negative weight and volume
            if row["weight_kg"] <= 0 or row["volume_m3"] <= 0:
                print("Skipped invalid order:", row["order_id"])
                continue

            # Validate priority
            if row["priority"] not in ["standard", "express"]:
                print("Skipped unknown priority:", row["order_id"])
                continue

            # Avoid importing existing orders
            existing_order = db.query(Order).filter_by(
                order_id=row["order_id"]
            ).first()

            if not existing_order:
                db.add(Order(**row))

        # Save everything
        db.commit()

        print("Database created successfully!")
        print("Drivers:", db.query(Driver).count())
        print("Trucks:", db.query(Truck).count())
        print("Orders:", db.query(Order).count())

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    load_data()
