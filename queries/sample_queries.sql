-- Sample SQL Queries for Retail Sales Data Warehouse

-- 1. Monthly Sales Trends with Year-over-Year Comparison
SELECT 
    dt.month_name,
    dt.year,
    SUM(fs.total_amount) as monthly_sales,
    LAG(SUM(fs.total_amount), 12) OVER (PARTITION BY dt.month_number ORDER BY dt.year) as prev_year_sales,
    ((SUM(fs.total_amount) - LAG(SUM(fs.total_amount), 12) OVER (PARTITION BY dt.month_number ORDER BY dt.year)) / 
     LAG(SUM(fs.total_amount), 12) OVER (PARTITION BY dt.month_number ORDER BY dt.year)) * 100 as yoy_growth
FROM fact_sales fs
JOIN dim_time dt ON fs.time_key = dt.time_key
GROUP BY dt.month_name, dt.month_number, dt.year
ORDER BY dt.year, dt.month_number;

-- 2. Product Performance Ranking by Category
SELECT 
    dp.category,
    dp.product_name,
    SUM(fs.total_amount) as product_sales,
    SUM(fs.quantity_sold) as units_sold,
    RANK() OVER (PARTITION BY dp.category ORDER BY SUM(fs.total_amount) DESC) as sales_rank,
    (SUM(fs.total_amount) / SUM(SUM(fs.total_amount)) OVER (PARTITION BY dp.category)) * 100 as category_share
FROM fact_sales fs
JOIN dim_product dp ON fs.product_key = dp.product_key
GROUP BY dp.category, dp.product_name
ORDER BY dp.category, sales_rank;

-- 3. Regional Sales Performance with Store Count
SELECT 
    ds.region,
    COUNT(DISTINCT ds.store_id) as store_count,
    SUM(fs.total_amount) as regional_sales,
    SUM(fs.total_amount) / COUNT(DISTINCT ds.store_id) as sales_per_store,
    COUNT(DISTINCT fs.customer_key) as unique_customers,
    SUM(fs.total_amount) / COUNT(DISTINCT fs.customer_key) as sales_per_customer
FROM fact_sales fs
JOIN dim_store ds ON fs.store_key = ds.store_key
GROUP BY ds.region
ORDER BY regional_sales DESC;

-- 4. Customer Lifetime Value Analysis
SELECT 
    dc.customer_id,
    dc.customer_name,
    dc.age_group,
    COUNT(DISTINCT fs.transaction_id) as total_transactions,
    SUM(fs.total_amount) as lifetime_value,
    AVG(fs.total_amount) as avg_transaction_value,
    MIN(dt.date_value) as first_purchase_date,
    MAX(dt.date_value) as last_purchase_date,
    julianday(MAX(dt.date_value)) - julianday(MIN(dt.date_value)) as customer_tenure_days
FROM fact_sales fs
JOIN dim_customer dc ON fs.customer_key = dc.customer_key
JOIN dim_time dt ON fs.time_key = dt.time_key
GROUP BY dc.customer_id, dc.customer_name, dc.age_group
HAVING COUNT(DISTINCT fs.transaction_id) >= 3
ORDER BY lifetime_value DESC
LIMIT 20;

-- 5. Seasonal Product Category Performance
SELECT 
    dp.category,
    dt.quarter,
    CASE dt.quarter
        WHEN 1 THEN 'Winter'
        WHEN 2 THEN 'Spring'
        WHEN 3 THEN 'Summer'
        WHEN 4 THEN 'Fall'
    END as season,
    SUM(fs.total_amount) as seasonal_sales,
    COUNT(fs.sales_key) as transaction_count,
    AVG(fs.total_amount) as avg_transaction_value
FROM fact_sales fs
JOIN dim_product dp ON fs.product_key = dp.product_key
JOIN dim_time dt ON fs.time_key = dt.time_key
GROUP BY dp.category, dt.quarter
ORDER BY dp.category, dt.quarter;

