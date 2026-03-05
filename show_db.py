import sqlite3
import pandas as pd

def show_db():
    conn = sqlite3.connect('spendsight.db')
    df = pd.read_sql_query('SELECT * FROM transactions', conn)
    conn.close()
    
    # Configure pandas display to show all columns and avoid truncating in the terminal
    pd.set_option('display.max_columns', None)
    pd.set_option('display.max_rows', 100)
    pd.set_option('display.width', 200)
    
    print("\n--- SPENDSIGHT DATABASE ---")
    print(f"Total Transactions: {len(df)}")
    print("-" * 50)
    print(df) # Show first 20 records
    print("-" * 50)
    
show_db()
