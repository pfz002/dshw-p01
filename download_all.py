# -*- coding: utf-8 -*-
"""Download all data with retry logic."""
import os, time, json
import pandas as pd
import numpy as np
import akshare as ak
from datetime import datetime

BASE_DIR = r'D:\数据分析\第二次作业\dshw-p01'
LOG_FILE = os.path.join(BASE_DIR, 'download_log.txt')

def log_download(name, success, shape=None, error=None):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    if success:
        msg = f"[{timestamp}] SUCCESS {name} shape={shape}"
    else:
        msg = f"[{timestamp}] FAILED  {name} Error: {error}"
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(msg + '\n')
    print(msg)

def retry_download(func, max_retries=5, delay=5, name='data'):
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if attempt < max_retries - 1:
                wait = delay * (attempt + 1)
                print(f"  Retry {attempt+1}/{max_retries} after {wait}s... Error: {e}")
                time.sleep(wait)
            else:
                return None, str(e)

# Reset log
with open(LOG_FILE, 'w', encoding='utf-8') as f:
    f.write(f"# Download Log - Started {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

stocks = [
    {'code': '002142', 'name': '宁波银行', 'industry': '银行'},
    {'code': '301607', 'name': '富特科技', 'industry': '汽车'},
    {'code': '300695', 'name': '兆丰股份', 'industry': '汽车'},
    {'code': '600895', 'name': '张江高科', 'industry': '房地产'},
    {'code': '600519', 'name': '贵州茅台', 'industry': '白酒'},
    {'code': '301158', 'name': '德石股份', 'industry': '能源'},
    {'code': '300084', 'name': '海默科技', 'industry': '能源'},
    {'code': '301307', 'name': '美利信', 'industry': '通信'},
    {'code': '688668', 'name': '鼎通科技', 'industry': '通信'},
    {'code': '002468', 'name': '申通快递', 'industry': '物流'},
]

START_DATE = '20200101'
END_DATE = datetime.now().strftime('%Y%m%d')

# ===== 1. Stock Data (using baostock) =====
import baostock as bs

# Determine market prefix for baostock
def get_bs_code(code):
    """Convert stock code to baostock format: sh.600519 / sz.002142"""
    if code.startswith('6') or code.startswith('9'):
        return f'sh.{code}'
    else:
        return f'sz.{code}'

bs.login()
stock_dir = os.path.join(BASE_DIR, 'data', 'stock')
for s in stocks:
    code = s['code']
    name = s['name']
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Downloading: {name}({code})...")

    bs_code = get_bs_code(code)
    rs = bs.query_history_k_data_plus(
        bs_code,
        'date,open,high,low,close,volume,amount',
        start_date='2020-01-01',
        end_date=datetime.now().strftime('%Y-%m-%d'),
        frequency='d',
        adjustflag='2'  # 后复权
    )
    rows = []
    while rs.next():
        rows.append(rs.get_row_data())

    if not rows:
        log_download(f'stock_{code}', success=False, error='No data returned')
        continue

    df = pd.DataFrame(rows, columns=['date','open','high','low','close','volume','amount'])
    # Convert numeric columns
    for col in ['open','high','low','close','volume','amount']:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    df['date'] = pd.to_datetime(df['date'])
    df = df.dropna(subset=['close']).reset_index(drop=True)

    filepath = os.path.join(stock_dir, f'stock_{code}.csv')
    df.to_csv(filepath, index=False, encoding='utf-8-sig')
    log_download(f'stock_{code}', success=True, shape=df.shape)

bs.logout()
print("\n========== Stocks done ==========")

# ===== 2. Index Data =====
index_dir = os.path.join(BASE_DIR, 'data', 'index')
indices = [
    {'symbol': 'sh000300', 'code': '000300', 'name': '沪深300'},
    {'symbol': 'sh000001', 'code': '000001', 'name': '上证综指'},
]
for idx in indices:
    print(f"\nDownloading index: {idx['name']}({idx['code']})...")
    time.sleep(3)

    def dl_index(sym=idx['symbol']):
        df = ak.stock_zh_index_daily(symbol=sym)
        df['date'] = pd.to_datetime(df['date'])
        df = df[(df['date'] >= '2020-01-01') & (df['date'] <= END_DATE)].copy().reset_index(drop=True)
        if 'amount' not in df.columns:
            df['amount'] = np.nan
        return df[['date','open','close','high','low','volume','amount']]

    result = retry_download(dl_index, max_retries=3, delay=5, name=f'index_{idx["code"]}')
    if isinstance(result, tuple) and result[0] is None:
        log_download(f'index_{idx["code"]}', success=False, error=result[1])
    else:
        filepath = os.path.join(index_dir, f'index_{idx["code"]}.csv')
        result.to_csv(filepath, index=False, encoding='utf-8-sig')
        log_download(f'index_{idx["code"]}', success=True, shape=result.shape)

print("\n========== Index done ==========")

# ===== 3. Macro Data =====
macro_dir = os.path.join(BASE_DIR, 'data', 'macro')

# 3.1 CPI
print("\nDownloading CPI...")
time.sleep(2)
try:
    cpi_df = ak.macro_china_cpi_yearly()
    cpi_df = cpi_df.rename(columns={'日期':'date','今值':'cpi_yoy'})
    cpi_df = cpi_df[['date','cpi_yoy']].copy()
    cpi_df['date'] = pd.to_datetime(cpi_df['date'])
    cpi_df = cpi_df[(cpi_df['date'] >= '2020-01-01')].dropna(subset=['cpi_yoy']).reset_index(drop=True)
    cpi_df['cpi_yoy'] = pd.to_numeric(cpi_df['cpi_yoy'], errors='coerce')
    cpi_df.to_csv(os.path.join(macro_dir, 'macro_cpi.csv'), index=False, encoding='utf-8-sig')
    log_download('macro_cpi', success=True, shape=cpi_df.shape)
except Exception as e:
    log_download('macro_cpi', success=False, error=str(e))

# 3.2 USD/CNY
print("Downloading USD/CNY...")
time.sleep(2)
try:
    fx_df = ak.currency_boc_safe()[['日期','美元']].rename(columns={'日期':'date','美元':'usd_cny'})
    fx_df['date'] = pd.to_datetime(fx_df['date'])
    fx_df = fx_df[fx_df['date'] >= '2020-01-01'].reset_index(drop=True)
    fx_df['usd_cny'] = pd.to_numeric(fx_df['usd_cny'], errors='coerce')
    fx_df.to_csv(os.path.join(macro_dir, 'macro_usd_cny.csv'), index=False, encoding='utf-8-sig')
    log_download('macro_usd_cny', success=True, shape=fx_df.shape)
except Exception as e:
    log_download('macro_usd_cny', success=False, error=str(e))

# 3.3 M2
print("Downloading M2...")
time.sleep(2)
try:
    m2_df = ak.macro_china_supply_of_money()
    # Correct column names
    date_col = '统计时间'
    m2_yoy_col = '货币和准货币（广义货币M2）同比增长'
    m2_df = m2_df[[date_col, m2_yoy_col]].rename(columns={date_col:'date', m2_yoy_col:'m2_yoy'})
    m2_df['date'] = pd.to_datetime(m2_df['date'], format='%Y.%m')
    m2_df = m2_df[m2_df['date'] >= '2020-01-01'].reset_index(drop=True)
    m2_df['m2_yoy'] = pd.to_numeric(m2_df['m2_yoy'], errors='coerce')
    m2_df = m2_df.dropna(subset=['m2_yoy']).reset_index(drop=True)
    m2_df.to_csv(os.path.join(macro_dir, 'macro_m2.csv'), index=False, encoding='utf-8-sig')
    log_download('macro_m2', success=True, shape=m2_df.shape)
except Exception as e:
    log_download('macro_m2', success=False, error=str(e))

# 3.4 LPR
print("Downloading LPR...")
time.sleep(2)
try:
    lpr_df = ak.macro_china_lpr()[['TRADE_DATE','LPR1Y']].rename(columns={'TRADE_DATE':'date','LPR1Y':'lpr_1y'})
    lpr_df['date'] = pd.to_datetime(lpr_df['date'])
    lpr_df = lpr_df[lpr_df['date'] >= '2020-01-01'].reset_index(drop=True)
    lpr_df['lpr_1y'] = pd.to_numeric(lpr_df['lpr_1y'], errors='coerce')
    lpr_df.to_csv(os.path.join(macro_dir, 'macro_lpr.csv'), index=False, encoding='utf-8-sig')
    log_download('macro_lpr', success=True, shape=lpr_df.shape)
except Exception as e:
    log_download('macro_lpr', success=False, error=str(e))

# 3.5 Industrial Production
print("Downloading Industrial Production...")
time.sleep(2)
try:
    ind_df = ak.macro_china_industrial_production_yoy()[['日期','今值']].rename(columns={'日期':'date','今值':'ind_prod_yoy'})
    ind_df['date'] = pd.to_datetime(ind_df['date'])
    ind_df = ind_df[ind_df['date'] >= '2020-01-01'].dropna(subset=['ind_prod_yoy']).reset_index(drop=True)
    ind_df['ind_prod_yoy'] = pd.to_numeric(ind_df['ind_prod_yoy'], errors='coerce')
    ind_df.to_csv(os.path.join(macro_dir, 'macro_ind_prod.csv'), index=False, encoding='utf-8-sig')
    log_download('macro_ind_prod', success=True, shape=ind_df.shape)
except Exception as e:
    log_download('macro_ind_prod', success=False, error=str(e))

print("\n========== Macro done ==========")

# ===== 4. Financial Data =====
def parse_pct(val):
    if pd.isna(val) or val is False or val == 'False':
        return np.nan
    if isinstance(val, (int, float)):
        return float(val)
    val = str(val).replace('%','').strip()
    try:
        return float(val)
    except:
        return np.nan

finance_dir = os.path.join(BASE_DIR, 'data', 'finance')
all_finance = []

for s in stocks:
    code = s['code']
    name = s['name']
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Downloading finance: {name}({code})...")
    time.sleep(3)

    def dl_fin(c=code):
        return ak.stock_financial_abstract_ths(symbol=c, indicator='按报告期')

    result = retry_download(dl_fin, max_retries=3, delay=5, name=f'finance_{code}')
    if isinstance(result, tuple) and result[0] is None:
        log_download(f'finance_{code}', success=False, error=result[1])
        continue

    df = result
    df['报告期'] = pd.to_datetime(df['报告期'], errors='coerce')
    df['year'] = df['报告期'].dt.year
    df = df.dropna(subset=['报告期'])
    df = df[df['year'] >= 2020].copy()
    df_yearly = df.sort_values('报告期').groupby('year').last().reset_index()

    indicators = {
        'ROE': '净资产收益率',
        'net_profit_margin': '销售净利率',
        'debt_ratio': '资产负债率',
        'revenue_growth': '营业总收入同比增长率',
    }
    for ind_name, col_name in indicators.items():
        if col_name in df_yearly.columns:
            for _, row in df_yearly.iterrows():
                all_finance.append({
                    'code': code, 'name': name, 'industry': s['industry'],
                    'year': int(row['year']), 'indicator': ind_name,
                    'value': parse_pct(row[col_name]),
                })
    log_download(f'finance_{code}', success=True, shape=(len(df_yearly),))

finance_df = pd.DataFrame(all_finance)
finance_df.to_csv(os.path.join(finance_dir, 'finance_ratios.csv'), index=False, encoding='utf-8-sig')
log_download('finance_ratios_combined', success=True, shape=finance_df.shape)
print(f"\nFinance summary: {finance_df.shape}")

print("\n========== ALL DONE ==========")
