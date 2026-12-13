import argparse
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.analysis import (
    build_order_level, calculate_kpis, customer_rfm, delivery_performance,
    monthly_trends, review_by_delivery_status,
)
from src.config import CHART_DIR, DEFAULT_RAW_DIR, OUTPUT_DIR, SAMPLE_DIR
from src.data_loader import load_tables
from src.database import save_analysis_database
from src.sample_data import generate_sample_data


def run_pipeline(data_dir: Path, output_dir: Path) -> None:
    tables = load_tables(data_dir)
    order_level = build_order_level(tables)
    kpis = calculate_kpis(order_level)
    monthly = monthly_trends(order_level)
    delivery = delivery_performance(order_level)
    review_delivery = review_by_delivery_status(delivery)
    rfm = customer_rfm(order_level)

    output_dir.mkdir(parents=True, exist_ok=True)
    chart_dir = output_dir / "charts"
    chart_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "kpi_summary.json").write_text(
        json.dumps(kpis, indent=2), encoding="utf-8"
    )
    monthly.to_csv(output_dir / "monthly_trends.csv", index=False)
    delivery.to_csv(output_dir / "delivery_performance.csv", index=False)
    review_delivery.to_csv(output_dir / "review_by_delivery_status.csv", index=False)
    rfm.to_csv(output_dir / "customer_rfm_segments.csv", index=False)
    order_level.to_csv(output_dir / "orders_enriched.csv", index=False)

    if not monthly.empty:
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.plot(monthly["month"], monthly["merchandise_revenue"], marker="o")
        ax.set(title="Delivered merchandise revenue by purchase month",
               xlabel="Purchase month", ylabel="Merchandise revenue")
        ax.tick_params(axis="x", rotation=45)
        fig.tight_layout()
        fig.savefig(chart_dir / "monthly_revenue.png", dpi=150)
        plt.close(fig)

    if not delivery.empty:
        counts = delivery["delivery_status"].value_counts()
        fig, ax = plt.subplots(figsize=(7, 4))
        counts.plot(kind="bar", ax=ax)
        ax.set(title="Delivered orders by delivery timing",
               xlabel="Delivery status", ylabel="Orders")
        ax.tick_params(axis="x", rotation=0)
        fig.tight_layout()
        fig.savefig(chart_dir / "delivery_status.png", dpi=150)
        plt.close(fig)

    save_analysis_database(
        output_dir / "ecommerce_analytics.db", order_level, monthly, delivery, rfm
    )
    print("Pipeline completed.")
    print(json.dumps(kpis, indent=2))
    print(f"Reports and database saved to: {output_dir.resolve()}")


def main() -> None:
    parser = argparse.ArgumentParser(description="E-commerce customer and operations analytics")
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_RAW_DIR,
                        help="Folder containing the five required Olist CSV files")
    parser.add_argument("--generate-sample", action="store_true",
                        help="Generate deterministic synthetic data and analyse it")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args()
    data_dir = args.data_dir
    if args.generate_sample:
        generate_sample_data(SAMPLE_DIR)
        data_dir = SAMPLE_DIR
    run_pipeline(data_dir, args.output_dir)


if __name__ == "__main__":
    main()