-- 6. Store Type Performance Analysis
SELECT 
    ds.store_type,
    ds.region,
    COUNT(DISTINCT ds.store_id) as store_count,
    SUM(fs.total_amount) as total_sales,
    AVG(fs.total_amount) as avg_transaction_value,
    SUM(fs.profit_amount) as total_profit,
    (SUM(fs.profit_amount) / SUM(fs.total_amount)) * 100 as profit_margin
FROM fact_sales fs
JOIN dim_store ds ON fs.store_key = ds.store_key
GROUP BY ds.store_type, ds.region
ORDER BY total_sales DESC;

-- 7. Day of Week Sales Pattern
SELECT 
    dt.day_name,
    dt.day_of_week,
    COUNT(fs.sales_key) as transaction_count,
    SUM(fs.total_amount) as daily_sales,
    AVG(fs.total_amount) as avg_transaction_value,
    SUM(fs.quantity_sold) as total_units_sold
FROM fact_sales fs
JOIN dim_time dt ON fs.time_key = dt.time_key
GROUP BY dt.day_name, dt.day_of_week
ORDER BY dt.day_of_week;

-- 8. Product Cross-Selling Analysis
SELECT 
    p1.category as primary_category,
    p2.category as cross_sell_category,
    COUNT(*) as combination_count,
    AVG(fs1.total_amount + fs2.total_amount) as avg_combined_value
FROM fact_sales fs1
JOIN fact_sales fs2 ON fs1.transaction_id = fs2.transaction_id AND fs1.product_key != fs2.product_key
JOIN dim_product p1 ON fs1.product_key = p1.product_key
JOIN dim_product p2 ON fs2.product_key = p2.product_key
WHERE p1.category != p2.category
GROUP BY p1.category, p2.category
HAVING COUNT(*) >= 10
ORDER BY combination_count DESC;

-- 9. Monthly Customer Retention Analysis
SELECT 
    dt.year,
    dt.month_name,
    COUNT(DISTINCT fs.customer_key) as active_customers,
    COUNT(DISTINCT prev_month.customer_key) as returning_customers,
    CAST(COUNT(DISTINCT prev_month.customer_key) AS FLOAT) / COUNT(DISTINCT fs.customer_key) * 100 as retention_rate
FROM fact_sales fs
JOIN dim_time dt ON fs.time_key = dt.time_key
LEFT JOIN (
    SELECT DISTINCT customer_key, 
           strftime('%Y', date_value) as year,
           strftime('%m', date_value) as month
    FROM fact_sales fs2
    JOIN dim_time dt2 ON fs2.time_key = dt2.time_key
) prev_month ON fs.customer_key = prev_month.customer_key 
                AND dt.year = prev_month.year 
                AND printf('%02d', dt.month_number) = printf('%02d', CAST(prev_month.month AS INTEGER) + 1)
GROUP BY dt.year, dt.month_name, dt.month_number
ORDER BY dt.year, dt.month_number;

-- 10. High-Value Transaction Analysis
SELECT 
    fs.transaction_id,
    dc.customer_name,
    ds.store_name,
    ds.region,
    dt.date_value,
    fs.total_amount,
    fs.profit_amount,
    (fs.profit_amount / fs.total_amount) * 100 as profit_margin,
    COUNT(fs2.sales_key) as items_in_transaction
FROM fact_sales fs
JOIN dim_customer dc ON fs.customer_key = dc.customer_key
JOIN dim_store ds ON fs.store_key = ds.store_key
JOIN dim_time dt ON fs.time_key = dt.time_key
JOIN fact_sales fs2 ON fs.transaction_id = fs2.transaction_id
WHERE fs.total_amount > (
    SELECT AVG(total_amount) + 2 * (
        SELECT SQRT(AVG((total_amount - avg_amount) * (total_amount - avg_amount)))
        FROM (SELECT total_amount, AVG(total_amount) OVER () as avg_amount FROM fact_sales)
    )
    FROM fact_sales
)
GROUP BY fs.transaction_id, dc.customer_name, ds.store_name, ds.region, dt.date_value, fs.total_amount, fs.profit_amount
ORDER BY fs.total_amount DESC;
