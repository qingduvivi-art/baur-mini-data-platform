# src/03_build_data_vault.py

from pathlib import Path
import os
import hashlib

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

RECORD_SOURCE = "OLIST"


def create_mysql_engine():
    connection_string = (
        f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}"
        f"@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}"
    )
    return create_engine(connection_string)


def hash_key(value):
    """Create a stable SHA256 hash key from a business key."""
    if pd.isna(value):
        return None

    value = str(value).strip().upper()
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def add_metadata(df):
    """Add Data Vault metadata columns."""
    df["load_date"] = pd.Timestamp.now()
    df["record_source"] = RECORD_SOURCE
    return df


def build_hubs(engine):
    customers = pd.read_sql("SELECT * FROM stg_customers", engine)
    orders = pd.read_sql("SELECT * FROM stg_orders", engine)
    products = pd.read_sql("SELECT * FROM stg_products", engine)
    sellers = pd.read_sql("SELECT * FROM stg_sellers", engine)

    hub_customer = customers[["customer_id"]].drop_duplicates()
    hub_customer["customer_hk"] = hub_customer["customer_id"].apply(hash_key)
    hub_customer = add_metadata(hub_customer)
    hub_customer = hub_customer[
        ["customer_hk", "customer_id", "load_date", "record_source"]
    ]

    hub_order = orders[["order_id"]].drop_duplicates()
    hub_order["order_hk"] = hub_order["order_id"].apply(hash_key)
    hub_order = add_metadata(hub_order)
    hub_order = hub_order[
        ["order_hk", "order_id", "load_date", "record_source"]
    ]

    hub_product = products[["product_id"]].drop_duplicates()
    hub_product["product_hk"] = hub_product["product_id"].apply(hash_key)
    hub_product = add_metadata(hub_product)
    hub_product = hub_product[
        ["product_hk", "product_id", "load_date", "record_source"]
    ]

    hub_seller = sellers[["seller_id"]].drop_duplicates()
    hub_seller["seller_hk"] = hub_seller["seller_id"].apply(hash_key)
    hub_seller = add_metadata(hub_seller)
    hub_seller = hub_seller[
        ["seller_hk", "seller_id", "load_date", "record_source"]
    ]

    hub_customer.to_sql("hub_customer", engine, if_exists="replace", index=False)
    hub_order.to_sql("hub_order", engine, if_exists="replace", index=False)
    hub_product.to_sql("hub_product", engine, if_exists="replace", index=False)
    hub_seller.to_sql("hub_seller", engine, if_exists="replace", index=False)

    print("Hub tables created.")


def build_links(engine):
    orders = pd.read_sql("SELECT * FROM stg_orders", engine)
    order_items = pd.read_sql("SELECT * FROM stg_order_items", engine)

    link_order_customer = orders[["order_id", "customer_id"]].drop_duplicates()
    link_order_customer["order_hk"] = link_order_customer["order_id"].apply(hash_key)
    link_order_customer["customer_hk"] = link_order_customer["customer_id"].apply(hash_key)
    link_order_customer["link_order_customer_hk"] = (
        link_order_customer["order_id"].astype(str)
        + "|"
        + link_order_customer["customer_id"].astype(str)
    ).apply(hash_key)
    link_order_customer = add_metadata(link_order_customer)
    link_order_customer = link_order_customer[
        [
            "link_order_customer_hk",
            "order_hk",
            "customer_hk",
            "load_date",
            "record_source",
        ]
    ]

    link_order_product = order_items[["order_id", "product_id"]].drop_duplicates()
    link_order_product["order_hk"] = link_order_product["order_id"].apply(hash_key)
    link_order_product["product_hk"] = link_order_product["product_id"].apply(hash_key)
    link_order_product["link_order_product_hk"] = (
        link_order_product["order_id"].astype(str)
        + "|"
        + link_order_product["product_id"].astype(str)
    ).apply(hash_key)
    link_order_product = add_metadata(link_order_product)
    link_order_product = link_order_product[
        [
            "link_order_product_hk",
            "order_hk",
            "product_hk",
            "load_date",
            "record_source",
        ]
    ]

    link_product_seller = order_items[["product_id", "seller_id"]].drop_duplicates()
    link_product_seller["product_hk"] = link_product_seller["product_id"].apply(hash_key)
    link_product_seller["seller_hk"] = link_product_seller["seller_id"].apply(hash_key)
    link_product_seller["link_product_seller_hk"] = (
        link_product_seller["product_id"].astype(str)
        + "|"
        + link_product_seller["seller_id"].astype(str)
    ).apply(hash_key)
    link_product_seller = add_metadata(link_product_seller)
    link_product_seller = link_product_seller[
        [
            "link_product_seller_hk",
            "product_hk",
            "seller_hk",
            "load_date",
            "record_source",
        ]
    ]

    link_order_customer.to_sql(
        "link_order_customer",
        engine,
        if_exists="replace",
        index=False,
    )
    link_order_product.to_sql(
        "link_order_product",
        engine,
        if_exists="replace",
        index=False,
    )
    link_product_seller.to_sql(
        "link_product_seller",
        engine,
        if_exists="replace",
        index=False,
    )

    print("Link tables created.")


