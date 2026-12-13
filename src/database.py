import sqlite3
from pathlib import Path
import pandas as pd


def save_analysis_database(
    db_path: Path,
    order_level: pd.DataFrame,
    monthly: pd.DataFrame,
    delivery: pd.DataFrame,
    rfm: pd.DataFrame,
) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as connection:
        order_level.to_sql("orders_enriched", connection, if_exists="replace", index=False)
        monthly.to_sql("monthly_trends", connection, if_exists="replace", index=False)
        delivery.to_sql("delivery_performance", connection, if_exists="replace", index=False)
        rfm.to_sql("customer_rfm", connection, if_exists="replace", index=False)
