import sqlite3
import pandas as pd
from faker import Faker
import random
import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import get_transactional_connection

fake = Faker()
Faker.seed(12345)
random.seed(12345)

def create_products_data():
    categories = {
        'Electronics': ['Smartphones', 'Laptops', 'Tablets', 'Headphones', 'Speakers'],
        'Clothing': ['Shirts', 'Pants', 'Dresses', 'Shoes', 'Accessories'],
        'Home & Garden': ['Furniture', 'Appliances', 'Decor', 'Tools', 'Plants'],
        'Sports': ['Equipment', 'Apparel', 'Footwear', 'Accessories', 'Supplements'],
        'Books': ['Fiction', 'Non-Fiction', 'Educational', 'Comics', 'Magazines']
    }
    
    products = []
    product_id = 1
    
    for category, subcategories in categories.items():
        for subcategory in subcategories:
            for i in range(random.randint(8, 15)):
                cost_price = round(random.uniform(5, 200), 2)
                markup = random.uniform(1.2, 3.0)
                unit_price = round(cost_price * markup, 2)
                
                products.append({
                    'product_id': f'P{product_id:04d}',
                    'product_name': f'{fake.word().title()} {subcategory[:-1] if subcategory.endswith("s") else subcategory}',
                    'category': category,
                    'subcategory': subcategory,
                    'unit_price': unit_price,
                    'cost_price': cost_price,
                    'created_date': fake.date_between(start_date='-2y', end_date='-1y')
                })
                product_id += 1
    
    return products

def create_stores_data():
    regions = ['North', 'South', 'East', 'West', 'Central']
    store_types = ['Flagship', 'Mall', 'Outlet', 'Online Hub']
    
    stores = []
    store_id = 1
    
    for i in range(25):
        city = fake.city()
        state = fake.state()
        region = random.choice(regions)
        
        stores.append({
            'store_id': f'S{store_id:03d}',
            'store_name': f'{fake.company()} {random.choice(store_types)}',
            'address': fake.address(),
            'city': city,
            'state': state,
            'region': region,
            'store_type': random.choice(store_types),
            'manager_name': fake.name(),
            'phone': fake.phone_number(),
            'created_date': fake.date_between(start_date='-3y', end_date='-2y')
        })
        store_id += 1
    
    return stores

def create_customers_data():
    customers = []
    customer_id = 1
    
    for i in range(1000):
        first_name = fake.first_name()
        last_name = fake.last_name()
        
        customers.append({
            'customer_id': f'C{customer_id:04d}',
            'first_name': first_name,
            'last_name': last_name,
            'email': f'{first_name.lower()}.{last_name.lower()}@{fake.domain_name()}',
            'phone': fake.phone_number(),
            'gender': random.choice(['Male', 'Female', 'Other']),
            'birth_date': fake.date_between(start_date='-80y', end_date='-18y'),
            'address': fake.address(),
            'city': fake.city(),
            'state': fake.state(),
            'created_date': fake.date_between(start_date='-2y', end_date='today')
        })
        customer_id += 1
    
    return customers

def create_transactions_data(customers, stores, products):
    transactions = []
    transaction_items = []
    transaction_id = 1
    item_id = 1
    
    start_date = datetime.date(2022, 1, 1)
    end_date = datetime.date(2024, 12, 31)
    
    for i in range(5000):
        customer = random.choice(customers)
        store = random.choice(stores)
        transaction_date = fake.date_between(start_date=start_date, end_date=end_date)
        
        trans_id = f'T{transaction_id:06d}'
        
        num_items = random.randint(1, 8)
        selected_products = random.sample(products, num_items)
        
        total_amount = 0
        
        for product in selected_products:
            quantity = random.randint(1, 5)
            unit_price = product['unit_price']
            discount_percent = random.choice([0, 0, 0, 5, 10, 15, 20])
            
            line_total = quantity * unit_price * (1 - discount_percent / 100)
            total_amount += line_total
            
            transaction_items.append({
                'item_id': item_id,
                'transaction_id': trans_id,
                'product_id': product['product_id'],
                'quantity': quantity,
                'unit_price': unit_price,
                'discount_percent': discount_percent,
                'line_total': round(line_total, 2)
            })
            item_id += 1
        
        transactions.append({
            'transaction_id': trans_id,
            'customer_id': customer['customer_id'],
            'store_id': store['store_id'],
            'transaction_date': transaction_date,
            'total_amount': round(total_amount, 2),
            'payment_method': random.choice(['Credit Card', 'Debit Card', 'Cash', 'PayPal', 'Apple Pay']),
            'status': 'completed'
        })
        transaction_id += 1
    
    return transactions, transaction_items

def populate_transactional_database():
    print("Generating dummy data...")
    
    products = create_products_data()
    stores = create_stores_data()
    customers = create_customers_data()
    transactions, transaction_items = create_transactions_data(customers, stores, products)
    
    print(f"Generated {len(products)} products")
    print(f"Generated {len(stores)} stores")
    print(f"Generated {len(customers)} customers")
    print(f"Generated {len(transactions)} transactions")
    print(f"Generated {len(transaction_items)} transaction items")
    
    conn = get_transactional_connection()
    
    with open('schema/transactional_schema.sql', 'r') as f:
        schema_sql = f.read()
    
    conn.executescript(schema_sql)
    
    pd.DataFrame(products).to_sql('products', conn, if_exists='replace', index=False)
    pd.DataFrame(stores).to_sql('stores', conn, if_exists='replace', index=False)
    pd.DataFrame(customers).to_sql('customers', conn, if_exists='replace', index=False)
    pd.DataFrame(transactions).to_sql('transactions', conn, if_exists='replace', index=False)
    pd.DataFrame(transaction_items).to_sql('transaction_items', conn, if_exists='replace', index=False)
    
    conn.commit()
    conn.close()
    
    print("Transactional database populated successfully!")

if __name__ == "__main__":
    populate_transactional_database()
