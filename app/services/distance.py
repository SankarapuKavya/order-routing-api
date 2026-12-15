
import math


# Approximate coordinates of depot city centres
DEPOT_COORDINATES = {
    "DEL": (28.6139, 77.2090),
    "BOM": (19.0760, 72.8777),
    "BLR": (12.9716, 77.5946),
    "HYD": (17.3850, 78.4867)
}


def haversine(lat1, lon1, lat2, lon2):
    earth_radius = 6371

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    lat_diff = lat2 - lat1
    lon_diff = lon2 - lon1

    a = (
        math.sin(lat_diff / 2) ** 2
        + math.cos(lat1) * math.cos(lat2)
        * math.sin(lon_diff / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return earth_radius * c


def calculate_trip_distance(depot, order):
    depot_lat, depot_lon = DEPOT_COORDINATES[depot]

    depot_to_pickup = haversine(
        depot_lat, depot_lon,
        order.pickup_lat, order.pickup_lon
    )

    pickup_to_drop = haversine(
        order.pickup_lat, order.pickup_lon,
        order.drop_lat, order.drop_lon
    )

    total_distance = depot_to_pickup + pickup_to_drop

    return depot_to_pickup, pickup_to_drop, total_distance
