#!/usr/bin/env python3

import argparse
import csv
from datetime import datetime, timedelta
from pathlib import Path


CUSTOMER_COUNT = 500
PRODUCT_COUNT = 2_000
ITEMS_PER_ORDER = 4
STATUSES = ("CREATED", "PAID", "COMPLETED")
REGIONS = ("JAKARTA", "BANDUNG", "SURABAYA", "MEDAN")
SEGMENTS = ("RETAIL", "PRIORITY", "SME")


def writer(path):
    handle = path.open("w", newline="", encoding="utf-8")
    return handle, csv.writer(handle, lineterminator="\n")


def generate(output_dir, order_count):
    output_dir.mkdir(parents=True, exist_ok=True)
    base = datetime(2026, 1, 1, 0, 0, 0)

    handle, rows = writer(output_dir / "customers.csv")
    with handle:
        for customer_id in range(1, CUSTOMER_COUNT + 1):
            rows.writerow((
                customer_id,
                f"Customer {customer_id:04d}",
                SEGMENTS[(customer_id - 1) % len(SEGMENTS)],
                REGIONS[(customer_id - 1) % len(REGIONS)],
                (base - timedelta(days=customer_id % 365)).strftime("%Y-%m-%d %H:%M:%S"),
            ))

    orders_handle, orders = writer(output_dir / "orders.csv")
    items_handle, items = writer(output_dir / "order_items.csv")
    statuses_handle, statuses = writer(output_dir / "order_status_history.csv")
    with orders_handle, items_handle, statuses_handle:
        item_id = 1
        status_id = 1
        for order_id in range(1, order_count + 1):
            customer_id = ((order_id * 37) % CUSTOMER_COUNT) + 1
            created_at = base + timedelta(
                days=(order_id * 13) % 60,
                seconds=(order_id * 97) % 86_400,
            )
            orders.writerow((
                order_id,
                customer_id,
                f"ORD-{order_id:09d}",
                created_at.strftime("%Y-%m-%d %H:%M:%S"),
            ))

            for offset in range(ITEMS_PER_ORDER):
                product_id = ((order_id * 17 + offset * 29) % PRODUCT_COUNT) + 1
                quantity = ((order_id + offset) % 4) + 1
                unit_price = 10_000 + (product_id % 250) * 1_000
                items.writerow((item_id, order_id, product_id, quantity, f"{unit_price}.00"))
                item_id += 1

            for offset, status in enumerate(STATUSES):
                statuses.writerow((
                    status_id,
                    order_id,
                    status,
                    (created_at + timedelta(minutes=offset * 15)).strftime("%Y-%m-%d %H:%M:%S"),
                ))
                status_id += 1


def main():
    parser = argparse.ArgumentParser(description="Generate deterministic CSV data for the query audit lab")
    parser.add_argument("--orders", type=int, default=50_000)
    parser.add_argument("--output", type=Path, default=Path("data/generated"))
    args = parser.parse_args()
    if args.orders < 1_000:
        parser.error("--orders must be at least 1000")
    generate(args.output, args.orders)
    print(f"Generated {args.orders:,} orders in {args.output}")


if __name__ == "__main__":
    main()
