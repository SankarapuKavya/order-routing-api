
# Data Dictionary

## 1. Drivers (drivers.csv)

Contains information about delivery drivers.

| Column | Description | Data Type |
|---|---|---|
| driver_id | Unique driver identifier | String |
| name | Driver name | String |
| licence_class | Driving licence class (HMV/LMV) | String |
| hazmat_certified | Hazmat certification | Boolean |
| depot | Driver's depot code | String |
| hours_driven_today | Hours already driven today | Float |
| on_duty | Driver duty availability | Boolean |
| rating | Driver rating | Float |

## 2. Trucks (trucks.csv)

Contains truck specifications and availability.

| Column | Description | Data Type |
|---|---|---|
| truck_id | Unique truck identifier | String |
| type | Truck category | String |
| capacity_kg | Maximum load capacity | Integer |
| capacity_m3 | Maximum volume capacity | Float |
| gvw_kg | Gross vehicle weight | Integer |
| refrigerated | Refrigeration availability | Boolean |
| hazmat_approved | Hazmat transport approval | Boolean |
| depot | Truck's depot code | String |
| status | Truck availability status | String |

## 3. Orders (orders.csv)

Contains customer delivery requirements.

| Column | Description | Data Type |
|---|---|---|
| order_id | Order identifier | String |
| customer | Customer name | String |
| pickup_lat | Pickup latitude | Float |
| pickup_lon | Pickup longitude | Float |
| drop_lat | Drop latitude | Float |
| drop_lon | Drop longitude | Float |
| weight_kg | Required load weight | Integer |
| volume_m3 | Required load volume | Float |
| temp_controlled | Temperature control requirement | Boolean |
| hazmat | Hazardous material requirement | Boolean |
| priority | Order priority | String |

## 4. Data Quality Observations

- Duplicate order ID: O0001.
- O0028 has zero weight and volume.
- O0026 exceeds maximum available truck weight capacity.
- O0020 exceeds maximum available truck volume capacity.
- Two trucks are under maintenance.
- Two drivers are off duty.

## 5. Data Handling Assumptions

- IDs are treated as unique identifiers.
- Invalid orders are rejected with clear validation errors.
- Duplicate order IDs are not processed as separate orders.
- Original CSV files are preserved without modification.
- Invalid resource records should not be silently treated as valid.
