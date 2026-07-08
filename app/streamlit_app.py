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

st.markdown(
    """
    <style>
    html, body, [class*="css"] {
        font-size: 20px;
    }

    .main-title {
        font-size: 44px;
        font-weight: 800;
        margin-bottom: 5px;
    }

    .subtitle {
        font-size: 24px;
        color: #666666;
        margin-bottom: 30px;
    }

    h1 {
        font-size: 38px !important;
    }

    h2 {
        font-size: 32px !important;
    }

    h3 {
        font-size: 26px !important;
    }

    [data-testid="stMetricValue"] {
        font-size: 34px;
    }

    [data-testid="stMetricLabel"] {
        font-size: 20px;
    }

    .diagram-box {
        border: 2px solid #d9d9d9;
        border-radius: 14px;
        padding: 28px;
        margin: 12px;
        text-align: center;
        font-size: 28px;
        font-weight: 700;
        background-color: #f8f9fa;
    }

    .diagram-arrow {
        text-align: center;
        font-size: 30px;
        font-weight: 800;
        margin: 0px;
    }

    .small-note {
        font-size: 18px;
        color: #666666;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


st.markdown(
    """
    <div class="main-title">Mini E-Commerce Data Platform</div>
    <div class="subtitle">ETL | Data Vault | Star Schema | Data Quality | Reporting</div>
    """,
    unsafe_allow_html=True,
)

fact_sales, dim_product, dim_customer, dim_date, dq_results = load_data()


# -----------------------------
# 1. Pipeline Overview
# -----------------------------

st.header("1. Pipeline Overview")

col1, col2, col3, col4, col5 = st.columns(5)

total_orders = fact_sales["order_hk"].nunique()
total_revenue = fact_sales["revenue"].sum()
total_customers = dim_customer["customer_hk"].nunique()
total_products = dim_product["product_hk"].nunique()

date_range_start = pd.to_datetime(dim_date["date"]).min().strftime("%Y-%m")
date_range_end = pd.to_datetime(dim_date["date"]).max().strftime("%Y-%m")
date_range = f"{date_range_start} to {date_range_end}"

col1.metric("Orders", f"{total_orders:,}")
col2.metric("Revenue (R$)", f"R$ {total_revenue:,.2f}")
col3.metric("Customers", f"{total_customers:,}")
col4.metric("Products", f"{total_products:,}")
col5.metric("Date Range", date_range)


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

st.table(dq_results)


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

fig_month.update_layout(
    title_font_size=26,
    font=dict(size=18),
    xaxis_title="Month",
    yaxis_title="Revenue",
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

fig_category.update_layout(
    title_font_size=24,
    font=dict(size=17),
    xaxis_title="Revenue",
    yaxis_title="Product Category",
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

fig_state.update_layout(
    title_font_size=24,
    font=dict(size=17),
    xaxis_title="Customer State",
    yaxis_title="Revenue",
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

fig_status.update_layout(
    title_font_size=26,
    font=dict(size=18),
)

st.plotly_chart(fig_status, use_container_width=True)


# -----------------------------
# 5. Data Warehouse Design
# -----------------------------

st.header("4. Data Warehouse Design")

tab1, tab2, tab3 = st.tabs(
    ["Data Vault Model", "Star Schema Model", "Sample Tables"]
)


with tab1:
    st.subheader("Data Vault Layer")

    st.markdown(
        """
        <p class="small-note">
        The Data Vault layer separates stable business keys, relationships and descriptive attributes.
        Hash keys are used to connect hubs, links and satellites.
        </p>
        """,
        unsafe_allow_html=True,
    )

    dv_col1, dv_col2, dv_col3 = st.columns(3)

    with dv_col1:
        st.markdown('<div class="diagram-box">hub_customer<br>customer_hk</div>', unsafe_allow_html=True)
        st.markdown('<div class="diagram-arrow">↓</div>', unsafe_allow_html=True)
        st.markdown('<div class="diagram-box">sat_customer<br>city, state</div>', unsafe_allow_html=True)

    with dv_col2:
        st.markdown('<div class="diagram-box">hub_order<br>order_hk</div>', unsafe_allow_html=True)
        st.markdown('<div class="diagram-arrow">↓</div>', unsafe_allow_html=True)
        st.markdown('<div class="diagram-box">sat_order<br>status, dates</div>', unsafe_allow_html=True)

    with dv_col3:
        st.markdown('<div class="diagram-box">hub_product<br>product_hk</div>', unsafe_allow_html=True)
        st.markdown('<div class="diagram-arrow">↓</div>', unsafe_allow_html=True)
        st.markdown('<div class="diagram-box">sat_product<br>category, size</div>', unsafe_allow_html=True)

    st.markdown("### Core Links")

    link_col1, link_col2, link_col3 = st.columns(3)

    with link_col1:
        st.markdown('<div class="diagram-box">link_order_customer<br>order_hk + customer_hk</div>', unsafe_allow_html=True)

    with link_col2:
        st.markdown('<div class="diagram-box">link_order_product<br>order_hk + product_hk</div>', unsafe_allow_html=True)

    with link_col3:
        st.markdown('<div class="diagram-box">link_product_seller<br>product_hk + seller_hk</div>', unsafe_allow_html=True)


with tab2:
    st.subheader("Star Schema Layer")

    st.markdown(
        """
        <p class="small-note">
        The Star Schema provides a reporting-ready model. The fact table stores business measures,
        while dimensions provide descriptive context for analysis.
        </p>
        """,
        unsafe_allow_html=True,
    )

    top_left, top_center, top_right = st.columns(3)

    with top_center:
        st.markdown('<div class="diagram-box">dim_date<br>date_id, year_month</div>', unsafe_allow_html=True)

    mid_left, mid_center, mid_right = st.columns(3)

    with mid_left:
        st.markdown('<div class="diagram-box">dim_customer<br>customer_hk, city, state</div>', unsafe_allow_html=True)

    with mid_center:
        st.markdown('<div class="diagram-box" style="background-color:#eef4ff;">fact_sales<br>price, freight, revenue</div>', unsafe_allow_html=True)

    with mid_right:
        st.markdown('<div class="diagram-box">dim_product<br>product_hk, category</div>', unsafe_allow_html=True)

    bottom_left, bottom_center, bottom_right = st.columns(3)

    with bottom_center:
        st.markdown('<div class="diagram-box">dim_seller<br>seller_hk, city, state</div>', unsafe_allow_html=True)


with tab3:
    st.subheader("Sample fact_sales")
    st.dataframe(fact_sales.head(20), use_container_width=True, height=420)

    st.subheader("Sample dim_customer")
    st.dataframe(dim_customer.head(20), use_container_width=True, height=420)

    st.subheader("Sample dim_product")
    st.dataframe(dim_product.head(20), use_container_width=True, height=420)
