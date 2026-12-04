from pathlib import Path
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "data" / "ev_charging_station_usage_grid_load.csv"


def main():
    df = pd.read_csv(CSV_PATH)
    df["date_time"] = pd.to_datetime(df["date_time"])
    df = df.drop_duplicates(subset=["record_id"]).dropna()

    cols = [
        "record_id",
        "date_time",
        "city_zone",
        "station_type",
        "vehicles_charged",
        "avg_charging_duration_minutes",
        "energy_dispensed_kwh",
        "grid_load_mw",
        "renewable_energy_used_percent",
        "peak_load_risk",
    ]
    rows = [tuple(x) for x in df[cols].itertuples(index=False, name=None)]

    conn = psycopg2.connect(
        host="localhost",
        port="5432",
        dbname="evchargeiq_db",
        user="postgres",
        password="Your_Paswword",
    )

    insert_sql = f"""
        INSERT INTO ev_charging_usage ({", ".join(cols)})
        VALUES %s
        ON CONFLICT (record_id) DO NOTHING;
    """

    with conn:
        with conn.cursor() as cur:
            execute_values(cur, insert_sql, rows)
            cur.execute("SELECT COUNT(*) FROM ev_charging_usage;")
            count = cur.fetchone()[0]

    conn.close()
    print(f"Loaded successfully. Total rows in ev_charging_usage: {count}")


if __name__ == "__main__":
    main()