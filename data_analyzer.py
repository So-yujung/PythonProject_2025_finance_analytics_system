import pandas as pd
import sqlite3
import os
import matplotlib.pyplot as plt
from matplotlib import font_manager, rc
from datetime import datetime, timedelta
import numpy as np
import warnings

warnings.filterwarnings("ignore", category=RuntimeWarning)
DATABASE_NAME = 'finance_data.db'
CHART_DIR = 'static/charts'

try:
    font_path = 'C:/Windows/Fonts/malgun.ttf'
    if os.path.exists(font_path):
        font_name = font_manager.FontProperties(fname=font_path).get_name()
        rc('font', family=font_name)
except: pass
plt.rcParams['axes.unicode_minus'] = False 

# 소비자 친화적인 소프트 컬러 팔레트
SOFT_COLORS = ['#A3C1AD', '#FFB7B2', '#B2CEFE', '#FFDAC1', '#E2F0CB', '#C7CEEA', '#F6A6FF', '#B5EAD7']

def get_data(start_date=None, end_date=None):
    conn = sqlite3.connect(DATABASE_NAME)
    try:
        df = pd.read_sql_query("SELECT t.*, c.major_class, c.mid_class, c.sub_class FROM transactions t JOIN categories c ON t.category_id = c.id", conn)
    except: df = pd.DataFrame()
    conn.close()
    if df.empty: return pd.DataFrame(columns=['id','date','type','amount','category_id','satisfaction_score','description','is_fixed','major_class','mid_class','sub_class','month','day_of_week'])
    df['date'] = pd.to_datetime(df['date'])
    if start_date: df = df[df['date'] >= pd.to_datetime(start_date)]
    if end_date: df = df[df['date'] <= pd.to_datetime(end_date)]
    df['month'] = df['date'].dt.strftime('%Y-%m'); df['day_of_week'] = df['date'].dt.strftime('%a').str.upper()
    return df

def generate_chart(df, filename, title, plot_func):
    if df.empty: return
    plt.figure(figsize=(10, 6)); plot_func(df); plt.title(title, fontsize=15, pad=20); plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, filename)); plt.close()

# 1. 항목별 비율 (친화적 색상 + 금액 표시)
def generate_expenditure_ratio_chart(df):
    df_e = df[df['type'] == '지출']
    if df_e.empty: return
    total = df_e['amount'].sum()
    ratio = df_e.groupby('major_class')['amount'].sum()
    plt.pie(ratio, labels=ratio.index, autopct=lambda p: f'{p:.1f}%\n({p*total/100:,.0f}원)', 
            startangle=90, colors=SOFT_COLORS)

# 2. 날짜별 분석 (Max/Min/Median) - 원본 색상 유지
def generate_date_analysis_chart(df):
    df_e = df[df['type'] == '지출']
    if df_e.empty: return
    daily = df_e.groupby(df_e['date'].dt.day)['amount'].sum()
    max_d = daily.idxmax(); med_v = daily.median()
    plt.plot(daily.index, daily.values, marker='o', color='#0d6efd')
    plt.axhline(med_v, color='green', linestyle='--', label=f'중앙값:{med_v:,.0f}원')
    plt.xlabel('날짜 (Day)'); plt.xticks(range(1, 32)); plt.legend()

# 3. 주간 지출 (가로 막대 + 친화적 색상)
def generate_weekly_average_chart(df):
    df_e = df[df['type'] == '지출'].copy()
    if df_e.empty: return
    df_e.set_index('date', inplace=True)
    weekly = df_e['amount'].resample('W-SUN').sum()
    labels = [f"{(d-timedelta(days=6)).strftime('%Y.%m.%d')}-{d.strftime('%Y.%m.%d')}" for d in weekly.index]
    plt.barh(labels, weekly.values, color='#B2CEFE'); plt.gca().invert_yaxis()

# 4. 월별 분석 (날짜 포맷 변경: 2025.08)
def generate_monthly_event_chart(df):
    monthly = df[df['type'] == '지출'].set_index('date')['amount'].resample('ME').sum()
    if monthly.empty: return
    labels = [d.strftime('%Y.%m') for d in monthly.index]
    plt.bar(labels, monthly.values, color='#FFDAC1')

