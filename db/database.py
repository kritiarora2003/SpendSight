import sqlite3
import os

DB_PATH = 'spendsight.db'

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            description TEXT NOT NULL,
            merchant TEXT,
            amount REAL NOT NULL,
            category TEXT,
            month INTEGER NOT NULL,
            year INTEGER NOT NULL,
            type TEXT NOT NULL,
            UNIQUE(date, description, amount)
        )
    ''')
    conn.commit()
    conn.close()

def insert_transactions(transactions_df):
    """
    Inserts a list of transactions into the database.
    Ignores duplicates based on the UNIQUE constraint.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # We will use INSERT OR IGNORE to handle duplicates gracefully
    records = transactions_df.to_dict('records')
    
    for row in records:
        cursor.execute('''
            INSERT OR IGNORE INTO transactions 
            (date, description, merchant, amount, category, month, year, type)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            row['date'],
            row['description'],
            row.get('merchant'),
            row['amount'],
            row.get('category'),
            row['month'],
            row['year'],
            row['type']
        ))
        
    conn.commit()
    conn.close()

def update_transaction_category(transaction_id, category):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE transactions
        SET category = ?
        WHERE id = ?
    ''', (category, transaction_id))
    conn.commit()
    conn.close()
