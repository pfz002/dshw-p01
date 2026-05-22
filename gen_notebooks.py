# -*- coding: utf-8 -*-
"""Generate 01_download.ipynb using nbformat to ensure valid JSON."""
import nbformat
import os

BASE = os.path.dirname(os.path.abspath(__file__))

nb = nbformat.v4.new_notebook()

# ---- Helper ----
def md(source):
    return nbformat.v4.new_markdown_cell(source)

def code(source):
    return nbformat.v4.new_code_cell(source)

# ===== Title =====
nb.cells.append(md("""# 01 数据下载

本 Notebook 完成以下数据的下载：
1. **个股行情**：10 只 A 股后复权日度行情（2020-01-01 至今）
2. **市场指数**：沪深 300（000300）和上证综指（000001）
3. **宏观指标**：CPI 同比增速、人民币/美元汇率、M2 同比增速、1 年期 LPR 利率、工业增加值增速
4. **财务指标**：ROE、净利润率、资产负债率、营业收入增速

数据来源：**akshare**（免费开源金融数据接口）

---
作者：潘福璋（25210218）"""))

# ===== Setup =====
nb.cells.append(code("""import os
import time
import pandas as pd
import numpy as np
import akshare as ak
from datetime import datetime

print(f"akshare version: {ak.__version__}")
print(f"pandas version: {pd.__version__}")"""))

# ===== Directory =====
nb.cells.append(md("""## 1. 项目目录创建

使用 `os.makedirs` 自动创建项目目录结构，不手动新建文件夹。"""))

nb.cells.append(code("""# 项目根目录
BASE_DIR = os.getcwd()
print(f"项目根目录: {BASE_DIR}")

# 创建所有子目录
dirs = [
    'data/stock',
    'data/index',
    'data/macro',
    'data/finance',
    'data/clean',
    'data/combined',
    'output',
]
for d in dirs:
    path = os.path.join(BASE_DIR, d)
    os.makedirs(path, exist_ok=True)
    print(f"  Created: {d}")

print("\\n目录结构创建完成。")"""))

# ===== Log =====
nb.cells.append(md("""## 2. 下载日志工具函数

每次下载操作的结果都会记录到 `download_log.txt`，方便后续排查数据问题。"""))

nb.cells.append(code("""LOG_FILE = os.path.join(BASE_DIR, 'download_log.txt')

def log_download(name, success, shape=None, error=None):
    \"\"\"记录下载结果到 download_log.txt\"\"\"
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    if success:
        msg = f"[{timestamp}] SUCCESS {name} shape={shape}\\n"
    else:
        msg = f"[{timestamp}] FAILED  {name} Error: {error}\\n"
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(msg)
    print(msg.strip())

# 清空旧日志
with open(LOG_FILE, 'w', encoding='utf-8') as f:
    f.write(f"# Download Log - Started {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\\n")
print("日志文件已初始化。")"""))

# ===== Stocks =====
nb.cells.append(md("""## 3. 个股行情数据下载

### 3.1 股票列表

| 代码 | 名称 | 行业 |
|------|------|------|
| 002142 | 宁波银行 | 银行 |
| 301607 | 富特科技 | 汽车 |
| 300695 | 兆丰股份 | 汽车 |
| 600895 | 张江高科 | 房地产 |
| 600519 | 贵州茅台 | 白酒 |
| 301158 | 德石股份 | 能源 |
| 300084 | 海默科技 | 能源 |
| 301307 | 美利信 | 通信 |
| 688668 | 鼎通科技 | 通信 |
| 002468 | 申通快递 | 物流 |

### 选股理由

1. **极具市场代表性**：沪深 300 指数由沪深市场市值大、流动性好的 300 只股票组成，覆盖两市约六成总市值，囊括 A 股核心资产和各行业龙头企业，能综合反映中国内地股市整体走势。
2. **行业分布均衡且现代化**：成分股行业分布均匀，包含金融、能源等传统产业巨头，同时显著提高消费、医药、科技等"新经济"板块权重，更具时代代表性。
3. **优胜劣汰的动态调整机制**：每半年进行一次样本股定期调整，剔除不符合标准的公司，纳入规模更大、交易更活跃的优质个股，确保指数始终由基本面质地优异的公司组成。"""))

nb.cells.append(code("""# 股票列表定义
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
print(f"数据时间范围: {START_DATE} ~ {END_DATE}")"""))