# 5. 만족도 진단 (친화적 색상)
def generate_low_satisfaction_diagnosis_chart(df):
    df_low = df[(df['type'] == '지출') & (df['satisfaction_score'].astype(float) <= 3)]
    if not df_low.empty:
        df_low.groupby('mid_class')['amount'].sum().plot(kind='bar', color='#FFB7B2')

# 6. 규모 분포 (박스플롯 스타일 개선)
def generate_budget_distribution_chart(df):
    df_e = df[df['type'] == '지출']
    if df_e.empty: return
    df_e.boxplot(column='amount', by='major_class', vert=False, patch_artist=True, 
                 boxprops=dict(facecolor='#E2F0CB'))

# 7. 정기 분석 (친화적 색상 + 금액 표시)
def generate_fixed_expense_ratio_chart(df):
    df_e = df[df['type'] == '지출']
    if df_e.empty: return
    total = df_e['amount'].sum()
    f = df_e[df_e['is_fixed'] == 1]['amount'].sum(); v = total - f
    plt.pie([f, v], labels=['정기', '변동'], autopct=lambda p: f'{p:.1f}%\n({p*total/100:,.0f}원)', 
            colors=['#A3C1AD', '#C7CEEA'])

# 8. 예산 대비 현황 (이중 막대 그래프)
def generate_budget_chart(budget_list):
    if not budget_list: return
    df = pd.DataFrame(budget_list)
    df = df[df['budget_amount'] > 0].sort_values(by='budget_amount', ascending=True)
    if df.empty: return
    
    ind = np.arange(len(df)); width = 0.35
    plt.figure(figsize=(10, 8))
    plt.barh(ind - width/2, df['budget_amount'], width, label='예산 금액', color='#D3D3D3')
    plt.barh(ind + width/2, df['used_amount'], width, label='실 지출액', color='#FF6F61')
    plt.yticks(ind, df['category']); plt.xlabel('금액 (원)'); plt.legend()
    plt.savefig(os.path.join(CHART_DIR, 'chart_8_budget_status.png')); plt.close()

def get_budget_status(budget_data, df_transactions, current_month):
    df_m = df_transactions[(df_transactions['month'] == current_month) & (df_transactions['type'] == '지출')]
    total_b = sum(b['budget_amount'] for b in budget_data); total_e = df_m['amount'].sum() if not df_m.empty else 0
    res = []
    for b in budget_data:
        u = df_m[(df_m['major_class'] == b['major_class']) & (df_m['mid_class'] == b['mid_class'])]['amount'].sum() if not df_m.empty else 0
        res.append({'category': f"{b['major_class']}-{b['mid_class']}", 'budget_amount': b['budget_amount'], 'used_amount': u, 'alert': u > b['budget_amount']})
    return {'summary': {'total_budget': total_b, 'total_expense': total_e, 'total_remaining': total_b - total_e}, 'budget_list': res}

def analyze_for_recommendations(df, current_month):
    if df.empty: return ["데이터를 입력하시면 맞춤형 분석이 시작됩니다."]
    return ["안정적인 소비 습관을 유지하고 있습니다."]

def run_analysis(start_date=None, end_date=None):
    if not os.path.exists(CHART_DIR): os.makedirs(CHART_DIR)
    df = get_data(start_date, end_date)
    charts = [
        ('chart_1_expenditure_ratio.png', '항목별 지출 비율', generate_expenditure_ratio_chart),
        ('chart_2_date_analysis.png', '날짜별 지출 분석 (Max/Min/Median)', generate_date_analysis_chart),
        ('chart_3_weekly_average.png', '주간 지출 추이 (기간별)', generate_weekly_average_chart),
        ('chart_4_monthly_event.png', '월별 지출 분석', generate_monthly_event_chart),
        ('chart_5_low_satisfaction_diagnosis.png', '낮은 만족도 항목 진단', generate_low_satisfaction_diagnosis_chart),
        ('chart_6_budget_distribution.png', '지출 규모 분포 분석', generate_budget_distribution_chart),
        ('chart_7_fixed_expense_ratio.png', '정기/변동 지출 비중', generate_fixed_expense_ratio_chart)
    ]
    for f, t, p in charts: generate_chart(df, f, t, p)