# src/01_load_raw.py

from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os


# 1. Load environment variables from .env file
load_dotenv()

MYSQL_USER = os.getenv("MYSQL_USER")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD")
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = os.getenv("MYSQL_PORT", "3306")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "olist_dw")


# 2. Define project paths
BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = BASE_DIR / "data" / "raw"


# 3. Map CSV files to raw database tables
CSV_TABLE_MAPPING = {
    "olist_customers_dataset.csv": "raw_customers",
    "olist_geolocation_dataset.csv": "raw_geolocation",
    "olist_order_items_dataset.csv": "raw_order_items",
    "olist_order_payments_dataset.csv": "raw_order_payments",
    "olist_order_reviews_dataset.csv": "raw_order_reviews",
    "olist_orders_dataset.csv": "raw_orders",
    "olist_products_dataset.csv": "raw_products",
    "olist_sellers_dataset.csv": "raw_sellers",
    "product_category_name_translation.csv": "raw_product_category_translation",
}


def create_mysql_engine(database: str | None = None):
    """Create a SQLAlchemy engine for MySQL."""
    if database:
        connection_string = (
            f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}"
            f"@{MYSQL_HOST}:{MYSQL_PORT}/{database}"
        )
    else:
        connection_string = (
            f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}"
            f"@{MYSQL_HOST}:{MYSQL_PORT}"
        )

    return create_engine(connection_string)


def create_database_if_not_exists() -> None:
    """Create the MySQL database if it does not exist."""
    engine = create_mysql_engine()

    with engine.connect() as connection:
        connection.execute(
            text(f"CREATE DATABASE IF NOT EXISTS {MYSQL_DATABASE}")
        )
        connection.commit()

    print(f"Database ready: {MYSQL_DATABASE}")


def load_csv_to_mysql(csv_path: Path, table_name: str, engine) -> None:
    """Load one CSV file into one MySQL raw table."""
    print(f"Loading {csv_path.name} into {table_name}...")

    df = pd.read_csv(csv_path)

    df.to_sql(
        name=table_name,
        con=engine,
        if_exists="replace",
        index=False,
    )

    print(f"Loaded {len(df):,} rows into {table_name}.")


def main() -> None:
    if not RAW_DATA_DIR.exists():
        raise FileNotFoundError(f"Raw data folder not found: {RAW_DATA_DIR}")

    create_database_if_not_exists()
    engine = create_mysql_engine(MYSQL_DATABASE)

    for csv_file, table_name in CSV_TABLE_MAPPING.items():
        csv_path = RAW_DATA_DIR / csv_file

        if not csv_path.exists():
            print(f"Warning: {csv_file} not found. Skipping.")
            continue

        load_csv_to_mysql(csv_path, table_name, engine)

    print("Raw layer successfully loaded into MySQL.")


if __name__ == "__main__":
    main()