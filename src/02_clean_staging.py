# src/02_clean_staging.py

from pathlib import Path
import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine


BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

MYSQL_USER = os.getenv("MYSQL_USER")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD")
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = os.getenv("MYSQL_PORT", "3306")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "olist_dw")


def create_mysql_engine():
    connection_string = (
        f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}"
        f"@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}"
    )
    return create_engine(connection_string)


def clean_orders(engine):
    df = pd.read_sql("SELECT * FROM raw_orders", engine)

    date_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]

    for col in date_columns:
        df[col] = pd.to_datetime(df[col], errors="coerce")

    df = df.drop_duplicates(subset=["order_id"])

    df.to_sql("stg_orders", engine, if_exists="replace", index=False)
    print(f"stg_orders created: {len(df):,} rows")


def clean_customers(engine):
    df = pd.read_sql("SELECT * FROM raw_customers", engine)

    df["customer_city"] = df["customer_city"].str.lower().str.strip()
    df["customer_state"] = df["customer_state"].str.upper().str.strip()

    df = df.drop_duplicates(subset=["customer_id"])

    df.to_sql("stg_customers", engine, if_exists="replace", index=False)
    print(f"stg_customers created: {len(df):,} rows")


def clean_products(engine):
    df = pd.read_sql("SELECT * FROM raw_products", engine)

    translation = pd.read_sql(
        "SELECT * FROM raw_product_category_translation",
        engine
    )

    df = df.merge(
        translation,
        on="product_category_name",
        how="left"
    )

    df["product_category_name_english"] = df[
        "product_category_name_english"
    ].fillna("unknown")

    df = df.drop_duplicates(subset=["product_id"])

    df.to_sql("stg_products", engine, if_exists="replace", index=False)
    print(f"stg_products created: {len(df):,} rows")


def clean_order_items(engine):
    df = pd.read_sql("SELECT * FROM raw_order_items", engine)

    df["shipping_limit_date"] = pd.to_datetime(
        df["shipping_limit_date"],
        errors="coerce"
    )

    numeric_columns = ["price", "freight_value"]

    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.drop_duplicates()

    df.to_sql("stg_order_items", engine, if_exists="replace", index=False)
    print(f"stg_order_items created: {len(df):,} rows")


def clean_payments(engine):
    df = pd.read_sql("SELECT * FROM raw_order_payments", engine)

    df["payment_value"] = pd.to_numeric(
        df["payment_value"],
        errors="coerce"
    )

    df["payment_installments"] = pd.to_numeric(
        df["payment_installments"],
        errors="coerce"
    )

    df = df.drop_duplicates()

    df.to_sql("stg_order_payments", engine, if_exists="replace", index=False)
    print(f"stg_order_payments created: {len(df):,} rows")


def clean_sellers(engine):
    df = pd.read_sql("SELECT * FROM raw_sellers", engine)

    df["seller_city"] = df["seller_city"].str.lower().str.strip()
    df["seller_state"] = df["seller_state"].str.upper().str.strip()

    df = df.drop_duplicates(subset=["seller_id"])

    df.to_sql("stg_sellers", engine, if_exists="replace", index=False)
    print(f"stg_sellers created: {len(df):,} rows")


def main():
    engine = create_mysql_engine()

    clean_orders(engine)
    clean_customers(engine)
    clean_products(engine)
    clean_order_items(engine)
    clean_payments(engine)
    clean_sellers(engine)

    print("Staging layer successfully created.")


if __name__ == "__main__":
    main()