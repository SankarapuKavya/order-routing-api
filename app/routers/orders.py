
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Order, Assignment
from app.schemas import OrderCreate
from app.services.routing import route_order


router = APIRouter(prefix="/orders", tags=["Orders"])


def save_order(db, order_data):

    existing = db.query(Order).filter_by(
        order_id=order_data.order_id
    ).first()

    if existing:
        # A repeated ID must not represent different order data
        for field, value in order_data.model_dump().items():
            if getattr(existing, field) != value:
                raise HTTPException(
                    status_code=409,
                    detail="Order ID already exists with different data"
                )
        return existing

    order = Order(**order_data.model_dump())

    db.add(order)
    db.commit()
    db.refresh(order)

    return order


@router.post("/route")
def route_single_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db)
):

    save_order(db, order_data)

    try:
        return route_order(db, order_data.order_id)

    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to process routing request"
        )


@router.post("/route-batch")
def route_batch(
    orders: list[OrderCreate],
    db: Session = Depends(get_db)
):

    # Express orders are processed first.
    # Within the same priority, heavier orders go first.
    sorted_orders = sorted(
        orders,
        key=lambda order: (
            0 if order.priority == "express" else 1,
            -order.weight_kg,
            -order.volume_m3
        )
    )

    results = []

    for order_data in sorted_orders:

        try:
            save_order(db, order_data)

            result = route_order(db, order_data.order_id)

            results.append(result)

        except HTTPException as error:
            results.append({
                "order_id": order_data.order_id,
                "status": "error",
                "message": error.detail
            })

        except Exception:
            results.append({
                "order_id": order_data.order_id,
                "status": "error",
                "message": "Unable to process this order"
            })

    return {
        "total_orders": len(results),
        "results": results
    }
