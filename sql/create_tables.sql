DROP TABLE IF EXISTS ev_charging_usage;

CREATE TABLE ev_charging_usage (
    record_id INT PRIMARY KEY,
    date_time TIMESTAMP NOT NULL,
    city_zone VARCHAR(30) NOT NULL,
    station_type VARCHAR(30) NOT NULL,
    vehicles_charged INT NOT NULL,
    avg_charging_duration_minutes NUMERIC(6, 2) NOT NULL,
    energy_dispensed_kwh NUMERIC(8, 2) NOT NULL,
    grid_load_mw NUMERIC(8, 2) NOT NULL,
    renewable_energy_used_percent NUMERIC(5, 2) NOT NULL,
    peak_load_risk VARCHAR(20) NOT NULL
);

SELECT
    city_zone,
    station_type,
    COUNT(*) AS total_records,
    ROUND(AVG(vehicles_charged)::numeric, 2) AS avg_vehicles_charged,
    ROUND(SUM(energy_dispensed_kwh)::numeric, 2) AS total_energy_kwh,
    ROUND(AVG(grid_load_mw)::numeric, 2) AS avg_grid_load_mw,
    ROUND(AVG(renewable_energy_used_percent)::numeric, 2) AS avg_renewable_pct
FROM ev_charging_usage
GROUP BY city_zone, station_type
ORDER BY total_energy_kwh DESC;

SELECT
    city_zone,
    peak_load_risk,
    COUNT(*) AS interval_count,
    ROUND(AVG(grid_load_mw)::numeric, 2) AS avg_grid_load_mw,
    ROUND(AVG(vehicles_charged)::numeric, 2) AS avg_vehicles_charged
FROM ev_charging_usage
GROUP BY city_zone, peak_load_risk
ORDER BY city_zone, peak_load_risk;

SELECT
    EXTRACT(HOUR FROM date_time)::int AS hour_of_day,
    COUNT(*) AS records_count,
    ROUND(AVG(vehicles_charged)::numeric, 2) AS avg_vehicles,
    ROUND(AVG(energy_dispensed_kwh)::numeric, 2) AS avg_energy_kwh,
    ROUND(AVG(grid_load_mw)::numeric, 2) AS avg_grid_load_mw
FROM ev_charging_usage
GROUP BY hour_of_day
ORDER BY hour_of_day;

WITH zone_ordered AS (
    SELECT
        record_id,
        date_time,
        city_zone,
        station_type,
        energy_dispensed_kwh,
        grid_load_mw,
        peak_load_risk,
        AVG(energy_dispensed_kwh) OVER (
            PARTITION BY city_zone
            ORDER BY date_time, record_id
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ) AS rolling_3_energy_kwh,
        RANK() OVER (
            PARTITION BY city_zone
            ORDER BY energy_dispensed_kwh DESC
        ) AS energy_rank_in_zone
    FROM ev_charging_usage
)
SELECT
    record_id,
    date_time,
    city_zone,
    station_type,
    energy_dispensed_kwh,
    ROUND(rolling_3_energy_kwh::numeric, 2) AS rolling_3_energy_kwh,
    energy_rank_in_zone,
    peak_load_risk
FROM zone_ordered
WHERE energy_rank_in_zone <= 5
ORDER BY city_zone, energy_rank_in_zone;