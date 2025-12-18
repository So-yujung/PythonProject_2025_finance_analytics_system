import sqlite3
import random
from datetime import datetime, timedelta
import os
import json

DATABASE_NAME = "finance_data.db"
CATEGORY_FILE = "categories.json"

def generate_mock_data():
    if os.path.exists(DATABASE_NAME):
        os.remove(DATABASE_NAME)
    
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    cursor.execute("CREATE TABLE categories (id INTEGER PRIMARY KEY AUTOINCREMENT, major_class TEXT, mid_class TEXT, sub_class TEXT)")
    cursor.execute("""
        CREATE TABLE transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, type TEXT, amount INTEGER, 
            category_id INTEGER, satisfaction_score INTEGER, description TEXT, is_fixed INTEGER DEFAULT 0
        )
    """)
    cursor.execute("CREATE TABLE budgets (id INTEGER PRIMARY KEY AUTOINCREMENT, month TEXT, major_class TEXT, mid_class TEXT, budget_amount REAL, UNIQUE(month, major_class, mid_class))")

    with open(CATEGORY_FILE, 'r', encoding='utf-8') as f:
        tree = json.load(f)['tree']
        all_cats = []
        for maj, mid_dict in tree.items():
            for mid, sub_list in mid_dict.items():
                for sub in sub_list:
                    all_cats.append((maj, mid, sub['name'], sub['id']))
    
    for c in all_cats:
        cursor.execute("INSERT INTO categories (major_class, mid_class, sub_class, id) VALUES (?, ?, ?, ?)", (c[0], c[1], c[2], c[3]))

    transactions = []
    today = datetime.now()
    
    # 최근 5개월 데이터 생성
    for i in range(5):
        target_month_date = today - timedelta(days=i*30)
        target_month_str = target_month_date.strftime('%Y-%m')
        
        # 1. 미래 기록 생성 방지
        if target_month_date > today and target_month_str != today.strftime('%Y-%m'): continue

        transactions.append((f"{target_month_str}-01", '수입', 3500000, 1, None, f"{target_month_str} 월급", 0))
        
        for _ in range(random.randint(30, 40)):
            day = random.randint(1, 28)
            date_obj = datetime.strptime(f"{target_month_str}-{day:02d}", '%Y-%m-%d')
            # 미래 날짜면 오늘로 고정
            if date_obj > today: date_obj = today
            date_str = date_obj.strftime('%Y-%m-%d')
            
            cat = random.choice([c for c in all_cats if c[3] > 2])
            amount = random.randint(1, 15) * 5000 
            sat = random.randint(1, 10)
            is_fixed = 1 if cat[0] in ('주거/통신', '생활비') else 0
            transactions.append((date_str, '지출', amount, cat[3], sat, f"{cat[2] if cat[2] else cat[1]} 테스트", is_fixed))

        # 2. 예산 현황 항목 확장 (8개)
        budgets = [
            ('식비', '외식', 400000), ('식비', '카페/음료', 120000),
            ('교통', '대중교통', 90000), ('취미/여가', '취미활동', 250000),
            ('생활용품', '생필품', 60000), ('생활비', '통신비', 80000),
            ('생활비', '구독료', 40000), ('주거/통신', '월세/대출', 650000)
        ]
        for b_maj, b_mid, b_amt in budgets:
            cursor.execute("INSERT OR IGNORE INTO budgets (month, major_class, mid_class, budget_amount) VALUES (?, ?, ?, ?)", 
                           (target_month_str, b_maj, b_mid, b_amt))

    cursor.executemany("INSERT INTO transactions (date, type, amount, category_id, satisfaction_score, description, is_fixed) VALUES (?, ?, ?, ?, ?, ?, ?)", transactions)
    conn.commit()
    conn.close()
    print(f"✅ 가상 데이터 5개월치 생성 완료 (미래 날짜 제외)")

if __name__ == "__main__":
    generate_mock_data()