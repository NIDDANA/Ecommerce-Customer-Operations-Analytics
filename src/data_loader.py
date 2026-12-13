from pathlib import Path
import pandas as pd

from src.config import REQUIRED_FILES

REQUIRED_COLUMNS = {
    "orders": {"order_id", "customer_id", "order_status", "order_purchase_timestamp",
               "order_delivered_customer_date", "order_estimated_delivery_date"},
    "items": {"order_id", "order_item_id", "price", "freight_value"},
    "payments": {"order_id", "payment_type", "payment_value"},
    "reviews": {"order_id", "review_score"},
    "customers": {"customer_id", "customer_unique_id"},
}


def load_tables(data_dir: Path) -> dict[str, pd.DataFrame]:
    """Load required Olist CSVs and validate their expected columns."""
    tables: dict[str, pd.DataFrame] = {}
    missing = [filename for filename in REQUIRED_FILES.values()
               if not (data_dir / filename).is_file()]
    if missing:
        raise FileNotFoundError(
            f"Missing required CSV file(s) in {data_dir}: {', '.join(missing)}. "
            "See data/README.md for setup instructions."
        )

    for table_name, filename in REQUIRED_FILES.items():
        frame = pd.read_csv(data_dir / filename)
        absent = REQUIRED_COLUMNS[table_name] - set(frame.columns)
        if absent:
            raise ValueError(
                f"{filename} is missing required column(s): {', '.join(sorted(absent))}"
            )
        tables[table_name] = frame

    for column in (
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ):
        tables["orders"][column] = pd.to_datetime(
            tables["orders"][column], errors="coerce"
        )

    for column in ("price", "freight_value"):
        tables["items"][column] = pd.to_numeric(
            tables["items"][column], errors="coerce"
        )
    tables["reviews"]["review_score"] = pd.to_numeric(
        tables["reviews"]["review_score"], errors="coerce"
    )
    return tables