nb.cells.append(code("""def download_stock(code, start_date, end_date):
    \"\"\"
    下载单只股票的后复权日度行情数据。
    使用 akshare 的 stock_zh_a_hist 接口，adjust='hfq' 获取后复权数据。
    保留字段：日期、开盘价、收盘价、最高价、最低价、成交量、成交额。
    \"\"\"
    try:
        df = ak.stock_zh_a_hist(
            symbol=code,
            period='daily',
            start_date=start_date,
            end_date=end_date,
            adjust='hfq'  # 后复权
        )
        col_map = {
            '日期': 'date',
            '开盘': 'open',
            '收盘': 'close',
            '最高': 'high',
            '最低': 'low',
            '成交量': 'volume',
            '成交额': 'amount',
        }
        df = df.rename(columns=col_map)[list(col_map.values())]
        return df
    except Exception as e:
        return None, str(e)


# 批量下载所有股票
stock_dir = os.path.join(BASE_DIR, 'data', 'stock')

for s in stocks:
    code = s['code']
    name = s['name']
    print(f"\\n正在下载: {name}({code})...")
    time.sleep(0.5)
    result = download_stock(code, START_DATE, END_DATE)
    if isinstance(result, tuple) and result[0] is None:
        log_download(f'stock_{code}', success=False, error=result[1])
    else:
        df = result
        filepath = os.path.join(stock_dir, f'stock_{code}.csv')
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        log_download(f'stock_{code}', success=True, shape=df.shape)

print("\\n========== 个股行情下载完成 ==========")"""))

# ===== Index =====
nb.cells.append(md("""## 4. 市场指数数据下载

### 指数选择说明

| 指数 | 代码 | 选择理由 |
|------|------|----------|
| 沪深 300 | 000300 | 必选，由沪深市场中市值大、流动性好的 300 只股票组成，覆盖两市约六成总市值，是 A 股市场最核心的宽基指数，也是 CAPM 模型中市场组合的标准代理变量。 |
| 上证综指 | 000001 | 上证综指是中国最早、最广为人知的股票指数，涵盖上海证券交易所全部上市股票，反映沪市整体走势。选择上证综指作为第二个基准，可以与沪深 300 形成对比：上证综指权重偏重大盘蓝筹和金融股，而沪深 300 行业分布更均衡。二者对比有助于理解不同指数构造方法对投资分析的影响。 |"""))

nb.cells.append(code("""def download_index(symbol, code):
    \"\"\"
    下载指数日度行情数据。
    使用 akshare 的 stock_zh_index_daily 接口。
    \"\"\"
    try:
        df = ak.stock_zh_index_daily(symbol=symbol)
        df['date'] = pd.to_datetime(df['date'])
        df = df[(df['date'] >= '2020-01-01') & (df['date'] <= END_DATE)].copy()
        df = df.reset_index(drop=True)
        if 'amount' not in df.columns:
            df['amount'] = np.nan
        col_order = ['date', 'open', 'close', 'high', 'low', 'volume', 'amount']
        df = df[col_order]
        return df
    except Exception as e:
        return None, str(e)


index_dir = os.path.join(BASE_DIR, 'data', 'index')

indices = [
    {'symbol': 'sh000300', 'code': '000300', 'name': '沪深300'},
    {'symbol': 'sh000001', 'code': '000001', 'name': '上证综指'},
]

for idx in indices:
    print(f"\\n正在下载指数: {idx['name']}({idx['code']})...")
    time.sleep(0.5)
    result = download_index(idx['symbol'], idx['code'])
    if isinstance(result, tuple) and result[0] is None:
        log_download(f'index_{idx["code"]}', success=False, error=result[1])
    else:
        df = result
        filepath = os.path.join(index_dir, f'index_{idx["code"]}.csv')
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        log_download(f'index_{idx["code"]}', success=True, shape=df.shape)

print("\\n========== 指数数据下载完成 ==========")"""))

# ===== Macro =====
nb.cells.append(md("""## 5. 宏观经济指标下载

### 指标选择及与股票市场的关联

| 指标 | 与股票市场的关联 |
|------|------------------|
| CPI 同比增速 | CPI 是衡量通货膨胀的核心指标。温和通胀（2-3%）通常利好股市，因企业定价能力增强、实际利率下降；过高通胀会引发紧缩预期，压制估值。 |
| 人民币/美元汇率 | 汇率直接影响出口企业盈利和外资流入。人民币贬值利好出口导向型企业，但可能引发资本外流压力；汇率稳定则增强外资配置 A 股的信心。 |
| M2 同比增速 | M2 反映市场流动性总量。M2 增速上升意味着货币环境宽松，更多资金可能流入股市推高估值；M2 增速放缓则暗示流动性收紧。 |
| 1 年期 LPR 利率 | LPR 是贷款市场基准利率，直接影响企业融资成本。LPR 下调降低企业财务费用、刺激投资和消费，利好股市；反之则增加融资压力。 |
| 工业增加值增速 | 工业增加值是 GDP 的重要组成部分，反映实体经济景气度。增速加快意味着企业盈利改善预期增强，周期性股票表现通常更好。 |"""))

