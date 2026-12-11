# data_clean.csv — data dictionary

| Column | Type | Meaning |
|---|---|---|
| truck_id | text | salted SHA-256 code of the plate (12 chars); same truck = same code within this dataset |
| plate_pattern | text | plate format only: digits → 9, Latin letters → A (e.g. 999AAA99); Chinese plates start with a character |
| plate_origin | text | KZ (999AAA99 / 999AA99), CN (starts with a Chinese character), other_foreign |
| is_kz_plate | 0/1 | 1 if plate_origin = KZ |
| date | date | booked slot date |
| hour | int 0–23 | booked slot hour (start) |
| weekday | text | day of week of the slot |
| is_weekend | 0/1 | Saturday or Sunday |
| is_night | 0/1 | slot hour 00–05 |
| status_raw | text | status as shown in the registry (Russian) |
| status | text | crossed / withdrawn_by_carrier / annulled / overdue / check_failed / not_paid |
| is_failed | 0/1 | target: pass annulled or overdue |
| is_withdrawn | 0/1 | pass withdrawn by the carrier |
| day_load | int | bookings with a final status on that date |
| is_busy_day | 0/1 | day_load above the median of the 42 days |
| slot_load | int | bookings in the same date and hour |
| truck_bookings | int | bookings of the same truck in the 42 days |
| temp_min_c | float | daily minimum temperature, Almaty airport (°C) |
| snow_reported | 0/1 | snow reported at Almaty airport that day |
