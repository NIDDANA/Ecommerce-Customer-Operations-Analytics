import pandas as pd

from src.analysis import calculate_kpis, delivery_performance, monthly_trends


def example_orders():
    return pd.DataFrame({
        "order_id": ["a", "b", "c"],
        "order_status": ["delivered", "delivered", "canceled"],
        "order_purchase_timestamp": pd.to_datetime([
            "2018-01-01", "2018-01-03", "2018-01-04"
        ]),
        "order_delivered_customer_date": pd.to_datetime([
            "2018-01-07", "2018-01-08", None
        ]),
        "order_estimated_delivery_date": pd.to_datetime([
            "2018-01-06", "2018-01-09", "2018-01-10"
        ]),
        "merchandise_revenue": [100.0, 50.0, 0.0],
        "freight_revenue": [10.0, 5.0, 0.0],
        "item_count": [1, 1, 0],
        "review_score": [4.0, 5.0, None],
    })


def test_kpis_use_delivered_orders_for_revenue_and_aov():
    result = calculate_kpis(example_orders())
    assert result["total_orders"] == 3
    assert result["delivered_orders"] == 2
    assert result["delivered_merchandise_revenue"] == 150.0
    assert result["average_order_value"] == 75.0
    assert result["late_delivered_orders"] == 1
    assert result["late_delivery_rate_pct"] == 50.0
    assert result["cancellation_rate_pct"] == 33.33


def test_delivery_performance_excludes_cancelled_orders():
    result = delivery_performance(example_orders())
    assert set(result["order_id"]) == {"a", "b"}
    assert result["delivery_status"].tolist() == ["Late", "On time or early"]


def test_monthly_trends_groups_by_purchase_month():
    result = monthly_trends(example_orders())
    assert len(result) == 1
    assert result.loc[0, "month"] == "2018-01"
    assert result.loc[0, "orders"] == 2