nb.cells.append(code("""macro_dir = os.path.join(BASE_DIR, 'data', 'macro')

# ========== 5.1 CPI 同比增速 ==========
print("正在下载 CPI 同比增速...")
try:
    cpi_df = ak.macro_china_cpi_yearly()
    cpi_df = cpi_df.rename(columns={'日期': 'date', '今值': 'cpi_yoy'})
    cpi_df = cpi_df[['date', 'cpi_yoy']].copy()
    cpi_df['date'] = pd.to_datetime(cpi_df['date'])
    cpi_df = cpi_df[cpi_df['date'] >= '2020-01-01'].reset_index(drop=True)
    cpi_df = cpi_df.dropna(subset=['cpi_yoy']).reset_index(drop=True)
    cpi_df['cpi_yoy'] = pd.to_numeric(cpi_df['cpi_yoy'], errors='coerce')
    filepath = os.path.join(macro_dir, 'macro_cpi.csv')
    cpi_df.to_csv(filepath, index=False, encoding='utf-8-sig')
    log_download('macro_cpi', success=True, shape=cpi_df.shape)
except Exception as e:
    log_download('macro_cpi', success=False, error=str(e))

time.sleep(1)

# ========== 5.2 人民币/美元汇率 ==========
print("正在下载人民币/美元汇率...")
try:
    fx_df = ak.currency_boc_safe()
    fx_df = fx_df[['日期', '美元']].copy()
    fx_df = fx_df.rename(columns={'日期': 'date', '美元': 'usd_cny'})
    fx_df['date'] = pd.to_datetime(fx_df['date'])
    fx_df = fx_df[fx_df['date'] >= '2020-01-01'].reset_index(drop=True)
    fx_df['usd_cny'] = pd.to_numeric(fx_df['usd_cny'], errors='coerce')
    filepath = os.path.join(macro_dir, 'macro_usd_cny.csv')
    fx_df.to_csv(filepath, index=False, encoding='utf-8-sig')
    log_download('macro_usd_cny', success=True, shape=fx_df.shape)
except Exception as e:
    log_download('macro_usd_cny', success=False, error=str(e))

time.sleep(1)

# ========== 5.3 M2 同比增速 ==========
print("正在下载 M2 同比增速...")
try:
    m2_df = ak.macro_china_supply_of_money()
    m2_df = m2_df.rename(columns={'月份': 'date', '货币和准货币(M2)-同比增长': 'm2_yoy'})
    m2_df = m2_df[['date', 'm2_yoy']].copy()
    m2_df['date'] = pd.to_datetime(m2_df['date'].str.replace('年', '-').str.replace('月份', ''), format='%Y-%m')
    m2_df = m2_df[m2_df['date'] >= '2020-01-01'].reset_index(drop=True)
    m2_df['m2_yoy'] = pd.to_numeric(m2_df['m2_yoy'], errors='coerce')
    filepath = os.path.join(macro_dir, 'macro_m2.csv')
    m2_df.to_csv(filepath, index=False, encoding='utf-8-sig')
    log_download('macro_m2', success=True, shape=m2_df.shape)
except Exception as e:
    log_download('macro_m2', success=False, error=str(e))

time.sleep(1)

# ========== 5.4 1年期 LPR 利率 ==========
print("正在下载 1 年期 LPR 利率...")
try:
    lpr_df = ak.macro_china_lpr()
    lpr_df = lpr_df.rename(columns={'TRADE_DATE': 'date', 'LPR1Y': 'lpr_1y'})
    lpr_df = lpr_df[['date', 'lpr_1y']].copy()
    lpr_df['date'] = pd.to_datetime(lpr_df['date'])
    lpr_df = lpr_df[lpr_df['date'] >= '2020-01-01'].reset_index(drop=True)
    lpr_df['lpr_1y'] = pd.to_numeric(lpr_df['lpr_1y'], errors='coerce')
    filepath = os.path.join(macro_dir, 'macro_lpr.csv')
    lpr_df.to_csv(filepath, index=False, encoding='utf-8-sig')
    log_download('macro_lpr', success=True, shape=lpr_df.shape)
except Exception as e:
    log_download('macro_lpr', success=False, error=str(e))

time.sleep(1)

# ========== 5.5 工业增加值增速 ==========
print("正在下载工业增加值增速...")
try:
    ind_df = ak.macro_china_industrial_production_yoy()
    ind_df = ind_df.rename(columns={'日期': 'date', '今值': 'ind_prod_yoy'})
    ind_df = ind_df[['date', 'ind_prod_yoy']].copy()
    ind_df['date'] = pd.to_datetime(ind_df['date'])
    ind_df = ind_df[ind_df['date'] >= '2020-01-01'].reset_index(drop=True)
    ind_df['ind_prod_yoy'] = pd.to_numeric(ind_df['ind_prod_yoy'], errors='coerce')
    ind_df = ind_df.dropna(subset=['ind_prod_yoy']).reset_index(drop=True)
    filepath = os.path.join(macro_dir, 'macro_ind_prod.csv')
    ind_df.to_csv(filepath, index=False, encoding='utf-8-sig')
    log_download('macro_ind_prod', success=True, shape=ind_df.shape)
except Exception as e:
    log_download('macro_ind_prod', success=False, error=str(e))

print("\\n========== 宏观指标下载完成 ==========")"""))

