import sqlite3
import pandas as pd
import os 
import json

DATABASE_NAME = "finance_data.db"
CATEGORY_FILE = "categories.json" 

def initialize_db(conn, cursor):
    cursor.execute("CREATE TABLE IF NOT EXISTS categories (id INTEGER PRIMARY KEY AUTOINCREMENT, major_class TEXT NOT NULL, mid_class TEXT, sub_class TEXT)")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            type TEXT NOT NULL,
            amount INTEGER NOT NULL,
            category_id INTEGER, 
            satisfaction_score INTEGER,
            description TEXT,
            is_fixed INTEGER DEFAULT 0, 
            FOREIGN KEY (category_id) REFERENCES categories(id)
        )
    """)
    cursor.execute("CREATE TABLE IF NOT EXISTS budgets (id INTEGER PRIMARY KEY AUTOINCREMENT, month TEXT NOT NULL, major_class TEXT NOT NULL, mid_class TEXT, budget_amount REAL NOT NULL, UNIQUE(month, major_class, mid_class))")
    conn.commit()

def insert_test_data(conn, cursor):
    try:
        cursor.execute("SELECT COUNT(*) FROM categories")
        if cursor.fetchone()[0] == 0 and os.path.exists(CATEGORY_FILE):
            with open(CATEGORY_FILE, 'r', encoding='utf-8') as f:
                tree = json.load(f)['tree']
                cat_data = [(maj, mid, sub['name']) for maj, m_dict in tree.items() for mid, s_list in m_dict.items() for sub in s_list]
            cursor.executemany("INSERT INTO categories (major_class, mid_class, sub_class) VALUES (?, ?, ?)", cat_data)
            conn.commit()
    except: pass

def fetch_all_transactions(filters=None, limit=None):
    conn = sqlite3.connect(DATABASE_NAME)
    query = "SELECT T.*, C.major_class, C.mid_class, C.sub_class FROM transactions T LEFT JOIN categories C ON T.category_id = C.id"
    params = []
    if filters:
        conds = []
        if filters.get('start_date'): conds.append("T.date >= ?"); params.append(filters['start_date'])
        if filters.get('end_date'): conds.append("T.date <= ?"); params.append(filters['end_date'])
        if filters.get('major_class_filter'): conds.append("C.major_class = ?"); params.append(filters['major_class_filter'])
        if conds: query += " WHERE " + " AND ".join(conds)
    query += " ORDER BY T.date DESC, T.id DESC"
    if limit: query += f" LIMIT {limit}"
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    if df.empty: return []
    df['day_of_week'] = pd.to_datetime(df['date']).dt.strftime('%a').str.upper()
    return df.where(pd.notnull(df), None).to_dict('records')

def fetch_all_budgets(month):
    conn = sqlite3.connect(DATABASE_NAME)
    df = pd.read_sql_query("SELECT major_class, mid_class, budget_amount FROM budgets WHERE month = ?", conn, params=(month,))
    conn.close(); return df.to_dict('records')

def set_budget_db(month, major, mid, amount):
    conn = sqlite3.connect(DATABASE_NAME)
    conn.execute("INSERT INTO budgets (month, major_class, mid_class, budget_amount) VALUES (?, ?, ?, ?) ON CONFLICT(month, major_class, mid_class) DO UPDATE SET budget_amount=excluded.budget_amount", (month, major, mid, amount))
    conn.commit(); conn.close()