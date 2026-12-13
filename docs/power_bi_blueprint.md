# Power BI dashboard blueprint

The Python pipeline exports flat CSVs that can be loaded into Power BI from `outputs/`. Use `orders_enriched.csv`, `monthly_trends.csv`, `delivery_performance.csv` and `customer_rfm_segments.csv`.

## Suggested pages

1. **Executive overview:** total orders, delivered merchandise revenue, average order value, cancellation rate and late-delivery rate.
2. **Fulfilment:** late vs on-time/early deliveries, delivery lead-time distribution and monthly trends.
3. **Customer experience proxy:** review-score distribution and average review score by delivery status.
4. **Customer value:** RFM segment size, monetary value and recency/frequency profile.

## Example DAX measures

Assuming the imported table is named `Orders`:

```DAX
Total Orders = DISTINCTCOUNT(Orders[order_id])

Delivered Orders =
CALCULATE(
    DISTINCTCOUNT(Orders[order_id]),
    Orders[order_status] = "delivered"
)

Delivered Merchandise Revenue =
CALCULATE(
    SUM(Orders[merchandise_revenue]),
    Orders[order_status] = "delivered"
)

Average Order Value =
DIVIDE([Delivered Merchandise Revenue], [Delivered Orders])

Average Review Score = AVERAGE(Orders[review_score])
```

For the late-delivery rate, use the exported `delivery_performance.csv` table:

```DAX
Late Delivered Orders =
CALCULATE(
    DISTINCTCOUNT(Delivery[order_id]),
    Delivery[delivery_status] = "Late"
)

Late Delivery Rate =
DIVIDE([Late Delivered Orders], DISTINCTCOUNT(Delivery[order_id]))
```

## Design and interpretation notes

- Add a date slicer using purchase timestamp/month.
- Keep merchandise revenue and freight value separate.
- Display the denominator alongside rates where possible.
- Label review score as a platform-review proxy; do not call it support CSAT.
- Do not label delivery performance as agent SLA.
- Include a note that results depend on the selected dataset version and filters.