# ===== Financial =====
nb.cells.append(md("""## 6. 财务指标下载

获取 10 只股票最近 5 个年度的财务指标：
- **净资产收益率（ROE）**：衡量股东权益的使用效率
- **净利润率**：衡量盈利能力
- **资产负债率**：衡量财务杠杆和偿债风险
- **营业收入增速**：衡量成长性

数据整理为**长格式**（Long format）：每行一只股票一个年度的观测，字段为 `code, year, indicator, value`。"""))

nb.cells.append(code("""def download_financial_data(code):
    \"\"\"下载单只股票的财务摘要数据（同花顺接口）。\"\"\"
    try:
        df = ak.stock_financial_abstract_ths(symbol=code, indicator='按报告期')
        return df
    except Exception as e:
        return None, str(e)


def parse_pct(val):
    \"\"\"将百分比字符串转为数值（如 '15.3%' -> 15.3）\"\"\"
    if pd.isna(val) or val is False or val == 'False':
        return np.nan
    if isinstance(val, (int, float)):
        return float(val)
    val = str(val).replace('%', '').strip()
    try:
        return float(val)
    except ValueError:
        return np.nan


finance_dir = os.path.join(BASE_DIR, 'data', 'finance')
all_finance = []

for s in stocks:
    code = s['code']
    name = s['name']
    print(f"正在下载财务数据: {name}({code})...")
    time.sleep(1)
    result = download_financial_data(code)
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
                val = parse_pct(row[col_name])
                all_finance.append({
                    'code': code,
                    'name': name,
                    'industry': s['industry'],
                    'year': int(row['year']),
                    'indicator': ind_name,
                    'value': val,
                })
    log_download(f'finance_{code}', success=True,
                 shape=(len(df_yearly), len(df_yearly.columns)))

finance_df = pd.DataFrame(all_finance)
filepath = os.path.join(finance_dir, 'finance_ratios.csv')
finance_df.to_csv(filepath, index=False, encoding='utf-8-sig')
log_download('finance_ratios_combined', success=True, shape=finance_df.shape)

print(f"\\n财务数据汇总: {finance_df.shape}")
print(finance_df.head(12))
print("\\n========== 财务指标下载完成 ==========")"""))

# ===== Summary =====
nb.cells.append(md("""## 7. 下载完成汇总"""))

nb.cells.append(code("""# 打印下载日志
print("\\n===== 下载日志 =====")
with open(LOG_FILE, 'r', encoding='utf-8') as f:
    print(f.read())

# 汇总已下载文件
print("\\n===== 已下载文件清单 =====")
for root, dirs, files in os.walk(os.path.join(BASE_DIR, 'data')):
    for f in sorted(files):
        fpath = os.path.join(root, f)
        size = os.path.getsize(fpath) / 1024
        print(f"  {os.path.relpath(fpath, BASE_DIR):40s} {size:>8.1f} KB")

print("\\n所有数据下载完成！请进入 02_clean.ipynb 进行数据清洗。")"""))

# Write notebook
out_path = os.path.join(BASE, '01_download.ipynb')
nbformat.write(nb, out_path)
print(f"Notebook written to {out_path}")
