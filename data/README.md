# Data setup

Download the Olist Brazilian E-Commerce Public Dataset from [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). Place the following source CSVs in this folder's `raw/` subfolder:

- `olist_orders_dataset.csv`
- `olist_order_items_dataset.csv`
- `olist_order_payments_dataset.csv`
- `olist_order_reviews_dataset.csv`
- `olist_customers_dataset.csv`

The pipeline currently uses these five tables. Keep the original filenames unchanged.

The dataset is not redistributed in this repository. Respect the dataset publisher's terms. Do not commit customer-level raw files or private data.

To run without the Kaggle download, use `python -m src.main --generate-sample`. This creates clearly synthetic demonstration data under `data/sample/`; it must not be described as real Olist findings.
