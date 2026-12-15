
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Driver, Assignment

router = APIRouter(prefix="/drivers", tags=["Drivers"])


@router.get("/")
def get_drivers(
    available_only: bool = False,
    db: Session = Depends(get_db)
):

    drivers = db.query(Driver).all()

    if available_only:
        assigned_ids = {
            item.driver_id
            for item in db.query(Assignment).filter_by(
                status="assigned"
            ).all()
        }

        drivers = [
            driver for driver in drivers
            if driver.on_duty and driver.driver_id not in assigned_ids
        ]

    return drivers
