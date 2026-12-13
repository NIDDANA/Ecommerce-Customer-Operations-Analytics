import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler


def build_order_level(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Aggregate item and review facts to one row per order before joining."""
    orders = tables["orders"].copy()
    items = tables["items"].groupby("order_id", as_index=False).agg(
        merchandise_revenue=("price", "sum"),
        freight_revenue=("freight_value", "sum"),
        item_count=("order_item_id", "count"),
    )
    reviews = tables["reviews"].groupby("order_id", as_index=False).agg(
        review_score=("review_score", "mean")
    )
    customers = tables["customers"][["customer_id", "customer_unique_id"]].drop_duplicates(
        "customer_id"
    )
    result = orders.merge(items, on="order_id", how="left")
    result = result.merge(reviews, on="order_id", how="left")
    result = result.merge(customers, on="customer_id", how="left")
    result["merchandise_revenue"] = result["merchandise_revenue"].fillna(0.0)
    result["freight_revenue"] = result["freight_revenue"].fillna(0.0)
    result["item_count"] = result["item_count"].fillna(0).astype(int)
    return result


def calculate_kpis(order_level: pd.DataFrame) -> dict[str, float | int]:
    """Calculate transparent order and delivery indicators."""
    total_orders = int(order_level["order_id"].nunique())
    delivered = order_level[
        order_level["order_status"].eq("delivered")
        & order_level["order_delivered_customer_date"].notna()
    ].copy()
    late = (
        delivered["order_delivered_customer_date"]
        > delivered["order_estimated_delivery_date"]
    )
    revenue = float(delivered["merchandise_revenue"].sum())
    delivered_count = int(delivered["order_id"].nunique())
    completed_or_cancelled = order_level["order_status"].isin(
        ["delivered", "canceled", "cancelled"]
    )
    denominator = int(order_level.loc[completed_or_cancelled, "order_id"].nunique())
    cancelled = int(order_level["order_status"].isin(["canceled", "cancelled"]).sum())

    return {
        "total_orders": total_orders,
        "delivered_orders": delivered_count,
        "cancelled_orders": cancelled,
        "cancellation_rate_pct": round(cancelled / denominator * 100, 2) if denominator else 0.0,
        "delivered_merchandise_revenue": round(revenue, 2),
        "average_order_value": round(revenue / delivered_count, 2) if delivered_count else 0.0,
        "late_delivered_orders": int(late.sum()),
        "late_delivery_rate_pct": round(float(late.mean()) * 100, 2) if len(late) else 0.0,
        "average_review_score": round(float(order_level["review_score"].mean()), 2)
        if order_level["review_score"].notna().any() else 0.0,
    }


def monthly_trends(order_level: pd.DataFrame) -> pd.DataFrame:
    delivered = order_level[order_level["order_status"].eq("delivered")].copy()
    delivered = delivered.dropna(subset=["order_purchase_timestamp"])
    delivered["month"] = delivered["order_purchase_timestamp"].dt.to_period("M").astype(str)
    return delivered.groupby("month", as_index=False).agg(
        orders=("order_id", "nunique"),
        merchandise_revenue=("merchandise_revenue", "sum"),
        average_review_score=("review_score", "mean"),
    ).sort_values("month")


def delivery_performance(order_level: pd.DataFrame) -> pd.DataFrame:
    delivered = order_level[
        order_level["order_status"].eq("delivered")
        & order_level["order_delivered_customer_date"].notna()
        & order_level["order_estimated_delivery_date"].notna()
    ].copy()
    delivered["delivery_days"] = (
        delivered["order_delivered_customer_date"] - delivered["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400
    delivered["delivery_status"] = np.where(
        delivered["order_delivered_customer_date"] > delivered["order_estimated_delivery_date"],
        "Late", "On time or early"
    )
    return delivered[[
        "order_id", "delivery_days", "delivery_status", "review_score"
    ]]


def review_by_delivery_status(delivery: pd.DataFrame) -> pd.DataFrame:
    return delivery.groupby("delivery_status", as_index=False).agg(
        orders=("order_id", "nunique"),
        average_review_score=("review_score", "mean"),
    )


def customer_rfm(
    order_level: pd.DataFrame, n_clusters: int = 4, random_state: int = 42
) -> pd.DataFrame:
    """Create customer-level RFM features and optional K-Means segment labels."""
    valid = order_level.dropna(subset=["customer_unique_id", "order_purchase_timestamp"]).copy()
    valid = valid[valid["order_status"].eq("delivered")]
    if valid.empty:
        return pd.DataFrame(columns=[
            "customer_unique_id", "recency_days", "frequency", "monetary", "segment"
        ])

    snapshot = valid["order_purchase_timestamp"].max() + pd.Timedelta(days=1)
    rfm = valid.groupby("customer_unique_id").agg(
        last_purchase=("order_purchase_timestamp", "max"),
        frequency=("order_id", "nunique"),
        monetary=("merchandise_revenue", "sum"),
    ).reset_index()
    rfm["recency_days"] = (snapshot - rfm["last_purchase"]).dt.days
    rfm = rfm.drop(columns="last_purchase")
    rfm["monetary"] = rfm["monetary"].clip(lower=0)
    features = np.log1p(rfm[["recency_days", "frequency", "monetary"]])
    scaled = StandardScaler().fit_transform(features)

    cluster_count = min(max(1, n_clusters), len(rfm))
    if cluster_count == 1:
        rfm["segment"] = 0
    else:
        model = KMeans(n_clusters=cluster_count, random_state=random_state, n_init=10)
        rfm["segment"] = model.fit_predict(scaled)
    return rfm[[
        "customer_unique_id", "recency_days", "frequency", "monetary", "segment"
    ]].sort_values(["segment", "monetary"], ascending=[True, False])
