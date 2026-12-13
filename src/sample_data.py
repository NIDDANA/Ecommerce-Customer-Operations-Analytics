from pathlib import Path
import numpy as np
import pandas as pd


def generate_sample_data(output_dir: Path, n_orders: int = 600, seed: int = 42) -> None:
    """Write small Olist-shaped synthetic CSVs; these are not real customer records."""
    rng = np.random.default_rng(seed)
    output_dir.mkdir(parents=True, exist_ok=True)
    start = pd.Timestamp("2018-01-01")
    purchase = start + pd.to_timedelta(rng.integers(0, 365, n_orders), unit="D")
    customer_ids = [f"customer_{i:05d}" for i in range(n_orders)]
    unique_ids = [f"person_{int(i)}" for i in rng.integers(0, max(1, n_orders * 0.72), n_orders)]
    statuses = rng.choice(["delivered", "canceled", "shipped"], n_orders, p=[0.91, 0.04, 0.05])
    delays = rng.integers(2, 18, n_orders)
    delivered = purchase + pd.to_timedelta(delays, unit="D")
    estimated = purchase + pd.to_timedelta(rng.integers(5, 16, n_orders), unit="D")
    delivered_values = [
        d if status == "delivered" else pd.NaT for d, status in zip(delivered, statuses)
    ]
    orders = pd.DataFrame({
        "order_id": [f"order_{i:06d}" for i in range(n_orders)],
        "customer_id": customer_ids,
        "order_status": statuses,
        "order_purchase_timestamp": purchase,
        "order_delivered_customer_date": delivered_values,
        "order_estimated_delivery_date": estimated,
    })
    item_rows, payment_rows, review_rows = [], [], []
    for i, order_id in enumerate(orders["order_id"]):
        item_n = int(rng.integers(1, 4))
        for item_no in range(1, item_n + 1):
            item_rows.append({
                "order_id": order_id, "order_item_id": item_no,
                "price": round(float(rng.uniform(15, 250)), 2),
                "freight_value": round(float(rng.uniform(3, 30)), 2),
            })
        payment_rows.append({
            "order_id": order_id,
            "payment_type": str(rng.choice(["credit_card", "boleto", "voucher"])),
            "payment_value": round(float(rng.uniform(25, 500)), 2),
        })
        if rng.random() < 0.88:
            score = int(rng.choice([1, 2, 3, 4, 5], p=[0.08, 0.08, 0.14, 0.28, 0.42]))
            if statuses[i] == "delivered" and delivered[i] > estimated[i]:
                score = int(rng.choice([1, 2, 3, 4]))
            review_rows.append({"order_id": order_id, "review_score": score})
    customers = pd.DataFrame({
        "customer_id": customer_ids,
        "customer_unique_id": unique_ids,
    })
    pd.DataFrame(item_rows).to_csv(output_dir / "olist_order_items_dataset.csv", index=False)
    pd.DataFrame(payment_rows).to_csv(output_dir / "olist_order_payments_dataset.csv", index=False)
    pd.DataFrame(review_rows).to_csv(output_dir / "olist_order_reviews_dataset.csv", index=False)
    orders.to_csv(output_dir / "olist_orders_dataset.csv", index=False)
    customers.to_csv(output_dir / "olist_customers_dataset.csv", index=False)
