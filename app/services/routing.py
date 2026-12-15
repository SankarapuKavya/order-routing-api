
from sqlalchemy import text

from app.models import Driver, Truck, Order, Assignment
from app.services.distance import calculate_trip_distance
from app.services.scoring import calculate_score


def route_order(db, order_id):
    try:
        # Lock SQLite for this routing transaction.
        # This prevents two requests reserving the same resources.
        db.execute(text("BEGIN IMMEDIATE"))

        # Find the order
        order = db.query(Order).filter_by(
            order_id=order_id
        ).first()

        if not order:
            db.rollback()
            raise ValueError("Order not found")

        # Check whether this order was already routed
        existing = db.query(Assignment).filter_by(
            order_id=order_id
        ).first()

        if existing and existing.status in ["assigned", "completed"]:
            driver = db.query(Driver).filter_by(
                driver_id=existing.driver_id
            ).first()

            truck = db.query(Truck).filter_by(
                truck_id=existing.truck_id
            ).first()

            db.commit()

            return {
    "status": existing.status,
    "order_id": order_id,

    "driver": driver.name,
    "driver_id": driver.driver_id,
    "truck_id": truck.truck_id,

    "driver_details": {
        "licence_class": driver.licence_class,
        "rating": driver.rating
    },

    "truck_details": {
        "type": truck.type,
        "capacity_kg": truck.capacity_kg,
        "capacity_m3": truck.capacity_m3
    },

    "estimated_hours": round(existing.estimated_hours, 2),
    "distance_km": round(existing.distance_km, 2),
    "reason": existing.reason
}

        drivers = db.query(Driver).all()
        trucks = db.query(Truck).all()

        # Resources already reserved by other open assignments
        assigned_driver_ids = {
            item.driver_id
            for item in db.query(Assignment).filter_by(
                status="assigned"
            ).all()
        }

        assigned_truck_ids = {
            item.truck_id
            for item in db.query(Assignment).filter_by(
                status="assigned"
            ).all()
        }

        valid_pairs = []
        blocked = {}

        def reject(rule, message):
            blocked.setdefault(rule, set()).add(message)

        # Check every possible driver and truck combination
        for driver in drivers:
            for truck in trucks:

                errors = []

                # Rule 1: Availability
                if truck.status != "available":
                    errors.append(("Rule 1", "Truck is not available"))

                if not driver.on_duty:
                    errors.append(("Rule 1", "Driver is not on duty"))

                if driver.driver_id in assigned_driver_ids:
                    errors.append(("Rule 1", "Driver already has an open order"))

                if truck.truck_id in assigned_truck_ids:
                    errors.append(("Rule 1", "Truck already has an open order"))

                # Rule 2: Capacity
                if truck.capacity_kg < order.weight_kg:
                    errors.append(("Rule 2", "Truck weight capacity is insufficient"))

                if truck.capacity_m3 < order.volume_m3:
                    errors.append(("Rule 2", "Truck volume capacity is insufficient"))

                # Rule 3: Temperature control
                if order.temp_controlled and not truck.refrigerated:
                    errors.append(("Rule 3", "Truck is not refrigerated"))

                # Rule 4: Hazmat
                if order.hazmat and not truck.hazmat_approved:
                    errors.append(("Rule 4", "Truck is not hazmat approved"))

                if order.hazmat and not driver.hazmat_certified:
                    errors.append(("Rule 4", "Driver is not hazmat certified"))

                # Rule 5: Heavy vehicle licence
                if truck.gvw_kg > 7500 and driver.licence_class != "HMV":
                    errors.append(("Rule 5", "Driver needs an HMV licence"))

                # Rule 6: Same depot
                if driver.depot != truck.depot:
                    errors.append(("Rule 6", "Driver and truck are at different depots"))

                # Calculate distance only for matching depots
                if driver.depot == truck.depot:

                    try:
                        depot_distance, delivery_distance, total_distance = (
                            calculate_trip_distance(truck.depot, order)
                        )

                        # Rule 8: Pickup within 100 km
                        if depot_distance > 100:
                            errors.append((
                                "Rule 8",
                                "Pickup is more than 100 km from the depot"
                            ))

                        # Rule 7: Daily driving limit
                        estimated_hours = total_distance / 40 + 0.5

                        if driver.hours_driven_today + estimated_hours > 9:
                            errors.append((
                                "Rule 7",
                                "Driver would exceed 9 driving hours"
                            ))

                    except KeyError:
                        errors.append((
                            "Depot",
                            "Unknown depot location"
                        ))

                if errors:
                    for rule, message in errors:
                        reject(rule, message)
                    continue

                # This pair passed all hard rules
                score = calculate_score(order, driver, truck)

                valid_pairs.append({
                    "driver": driver,
                    "truck": truck,
                    "distance": total_distance,
                    "estimated_hours": estimated_hours,
                    "score": score
                })

        # No valid driver and truck combination
        if not valid_pairs:

            db.rollback()

            return {
                "status": "not_assigned",
                "order_id": order_id,
                "message": "No valid driver and truck combination found",
                "blocked_by": [
                    {
                        "rule": rule,
                        "reasons": sorted(messages)
                    }
                    for rule, messages in sorted(blocked.items())
                ]
            }

        # Select the best pair
        valid_pairs.sort(key=lambda item: item["score"])
        best = valid_pairs[0]

        driver = best["driver"]
        truck = best["truck"]

        reason = (
            f"Selected {truck.truck_id} because it has suitable capacity. "
            f"Selected {driver.name} based on the order priority and driver "
            f"rating. Both resources passed all eight routing rules."
        )

        # Save assignment
        if existing:
            # Reuse a cancelled assignment record
            existing.driver_id = driver.driver_id
            existing.truck_id = truck.truck_id
            existing.distance_km = best["distance"]
            existing.estimated_hours = best["estimated_hours"]
            existing.reason = reason
            existing.status = "assigned"

            assignment = existing

        else:
            assignment = Assignment(
                order_id=order_id,
                driver_id=driver.driver_id,
                truck_id=truck.truck_id,
                distance_km=best["distance"],
                estimated_hours=best["estimated_hours"],
                reason=reason,
                status="assigned"
            )

            db.add(assignment)

        db.commit()

        return {
    "status": "assigned",
    "order_id": order_id,

    "driver": driver.name,
    "driver_id": driver.driver_id,
    "truck_id": truck.truck_id,

    "driver_details": {
        "licence_class": driver.licence_class,
        "rating": driver.rating
    },

    "truck_details": {
        "type": truck.type,
        "capacity_kg": truck.capacity_kg,
        "capacity_m3": truck.capacity_m3
    },

    "distance_km": round(best["distance"], 2),
    "estimated_hours": round(best["estimated_hours"], 2),
    "reason": reason
}
    except Exception:
        db.rollback()
        raise
