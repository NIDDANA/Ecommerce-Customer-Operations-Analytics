# E-commerce Customer & Operations Analytics

An original, end-to-end analytics portfolio project that examines e-commerce sales, fulfilment performance, delivery experience and customer value. It combines Python, pandas, SQL (SQLite), customer segmentation and a Power BI dashboard specification.

## Business questions

- How are orders, merchandise revenue and average order value changing over time?
- Which order statuses and delivery patterns create operational risk?
- How often are orders delivered later than the estimated date?
- Do late deliveries coincide with lower customer review scores?
- Which customer groups contribute the most monetary value, and who may need retention attention?

## Data and honest interpretation

The project is designed for the **Olist Brazilian E-Commerce Public Dataset**. Download the CSV files from [Kaggle – Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and place the required files in `data/raw/` (see [data/README.md](data/README.md)).

No third-party dataset is committed to this repository. A deterministic synthetic-data generator is included so the pipeline can be run and tested without downloading the full dataset. Synthetic output is for software demonstration only: it is not evidence about Olist, a real company, or actual customer outcomes.

**Important scope note:** the Olist dataset does not contain customer-support tickets, agent-level SLA records, refund reasons or a direct customer-satisfaction survey. Review scores are used only as an imperfect customer-experience proxy. Delivery performance is not the same as support SLA performance.

## Technology

- Python 3.10+
- pandas and NumPy for data preparation and analysis
- SQLite for queryable analytical tables
- scikit-learn for reproducible RFM segmentation
- Matplotlib for generated charts
- pytest for unit tests
- Power BI measures and page design documented in `docs/power_bi_blueprint.md`

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m src.main --generate-sample
pytest -q
```

The sample run creates CSVs under `data/sample/`, processed outputs under `outputs/`, a SQLite database at `outputs/ecommerce_analytics.db`, and charts under `outputs/charts/`. Generated data and outputs are ignored by Git.

## Run with the Olist dataset

1. Download the dataset from Kaggle.
2. Put these files in `data/raw/` using the exact filenames:
   - `olist_orders_dataset.csv`
   - `olist_order_items_dataset.csv`
   - `olist_order_payments_dataset.csv`
   - `olist_order_reviews_dataset.csv`
   - `olist_customers_dataset.csv`
3. Run:

```bash
python -m src.main --data-dir data/raw
```

The pipeline validates required columns and reports missing files clearly. Additional Olist tables are not required for the current analyses.

## Project structure

```text
.
├── data/
│   └── README.md
├── docs/
│   └── power_bi_blueprint.md
├── outputs/                 # generated; git-ignored
├── sql/
│   └── analysis_queries.sql
├── src/
│   ├── analysis.py
│   ├── config.py
│   ├── data_loader.py
│   ├── database.py
│   ├── main.py
│   └── sample_data.py
├── tests/
│   └── test_analysis.py
├── .gitignore
└── requirements.txt
```

## Methodology and metric definitions

- **Orders:** distinct `order_id` values.
- **Merchandise revenue:** sum of item `price`; freight is reported separately and is not silently mixed into merchandise revenue.
- **Average order value:** merchandise revenue divided by delivered/non-cancelled order count for the selected reporting view. The output labels the denominator explicitly.
- **Late delivery:** delivered orders where actual customer delivery timestamp is later than the estimated delivery timestamp.
- **Delivery lead time:** calendar-day difference between purchase and customer delivery timestamps.
- **Review score:** average available review score; interpret as a platform review proxy, not a complete measure of satisfaction.
- **RFM:** recency (days since last purchase relative to the dataset snapshot), frequency (distinct orders), and monetary value (sum of item prices). K-Means operates on log-transformed RFM values after standardisation; segment IDs are algorithmic labels, not inherent customer identities.

Cancelled orders are excluded from delivery-time calculations. Missing timestamps are not imputed into operational outcomes. The pipeline keeps definitions visible so that assumptions can be challenged.

## Outputs

- `kpi_summary.csv`
- `monthly_trends.csv`
- `delivery_performance.csv`
- `review_by_delivery_status.csv`
- `customer_rfm_segments.csv`
- `ecommerce_analytics.db`
- `charts/monthly_revenue.png` and `charts/delivery_status.png`

## Quality and limitations

The project includes unit tests for core metric calculations. The synthetic generator is intended for repeatable smoke tests, not statistical validation. Real-data results depend on the downloaded dataset version, data quality and the assumptions above. No business impact, model accuracy or operational improvement is claimed without measured evidence.

## Attribution

This is an independently written implementation and project structure. The analysis is informed by common e-commerce analytics practices and uses the Olist public dataset; it does not copy another repository's code or claim ownership of the dataset. Dataset terms and attribution requirements remain with the original publisher.

## Suggested interview walkthrough

Be ready to explain the join keys, handling of missing delivery timestamps, why review score is only a proxy, the difference between merchandise revenue and freight, how RFM is constructed, why clustering labels need interpretation, and how you would validate findings with operational stakeholders.
