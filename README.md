# BAUR Mini Data Platform

An end-to-end **Data Engineering** project inspired by the responsibilities of a modern e-commerce data platform.

The project demonstrates how raw business data is transformed into a reporting-ready data warehouse using **ETL pipelines**, **Data Vault**, **Star Schema**, **Data Quality validation**, an interactive **Streamlit Dashboard**, and **Docker**.

---

## Project Overview

This project simulates the daily work of a Data Engineer.

The complete pipeline covers:

* ETL / ELT Pipeline
* MySQL Data Warehouse
* Data Cleaning & Transformation
* Data Vault Modeling
* Star Schema Modeling
* Automated Data Quality Checks
* Interactive Reporting Dashboard
* Docker Containerization

---

## Architecture

> *(Architecture diagram will be added here)*

```
CSV Files
    │
    ▼
Raw Layer (MySQL)
    │
    ▼
Staging Layer
    │
    ▼
Data Vault
(Hubs • Links • Satellites)
    │
    ▼
Star Schema
(Fact + Dimensions)
    │
    ▼
Data Quality Checks
    │
    ▼
Streamlit Dashboard
    │
    ▼
Docker
```

---

## Technology Stack

| Category         | Technology  |
| ---------------- | ----------- |
| Programming      | Python      |
| Database         | MySQL       |
| Data Processing  | Pandas      |
| SQL              | SQLAlchemy  |
| Data Warehouse   | Data Vault  |
| Data Modeling    | Star Schema |
| Dashboard        | Streamlit   |
| Visualization    | Plotly      |
| Version Control  | Git         |
| Containerization | Docker      |

---

## Dataset

**Brazilian E-Commerce Public Dataset by Olist**

The project integrates multiple business datasets, including:

* Customers
* Orders
* Order Items
* Products
* Sellers
* Payments
* Reviews

---

## Project Structure

```
baur-mini-data-platform/

├── app/
│   └── streamlit_app.py
│
├── src/
│   ├── 01_load_raw.py
│   ├── 02_clean_staging.py
│   ├── 03_build_data_vault.py
│   ├── 04_build_star_schema.py
│   └── 05_data_quality_checks.py
│
├── sql/
│   ├── create_raw_tables.sql
│   ├── create_data_vault.sql
│   └── create_star_schema.sql
│
├── docs/
│
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## ETL Pipeline

### Step 1 – Load Raw Data

Import raw CSV files into MySQL.

### Step 2 – Staging

Clean and standardize the source data.

Examples:

* Remove duplicates
* Convert timestamps
* Handle missing values
* Standardize column names

### Step 3 – Data Vault

Build a scalable Data Vault model.

Components:

* Hubs
* Links
* Satellites

Business entities are connected using Hash Keys.

### Step 4 – Star Schema

Transform the Data Vault into a reporting-ready Star Schema.

**Fact Table**

* fact_sales

**Dimension Tables**

* dim_customer
* dim_product
* dim_seller
* dim_date

### Step 5 – Data Quality

Automated validation checks include:

* Missing values
* Negative revenue
* Foreign key integrity
* Business rule validation

Results are stored in the **dq_results** table.

### Step 6 – Reporting

Interactive Streamlit dashboard including:

* KPI Overview
* Revenue Trends
* Product Analysis
* Customer Analysis
* Data Quality Monitoring

### Step 7 – Docker

The application is containerized to ensure a consistent and reproducible runtime environment.

---

## Dashboard

### Overview
![Dashboard Overview.png](docs/Dashboard%20Overview.png)

### Revenue Trend
![revenue_trend.png](docs/revenue_trend.png)

### Data Quality
![data_quality.png](docs/data_quality.png)


## Key Learning Outcomes

This project demonstrates practical experience with:

* End-to-end ETL development
* Data Warehouse design
* Data Vault modeling
* Star Schema modeling
* Data Quality automation
* Reporting-ready data pipelines
* Docker-based deployment
