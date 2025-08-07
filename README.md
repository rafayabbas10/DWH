# Retail Sales Data Warehouse for Business Analytics

A comprehensive data warehousing project demonstrating dimensional modeling, ETL processes, and ROLAP cube creation for retail sales analytics.

## Project Overview

This project implements a complete data warehouse solution for analyzing retail sales data, enabling business users to generate reports on sales performance by product, time, and store location. The project demonstrates key data warehousing concepts including:

- **Star Schema Design**: Dimensional modeling with fact and dimension tables
- **ETL Process**: Extract, Transform, Load operations from transactional to analytical database
- **ROLAP Cube**: Relational OLAP implementation for multi-dimensional analysis
- **Business Intelligence**: Comprehensive reporting and analytics capabilities

## Architecture

### Data Model
The project uses a **star schema** design with:

**Fact Table:**
- `fact_sales`: Central fact table containing sales transactions with measures

**Dimension Tables:**
- `dim_product`: Product information (category, subcategory, pricing)
- `dim_store`: Store information (location, type, region)
- `dim_customer`: Customer demographics and segmentation
- `dim_time`: Time dimension with various date attributes

### Technology Stack
- **Database**: SQLite for both transactional and analytical databases
- **ETL**: Python with pandas for data processing
- **Analytics**: SQL-based ROLAP cubes and Python analysis scripts
- **Data Generation**: Faker library for realistic dummy data

## Project Structure

```
DWH/
├── config.py                          # Database configuration
├── main.py                           # Main execution script
├── requirements.txt                  # Python dependencies
├── schema/
│   ├── transactional_schema.sql     # Source system schema
│   └── star_schema.sql              # Data warehouse schema
├── data_generation/
│   └── generate_dummy_data.py       # Dummy data generation
├── etl/
│   └── etl_process.py               # ETL pipeline implementation
├── analysis/
│   └── rolap_cube.py                # ROLAP cube creation and analysis
├── reports/
│   └── business_reports.py          # Business intelligence reports
└── queries/
    └── sample_queries.sql           # Sample analytical queries
```

## Getting Started

### Prerequisites
- Python 3.7+
- SQLite3

### Installation

1. Clone or download the project files
2. Install dependencies:
```bash
pip install -r requirements.txt
```

### Running the Project

Execute the complete project pipeline:
```bash
python main.py
```

This will:
1. Generate transactional database with dummy data (5,000 transactions)
2. Run ETL process to populate the data warehouse
3. Create ROLAP cubes for analysis
4. Generate sample business reports

### Individual Components

Run specific components separately:

```bash
# Generate dummy data only
python data_generation/generate_dummy_data.py

# Run ETL process only
python etl/etl_process.py

# Create ROLAP cubes only
python analysis/rolap_cube.py

# Generate business reports only
python reports/business_reports.py
```

## Key Features

### 1. Dimensional Modeling
- **Star Schema**: Optimized for analytical queries
- **Slowly Changing Dimensions**: Proper handling of dimension changes
- **Surrogate Keys**: Auto-generated keys for dimension tables
- **Time Dimension**: Comprehensive date attributes for temporal analysis

### 2. ETL Process
- **Data Extraction**: Pulls data from normalized transactional database
- **Data Transformation**: 
  - Dimension lookups and surrogate key mapping
  - Data cleansing and validation
  - Calculated measures (profit, margins, etc.)
  - Customer age group segmentation
- **Data Loading**: Populates star schema with transformed data

### 3. ROLAP Cube Implementation
- **Multi-dimensional Views**: Pre-aggregated data cubes
- **Drill-down Analysis**: Navigate from summary to detail
- **Slice and Dice**: Filter data by multiple dimensions
- **Roll-up Operations**: Aggregate data at different levels

### 4. Business Intelligence Reports
- **Sales Performance**: Quarterly and yearly trends
- **Product Analysis**: Category and product performance
- **Regional Analysis**: Geographic sales patterns
- **Customer Segmentation**: Demographic-based analysis
- **Seasonal Trends**: Time-based sales patterns

## Sample Data

The project generates realistic dummy data including:
- **250+ Products** across 5 categories (Electronics, Clothing, Home & Garden, Sports, Books)
- **25 Stores** across 5 regions with different store types
- **1,000 Customers** with demographic information
- **5,000 Transactions** spanning 2022-2024 with realistic patterns

## Key Business Questions Answered

1. **What are our top-performing products by category?**
2. **How do sales vary by season and region?**
3. **Which customer segments are most valuable?**
4. **What are the monthly and quarterly sales trends?**
5. **How effective are our discount strategies?**
6. **Which stores and regions perform best?**
7. **What are the cross-selling opportunities?**
8. **How do sales patterns vary by day of week?**

## Sample Queries

The project includes comprehensive SQL queries demonstrating:
- Year-over-year growth analysis
- Product performance ranking
- Customer lifetime value calculation
- Seasonal trend analysis
- Cross-selling pattern identification

## Learning Objectives Demonstrated

### Data Warehousing Concepts
- **Dimensional Modeling**: Star vs. snowflake schema design
- **ETL Design Patterns**: Extraction, transformation, and loading strategies
- **Data Quality**: Handling missing data, duplicates, and inconsistencies
- **Performance Optimization**: Indexing and query optimization

### ROLAP Implementation
- **Aggregation Strategies**: Pre-computed vs. on-demand aggregation
- **Cube Operations**: Drill-down, roll-up, slice, dice, and pivot
- **Materialized Views**: Performance optimization through pre-computation
- **Hierarchical Navigation**: Time, geography, and product hierarchies

### Business Intelligence
- **KPI Development**: Identifying and calculating key performance indicators
- **Trend Analysis**: Time series analysis and pattern recognition
- **Comparative Analysis**: Period-over-period and cohort comparisons
- **Segmentation**: Customer and product segmentation strategies

## Database Files Generated

After running the project, you'll have:
- `transactional_db.sqlite`: Source OLTP database
- `data_warehouse.sqlite`: Target OLAP database with star schema

You can explore these databases using any SQLite browser or command-line tools.

## Extension Opportunities

This project can be extended with:
- Real-time data streaming and incremental ETL
- Advanced analytics (forecasting, clustering, classification)
- Dashboard and visualization layer
- Data quality monitoring and alerting
- Multi-dimensional OLAP server integration
- Cloud deployment and scalability features

## Conclusion

This project provides a comprehensive foundation for understanding data warehousing concepts and implementing business intelligence solutions. It demonstrates the complete lifecycle from transactional data to actionable business insights through dimensional modeling, ETL processes, and analytical reporting.
