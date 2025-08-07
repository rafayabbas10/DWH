import sqlite3
import pandas as pd
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import get_warehouse_connection

class ROLAPCube:
    def __init__(self):
        self.conn = get_warehouse_connection()
    
    def create_monthly_product_sales_cube(self):
        print("Creating Monthly Product Sales ROLAP Cube...")
        
        cube_query = """
        CREATE VIEW IF NOT EXISTS cube_monthly_product_sales AS
        SELECT 
            dp.category,
            dp.subcategory,
            dp.product_name,
            dt.year,
            dt.month_name,
            dt.quarter,
            ds.region,
            ds.store_type,
            COUNT(fs.sales_key) as transaction_count,
            SUM(fs.quantity_sold) as total_quantity,
            SUM(fs.total_amount) as total_sales,
            SUM(fs.cost_amount) as total_cost,
            SUM(fs.profit_amount) as total_profit,
            AVG(fs.total_amount) as avg_transaction_value,
            SUM(fs.discount_amount) as total_discounts
        FROM fact_sales fs
        JOIN dim_product dp ON fs.product_key = dp.product_key
        JOIN dim_time dt ON fs.time_key = dt.time_key
        JOIN dim_store ds ON fs.store_key = ds.store_key
        GROUP BY 
            dp.category,
            dp.subcategory,
            dp.product_name,
            dt.year,
            dt.month_name,
            dt.quarter,
            ds.region,
            ds.store_type
        """
        
        self.conn.execute("DROP VIEW IF EXISTS cube_monthly_product_sales")
        self.conn.execute(cube_query)
        self.conn.commit()
        print("Monthly Product Sales cube created successfully!")
    
    def create_aggregated_cubes(self):
        print("Creating aggregated ROLAP cubes...")
        
        monthly_summary_query = """
        CREATE VIEW IF NOT EXISTS cube_monthly_summary AS
        SELECT 
            dt.year,
            dt.month_name,
            dt.quarter,
            COUNT(DISTINCT fs.transaction_id) as transaction_count,
            COUNT(DISTINCT fs.customer_key) as unique_customers,
            SUM(fs.quantity_sold) as total_quantity,
            SUM(fs.total_amount) as total_sales,
            SUM(fs.profit_amount) as total_profit,
            AVG(fs.total_amount) as avg_transaction_value,
            (SUM(fs.profit_amount) / SUM(fs.total_amount)) * 100 as profit_margin_percent
        FROM fact_sales fs
        JOIN dim_time dt ON fs.time_key = dt.time_key
        GROUP BY dt.year, dt.month_name, dt.quarter
        ORDER BY dt.year, dt.month_number
        """
        
        product_performance_query = """
        CREATE VIEW IF NOT EXISTS cube_product_performance AS
        SELECT 
            dp.category,
            dp.subcategory,
            dp.product_name,
            COUNT(fs.sales_key) as transaction_count,
            SUM(fs.quantity_sold) as total_quantity_sold,
            SUM(fs.total_amount) as total_sales,
            SUM(fs.profit_amount) as total_profit,
            AVG(fs.total_amount) as avg_sale_amount,
            (SUM(fs.profit_amount) / SUM(fs.total_amount)) * 100 as profit_margin_percent,
            RANK() OVER (PARTITION BY dp.category ORDER BY SUM(fs.total_amount) DESC) as sales_rank_in_category
        FROM fact_sales fs
        JOIN dim_product dp ON fs.product_key = dp.product_key
        GROUP BY dp.category, dp.subcategory, dp.product_name
        """
        
        regional_analysis_query = """
        CREATE VIEW IF NOT EXISTS cube_regional_analysis AS
        SELECT 
            ds.region,
            ds.store_type,
            ds.city,
            ds.state,
            COUNT(DISTINCT fs.transaction_id) as transaction_count,
            COUNT(DISTINCT fs.customer_key) as unique_customers,
            SUM(fs.total_amount) as total_sales,
            SUM(fs.profit_amount) as total_profit,
            AVG(fs.total_amount) as avg_transaction_value,
            (SUM(fs.profit_amount) / SUM(fs.total_amount)) * 100 as profit_margin_percent
        FROM fact_sales fs
        JOIN dim_store ds ON fs.store_key = ds.store_key
        GROUP BY ds.region, ds.store_type, ds.city, ds.state
        """
        
        self.conn.execute("DROP VIEW IF EXISTS cube_monthly_summary")
        self.conn.execute("DROP VIEW IF EXISTS cube_product_performance")
        self.conn.execute("DROP VIEW IF EXISTS cube_regional_analysis")
        
        self.conn.execute(monthly_summary_query)
        self.conn.execute(product_performance_query)
        self.conn.execute(regional_analysis_query)
        
        self.conn.commit()
        print("Aggregated cubes created successfully!")
    
    def create_all_cubes(self):
        self.create_monthly_product_sales_cube()
        self.create_aggregated_cubes()
        print("All ROLAP cubes created successfully!")
    
    def drill_down_analysis(self, dimension, filter_value=None):
        print(f"\nDrill-down analysis by {dimension}...")
        
        if dimension.lower() == 'time':
            query = """
            SELECT 
                year,
                quarter,
                month_name,
                total_sales,
                total_profit,
                profit_margin_percent,
                transaction_count
            FROM cube_monthly_summary
            ORDER BY year, quarter
            """
        
        elif dimension.lower() == 'product':
            query = """
            SELECT 
                category,
                subcategory,
                COUNT(*) as product_count,
                SUM(total_sales) as category_sales,
                SUM(total_profit) as category_profit,
                AVG(profit_margin_percent) as avg_profit_margin
            FROM cube_product_performance
            GROUP BY category, subcategory
            ORDER BY category_sales DESC
            """
        
        elif dimension.lower() == 'region':
            query = """
            SELECT 
                region,
                store_type,
                COUNT(*) as store_count,
                SUM(total_sales) as regional_sales,
                SUM(total_profit) as regional_profit,
                AVG(profit_margin_percent) as avg_profit_margin
            FROM cube_regional_analysis
            GROUP BY region, store_type
            ORDER BY regional_sales DESC
            """
        else:
            print(f"Unknown dimension: {dimension}")
            return None
        
        df = pd.read_sql_query(query, self.conn)
        return df
    
    def slice_and_dice_analysis(self, year=None, category=None, region=None):
        print("\nSlice and Dice Analysis...")
        
        base_query = """
        SELECT 
            dp.category,
            dt.year,
            dt.month_name,
            ds.region,
            SUM(fs.total_amount) as total_sales,
            SUM(fs.profit_amount) as total_profit,
            COUNT(fs.sales_key) as transaction_count
        FROM fact_sales fs
        JOIN dim_product dp ON fs.product_key = dp.product_key
        JOIN dim_time dt ON fs.time_key = dt.time_key
        JOIN dim_store ds ON fs.store_key = ds.store_key
        WHERE 1=1
        """
        
        conditions = []
        if year:
            conditions.append(f"dt.year = {year}")
        if category:
            conditions.append(f"dp.category = '{category}'")
        if region:
            conditions.append(f"ds.region = '{region}'")
        
        if conditions:
            base_query += " AND " + " AND ".join(conditions)
        
        base_query += """
        GROUP BY dp.category, dt.year, dt.month_name, ds.region
        ORDER BY total_sales DESC
        """
        
        df = pd.read_sql_query(base_query, self.conn)
        return df
    
    def top_performers_analysis(self):
        print("\nTop Performers Analysis...")
        
        top_products_query = """
        SELECT 
            product_name,
            category,
            total_sales,
            total_profit,
            profit_margin_percent,
            sales_rank_in_category
        FROM cube_product_performance
        WHERE sales_rank_in_category <= 3
        ORDER BY category, sales_rank_in_category
        """
        
        top_regions_query = """
        SELECT 
            region,
            store_type,
            total_sales,
            total_profit,
            profit_margin_percent
        FROM cube_regional_analysis
        ORDER BY total_sales DESC
        LIMIT 10
        """
        
        top_months_query = """
        SELECT 
            year,
            month_name,
            total_sales,
            total_profit,
            profit_margin_percent
        FROM cube_monthly_summary
        ORDER BY total_sales DESC
        LIMIT 12
        """
        
        top_products = pd.read_sql_query(top_products_query, self.conn)
        top_regions = pd.read_sql_query(top_regions_query, self.conn)
        top_months = pd.read_sql_query(top_months_query, self.conn)
        
        return {
            'top_products': top_products,
            'top_regions': top_regions,
            'top_months': top_months
        }
    
    def close_connection(self):
        self.conn.close()

if __name__ == "__main__":
    cube = ROLAPCube()
    try:
        cube.create_all_cubes()
        
        print("\n=== Sample Drill-down Analyses ===")
        time_analysis = cube.drill_down_analysis('time')
        print("\nTime Analysis:")
        print(time_analysis.head(10))
        
        product_analysis = cube.drill_down_analysis('product')
        print("\nProduct Analysis:")
        print(product_analysis.head(10))
        
        print("\n=== Sample Slice and Dice ===")
        filtered_analysis = cube.slice_and_dice_analysis(year=2024, category='Electronics')
        print("\n2024 Electronics Analysis:")
        print(filtered_analysis.head(10))
        
        print("\n=== Top Performers ===")
        top_performers = cube.top_performers_analysis()
        print("\nTop Products by Category:")
        print(top_performers['top_products'].head(10))
        
    finally:
        cube.close_connection()
