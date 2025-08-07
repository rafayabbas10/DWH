import sqlite3
import os

TRANSACTIONAL_DB = "transactional_db.sqlite"
WAREHOUSE_DB = "data_warehouse.sqlite"

def get_transactional_connection():
    return sqlite3.connect(TRANSACTIONAL_DB)

def get_warehouse_connection():
    return sqlite3.connect(WAREHOUSE_DB)
