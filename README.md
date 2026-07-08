# BAUR Mini Data Platform

An end-to-end **Data Engineering** project inspired by the responsibilities of a modern e-commerce data platform.

The project demonstrates how raw business data is transformed into a reporting-ready data warehouse using **ETL pipelines**, **Data Vault**, **Star Schema**, **Data Quality validation**, an interactive **Streamlit Dashboard**, **Docker**, and example **Kubernetes deployment** configurations.

---

# Project Overview

This project simulates the daily work of a Data Engineer by implementing a complete modern data pipeline from raw source data to business reporting.

The pipeline includes:

* ETL / ELT Pipeline
* MySQL Data Warehouse
* Data Cleaning & Transformation
* Data Vault Modeling
* Star Schema Modeling
* Automated Data Quality Validation
* Business Reporting Dashboard
* Docker Containerization
* Kubernetes Deployment Configuration

---

# Architecture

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
Docker Image
    │
    ▼
Kubernetes Deployment
```

---

# Technology Stack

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
| Orchestration    | Kubernetes  |

---

# Dataset

**Brazilian E-Commerce Public Dataset by Olist**

The project integrates multiple business datasets including:

* Customers
* Orders
* Order Items
* Products
* Sellers
* Payments
* Reviews

---

# Project Structure

```
baur-mini-data-platform/

├── app/
│   └── streamlit_app.py
│
├── data/
│   └── raw/
│
├── docs/
│
├── k8s/
│   ├── deployment.yaml
│   └── service.yaml
│
├── src/
│   ├── 01_load_raw.py
│   ├── 02_clean_staging.py
│   ├── 03_build_data_vault.py
│   ├── 04_build_star_schema.py
│   └── 05_data_quality_checks.py
│
├── Dockerfile
├── requirements.txt
├── README.md
├── .gitignore
└── .env.example
```

---

# ETL Pipeline

## Step 1 — Load Raw Data

Import raw CSV files into MySQL Raw tables.

---

## Step 2 — Staging Layer

Clean and standardize the source data before loading it into the warehouse.

Typical transformations include:

* Remove duplicates
* Handle missing values
* Convert timestamps
* Standardize column names
* Normalize categorical values

---

## Step 3 — Data Vault Layer

The Data Vault layer provides a scalable and auditable integration model by separating business entities, relationships and descriptive attributes.

### Hubs

Store stable business keys.

- hub_customer
- hub_order
- hub_product
- hub_seller

### Links

Store relationships between business entities.

- link_order_customer
- link_order_product
- link_product_seller

### Satellites

Store descriptive business attributes and historical information.

- sat_customer
- sat_order
- sat_product
- sat_seller

Hash Keys are generated for all business entities to efficiently connect Hubs, Links and Satellites across the Data Vault model.

---

## Step 4 — Star Schema

The Data Vault model is transformed into a reporting-ready Star Schema.

### Fact Table

* fact_sales

### Dimension Tables

* dim_customer
* dim_product
* dim_seller
* dim_date

The Star Schema is optimized for business reporting and dashboard visualization.
![star schema.png](docs/star%20schema.png)

---

## Step 5 — Data Quality

Automated validation checks include:

* Missing values
* Duplicate records
* Negative revenue
* Foreign key integrity
* Business rule validation

Validation results are stored in the **dq_results** table and visualized in the dashboard.

---

## Step 6 — Business Analytics Dashboard

Interactive Streamlit dashboard including:

* Pipeline Overview
* Business KPIs
* Revenue Trends
* Product Analysis
* Customer Analysis
* Data Quality Monitoring
* Data Vault Overview
* Star Schema Overview

---

## Step 7 — Docker

The application is packaged into a Docker image to provide a consistent runtime environment across different machines.

---

## Step 8 — Kubernetes

Example Kubernetes deployment files are included in the **k8s/** directory.

* deployment.yaml
* service.yaml

These files demonstrate how the Docker image can be deployed and exposed in a Kubernetes environment.

---

# Dashboard

## Pipeline Overview

![pipeline overview.png](docs/pipeline%20overview.png)

## Data Quality

![data_quality.png](docs/data_quality.png)

## Business Analytics

![Business Analytics.png](docs/Business%20Analytics.png)

## Sample Tables - Star Schmea

![sample tables.png](docs/sample%20tables.png)

---

# Key Learning Outcomes

This project demonstrates practical experience with:

* End-to-end ETL development
* Data Warehouse architecture
* Data Vault modeling
* Star Schema modeling
* Data Quality automation
* Business reporting
* Streamlit dashboard development
* Docker containerization
* Kubernetes deployment concepts
* Git-based version control
