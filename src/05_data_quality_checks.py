# src/05_data_quality_checks.py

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


def add_result(results, check_name, failed_rows):
    status = "PASS" if failed_rows == 0 else "FAIL"

    results.append(
        {
            "check_name": check_name,
            "status": status,
            "failed_rows": int(failed_rows),
            "checked_at": pd.Timestamp.now(),
        }
    )


def main():
    engine = create_mysql_engine()

    fact_sales = pd.read_sql("SELECT * FROM fact_sales", engine)
    dim_customer = pd.read_sql("SELECT * FROM dim_customer", engine)
    dim_product = pd.read_sql("SELECT * FROM dim_product", engine)
    dim_seller = pd.read_sql("SELECT * FROM dim_seller", engine)
    dim_date = pd.read_sql("SELECT * FROM dim_date", engine)

    results = []

    add_result(
        results,
        "fact_sales_order_hk_not_null",
        fact_sales["order_hk"].isna().sum(),
    )

    add_result(
        results,
        "fact_sales_customer_hk_not_null",
        fact_sales["customer_hk"].isna().sum(),
    )

    add_result(
        results,
        "fact_sales_product_hk_not_null",
        fact_sales["product_hk"].isna().sum(),
    )

    add_result(
        results,
        "fact_sales_seller_hk_not_null",
        fact_sales["seller_hk"].isna().sum(),
    )

    add_result(
        results,
        "revenue_not_negative",
        (fact_sales["revenue"] < 0).sum(),
    )

    add_result(
        results,
        "price_not_negative",
        (fact_sales["price"] < 0).sum(),
    )

    add_result(
        results,
        "freight_value_not_negative",
        (fact_sales["freight_value"] < 0).sum(),
    )

    add_result(
        results,
        "customer_exists_in_dimension",
        (~fact_sales["customer_hk"].isin(dim_customer["customer_hk"])).sum(),
    )

    add_result(
        results,
        "product_exists_in_dimension",
        (~fact_sales["product_hk"].isin(dim_product["product_hk"])).sum(),
    )

    add_result(
        results,
        "seller_exists_in_dimension",
        (~fact_sales["seller_hk"].isin(dim_seller["seller_hk"])).sum(),
    )

    add_result(
        results,
        "date_exists_in_dimension",
        (~fact_sales["date_id"].isin(dim_date["date_id"])).sum(),
    )

    dq_results = pd.DataFrame(results)

    dq_results.to_sql(
        "dq_results",
        engine,
        if_exists="replace",
        index=False,
    )

    print(dq_results)
    print("Data quality checks completed.")


if __name__ == "__main__":
    main()