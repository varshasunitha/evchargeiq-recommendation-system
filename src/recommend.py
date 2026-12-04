import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

from preprocess import engineer_features, load_raw_data


def train_risk_model(df: pd.DataFrame):
    feature_cols = [
        "hour",
        "day_of_week",
        "is_weekend",
        "vehicles_charged",
        "avg_charging_duration_minutes",
        "energy_dispensed_kwh",
        "grid_load_mw",
        "renewable_energy_used_percent",
        "grid_stress_index",
    ]
    X = df[feature_cols]
    y = df["peak_load_risk"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(n_estimators=150, random_state=42)
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    acc = accuracy_score(y_test, preds)
    return model, acc, feature_cols


def recommend_stations(df: pd.DataFrame, city_zone: str, target_hour: int, top_n: int = 3) -> pd.DataFrame:
    subset = df[df["city_zone"].str.lower() == city_zone.lower()].copy()
    if subset.empty:
        subset = df.copy()

    # Prefer matching hour if available, otherwise fall back to all hours in that zone
    hour_subset = subset[subset["hour"] == target_hour]
    working_df = hour_subset if len(hour_subset) >= 3 else subset

    summary = (
        working_df.groupby(["city_zone", "station_type"], as_index=False)
        .agg(
            samples=("record_id", "count"),
            avg_grid_load_mw=("grid_load_mw", "mean"),
            avg_renewable_pct=("renewable_energy_used_percent", "mean"),
            avg_duration_min=("avg_charging_duration_minutes", "mean"),
            avg_vehicles=("vehicles_charged", "mean"),
            high_risk_pct=("peak_load_risk", lambda s: (s == "High").mean() * 100.0),
        )
    )

    def _norm(series: pd.Series) -> pd.Series:
        span = series.max() - series.min()
        if span == 0:
            return pd.Series(0.5, index=series.index)
        return (series - series.min()) / span

    score = (
        0.35 * (1.0 - _norm(summary["avg_grid_load_mw"]))
        + 0.25 * (1.0 - _norm(summary["high_risk_pct"]))
        + 0.25 * _norm(summary["avg_renewable_pct"])
        + 0.15 * (1.0 - _norm(summary["avg_duration_min"]))
    ) * 100.0

    summary["recommendation_score"] = score.round(2)
    summary["avg_grid_load_mw"] = summary["avg_grid_load_mw"].round(2)
    summary["avg_renewable_pct"] = summary["avg_renewable_pct"].round(2)
    summary["avg_duration_min"] = summary["avg_duration_min"].round(1)
    summary["high_risk_pct"] = summary["high_risk_pct"].round(1)

    return summary.sort_values("recommendation_score", ascending=False).head(top_n).reset_index(drop=True)


if __name__ == "__main__":
    data = engineer_features(load_raw_data())
    _, test_acc, _ = train_risk_model(data)
    print(f"Peak Load Risk Classifier Accuracy: {test_acc:.2%}\n")

    recs = recommend_stations(data, city_zone="North", target_hour=18, top_n=3)
    print("Top Recommendations for North Zone around 18:00:")
    print(recs.to_string(index=False))