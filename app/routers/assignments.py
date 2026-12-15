
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Assignment, Driver, Truck

router = APIRouter(prefix="/assignments", tags=["Assignments"])


# Get all assignments
@router.get("/")
def get_assignments(db: Session = Depends(get_db)):

    return db.query(Assignment).all()


# Get one assignment
@router.get("/{order_id}")
def get_assignment(
    order_id: str,
    db: Session = Depends(get_db)
):

    assignment = db.query(Assignment).filter_by(
        order_id=order_id
    ).first()

    if not assignment:
        raise HTTPException(404, "Assignment not found")

    return assignment


# Cancel assignment
@router.delete("/{order_id}")
def cancel_assignment(
    order_id: str,
    db: Session = Depends(get_db)
):

    assignment = db.query(Assignment).filter_by(
        order_id=order_id
    ).first()

    if not assignment:
        raise HTTPException(404, "Assignment not found")

    if assignment.status == "completed":
        raise HTTPException(
            409,
            "Completed assignment cannot be cancelled"
        )

    if assignment.status == "cancelled":
        return {
            "message": "Assignment is already cancelled",
            "order_id": order_id
        }

    assignment.status = "cancelled"

    db.commit()

    return {
        "message": "Assignment cancelled successfully",
        "order_id": order_id,
        "driver_id": assignment.driver_id,
        "truck_id": assignment.truck_id
    }


# Complete delivery
@router.post("/{order_id}/complete")
def complete_assignment(
    order_id: str,
    db: Session = Depends(get_db)
):

    assignment = db.query(Assignment).filter_by(
        order_id=order_id
    ).first()

    if not assignment:
        raise HTTPException(404, "Assignment not found")

    if assignment.status == "completed":
        return {
            "message": "Assignment already completed",
            "order_id": order_id
        }

    if assignment.status != "assigned":
        raise HTTPException(
            409,
            "Only active assignments can be completed"
        )

    driver = db.query(Driver).filter_by(
        driver_id=assignment.driver_id
    ).first()

    if not driver:
        raise HTTPException(404, "Driver not found")

    # Add completed trip hours to driver's daily hours
    driver.hours_driven_today += assignment.estimated_hours

    # Mark delivery completed
    assignment.status = "completed"

    db.commit()

    return {
        "message": "Delivery completed successfully",
        "order_id": order_id,
        "driver_id": driver.driver_id,
        "updated_hours": round(driver.hours_driven_today, 2),
        "status": "completed"
    }
