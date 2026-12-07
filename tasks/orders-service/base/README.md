# orders

Order lookup and reporting for the shop. Reads `data/orders.json` and `data/customers.json`.

## Usage

```
python3 -m orders list [--status S] [--customer ID] [--country CC] [--min-total N]
                       [--sort created|total|items|id] [--desc]
                       [--page N] [--per-page N] [--format table|json|csv]
python3 -m orders show ORDER_ID
python3 -m orders report [--format text|md|json] [--currency USD] [--now ISO_TIME]
python3 -m orders export PATH.csv|PATH.json [--status S]
```

Dates are shown in the customer's own timezone. Order timestamps are stored in UTC.

## Settings

| Variable | Default |
|---|---|
| `ORDERS_DATA_DIR` | `data/` |
| `ORDERS_FORMAT` | `table` |
| `ORDERS_PER_PAGE` | `20` |
| `ORDERS_REPORT_CURRENCY` | `USD` |

## Tests

```
python3 -m unittest
```
