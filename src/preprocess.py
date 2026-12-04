import os
from pathlib import Path
import pandas as pd
import psycopg2
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"
CSV_PATH = BASE_DIR / "data" / "ev_charging_station_usage_grid_load.csv"

load_dotenv(dotenv_path=ENV_PATH, override=True)


def load_raw_data() -> pd.DataFrame:
    db_password = os.getenv("DB_PASSWORD")
    if db_password:
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
            dbname=os.getenv("DB_NAME", "evchargeiq_db"),
            user=os.getenv("DB_USER", "postgres"),
            password=db_password,
        )
        try:
            df = pd.read_sql("SELECT * FROM ev_charging_usage ORDER BY record_id;", conn)
        finally:
            conn.close()
    else:
        df = pd.read_csv(CSV_PATH)

    df["date_time"] = pd.to_datetime(df["date_time"])
    return df.drop_duplicates(subset=["record_id"]).sort_values("date_time").reset_index(drop=True)


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["hour"] = out["date_time"].dt.hour
    out["day_of_week"] = out["date_time"].dt.dayofweek
    out["day_name"] = out["date_time"].dt.day_name()
    out["is_weekend"] = out["day_of_week"].isin([5, 6]).astype(int)

    out["renewable_energy_kwh"] = (
        out["energy_dispensed_kwh"] * (out["renewable_energy_used_percent"] / 100.0)
    ).round(2)

    out["energy_per_vehicle_kwh"] = (
        out["energy_dispensed_kwh"] / out["vehicles_charged"].clip(lower=1)
    ).round(2)

    # Higher values indicate higher grid strain relative to renewable support
    out["grid_stress_index"] = (
        out["grid_load_mw"] / (out["renewable_energy_used_percent"] + 1.0)
    ).round(2)

    risk_map = {"Low": 0, "Medium": 1, "High": 2}
    out["peak_load_risk_code"] = out["peak_load_risk"].map(risk_map).fillna(1).astype(int)

    return out


if __name__ == "__main__":
    raw_df = load_raw_data()
    feat_df = engineer_features(raw_df)
    print(f"Engineered dataset shape: {feat_df.shape}")
    print(
        feat_df[
            [
                "record_id",
                "city_zone",
                "station_type",
                "hour",
                "renewable_energy_kwh",
                "grid_stress_index",
                "peak_load_risk",
            ]
        ].head(5)
    )