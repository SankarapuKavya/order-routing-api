
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Truck, Assignment

router = APIRouter(prefix="/trucks", tags=["Trucks"])


@router.get("/")
def get_trucks(
    available_only: bool = False,
    db: Session = Depends(get_db)
):

    trucks = db.query(Truck).all()

    if available_only:
        assigned_ids = {
            item.truck_id
            for item in db.query(Assignment).filter_by(
                status="assigned"
            ).all()
        }

        trucks = [
            truck for truck in trucks
            if truck.status == "available"
            and truck.truck_id not in assigned_ids
        ]

    return trucks
