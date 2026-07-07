# src/04_build_star_schema.py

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


def build_dim_customer(engine):
    hub_customer = pd.read_sql("SELECT * FROM hub_customer", engine)
    sat_customer = pd.read_sql("SELECT * FROM sat_customer", engine)

    dim_customer = hub_customer.merge(
        sat_customer,
        on="customer_hk",
        how="left"
    )

    dim_customer = dim_customer[
        [
            "customer_hk",
            "customer_id",
            "customer_unique_id",
            "customer_zip_code_prefix",
            "customer_city",
            "customer_state",
        ]
    ].drop_duplicates()

    dim_customer.to_sql("dim_customer", engine, if_exists="replace", index=False)
    print(f"dim_customer created: {len(dim_customer):,} rows")


def build_dim_product(engine):
    hub_product = pd.read_sql("SELECT * FROM hub_product", engine)
    sat_product = pd.read_sql("SELECT * FROM sat_product", engine)

    dim_product = hub_product.merge(
        sat_product,
        on="product_hk",
        how="left"
    )

    dim_product = dim_product[
        [
            "product_hk",
            "product_id",
            "product_category_name",
            "product_category_name_english",
            "product_weight_g",
            "product_length_cm",
            "product_height_cm",
            "product_width_cm",
        ]
    ].drop_duplicates()

    dim_product.to_sql("dim_product", engine, if_exists="replace", index=False)
    print(f"dim_product created: {len(dim_product):,} rows")


def build_dim_seller(engine):
    hub_seller = pd.read_sql("SELECT * FROM hub_seller", engine)
    sat_seller = pd.read_sql("SELECT * FROM sat_seller", engine)

    dim_seller = hub_seller.merge(
        sat_seller,
        on="seller_hk",
        how="left"
    )

    dim_seller = dim_seller[
        [
            "seller_hk",
            "seller_id",
            "seller_zip_code_prefix",
            "seller_city",
            "seller_state",
        ]
    ].drop_duplicates()

    dim_seller.to_sql("dim_seller", engine, if_exists="replace", index=False)
    print(f"dim_seller created: {len(dim_seller):,} rows")


def build_dim_date(engine):
    sat_order = pd.read_sql("SELECT * FROM sat_order", engine)

    dates = pd.to_datetime(
        sat_order["order_purchase_timestamp"],
        errors="coerce"
    ).dropna().drop_duplicates()

    dim_date = pd.DataFrame({"date": dates.dt.date})
    dim_date = dim_date.drop_duplicates()

    dim_date["date_id"] = pd.to_datetime(dim_date["date"]).dt.strftime("%Y%m%d").astype(int)
    dim_date["year"] = pd.to_datetime(dim_date["date"]).dt.year
    dim_date["month"] = pd.to_datetime(dim_date["date"]).dt.month
    dim_date["day"] = pd.to_datetime(dim_date["date"]).dt.day
    dim_date["year_month"] = pd.to_datetime(dim_date["date"]).dt.strftime("%Y-%m")

    dim_date = dim_date[
        [
            "date_id",
            "date",
            "year",
            "month",
            "day",
            "year_month",
        ]
    ]

    dim_date.to_sql("dim_date", engine, if_exists="replace", index=False)
    print(f"dim_date created: {len(dim_date):,} rows")


def build_fact_sales(engine):
    order_items = pd.read_sql("SELECT * FROM stg_order_items", engine)
    payments = pd.read_sql("SELECT * FROM stg_order_payments", engine)

    hub_order = pd.read_sql("SELECT order_id, order_hk FROM hub_order", engine)
    hub_product = pd.read_sql("SELECT product_id, product_hk FROM hub_product", engine)
    hub_seller = pd.read_sql("SELECT seller_id, seller_hk FROM hub_seller", engine)
    link_order_customer = pd.read_sql("SELECT order_hk, customer_hk FROM link_order_customer", engine)
    sat_order = pd.read_sql("SELECT order_hk, order_purchase_timestamp, order_status FROM sat_order", engine)

    fact_sales = order_items.merge(
        hub_order,
        on="order_id",
        how="left"
    ).merge(
        hub_product,
        on="product_id",
        how="left"
    ).merge(
        hub_seller,
        on="seller_id",
        how="left"
    ).merge(
        link_order_customer,
        on="order_hk",
        how="left"
    ).merge(
        sat_order,
        on="order_hk",
        how="left"
    )

    payment_per_order = payments.groupby("order_id", as_index=False)["payment_value"].sum()
    fact_sales = fact_sales.merge(
        payment_per_order,
        on="order_id",
        how="left"
    )

    fact_sales["order_date"] = pd.to_datetime(
        fact_sales["order_purchase_timestamp"],
        errors="coerce"
    ).dt.date

    fact_sales["date_id"] = pd.to_datetime(
        fact_sales["order_date"]
    ).dt.strftime("%Y%m%d").astype("Int64")

    fact_sales["revenue"] = fact_sales["price"] + fact_sales["freight_value"]

    fact_sales = fact_sales[
        [
            "order_id",
            "order_item_id",
            "order_hk",
            "customer_hk",
            "product_hk",
            "seller_hk",
            "date_id",
            "order_status",
            "price",
            "freight_value",
            "revenue",
            "payment_value",
        ]
    ]

    fact_sales.to_sql("fact_sales", engine, if_exists="replace", index=False)
    print(f"fact_sales created: {len(fact_sales):,} rows")


def main():
    engine = create_mysql_engine()

    build_dim_customer(engine)
    build_dim_product(engine)
    build_dim_seller(engine)
    build_dim_date(engine)
    build_fact_sales(engine)

    print("Star schema successfully created.")


if __name__ == "__main__":
    main()