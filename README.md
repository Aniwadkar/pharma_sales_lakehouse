# Pharma Sales Data Lakehouse

A modern data pipeline for pharmaceutical sales analysis using dbt, PostgreSQL, and Python. This project transforms raw pharmaceutical sales data into analytical marts for business intelligence and reporting.

## 📊 Project Overview

This data lakehouse project processes pharmaceutical sales data through various layers:
- Raw data ingestion from CSV files
- Staging layer with initial transformations
- Dimensional modeling (Facts & Dimensions)
- Business-focused mart views
- Power BI dashboard integration

## 🏗️ Project Structure

```
pharma_sales_lakehouse/
├── dashboard.pbix              # Power BI dashboard
├── data/
│   └── raw/
│       └── pharma-data.csv    # Raw sales data
├── dbt/
│   └── pharma_sales/
│       ├── models/
│       │   ├── marts/         # Business-specific transformed views
│       │   │   ├── dims/      # Dimension tables
│       │   │   ├── facts/     # Fact tables
│       │   │   └── gold/      # Final presentation layer
│       │   └── staging/       # Initial data transformations
│       ├── macros/           # Custom SQL macros
│       └── tests/            # Data quality tests
├── docs/                     # Project documentation
├── sql/                     # SQL utilities and queries
└── src/                     # Python source code
    ├── db/                 # Database connection handling
    └── etl/                # ETL processing scripts
```

## 🔧 Tech Stack

- **dbt**: Data transformation and modeling
- **PostgreSQL**: Data warehouse
- **Python**: ETL processes and utilities
- **Docker**: Database containerization
- **Power BI**: Data visualization and reporting

## ⚙️ Setup Instructions

1. **Clone the Repository**
   ```bash
   git clone [repository-url]
   cd pharma_sales_lakehouse
   ```

2. **Set Up Python Environment**
   ```bash
   python -m venv venv
   # On Windows:
   ./venv/Scripts/Activate.ps1
   # On Unix:
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Start PostgreSQL Database**
   ```bash
   docker-compose up -d
   ```

4. **Load Raw Data**
   ```bash
   # CSV should be placed at data/raw/pharma-data.csv
   python src/etl/load_raw_data.py
   ```

5. **Configure and Run dbt**
   ```bash
   cd dbt/pharma_sales
   dbt deps
   dbt run --profiles-dir .
   dbt test --profiles-dir .
   ```

## 📈 Data Models

### Staging Layer
- `stg_sales_raw`: Initial cleaned version of raw sales data

### Dimension Tables
- `dim_customer`: Customer demographics and attributes
- `dim_date`: Date dimension with various date attributes
- `dim_product`: Product catalog and classifications

### Fact Tables
- `fact_sales`: Core sales transactions

### Mart Views
- `mart_region_performance`: Regional sales analysis
- `mart_sales_summary`: Monthly sales aggregations
- `mart_top_products`: Product performance metrics

## 🎯 Key Performance Indicators (KPIs)

The project tracks several key metrics:
- Total Revenue
- Units Sold
- Average Order Value (AOV)
- Top-performing Products
- Regional Performance
- Monthly Sales Trends

## 🧪 Data Quality Tests

The project includes various data quality tests:
- Uniqueness checks on key fields
- Null value validations
- Value range validations
- Relationship integrity checks

Recent test results show:
- ✅ 9 Passed tests
- ⚠️ 1 Warning (sales amount validation)
- ❌ 1 Failed test (customer ID uniqueness)

## 🔍 Data Quality Notes

1. **Current Data Quality Flags**:
   - 751 duplicate customer IDs identified
   - 20,545 records with unexpected sales amounts

2. **Monitoring Needs**:
   - Data freshness monitoring
   - Regular test execution
   - Alert system for quality issues

## 📝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.
