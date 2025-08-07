import sqlite3
import pandas as pd
import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import get_transactional_connection, get_warehouse_connection

class DataWarehouseETL:
    def __init__(self):
        self.source_conn = get_transactional_connection()
        self.target_conn = get_warehouse_connection()
    
    def create_warehouse_schema(self):
        print("Creating data warehouse schema...")
        with open('schema/star_schema.sql', 'r') as f:
            schema_sql = f.read()
        
        self.target_conn.executescript(schema_sql)
        self.target_conn.commit()
        print("Data warehouse schema created successfully!")
    
    def extract_and_load_dim_product(self):
        print("Loading dim_product...")
        
        query = """
        SELECT DISTINCT 
            product_id,
            product_name,
            category,
            subcategory,
            unit_price,
            created_date
        FROM products
        ORDER BY product_id
        """
        
        df = pd.read_sql_query(query, self.source_conn)
        df['product_key'] = range(1, len(df) + 1)
        
        columns_order = ['product_key', 'product_id', 'product_name', 'category', 'subcategory', 'unit_price', 'created_date']
        df = df[columns_order]
        
        df.to_sql('dim_product', self.target_conn, if_exists='replace', index=False)
        print(f"Loaded {len(df)} products into dim_product")
        return df
    
    def extract_and_load_dim_store(self):
        print("Loading dim_store...")
        
        query = """
        SELECT DISTINCT 
            store_id,
            store_name,
            city,
            state,
            region,
            store_type,
            created_date
        FROM stores
        ORDER BY store_id
        """
        
        df = pd.read_sql_query(query, self.source_conn)
        df['store_key'] = range(1, len(df) + 1)
        
        columns_order = ['store_key', 'store_id', 'store_name', 'city', 'state', 'region', 'store_type', 'created_date']
        df = df[columns_order]
        
        df.to_sql('dim_store', self.target_conn, if_exists='replace', index=False)
        print(f"Loaded {len(df)} stores into dim_store")
        return df
    
    def extract_and_load_dim_customer(self):
        print("Loading dim_customer...")
        
        query = """
        SELECT DISTINCT 
            customer_id,
            (first_name || ' ' || last_name) as customer_name,
            gender,
            CASE 
                WHEN (julianday('now') - julianday(birth_date))/365.25 < 25 THEN '18-24'
                WHEN (julianday('now') - julianday(birth_date))/365.25 < 35 THEN '25-34'
                WHEN (julianday('now') - julianday(birth_date))/365.25 < 45 THEN '35-44'
                WHEN (julianday('now') - julianday(birth_date))/365.25 < 55 THEN '45-54'
                WHEN (julianday('now') - julianday(birth_date))/365.25 < 65 THEN '55-64'
                ELSE '65+'
            END as age_group,
            city,
            state,
            created_date
        FROM customers
        ORDER BY customer_id
        """
        
        df = pd.read_sql_query(query, self.source_conn)
        df['customer_key'] = range(1, len(df) + 1)
        
        columns_order = ['customer_key', 'customer_id', 'customer_name', 'gender', 'age_group', 'city', 'state', 'created_date']
        df = df[columns_order]
        
        df.to_sql('dim_customer', self.target_conn, if_exists='replace', index=False)
        print(f"Loaded {len(df)} customers into dim_customer")
        return df
    
    def extract_and_load_dim_time(self):
        print("Loading dim_time...")
        
        start_date = datetime.date(2022, 1, 1)
        end_date = datetime.date(2024, 12, 31)
        
        dates = []
        current_date = start_date
        
        while current_date <= end_date:
            day_of_week = current_date.weekday() + 1
            day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                          'July', 'August', 'September', 'October', 'November', 'December']
            
            quarter = (current_date.month - 1) // 3 + 1
            is_weekend = day_of_week in [6, 7]
            fiscal_year = current_date.year if current_date.month >= 4 else current_date.year - 1
            
            dates.append({
                'date_value': current_date,
                'day_of_week': day_of_week,
                'day_name': day_names[current_date.weekday()],
                'month_number': current_date.month,
                'month_name': month_names[current_date.month - 1],
                'quarter': quarter,
                'year': current_date.year,
                'is_weekend': is_weekend,
                'fiscal_year': fiscal_year
            })
            
            current_date += datetime.timedelta(days=1)
        
        df = pd.DataFrame(dates)
        df['time_key'] = range(1, len(df) + 1)
        
        columns_order = ['time_key', 'date_value', 'day_of_week', 'day_name', 'month_number', 
                        'month_name', 'quarter', 'year', 'is_weekend', 'fiscal_year']
        df = df[columns_order]
        
        df.to_sql('dim_time', self.target_conn, if_exists='replace', index=False)
        print(f"Loaded {len(df)} time records into dim_time")
        return df
    
    def extract_and_load_fact_sales(self, dim_product, dim_store, dim_customer, dim_time):
        print("Loading fact_sales...")
        
        query = """
        SELECT 
            t.transaction_id,
            t.customer_id,
            t.store_id,
            DATE(t.transaction_date) as transaction_date,
            ti.product_id,
            ti.quantity,
            ti.unit_price,
            ti.line_total,
            ti.discount_percent,
            p.cost_price
        FROM transactions t
        JOIN transaction_items ti ON t.transaction_id = ti.transaction_id
        JOIN products p ON ti.product_id = p.product_id
        WHERE t.status = 'completed'
        ORDER BY t.transaction_date, t.transaction_id
        """
        
        df = pd.read_sql_query(query, self.source_conn)
        
        df = df.merge(dim_product[['product_key', 'product_id']], on='product_id', how='left')
        df = df.merge(dim_store[['store_key', 'store_id']], on='store_id', how='left')
        df = df.merge(dim_customer[['customer_key', 'customer_id']], on='customer_id', how='left')
        
        df['transaction_date'] = pd.to_datetime(df['transaction_date']).dt.strftime('%Y-%m-%d')
        dim_time['date_value'] = pd.to_datetime(dim_time['date_value']).dt.strftime('%Y-%m-%d')
        dim_time_lookup = dim_time.set_index('date_value')['time_key'].to_dict()
        df['time_key'] = df['transaction_date'].map(dim_time_lookup)
        
        df['total_amount'] = df['line_total']
        df['discount_amount'] = df['quantity'] * df['unit_price'] * (df['discount_percent'] / 100)
        df['cost_amount'] = df['quantity'] * df['cost_price']
        df['profit_amount'] = df['total_amount'] - df['cost_amount']
        
        fact_sales = pd.DataFrame({
            'product_key': df['product_key'],
            'store_key': df['store_key'],
            'time_key': df['time_key'],
            'customer_key': df['customer_key'],
            'transaction_id': df['transaction_id'],
            'quantity_sold': df['quantity'],
            'unit_price': df['unit_price'],
            'total_amount': df['total_amount'],
            'discount_amount': df['discount_amount'],
            'cost_amount': df['cost_amount'],
            'profit_amount': df['profit_amount']
        })
        
        fact_sales['sales_key'] = range(1, len(fact_sales) + 1)
        
        columns_order = ['sales_key', 'product_key', 'store_key', 'time_key', 'customer_key',
                        'transaction_id', 'quantity_sold', 'unit_price', 'total_amount', 
                        'discount_amount', 'cost_amount', 'profit_amount']
        fact_sales = fact_sales[columns_order]
        
        fact_sales.to_sql('fact_sales', self.target_conn, if_exists='replace', index=False)
        print(f"Loaded {len(fact_sales)} sales records into fact_sales")
        return fact_sales
    
    def run_etl(self):
        print("Starting ETL process...")
        
        self.create_warehouse_schema()
        
        dim_product = self.extract_and_load_dim_product()
        dim_store = self.extract_and_load_dim_store()
        dim_customer = self.extract_and_load_dim_customer()
        dim_time = self.extract_and_load_dim_time()
        
        fact_sales = self.extract_and_load_fact_sales(dim_product, dim_store, dim_customer, dim_time)
        
        self.target_conn.commit()
        
        print("ETL process completed successfully!")
        
        self.print_summary()
    
    def print_summary(self):
        print("\n=== Data Warehouse Summary ===")
        
        tables = ['dim_product', 'dim_store', 'dim_customer', 'dim_time', 'fact_sales']
        
        for table in tables:
            count_query = f"SELECT COUNT(*) as count FROM {table}"
            result = self.target_conn.execute(count_query).fetchone()
            print(f"{table}: {result[0]:,} records")
    
    def close_connections(self):
        self.source_conn.close()
        self.target_conn.close()

if __name__ == "__main__":
    etl = DataWarehouseETL()
    try:
        etl.run_etl()
    finally:
        etl.close_connections()
