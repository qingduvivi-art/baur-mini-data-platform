from pathlib import Path
import os

import pandas as pd
import streamlit as st
import plotly.express as px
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


@st.cache_data
def load_data():
    engine = create_mysql_engine()

    fact_sales = pd.read_sql("SELECT * FROM fact_sales", engine)
    dim_product = pd.read_sql("SELECT * FROM dim_product", engine)
    dim_customer = pd.read_sql("SELECT * FROM dim_customer", engine)
    dim_date = pd.read_sql("SELECT * FROM dim_date", engine)
    dq_results = pd.read_sql("SELECT * FROM dq_results", engine)

    return fact_sales, dim_product, dim_customer, dim_date, dq_results


st.set_page_config(
    page_title="Mini E-Commerce Data Platform",
    layout="wide",
)

st.title("Mini E-Commerce Data Platform")
st.caption("ETL | Data Vault | Star Schema | Data Quality | Reporting")

fact_sales, dim_product, dim_customer, dim_date, dq_results = load_data()


# -----------------------------
# 1. Pipeline Overview
# -----------------------------

st.header("1. Pipeline Overview")

col1, col2, col3, col4 = st.columns(4)

total_orders = fact_sales["order_hk"].nunique()
total_revenue = fact_sales["revenue"].sum()
total_customers = dim_customer["customer_hk"].nunique()
total_products = dim_product["product_hk"].nunique()

col1.metric("Orders", f"{total_orders:,}")
col2.metric("Revenue", f"{total_revenue:,.2f}")
col3.metric("Customers", f"{total_customers:,}")
col4.metric("Products", f"{total_products:,}")


# -----------------------------
# 2. Data Quality Dashboard
# -----------------------------

st.header("2. Data Quality Status")

dq_col1, dq_col2, dq_col3 = st.columns(3)

passed_checks = (dq_results["status"] == "PASS").sum()
failed_checks = (dq_results["status"] == "FAIL").sum()
total_failed_rows = dq_results["failed_rows"].sum()

dq_col1.metric("Passed Checks", int(passed_checks))
dq_col2.metric("Failed Checks", int(failed_checks))
dq_col3.metric("Failed Rows", int(total_failed_rows))

st.dataframe(dq_results, use_container_width=True)


# -----------------------------
# 3. Prepare Reporting Data
# -----------------------------

reporting_df = (
    fact_sales
    .merge(dim_product, on="product_hk", how="left")
    .merge(dim_customer, on="customer_hk", how="left")
    .merge(dim_date, on="date_id", how="left")
)


# -----------------------------
# 4. Reporting Charts
# -----------------------------

st.header("3. Reporting Dashboard")

revenue_by_month = (
    reporting_df
    .groupby("year_month", as_index=False)["revenue"]
    .sum()
    .sort_values("year_month")
)

fig_month = px.line(
    revenue_by_month,
    x="year_month",
    y="revenue",
    title="Revenue by Month",
    markers=True,
)

st.plotly_chart(fig_month, use_container_width=True)


chart_col1, chart_col2 = st.columns(2)

top_categories = (
    reporting_df
    .groupby("product_category_name_english", as_index=False)["revenue"]
    .sum()
    .sort_values("revenue", ascending=False)
    .head(10)
)

fig_category = px.bar(
    top_categories,
    x="revenue",
    y="product_category_name_english",
    orientation="h",
    title="Top 10 Product Categories by Revenue",
)

chart_col1.plotly_chart(fig_category, use_container_width=True)


revenue_by_state = (
    reporting_df
    .groupby("customer_state", as_index=False)["revenue"]
    .sum()
    .sort_values("revenue", ascending=False)
    .head(10)
)

fig_state = px.bar(
    revenue_by_state,
    x="customer_state",
    y="revenue",
    title="Top 10 Customer States by Revenue",
)

chart_col2.plotly_chart(fig_state, use_container_width=True)


order_status = (
    fact_sales
    .groupby("order_status", as_index=False)["order_hk"]
    .nunique()
    .rename(columns={"order_hk": "orders"})
)

fig_status = px.pie(
    order_status,
    names="order_status",
    values="orders",
    title="Order Status Distribution",
)

st.plotly_chart(fig_status, use_container_width=True)


# -----------------------------
# 5. Data Model Explanation
# -----------------------------

st.header("4. Data Warehouse Design")

tab1, tab2, tab3 = st.tabs(
    ["Data Vault", "Star Schema", "Sample Tables"]
)

with tab1:
    st.subheader("Data Vault Layer")

    st.markdown(
        """
        The Data Vault layer separates stable business keys, relationships and descriptive attributes.

        **Hubs**
        - `hub_customer`
        - `hub_order`
        - `hub_product`
        - `hub_seller`

        **Links**
        - `link_order_customer`
        - `link_order_product`
        - `link_product_seller`

        **Satellites**
        - `sat_customer`
        - `sat_order`
        - `sat_product`
        - `sat_seller`

        Hash keys such as `customer_hk`, `order_hk`, `product_hk` and `seller_hk`
        are used to connect the Data Vault entities.
        """
    )

with tab2:
    st.subheader("Star Schema Layer")

    st.markdown(
        """
        The Star Schema provides a reporting-ready data model.

        **Fact Table**
        - `fact_sales`

        **Dimensions**
        - `dim_customer`
        - `dim_product`
        - `dim_seller`
        - `dim_date`

        The fact table stores measures such as `price`, `freight_value`, `revenue`
        and `payment_value`. Dimensions provide descriptive context for reporting.
        """
    )

with tab3:
    st.subheader("Sample fact_sales")
    st.dataframe(fact_sales.head(20), use_container_width=True)

    st.subheader("Sample dim_customer")
    st.dataframe(dim_customer.head(20), use_container_width=True)

    st.subheader("Sample dim_product")
    st.dataframe(dim_product.head(20), use_container_width=True)
