import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import get_warehouse_connection

class BusinessReports:
    def __init__(self):
        self.conn = get_warehouse_connection()
    
    def sales_performance_report(self):
        print("=== SALES PERFORMANCE REPORT ===")
        
        query = """
        SELECT 
            dt.year,
            dt.quarter,
            SUM(fs.total_amount) as quarterly_sales,
            SUM(fs.profit_amount) as quarterly_profit,
            COUNT(DISTINCT fs.transaction_id) as transaction_count,
            COUNT(DISTINCT fs.customer_key) as unique_customers,
            (SUM(fs.profit_amount) / SUM(fs.total_amount)) * 100 as profit_margin
        FROM fact_sales fs
        JOIN dim_time dt ON fs.time_key = dt.time_key
        GROUP BY dt.year, dt.quarter
        ORDER BY dt.year, dt.quarter
        """
        
        df = pd.read_sql_query(query, self.conn)
        print(df.to_string(index=False))
        
        if len(df) > 0:
            total_sales = df['quarterly_sales'].sum()
            total_profit = df['quarterly_profit'].sum()
            overall_margin = (total_profit / total_sales) * 100 if total_sales > 0 else 0
            
            print(f"\nOVERALL SUMMARY:")
            print(f"Total Sales: ${total_sales:,.2f}")
            print(f"Total Profit: ${total_profit:,.2f}")
            print(f"Overall Profit Margin: {overall_margin:.2f}%")
        else:
            print("\nNo data available for sales performance report.")
        
        return df
    
    def product_category_analysis(self):
        print("\n=== PRODUCT CATEGORY ANALYSIS ===")
        
        query = """
        SELECT 
            dp.category,
            COUNT(DISTINCT dp.product_id) as product_count,
            SUM(fs.quantity_sold) as units_sold,
            SUM(fs.total_amount) as total_sales,
            SUM(fs.profit_amount) as total_profit,
            AVG(fs.total_amount) as avg_sale_amount,
            (SUM(fs.profit_amount) / SUM(fs.total_amount)) * 100 as profit_margin
        FROM fact_sales fs
        JOIN dim_product dp ON fs.product_key = dp.product_key
        GROUP BY dp.category
        ORDER BY total_sales DESC
        """
        
        df = pd.read_sql_query(query, self.conn)
        print(df.to_string(index=False))
        
        return df
    
    def monthly_trends_report(self):
        print("\n=== MONTHLY SALES TRENDS ===")
        
        query = """
        SELECT 
            dt.year,
            dt.month_number,
            dt.month_name,
            SUM(fs.total_amount) as monthly_sales,
            SUM(fs.profit_amount) as monthly_profit,
            COUNT(DISTINCT fs.transaction_id) as transactions,
            LAG(SUM(fs.total_amount)) OVER (ORDER BY dt.year, dt.month_number) as prev_month_sales,
            ((SUM(fs.total_amount) - LAG(SUM(fs.total_amount)) OVER (ORDER BY dt.year, dt.month_number)) / 
             LAG(SUM(fs.total_amount)) OVER (ORDER BY dt.year, dt.month_number)) * 100 as growth_rate
        FROM fact_sales fs
        JOIN dim_time dt ON fs.time_key = dt.time_key
        GROUP BY dt.year, dt.month_number, dt.month_name
        ORDER BY dt.year, dt.month_number
        """
        
        df = pd.read_sql_query(query, self.conn)
        print(df.to_string(index=False))
        
        return df
    
    def regional_performance_report(self):
        print("\n=== REGIONAL PERFORMANCE ANALYSIS ===")
        
        query = """
        SELECT 
            ds.region,
            ds.store_type,
            COUNT(DISTINCT ds.store_id) as store_count,
            SUM(fs.total_amount) as regional_sales,
            SUM(fs.profit_amount) as regional_profit,
            AVG(fs.total_amount) as avg_transaction_value,
            COUNT(DISTINCT fs.customer_key) as unique_customers,
            (SUM(fs.profit_amount) / SUM(fs.total_amount)) * 100 as profit_margin
        FROM fact_sales fs
        JOIN dim_store ds ON fs.store_key = ds.store_key
        GROUP BY ds.region, ds.store_type
        ORDER BY regional_sales DESC
        """
        
        df = pd.read_sql_query(query, self.conn)
        print(df.to_string(index=False))
        
        return df
    
    def customer_segmentation_report(self):
        print("\n=== CUSTOMER SEGMENTATION ANALYSIS ===")
        
        query = """
        SELECT 
            dc.age_group,
            dc.gender,
            COUNT(DISTINCT dc.customer_id) as customer_count,
            SUM(fs.total_amount) as segment_sales,
            AVG(fs.total_amount) as avg_transaction_value,
            COUNT(fs.sales_key) as total_transactions,
            (COUNT(fs.sales_key) * 1.0 / COUNT(DISTINCT dc.customer_id)) as avg_transactions_per_customer
        FROM fact_sales fs
        JOIN dim_customer dc ON fs.customer_key = dc.customer_key
        GROUP BY dc.age_group, dc.gender
        ORDER BY segment_sales DESC
        """
        
        df = pd.read_sql_query(query, self.conn)
        print(df.to_string(index=False))
        
        return df
    
    def top_products_report(self):
        print("\n=== TOP 10 BEST SELLING PRODUCTS ===")
        
        query = """
        SELECT 
            dp.product_name,
            dp.category,
            dp.subcategory,
            SUM(fs.quantity_sold) as units_sold,
            SUM(fs.total_amount) as total_sales,
            SUM(fs.profit_amount) as total_profit,
            AVG(fs.total_amount) as avg_sale_amount,
            (SUM(fs.profit_amount) / SUM(fs.total_amount)) * 100 as profit_margin
        FROM fact_sales fs
        JOIN dim_product dp ON fs.product_key = dp.product_key
        GROUP BY dp.product_name, dp.category, dp.subcategory
        ORDER BY total_sales DESC
        LIMIT 10
        """
        
        df = pd.read_sql_query(query, self.conn)
        print(df.to_string(index=False))
        
        return df
    
    def seasonal_analysis_report(self):
        print("\n=== SEASONAL SALES ANALYSIS ===")
        
        query = """
        SELECT 
            dt.quarter,
            CASE dt.quarter
                WHEN 1 THEN 'Winter'
                WHEN 2 THEN 'Spring'
                WHEN 3 THEN 'Summer'
                WHEN 4 THEN 'Fall'
            END as season,
            SUM(fs.total_amount) as seasonal_sales,
            SUM(fs.profit_amount) as seasonal_profit,
            COUNT(fs.sales_key) as transaction_count,
            AVG(fs.total_amount) as avg_transaction_value
        FROM fact_sales fs
        JOIN dim_time dt ON fs.time_key = dt.time_key
        GROUP BY dt.quarter
        ORDER BY seasonal_sales DESC
        """
        
        df = pd.read_sql_query(query, self.conn)
        print(df.to_string(index=False))
        
        return df
    
    def discount_impact_analysis(self):
        print("\n=== DISCOUNT IMPACT ANALYSIS ===")
        
        query = """
        SELECT 
            CASE 
                WHEN fs.discount_amount = 0 THEN 'No Discount'
                WHEN fs.discount_amount <= (fs.unit_price * fs.quantity_sold * 0.1) THEN 'Low Discount (≤10%)'
                WHEN fs.discount_amount <= (fs.unit_price * fs.quantity_sold * 0.2) THEN 'Medium Discount (11-20%)'
                ELSE 'High Discount (>20%)'
            END as discount_category,
            COUNT(fs.sales_key) as transaction_count,
            SUM(fs.total_amount) as total_sales,
            AVG(fs.total_amount) as avg_transaction_value,
            SUM(fs.discount_amount) as total_discounts_given,
            (SUM(fs.profit_amount) / SUM(fs.total_amount)) * 100 as profit_margin
        FROM fact_sales fs
        GROUP BY discount_category
        ORDER BY total_sales DESC
        """
        
        df = pd.read_sql_query(query, self.conn)
        print(df.to_string(index=False))
        
        return df
    
    def generate_all_reports(self):
        print("RETAIL SALES DATA WAREHOUSE - BUSINESS ANALYTICS REPORTS")
        print("=" * 60)
        
        sales_perf = self.sales_performance_report()
        category_analysis = self.product_category_analysis()
        monthly_trends = self.monthly_trends_report()
        regional_perf = self.regional_performance_report()
        customer_seg = self.customer_segmentation_report()
        top_products = self.top_products_report()
        seasonal = self.seasonal_analysis_report()
        discount_impact = self.discount_impact_analysis()
        
        return {
            'sales_performance': sales_perf,
            'category_analysis': category_analysis,
            'monthly_trends': monthly_trends,
            'regional_performance': regional_perf,
            'customer_segmentation': customer_seg,
            'top_products': top_products,
            'seasonal_analysis': seasonal,
            'discount_impact': discount_impact
        }
    
    def close_connection(self):
        self.conn.close()

if __name__ == "__main__":
    reports = BusinessReports()
    try:
        all_reports = reports.generate_all_reports()
    finally:
        reports.close_connection()
