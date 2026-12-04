# EVChargeIQ — Smart EV Charging Demand & Station Recommendation System

An end-to-end data analytics and decision-support project built with **PostgreSQL**, **Python**, **scikit-learn**, and **Streamlit**. EVChargeIQ analyzes 2,800 EV charging and power grid records across city zones to identify peak-load risks and recommend the optimal charging station option (`Station A`, `Station B`, or `Station C`) for a driver's target charging hour.

---

## Business Problem & Objective
Rapid EV adoption creates uneven demand across urban charging zones, increasing power grid strain during peak hours. EVChargeIQ solves two practical problems:
1. **Grid & Demand Analytics:** Identify peak charging hours, high-risk grid intervals, and renewable energy utilization across city zones and charger types (`Normal`, `Fast`, `Supercharger`).
2. **Driver Decision Support:** Compare three candidate stations (`Station A`, `Station B`, `Station C`) at a target hour and recommend the best option based on grid load, peak-risk rate, renewable energy share, and charging speed.

---

## Tech Stack
- **Database:** PostgreSQL (`evchargeiq_db`)
- **Data Engineering & Analytics:** Python, Pandas, NumPy, SQL (CTEs, Aggregations, Window Functions)
- **Machine Learning:** scikit-learn (Random Forest Classifier for `peak_load_risk` + weighted multi-criteria station scoring)
- **Interactive Dashboard:** Streamlit

---

## Project Architecture
```text
EVChargeIQ/
├── app/
│   └── streamlit_app.py         # Interactive Station A/B/C comparison & hourly analytics dashboard
├── data/
│   └── ev_charging_station_usage_grid_load.csv
├── sql/
│   ├── 01_create_tables.sql     # PostgreSQL schema definition
│   └── 02_analytics_queries.sql # Zone demand, peak risk, hourly trends & window-function queries
├── src/
│   ├── load_data.py             # ETL script loading validated CSV records into PostgreSQL
│   ├── preprocess.py            # Database extraction & time/grid feature engineering
│   └── recommend.py             # Peak-load risk ML model & 3-station recommendation engine
├── .gitignore
├── README.md
└── requirements.txt

How to Run Locally

Clone the repository and install dependencies:

git clone [https://github.com/vvarsha2831/evchargeiq-recommendation-system.git](https://github.com/vvarsha2831/evchargeiq-recommendation-system.git)
cd evchargeiq-recommendation-system
python -m pip install -r requirements.txt

Create a .env file in the root directory:

DB_HOST=localhost
DB_PORT=5432
DB_NAME=evchargeiq_db
DB_USER=postgres
DB_PASSWORD=your_postgres_password

Set up PostgreSQL and load the dataset:

Create database evchargeiq_db and run sql/01_create_tables.sql.

Load the 2,800 records:

python src/load_data.py

Run feature engineering, recommendation engine, and dashboard:

python src/preprocess.py
python src/recommend.py
python -m streamlit run app/streamlit_app.py