def build_satellites(engine):
    customers = pd.read_sql("SELECT * FROM stg_customers", engine)
    orders = pd.read_sql("SELECT * FROM stg_orders", engine)
    products = pd.read_sql("SELECT * FROM stg_products", engine)
    sellers = pd.read_sql("SELECT * FROM stg_sellers", engine)

    sat_customer = customers[
        [
            "customer_id",
            "customer_unique_id",
            "customer_zip_code_prefix",
            "customer_city",
            "customer_state",
        ]
    ].drop_duplicates()
    sat_customer["customer_hk"] = sat_customer["customer_id"].apply(hash_key)
    sat_customer = add_metadata(sat_customer)
    sat_customer = sat_customer[
        [
            "customer_hk",
            "customer_unique_id",
            "customer_zip_code_prefix",
            "customer_city",
            "customer_state",
            "load_date",
            "record_source",
        ]
    ]

    sat_order = orders[
        [
            "order_id",
            "order_status",
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ]
    ].drop_duplicates()
    sat_order["order_hk"] = sat_order["order_id"].apply(hash_key)
    sat_order = add_metadata(sat_order)
    sat_order = sat_order[
        [
            "order_hk",
            "order_status",
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
            "load_date",
            "record_source",
        ]
    ]

    sat_product = products[
        [
            "product_id",
            "product_category_name",
            "product_category_name_english",
            "product_name_lenght",
            "product_description_lenght",
            "product_photos_qty",
            "product_weight_g",
            "product_length_cm",
            "product_height_cm",
            "product_width_cm",
        ]
    ].drop_duplicates()
    sat_product["product_hk"] = sat_product["product_id"].apply(hash_key)
    sat_product = add_metadata(sat_product)
    sat_product = sat_product[
        [
            "product_hk",
            "product_category_name",
            "product_category_name_english",
            "product_name_lenght",
            "product_description_lenght",
            "product_photos_qty",
            "product_weight_g",
            "product_length_cm",
            "product_height_cm",
            "product_width_cm",
            "load_date",
            "record_source",
        ]
    ]

    sat_seller = sellers[
        [
            "seller_id",
            "seller_zip_code_prefix",
            "seller_city",
            "seller_state",
        ]
    ].drop_duplicates()
    sat_seller["seller_hk"] = sat_seller["seller_id"].apply(hash_key)
    sat_seller = add_metadata(sat_seller)
    sat_seller = sat_seller[
        [
            "seller_hk",
            "seller_zip_code_prefix",
            "seller_city",
            "seller_state",
            "load_date",
            "record_source",
        ]
    ]

    sat_customer.to_sql("sat_customer", engine, if_exists="replace", index=False)
    sat_order.to_sql("sat_order", engine, if_exists="replace", index=False)
    sat_product.to_sql("sat_product", engine, if_exists="replace", index=False)
    sat_seller.to_sql("sat_seller", engine, if_exists="replace", index=False)

    print("Satellite tables created.")


def main():
    engine = create_mysql_engine()

    build_hubs(engine)
    build_links(engine)
    build_satellites(engine)

    print("Data Vault layer successfully created.")


if __name__ == "__main__":
    main()