import sqlite3
import os
from flask import Flask, render_template, redirect, url_for, request, json, flash
from datetime import datetime
import db_manager as db
import data_analyzer as da

app = Flask(__name__)
app.secret_key = os.urandom(24) 

def ensure_db():
    conn = sqlite3.connect(db.DATABASE_NAME)
    db.initialize_db(conn, conn.cursor())
    db.insert_test_data(conn, conn.cursor())
    conn.close()

def parse_amount(s):
    if not s: return 0
    return int(str(s).replace(',', ''))

@app.route('/')
def index():
    ensure_db()
    categories_dict = db.json.load(open(db.CATEGORY_FILE, 'r', encoding='utf-8'))
    cur_month = datetime.now().strftime('%Y-%m')
    filters = {'start_date': request.args.get('start_date'), 'end_date': request.args.get('end_date'), 'major_class_filter': request.args.get('major_class_filter')}
    list_limit = request.args.get('list_limit', 20, type=int)
    
    rep_s, rep_e = request.args.get('report_start'), request.args.get('report_end')
    da.run_analysis(rep_s, rep_e)
    
    trans = db.fetch_all_transactions(filters=filters, limit=list_limit)
    df_all = da.get_data()
    b_status = da.get_budget_status(db.fetch_all_budgets(cur_month), df_all, cur_month)
    da.generate_budget_chart(b_status['budget_list'])
    
    return render_template(
        'index.html', transactions=trans, categories_dict=categories_dict, 
        today=datetime.now().strftime('%Y-%m-%d'), current_month=cur_month, 
        budget_status=b_status, recommendations=da.analyze_for_recommendations(df_all, cur_month),
        current_filters=filters, total_rows=len(db.fetch_all_transactions(filters=filters)), 
        current_limit=list_limit, report_start=rep_s, report_end=rep_e,
        current_income=sum(t['amount'] for t in trans if t['type']=='수입'),
        current_expense=sum(t['amount'] for t in trans if t['type']=='지출'),
        current_net=sum(t['amount'] for t in trans if t['type']=='수입') - sum(t['amount'] for t in trans if t['type']=='지출')
    )

@app.route('/add_transaction', methods=['POST'])
def add_transaction():
    amt = parse_amount(request.form['amount'])
    sat = int(request.form.get('satisfaction_score')) if request.form.get('satisfaction_score') else None
    conn = sqlite3.connect(db.DATABASE_NAME)
    cat = conn.execute("SELECT major_class FROM categories WHERE id=?", (request.form['category_id'],)).fetchone()
    is_f = 1 if cat and cat[0] in ('주거/통신', '생활비') else 0
    conn.execute("INSERT INTO transactions (date, type, amount, category_id, satisfaction_score, description, is_fixed) VALUES (?,?,?,?,?,?,?)",
                 (request.form['date'], request.form['type'], amt, request.form['category_id'], sat, request.form.get('description'), is_f))
    conn.commit(); conn.close(); da.run_analysis(); return redirect(url_for('index'))

@app.route('/edit_transaction/<int:transaction_id>', methods=['GET', 'POST'])
def edit_transaction(transaction_id):
    conn = sqlite3.connect(db.DATABASE_NAME); conn.row_factory = sqlite3.Row
    if request.method == 'POST':
        amt = parse_amount(request.form['amount'])
        sat = int(request.form.get('satisfaction_score')) if request.form.get('satisfaction_score') else None
        conn.execute("UPDATE transactions SET date=?, type=?, amount=?, category_id=?, satisfaction_score=?, description=? WHERE id=?",
                     (request.form['date'], request.form['type'], amt, request.form['category_id'], sat, request.form.get('description'), transaction_id))
        conn.commit(); conn.close(); da.run_analysis(); return redirect(url_for('index'))
    
    t = conn.execute("SELECT T.*, C.major_class, C.mid_class FROM transactions T JOIN categories C ON T.category_id = C.id WHERE T.id=?", (transaction_id,)).fetchone()
    conn.close()
    return render_template('edit.html', transaction=t, categories_dict=db.json.load(open(db.CATEGORY_FILE, 'r', encoding='utf-8')))

@app.route('/delete_transaction/<int:transaction_id>', methods=['POST'])
def delete_transaction(transaction_id):
    conn = sqlite3.connect(db.DATABASE_NAME)
    conn.execute("DELETE FROM transactions WHERE id=?", (transaction_id,))
    conn.commit(); conn.close(); da.run_analysis(); return redirect(url_for('index'))

@app.route('/set_budget', methods=['POST'])
def set_budget():
    amt = parse_amount(request.form['budget_amount'])
    db.set_budget_db(request.form['budget_month'], request.form['budget_major_class'], request.form['budget_mid_class'], amt)
    da.run_analysis(); return redirect(url_for('index'))

@app.route('/charts/<filename>')
def serve_chart(filename):
    return redirect(url_for('static', filename=f'charts/{filename}'))

if __name__ == '__main__':
    ensure_db(); da.run_analysis(); app.run(debug=True, port=5000)