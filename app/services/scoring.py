
def calculate_score(order, driver, truck):

    # Avoid using specialized resources unnecessarily
    driver_hazmat_penalty = (
        1 if not order.hazmat and driver.hazmat_certified else 0
    )

    truck_hazmat_penalty = (
        1 if not order.hazmat and truck.hazmat_approved else 0
    )

    # Calculate truck capacity utilization
    weight_ratio = truck.capacity_kg / order.weight_kg
    volume_ratio = truck.capacity_m3 / order.volume_m3

    capacity_waste = max(weight_ratio, volume_ratio)

    # Express orders get higher-rated drivers
    if order.priority == "express":
        driver_score = -driver.rating
    else:
        # Preserve higher-rated drivers for express orders
        driver_score = driver.rating

    return (
        driver_hazmat_penalty,
        truck_hazmat_penalty,
        driver_score,
        capacity_waste,
        driver.hours_driven_today
    )
