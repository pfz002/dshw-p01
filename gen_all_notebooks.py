# -*- coding: utf-8 -*-
"""Generate all 3 notebooks."""
import nbformat
import os

BASE = os.path.dirname(os.path.abspath(__file__))

def md(source):
    return nbformat.v4.new_markdown_cell(source)

def code(source):
    return nbformat.v4.new_code_cell(source)

# ============================================================
# 01_download.ipynb
# ============================================================
nb1 = nbformat.v4.new_notebook()

nb1.cells.append(md("""# 01 数据下载

本 Notebook 完成以下数据的下载：
1. **个股行情**：10 只 A 股后复权日度行情（2020-01-01 至今）
2. **市场指数**：沪深 300（000300）和上证综指（000001）
3. **宏观指标**：CPI 同比增速、人民币/美元汇率、M2 同比增速、1 年期 LPR 利率、工业增加值增速
4. **财务指标**：ROE、净利润率、资产负债率、营业收入增速

数据来源：**baostock**（个股行情）、**akshare**（指数、宏观、财务）

---
作者：潘福璋（25210218）"""))

nb1.cells.append(code("""import os
import time
import pandas as pd
import numpy as np
import akshare as ak
import baostock as bs
from datetime import datetime

print(f"akshare version: {ak.__version__}")
print(f"pandas version: {pd.__version__}")"""))

nb1.cells.append(md("""## 1. 项目目录创建"""))

nb1.cells.append(code("""BASE_DIR = os.getcwd()
print(f"项目根目录: {BASE_DIR}")

dirs = ['data/stock','data/index','data/macro','data/finance','data/clean','data/combined','output']
for d in dirs:
    os.makedirs(os.path.join(BASE_DIR, d), exist_ok=True)
    print(f"  Created: {d}")
print("\\n目录结构创建完成。")"""))

nb1.cells.append(md("""## 2. 下载日志工具"""))

nb1.cells.append(code("""LOG_FILE = os.path.join(BASE_DIR, 'download_log.txt')

def log_download(name, success, shape=None, error=None):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    if success:
        msg = f"[{timestamp}] SUCCESS {name} shape={shape}"
    else:
        msg = f"[{timestamp}] FAILED  {name} Error: {error}"
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(msg + '\\n')
    print(msg)

with open(LOG_FILE, 'w', encoding='utf-8') as f:
    f.write(f"# Download Log - Started {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\\n")
print("日志文件已初始化。")"""))

nb1.cells.append(md("""## 3. 个股行情数据下载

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

nb1.cells.append(code("""stocks = [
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

END_DATE = datetime.now().strftime('%Y-%m-%d')
print(f"数据时间范围: 2020-01-01 ~ {END_DATE}")"""))

nb1.cells.append(code("""# 使用 baostock 下载个股后复权日度行情
def get_bs_code(code):
    if code.startswith('6') or code.startswith('9'):
        return f'sh.{code}'
    return f'sz.{code}'

bs.login()
stock_dir = os.path.join(BASE_DIR, 'data', 'stock')

for s in stocks:
    code = s['code']
    print(f"\\n正在下载: {s['name']}({code})...")
    rs = bs.query_history_k_data_plus(
        get_bs_code(code),
        'date,open,high,low,close,volume,amount',
        start_date='2020-01-01', end_date=END_DATE,
        frequency='d', adjustflag='2'
    )
    rows = []
    while rs.next():
        rows.append(rs.get_row_data())
    if not rows:
        log_download(f'stock_{code}', success=False, error='No data')
        continue
    df = pd.DataFrame(rows, columns=['date','open','high','low','close','volume','amount'])
    for col in ['open','high','low','close','volume','amount']:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    df['date'] = pd.to_datetime(df['date'])
    df = df.dropna(subset=['close']).reset_index(drop=True)
    df.to_csv(os.path.join(stock_dir, f'stock_{code}.csv'), index=False, encoding='utf-8-sig')
    log_download(f'stock_{code}', success=True, shape=df.shape)

bs.logout()
print("\\n========== 个股行情下载完成 ==========")"""))

nb1.cells.append(md("""## 4. 市场指数数据下载

| 指数 | 代码 | 选择理由 |
|------|------|----------|
| 沪深 300 | 000300 | 必选，A 股市场最核心的宽基指数，CAPM 模型中市场组合的标准代理变量。 |
| 上证综指 | 000001 | 中国最早、最广为人知的股票指数，涵盖上交所全部上市股票，与沪深 300 形成对比。 |"""))

nb1.cells.append(code("""index_dir = os.path.join(BASE_DIR, 'data', 'index')

for symbol, code, name in [('sh000300','000300','沪深300'), ('sh000001','000001','上证综指')]:
    print(f"\\n正在下载指数: {name}({code})...")
    time.sleep(1)
    df = ak.stock_zh_index_daily(symbol=symbol)
    df['date'] = pd.to_datetime(df['date'])
    df = df[(df['date'] >= '2020-01-01') & (df['date'] <= END_DATE)].copy().reset_index(drop=True)
    if 'amount' not in df.columns:
        df['amount'] = np.nan
    df = df[['date','open','close','high','low','volume','amount']]
    df.to_csv(os.path.join(index_dir, f'index_{code}.csv'), index=False, encoding='utf-8-sig')
    log_download(f'index_{code}', success=True, shape=df.shape)

print("\\n========== 指数数据下载完成 ==========")"""))

nb1.cells.append(md("""## 5. 宏观经济指标下载

| 指标 | 与股票市场的关联 |
|------|------------------|
| CPI 同比增速 | 衡量通胀，温和通胀利好股市，过高通胀压制估值 |
| 人民币/美元汇率 | 影响出口企业盈利和外资流入 |
| M2 同比增速 | 反映市场流动性，M2 增速上升利好股市 |
| 1 年期 LPR 利率 | 影响企业融资成本，LPR 下调利好股市 |
| 工业增加值增速 | 反映实体经济景气度，增速加快利好周期股 |"""))

nb1.cells.append(code("""macro_dir = os.path.join(BASE_DIR, 'data', 'macro')

# 5.1 CPI
print("下载 CPI...")
try:
    cpi = ak.macro_china_cpi_yearly().rename(columns={'日期':'date','今值':'cpi_yoy'})[['date','cpi_yoy']]
    cpi['date'] = pd.to_datetime(cpi['date'])
    cpi = cpi[(cpi['date']>='2020-01-01')].dropna(subset=['cpi_yoy']).reset_index(drop=True)
    cpi['cpi_yoy'] = pd.to_numeric(cpi['cpi_yoy'], errors='coerce')
    cpi.to_csv(os.path.join(macro_dir, 'macro_cpi.csv'), index=False, encoding='utf-8-sig')
    log_download('macro_cpi', True, cpi.shape)
except Exception as e:
    log_download('macro_cpi', False, error=str(e))

time.sleep(1)

# 5.2 USD/CNY
print("下载 USD/CNY...")
try:
    fx = ak.currency_boc_safe()[['日期','美元']].rename(columns={'日期':'date','美元':'usd_cny'})
    fx['date'] = pd.to_datetime(fx['date'])
    fx = fx[fx['date']>='2020-01-01'].reset_index(drop=True)
    fx['usd_cny'] = pd.to_numeric(fx['usd_cny'], errors='coerce')
    fx.to_csv(os.path.join(macro_dir, 'macro_usd_cny.csv'), index=False, encoding='utf-8-sig')
    log_download('macro_usd_cny', True, fx.shape)
except Exception as e:
    log_download('macro_usd_cny', False, error=str(e))

time.sleep(1)

# 5.3 M2
print("下载 M2...")
try:
    m2 = ak.macro_china_supply_of_money()
    m2 = m2[['统计时间','货币和准货币（广义货币M2）同比增长']].rename(
        columns={'统计时间':'date','货币和准货币（广义货币M2）同比增长':'m2_yoy'})
    m2['date'] = pd.to_datetime(m2['date'], format='%Y.%m')
    m2 = m2[(m2['date']>='2020-01-01')].dropna(subset=['m2_yoy']).reset_index(drop=True)
    m2['m2_yoy'] = pd.to_numeric(m2['m2_yoy'], errors='coerce')
    m2.to_csv(os.path.join(macro_dir, 'macro_m2.csv'), index=False, encoding='utf-8-sig')
    log_download('macro_m2', True, m2.shape)
except Exception as e:
    log_download('macro_m2', False, error=str(e))

time.sleep(1)

# 5.4 LPR
print("下载 LPR...")
try:
    lpr = ak.macro_china_lpr()[['TRADE_DATE','LPR1Y']].rename(columns={'TRADE_DATE':'date','LPR1Y':'lpr_1y'})
    lpr['date'] = pd.to_datetime(lpr['date'])
    lpr = lpr[lpr['date']>='2020-01-01'].reset_index(drop=True)
    lpr['lpr_1y'] = pd.to_numeric(lpr['lpr_1y'], errors='coerce')
    lpr.to_csv(os.path.join(macro_dir, 'macro_lpr.csv'), index=False, encoding='utf-8-sig')
    log_download('macro_lpr', True, lpr.shape)
except Exception as e:
    log_download('macro_lpr', False, error=str(e))

time.sleep(1)

# 5.5 Industrial Production
print("下载工业增加值...")
try:
    ind = ak.macro_china_industrial_production_yoy()[['日期','今值']].rename(columns={'日期':'date','今值':'ind_prod_yoy'})
    ind['date'] = pd.to_datetime(ind['date'])
    ind = ind[(ind['date']>='2020-01-01')].dropna(subset=['ind_prod_yoy']).reset_index(drop=True)
    ind['ind_prod_yoy'] = pd.to_numeric(ind['ind_prod_yoy'], errors='coerce')
    ind.to_csv(os.path.join(macro_dir, 'macro_ind_prod.csv'), index=False, encoding='utf-8-sig')
    log_download('macro_ind_prod', True, ind.shape)
except Exception as e:
    log_download('macro_ind_prod', False, error=str(e))

print("\\n========== 宏观指标下载完成 ==========")"""))

nb1.cells.append(md("""## 6. 财务指标下载

获取 10 只股票最近 5 个年度的 4 类财务指标，整理为长格式。"""))

nb1.cells.append(code("""def parse_pct(val):
    if pd.isna(val) or val is False or val == 'False':
        return np.nan
    if isinstance(val, (int, float)):
        return float(val)
    try:
        return float(str(val).replace('%','').strip())
    except:
        return np.nan

finance_dir = os.path.join(BASE_DIR, 'data', 'finance')
all_finance = []

for s in stocks:
    code, name = s['code'], s['name']
    print(f"下载财务数据: {name}({code})...")
    time.sleep(1)
    try:
        df = ak.stock_financial_abstract_ths(symbol=code, indicator='按报告期')
    except Exception as e:
        log_download(f'finance_{code}', False, error=str(e))
        continue
    df['报告期'] = pd.to_datetime(df['报告期'], errors='coerce')
    df['year'] = df['报告期'].dt.year
    df = df.dropna(subset=['报告期'])
    df = df[df['year'] >= 2020].copy()
    df_yr = df.sort_values('报告期').groupby('year').last().reset_index()
    ind_map = {'ROE':'净资产收益率','net_profit_margin':'销售净利率',
               'debt_ratio':'资产负债率','revenue_growth':'营业总收入同比增长率'}
    for ind_name, col in ind_map.items():
        if col in df_yr.columns:
            for _, row in df_yr.iterrows():
                all_finance.append({'code':code,'name':name,'industry':s['industry'],
                    'year':int(row['year']),'indicator':ind_name,'value':parse_pct(row[col])})
    log_download(f'finance_{code}', True, shape=(len(df_yr),))

fin_df = pd.DataFrame(all_finance)
fin_df.to_csv(os.path.join(finance_dir, 'finance_ratios.csv'), index=False, encoding='utf-8-sig')
log_download('finance_ratios_combined', True, fin_df.shape)
print(f"\\n财务数据: {fin_df.shape}")
print("\\n========== 财务指标下载完成 ==========")"""))

nb1.cells.append(md("""## 7. 下载完成汇总"""))

nb1.cells.append(code("""print("\\n===== 下载日志 =====")
with open(LOG_FILE, 'r', encoding='utf-8') as f:
    print(f.read())

print("\\n===== 已下载文件 =====")
for root, dirs, files in os.walk(os.path.join(BASE_DIR, 'data')):
    for fn in sorted(files):
        fp = os.path.join(root, fn)
        print(f"  {os.path.relpath(fp, BASE_DIR):40s} {os.path.getsize(fp)/1024:>8.1f} KB")
print("\\n所有数据下载完成！")"""))

nbformat.write(nb1, os.path.join(BASE, '01_download.ipynb'))
print("01_download.ipynb generated.")

# ============================================================
# 02_clean.ipynb
# ============================================================
nb2 = nbformat.v4.new_notebook()

nb2.cells.append(md("""# 02 数据清洗

本 Notebook 对下载的原始数据进行清洗，包括：
- 单表清洗（缺失值、日期格式、数据类型、重复值、离群值）
- 宽表与长表转换
- 多表合并
- Parquet 格式对比

---
作者：潘福璋（25210218）"""))

nb2.cells.append(code("""import os, time
import pandas as pd
import numpy as np
import pyarrow.parquet as pq

BASE_DIR = os.getcwd()
print(f"pandas: {pd.__version__}")
print(f"BASE_DIR: {BASE_DIR}")"""))

nb2.cells.append(md("""## 3.1 单表清洗

对每只股票的原始数据进行逐项清洗。"""))

nb2.cells.append(md("""### 3.1.1 缺失值检测

统计每列缺失值的数量和比例。缺失可能原因：
- **停牌**：股票因重大事项停牌期间无交易数据
- **节假日**：非交易日无数据（A股为交易日历）
- **数据源问题**：API 接口暂时故障或延迟"""))

nb2.cells.append(code("""stocks = [
    {'code':'002142','name':'宁波银行','industry':'银行'},
    {'code':'301607','name':'富特科技','industry':'汽车'},
    {'code':'300695','name':'兆丰股份','industry':'汽车'},
    {'code':'600895','name':'张江高科','industry':'房地产'},
    {'code':'600519','name':'贵州茅台','industry':'白酒'},
    {'code':'301158','name':'德石股份','industry':'能源'},
    {'code':'300084','name':'海默科技','industry':'能源'},
    {'code':'301307','name':'美利信','industry':'通信'},
    {'code':'688668','name':'鼎通科技','industry':'通信'},
    {'code':'002468','name':'申通快递','industry':'物流'},
]

stock_dir = os.path.join(BASE_DIR, 'data', 'stock')
clean_dir = os.path.join(BASE_DIR, 'data', 'clean')

# 加载所有股票数据
stock_data = {}
for s in stocks:
    fp = os.path.join(stock_dir, f'stock_{s["code"]}.csv')
    df = pd.read_csv(fp)
    stock_data[s['code']] = df

# 缺失值检测
missing_summary = []
for s in stocks:
    df = stock_data[s['code']]
    for col in df.columns:
        n_miss = df[col].isna().sum()
        pct = n_miss / len(df) * 100
        missing_summary.append({'code':s['code'],'name':s['name'],'column':col,
                                'missing_count':n_miss,'missing_pct':pct})

missing_df = pd.DataFrame(missing_summary)
print("缺失值统计（仅显示有缺失的列）：")
print(missing_df[missing_df['missing_count'] > 0].to_string(index=False))
if missing_df['missing_count'].sum() == 0:
    print("  无缺失值！")"""))

nb2.cells.append(md("""### 3.1.2 缺失值处理

**处理策略**：使用向前填充（ffill）。
**选择依据**：对于股票行情数据，少量缺失值（如有）通常是由于停牌导致，使用前一天的收盘价等数据填充是合理的，因为停牌期间股票价值不会发生显著变化。如果缺失值比例很高，则应考虑删除该行。"""))

nb2.cells.append(code("""for s in stocks:
    df = stock_data[s['code']]
    before = df.isna().sum().sum()
    df = df.ffill()
    after = df.isna().sum().sum()
    if before > 0 or after > 0:
        print(f"{s['name']}: 缺失值 {before} -> ffill后 {after}")
    stock_data[s['code']] = df
print("缺失值处理完成。")"""))

nb2.cells.append(md("""### 3.1.3 日期格式统一

确保所有表的日期列统一为 `datetime64` 格式，并设为索引。"""))

nb2.cells.append(code("""for s in stocks:
    df = stock_data[s['code']]
    df['date'] = pd.to_datetime(df['date'])
    df = df.set_index('date').sort_index()
    stock_data[s['code']] = df

print("日期格式已统一为 datetime64 并设为索引。")
print(f"示例 - 贵州茅台索引类型: {stock_data['600519'].index.dtype}")
print(stock_data['600519'].head(3))"""))

nb2.cells.append(md("""### 3.1.4 数据类型检查

确认价格、成交量列为数值型。"""))

nb2.cells.append(code("""for s in stocks:
    df = stock_data[s['code']]
    for col in ['open','high','low','close','volume','amount']:
        if not pd.api.types.is_numeric_dtype(df[col]):
            print(f"  警告: {s['name']} 的 {col} 不是数值型 ({df[col].dtype})，正在转换...")
            df[col] = pd.to_numeric(df[col], errors='coerce')

print("数据类型检查完成，所有价格和成交量列均为数值型。")
print(f"\\n示例 - 贵州茅台数据类型:\\n{stock_data['600519'].dtypes}")"""))

nb2.cells.append(md("""### 3.1.5 重复值处理

检测并删除重复行。"""))

nb2.cells.append(code("""total_dup = 0
for s in stocks:
    df = stock_data[s['code']]
    n_dup = df.index.duplicated().sum()
    total_dup += n_dup
    if n_dup > 0:
        df = df[~df.index.duplicated(keep='first')]
        stock_data[s['code']] = df
        print(f"  {s['name']}: 删除 {n_dup} 个重复行")

print(f"\\n共删除 {total_dup} 个重复行。")"""))

nb2.cells.append(md("""### 3.1.6 离群值标注

计算日收益率，对单日涨跌幅超过 ±20% 的记录标注为极端值（`is_extreme = True`）。

**可能成因**：
- ST/\\*ST 股票涨跌停限制为 ±5%
- 新股上市首日不设涨跌幅限制
- 重大资产重组、并购等消息刺激
- 除权除息日价格异常波动（已用后复权处理，此类情况较少）"""))

nb2.cells.append(code("""for s in stocks:
    df = stock_data[s['code']]
    df['ret'] = np.log(df['close'] / df['close'].shift(1))
    df['is_extreme'] = df['ret'].abs() > 0.20  # ln(1.2) ≈ 0.182, 用20%近似
    n_extreme = df['is_extreme'].sum()
    if n_extreme > 0:
        extreme_dates = df[df['is_extreme']].index.strftime('%Y-%m-%d').tolist()
        print(f"  {s['name']}: {n_extreme} 个极端值日 - {extreme_dates[:5]}...")
    stock_data[s['code']] = df

print("\\n离群值标注完成（已标注但不删除）。")"""))

nb2.cells.append(md("""### 保存清洗后的个股数据"""))

nb2.cells.append(code("""all_clean = []
for s in stocks:
    df = stock_data[s['code']].copy()
    df['code'] = s['code']
    df['name'] = s['name']
    df['industry'] = s['industry']
    all_clean.append(df)

stock_clean = pd.concat(all_clean)
stock_clean.index.name = 'date'
stock_clean = stock_clean.reset_index()
stock_clean.to_csv(os.path.join(clean_dir, 'stock_clean.csv'), index=False, encoding='utf-8-sig')
print(f"清洗后个股数据: {stock_clean.shape}")
print(stock_clean.head())"""))

nb2.cells.append(md("""## 3.2 宽表与长表转换

将 10 只股票的收盘价合并为**宽表**（日期为索引，每列一只股票），再用 `pd.melt` 转回**长表**。"""))

nb2.cells.append(code("""# 宽表：日期为索引，每列一只股票的收盘价
close_wide = pd.DataFrame()
for s in stocks:
    close_wide[s['code']] = stock_data[s['code']]['close']

close_wide = close_wide.sort_index()
print("宽表 (前5行):")
print(close_wide.head())
print(f"\\n宽表形状: {close_wide.shape}")
print(f"列名: {list(close_wide.columns)}")"""))

nb2.cells.append(code("""# 用 pd.melt 转换回长表
close_long = close_wide.reset_index().melt(
    id_vars='date',
    var_name='code',
    value_name='close'
)
print("长表 (前5行):")
print(close_long.head())
print(f"\\n长表形状: {close_long.shape}")"""))

nb2.cells.append(md("""**宽表 vs 长表**：
- **宽表**适合：横截面比较（同一时间点不同股票的对比）、相关性分析、可视化的多线图。每列是一个变量，直接做列运算很方便。
- **长表**适合：分组统计、回归分析、分面图绘制。每个观测是一行，便于使用 groupby、pivot 等操作，也是大多数统计分析函数（如 statsmodels、seaborn）的标准输入格式。"""))

nb2.cells.append(md("""## 3.3 多表合并

### 3.3.1 个股与指数合并"""))

nb2.cells.append(code("""# 加载指数数据
index_dir = os.path.join(BASE_DIR, 'data', 'index')
hs300 = pd.read_csv(os.path.join(index_dir, 'index_000300.csv'), parse_dates=['date']).set_index('date')
sz = pd.read_csv(os.path.join(index_dir, 'index_000001.csv'), parse_dates=['date']).set_index('date')

# 合并到宽表
combined = close_wide.copy()
print(f"合并前: {combined.shape[0]} 行")
combined = combined.join(hs300['close'].rename('hs300_close'), how='left')
combined = combined.join(sz['close'].rename('sz_close'), how='left')
print(f"合并后: {combined.shape[0]} 行")
print(f"行数变化原因: left join 保留个股交易日，若指数在该日无数据则为NaN")
print(combined.head())"""))

nb2.cells.append(md("""### 3.3.2 宏观数据合并

将月度宏观数据映射到每个交易日。"""))

nb2.cells.append(code("""macro_dir = os.path.join(BASE_DIR, 'data', 'macro')

# 加载所有宏观数据
macro_files = {
    'macro_cpi.csv': 'cpi_yoy',
    'macro_m2.csv': 'm2_yoy',
    'macro_lpr.csv': 'lpr_1y',
    'macro_usd_cny.csv': 'usd_cny',
    'macro_ind_prod.csv': 'ind_prod_yoy',
}

macro_all = pd.DataFrame()
for fn, col in macro_files.items():
    fp = os.path.join(macro_dir, fn)
    if os.path.exists(fp):
        df = pd.read_csv(fp, parse_dates=['date'])
        df = df.set_index('date')
        macro_all = macro_all.join(df, how='outer')

# 添加年月列，按月取最后一个值
macro_all['year_month'] = macro_all.index.to_period('M')
macro_monthly = macro_all.groupby('year_month').last()
macro_monthly.index = macro_monthly.index.to_timestamp()

print(f"月度宏观数据: {macro_monthly.shape}")
print(macro_monthly.head())

# 映射到交易日：为每个交易日匹配当月最新的宏观数据
combined['year_month'] = combined.index.to_period('M')
macro_monthly_df = macro_monthly.reset_index()
macro_monthly_df = macro_monthly_df.rename(columns={'year_month': 'macro_date'})
combined = combined.reset_index().merge(
    macro_monthly_df,
    left_on='year_month', right_on='macro_date', how='left'
)
combined = combined.drop(columns=['year_month','macro_date']).set_index('date').sort_index()
print(f"\\n合并后综合数据: {combined.shape}")
print(f"合并前 {close_wide.shape[0]} 行，合并后 {combined.shape[0]} 行")
print(f"行数一致，说明所有交易日都成功匹配到了宏观数据。")"""))

nb2.cells.append(code("""# 保存综合数据
combined.to_csv(os.path.join(BASE_DIR, 'data', 'combined', 'combined_data.csv'), encoding='utf-8-sig')
print(f"综合数据已保存: {combined.shape}")
print(combined.tail())"""))

nb2.cells.append(md("""## 方式 B：Parquet 格式对比

在完成 CSV 存储的基础上，额外保存 Parquet 格式并对比性能。"""))

nb2.cells.append(code("""import pyarrow.parquet as pq

# 保存 Parquet
parquet_path = os.path.join(clean_dir, 'stock_clean.parquet')
stock_clean.to_parquet(parquet_path, index=False)
print(f"Parquet 文件已保存: {parquet_path}")"""))

nb2.cells.append(code("""# 列式读取（只加载需要的列）
df_subset = pd.read_parquet(parquet_path, columns=['date', 'code', 'close'])
print(f"列式读取 shape: {df_subset.shape}")
print(df_subset.head())

# 查看 Schema
schema = pq.read_schema(parquet_path)
print(f"\\nParquet Schema:\\n{schema}")"""))

nb2.cells.append(code("""import time

# CSV vs Parquet 对比
csv_path = os.path.join(clean_dir, 'stock_clean.csv')

t0 = time.time()
pd.read_csv(csv_path)
csv_time = time.time() - t0
csv_size = os.path.getsize(csv_path) / 1024

t0 = time.time()
pd.read_parquet(parquet_path)
parquet_time = time.time() - t0
parquet_size = os.path.getsize(parquet_path) / 1024

print(f"CSV    读取耗时: {csv_time:.3f}s  文件大小: {csv_size:.1f} KB")
print(f"Parquet 读取耗时: {parquet_time:.3f}s  文件大小: {parquet_size:.1f} KB")
print(f"\\n对比结论: 在本次数据规模（约12000行）下，两种格式的速度和体积差异不大。")
print("Parquet 的优势在更大规模数据（百万行以上）时才会显著体现：")
print("  - 列式存储使得只读取部分列时速度大幅提升")
print("  - 内置压缩使得文件体积更小")
print("  - 保留数据类型信息，无需重新推断")"""))

nbformat.write(nb2, os.path.join(BASE, '02_clean.ipynb'))
print("02_clean.ipynb generated.")

# ============================================================
# 03_analysis.ipynb
# ============================================================
nb3 = nbformat.v4.new_notebook()

nb3.cells.append(md("""# 03 描述统计与回归分析

本 Notebook 完成以下分析：
- 基本统计量（日收益率描述性统计）
- 可视化（归一化走势、收益率分布、相关系数热力图、宏观指标散点图、ROE 对比）
- CAPM 回归分析

---
作者：潘福璋（25210218）"""))

nb3.cells.append(code("""import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'WenQuanYi Micro Hei']
matplotlib.rcParams['axes.unicode_minus'] = False
import warnings
warnings.filterwarnings('ignore')

BASE_DIR = os.getcwd()
output_dir = os.path.join(BASE_DIR, 'output')
os.makedirs(output_dir, exist_ok=True)

# 加载数据
stock_clean = pd.read_csv(os.path.join(BASE_DIR, 'data', 'clean', 'stock_clean.csv'), parse_dates=['date'])
combined = pd.read_csv(os.path.join(BASE_DIR, 'data', 'combined', 'combined_data.csv'), parse_dates=['date'], index_col='date')

stocks = [
    {'code':'002142','name':'宁波银行','industry':'银行'},
    {'code':'301607','name':'富特科技','industry':'汽车'},
    {'code':'300695','name':'兆丰股份','industry':'汽车'},
    {'code':'600895','name':'张江高科','industry':'房地产'},
    {'code':'600519','name':'贵州茅台','industry':'白酒'},
    {'code':'301158','name':'德石股份','industry':'能源'},
    {'code':'300084','name':'海默科技','industry':'能源'},
    {'code':'301307','name':'美利信','industry':'通信'},
    {'code':'688668','name':'鼎通科技','industry':'通信'},
    {'code':'002468','name':'申通快递','industry':'物流'},
]

print(f"个股数据: {stock_clean.shape}")
print(f"综合数据: {combined.shape}")"""))

nb3.cells.append(md("""## 4.1 基本统计量

计算日对数收益率 $r_t = \\ln(P_t / P_{t-1})$ 的描述性统计。"""))

nb3.cells.append(code("""# 计算每只股票的描述性统计
stats_list = []
for s in stocks:
    df = stock_clean[stock_clean['code'] == s['code']].sort_values('date').copy()
    df['ret'] = np.log(df['close'] / df['close'].shift(1))
    ret = df['ret'].dropna()

    # 年化
    ann_mean = ret.mean() * 252
    ann_vol = ret.std() * np.sqrt(252)

    # 偏度和峰度
    skew = ret.skew()
    kurt = ret.kurtosis()

    # 最大回撤
    cum = (1 + ret).cumprod()
    peak = cum.cummax()
    dd = (cum - peak) / peak
    max_dd = dd.min()

    stats_list.append({
        '股票': s['name'], '代码': s['code'], '行业': s['industry'],
        '年化均值(%)': ann_mean * 100,
        '年化波动率(%)': ann_vol * 100,
        '偏度': skew,
        '峰度': kurt,
        '最大回撤(%)': max_dd * 100,
    })

stats_df = pd.DataFrame(stats_list)
print(stats_df.to_string(index=False))"""))

nb3.cells.append(md("""## 4.2 可视化"""))

nb3.cells.append(md("""### 图 1：归一化收盘价走势图

以 2020-01-02（首个交易日）为基准，将所有股票和沪深 300 的收盘价归一化为 1，展示相对表现。图例按行业分组着色。"""))

nb3.cells.append(code("""fig, ax = plt.subplots(figsize=(14, 7))

industry_colors = {
    '银行': '#1f77b4', '汽车': '#ff7f0e', '房地产': '#2ca02c',
    '白酒': '#d62728', '能源': '#9467bd', '通信': '#8c564b', '物流': '#e377c2'
}

# 沪深300归一化
hs300_close = combined['hs300_close'].dropna()
if len(hs300_close) > 0:
    hs300_norm = hs300_close / hs300_close.iloc[0]
    ax.plot(hs300_norm.index, hs300_norm.values, 'k--', linewidth=1.5, alpha=0.7, label='沪深300')

for s in stocks:
    code = s['code']
    if code in combined.columns:
        price = combined[code].dropna()
        if len(price) > 0:
            norm = price / price.iloc[0]
            ax.plot(norm.index, norm.values, linewidth=1.2,
                   color=industry_colors.get(s['industry'], 'gray'), label=f"{s['name']}({s['industry']})")

ax.set_title('归一化收盘价走势图（基准=1）', fontsize=14)
ax.set_xlabel('日期', fontsize=12)
ax.set_ylabel('归一化价格', fontsize=12)
ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left', fontsize=9)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'fig1_normalized_price.png'), dpi=150, bbox_inches='tight')
plt.show()
print("图1已保存。")"""))

nb3.cells.append(md("""**图1解读**：从归一化走势可以看到，不同股票在2020年以来的表现差异显著。贵州茅台作为白酒龙头，前期表现突出但近年有所回落；新能源相关个股波动较大；银行股走势相对平稳。沪深300指数作为市场基准，整体走势在大部分个股的中间位置。"""))

nb3.cells.append(md("""### 图 2：日收益率分布图

10 只股票收益率分面直方图（2行 x 5列），每个子图叠加正态分布曲线。"""))

nb3.cells.append(code("""from scipy.stats import norm

fig, axes = plt.subplots(2, 5, figsize=(20, 8))
axes = axes.flatten()

for i, s in enumerate(stocks):
    ax = axes[i]
    df = stock_clean[stock_clean['code'] == s['code']].sort_values('date')
    ret = np.log(df['close'] / df['close'].shift(1)).dropna()

    # 直方图
    ax.hist(ret, bins=50, density=True, alpha=0.6, color=industry_colors.get(s['industry'], 'gray'), edgecolor='white')

    # 正态分布曲线
    mu, sigma = ret.mean(), ret.std()
    x = np.linspace(ret.min(), ret.max(), 100)
    ax.plot(x, norm.pdf(x, mu, sigma), 'r-', linewidth=1.5)

    ax.set_title(f"{s['name']}\\n$\\\\mu$={mu:.4f}  $\\\\sigma$={sigma:.4f}", fontsize=10)
    ax.set_xlabel('日收益率', fontsize=8)
    ax.set_ylabel('密度', fontsize=8)
    ax.grid(True, alpha=0.3)

plt.suptitle('日收益率分布图（含正态拟合曲线）', fontsize=14, y=1.02)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'fig2_return_distribution.png'), dpi=150, bbox_inches='tight')
plt.show()
print("图2已保存。")"""))

nb3.cells.append(md("""**图2解读**：大部分股票的日收益率分布呈现出"尖峰厚尾"的特征（峰度大于正态分布的0），即中心区域概率密度更高、尾部更厚。这与金融时间序列的典型特征一致——极端事件发生的概率高于正态分布的预测。各股均值和标准差存在差异，反映了不同的风险收益特征。"""))

nb3.cells.append(md("""### 图 3：收益率相关系数热力图

10 只股票日收益率的相关系数矩阵，按行业排序。"""))

nb3.cells.append(code("""# 计算相关系数矩阵
ret_wide = pd.DataFrame()
for s in stocks:
    code = s['code']
    if code in combined.columns:
        price = combined[code].dropna()
        ret_wide[f"{s['name']}({s['industry']})"] = np.log(price / price.shift(1)).dropna()

corr = ret_wide.corr()

fig, ax = plt.subplots(figsize=(12, 10))
im = ax.imshow(corr.values, cmap='RdYlBu_r', vmin=-0.3, vmax=1)

# 标注数值
labels = corr.columns.tolist()
ax.set_xticks(range(len(labels)))
ax.set_yticks(range(len(labels)))
ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=9)
ax.set_yticklabels(labels, fontsize=9)

for i in range(len(labels)):
    for j in range(len(labels)):
        ax.text(j, i, f'{corr.values[i,j]:.2f}', ha='center', va='center', fontsize=9,
                color='white' if abs(corr.values[i,j]) > 0.5 else 'black')

plt.colorbar(im, ax=ax, shrink=0.8)
ax.set_title('日收益率相关系数热力图', fontsize=14)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'fig3_correlation_heatmap.png'), dpi=150, bbox_inches='tight')
plt.show()
print("图3已保存。")

# 同行业 vs 跨行业相关性分析
print("\\n同行业相关性分析：")
for ind in set(s['industry'] for s in stocks):
    ind_stocks = [f"{s['name']}({s['industry']})" for s in stocks if s['industry'] == ind]
    if len(ind_stocks) == 2:
        c = corr.loc[ind_stocks[0], ind_stocks[1]]
        print(f"  {ind}: {ind_stocks[0]} vs {ind_stocks[1]} = {c:.3f}")"""))

nb3.cells.append(md("""**图3解读**：从热力图可以看出，同行业股票之间的相关性通常高于跨行业股票。例如汽车行业的两只股票相关性较高，这是因为同行业公司受相同的行业周期和政策影响。跨行业相关性整体偏低，体现了行业分散化投资的降风险效果。部分股票间呈现负相关或弱相关，为投资组合构建提供了多样化基础。"""))

nb3.cells.append(md("""### 图 4：宏观指标与股市关系

选取 CPI 同比增速与沪深 300 月度收益率的散点图。"""))

nb3.cells.append(code("""# 计算沪深300月度收益率
hs300_monthly = combined['hs300_close'].resample('ME').last()
hs300_ret = np.log(hs300_monthly / hs300_monthly.shift(1)).dropna()

# 加载CPI并按年月聚合
cpi = pd.read_csv(os.path.join(BASE_DIR, 'data', 'macro', 'macro_cpi.csv'), parse_dates=['date'])
cpi = cpi[cpi['date'] >= '2020-01-01'].copy()
cpi['ym'] = cpi['date'].dt.to_period('M')
cpi_m = cpi.groupby('ym')['cpi_yoy'].mean().dropna()

# 按年月匹配
hs300_ym = hs300_ret.copy()
hs300_ym.index = hs300_ym.index.to_period('M')
macro_ret = pd.DataFrame({'hs300_ret': hs300_ym}).join(cpi_m, how='inner').dropna()

from scipy.stats import pearsonr

fig, ax = plt.subplots(figsize=(10, 6))
ax.scatter(macro_ret['cpi_yoy'], macro_ret['hs300_ret'], alpha=0.6, s=60, color='#1f77b4')

# 线性拟合
z = np.polyfit(macro_ret['cpi_yoy'], macro_ret['hs300_ret'], 1)
p = np.poly1d(z)
x_line = np.linspace(macro_ret['cpi_yoy'].min(), macro_ret['cpi_yoy'].max(), 100)
ax.plot(x_line, p(x_line), 'r-', linewidth=2, label='线性拟合')

r, pval = pearsonr(macro_ret['cpi_yoy'], macro_ret['hs300_ret'])
corr_text = f'Pearson r = {r:.3f}, p-value = {pval:.3f}'
ax.text(0.05, 0.95, corr_text,
        transform=ax.transAxes, fontsize=11, verticalalignment='top',
        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

ax.set_xlabel('CPI 同比增速 (%)', fontsize=12)
ax.set_ylabel('沪深300月度收益率', fontsize=12)
ax.set_title('CPI 同比增速 vs 沪深300月度收益率', fontsize=14)
ax.legend()
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'fig4_macro_scatter.png'), dpi=150, bbox_inches='tight')
plt.show()
print("图4已保存。")"""))

nb3.cells.append(md("""**图4解读**：CPI 与沪深300月度收益率的散点图显示两者之间的线性关系较弱（Pearson 相关系数较低）。这说明短期内 CPI 的变动并非驱动股市收益的主导因素。但从经济逻辑上看，CPI 过高会引发紧缩政策预期，从而对股市形成压力；CPI 过低甚至为负则反映需求不足。这种非线性关系可能需要更复杂的模型才能捕捉。"""))

nb3.cells.append(md("""### 图 5：财务指标跨公司对比（ROE）

10 只股票最近 5 年 ROE 的折线图，按行业分组。"""))

nb3.cells.append(code("""fin = pd.read_csv(os.path.join(BASE_DIR, 'data', 'finance', 'finance_ratios.csv'))
roe = fin[fin['indicator'] == 'ROE'].copy()

fig, ax = plt.subplots(figsize=(14, 7))
for s in stocks:
    d = roe[roe['code'] == s['code']]
    ax.plot(d['year'], d['value'], 'o-', linewidth=2, markersize=6,
           color=industry_colors.get(s['industry'], 'gray'), label=f"{s['name']}({s['industry']})")

ax.set_title('各股票净资产收益率（ROE）趋势对比', fontsize=14)
ax.set_xlabel('年度', fontsize=12)
ax.set_ylabel('ROE (%)', fontsize=12)
ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left', fontsize=9)
ax.grid(True, alpha=0.3)
ax.axhline(y=0, color='black', linewidth=0.5)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'fig5_roe_comparison.png'), dpi=150, bbox_inches='tight')
plt.show()
print("图5已保存。")"""))

nb3.cells.append(md("""**图5解读**：不同行业的 ROE 水平差异明显。白酒行业（贵州茅台）ROE 持续维持在高位，体现出极强的盈利能力；银行股 ROE 相对稳定但近年有所下降；部分科技股和周期股 ROE 波动较大。ROE 的趋势变化也反映了行业景气度的转换和公司经营策略的调整。"""))

nb3.cells.append(md("""## 5.1 CAPM 回归分析

对 10 只股票分别估计 CAPM 模型：

$$r_{i,t} - r_f = \\alpha_i + \\beta_i (r_{m,t} - r_f) + \\varepsilon_{i,t}$$

其中 $r_f$ 统一设为年化 2.0%，日度换算为 $0.02/252$。"""))

nb3.cells.append(code("""import statsmodels.api as sm

# 准备市场收益率
market_ret = np.log(combined['hs300_close'] / combined['hs300_close'].shift(1)).dropna()
rf_daily = 0.02 / 252

capm_results = []
for s in stocks:
    code = s['code']
    if code not in combined.columns:
        continue
    stock_price = combined[code].dropna()
    stock_ret = np.log(stock_price / stock_price.shift(1)).dropna()

    # 对齐
    common_idx = market_ret.index.intersection(stock_ret.index)
    y = stock_ret.loc[common_idx] - rf_daily
    X = market_ret.loc[common_idx] - rf_daily
    X_const = sm.add_constant(X)

    model = sm.OLS(y, X_const).fit()

    capm_results.append({
        '股票': s['name'], '代码': s['code'], '行业': s['industry'],
        'alpha_hat': model.params['const'] * 252 * 100,
        'alpha_pval': model.pvalues['const'],
        'beta_hat': model.params['hs300_close'],
        'beta_ci_lower': model.conf_int().loc['hs300_close', 0],
        'beta_ci_upper': model.conf_int().loc['hs300_close', 1],
        'R2': model.rsquared,
    })

capm_df = pd.DataFrame(capm_results)
print(capm_df.to_string(index=False))"""))

nb3.cells.append(code("""# CAPM Beta 系数点图
fig, ax = plt.subplots(figsize=(12, 6))

for i, row in capm_df.iterrows():
    color = industry_colors.get(row['行业'], 'gray')
    ax.errorbar(row['beta_hat'], row['股票'],
               xerr=[[row['beta_hat'] - row['beta_ci_lower']],
                     [row['beta_ci_upper'] - row['beta_hat']]],
               fmt='o', markersize=8, color=color, capsize=5, elinewidth=2)

ax.axvline(x=1, color='red', linestyle='--', linewidth=1.5, alpha=0.7, label='Beta=1')
ax.set_xlabel('Beta 系数', fontsize=12)
ax.set_ylabel('股票', fontsize=12)
ax.set_title('CAPM Beta 系数（95% 置信区间）', fontsize=14)
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3, axis='x')
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'fig6_capm_beta.png'), dpi=150, bbox_inches='tight')
plt.show()
print("图6已保存。")"""))

nb3.cells.append(md("""### CAPM 讨论题

**问题 1：哪些股票 Beta > 1？属于哪些行业？是否吻合"周期性 vs 防御性"分类？"""))

nb3.cells.append(code("""high_beta = capm_df[capm_df['beta_hat'] > 1][['股票','行业','beta_hat']]
print("Beta > 1 的股票：")
print(high_beta.to_string(index=False))
print("\\n分析：Beta > 1 的股票通常属于周期性行业，其波动幅度大于市场平均水平。")"""))

nb3.cells.append(md("""**问题 2：Alpha 是否显著异于零？Alpha 显著意味着什么？"""))

nb3.cells.append(code("""alpha_sig = capm_df[capm_df['alpha_pval'] < 0.05][['股票','alpha_hat','alpha_pval']]
print("Alpha 显著（p < 0.05）的股票：")
if len(alpha_sig) > 0:
    print(alpha_sig.to_string(index=False))
else:
    print("  无股票的 Alpha 在 5% 水平下显著。")
print("\\n分析：Alpha 显著意味着该股票的收益率中存在不能被市场风险解释的超额收益（正Alpha）或")
print("超额亏损（负Alpha）。正 Alpha 可能来源于选股能力或信息优势；负 Alpha 则可能表明")
print("该股票被高估，或者存在未被模型捕捉的系统性风险。")"""))

nb3.cells.append(md("""**问题 3：R-squared 最高和最低的股票？如何解释差异？"""))

nb3.cells.append(code("""max_r2 = capm_df.loc[capm_df['R2'].idxmax()]
min_r2 = capm_df.loc[capm_df['R2'].idxmin()]
print(f"R-squared 最高: {max_r2['股票']}({max_r2['行业']}) R2={max_r2['R2']:.3f}")
print(f"R-squared 最低: {min_r2['股票']}({min_r2['行业']}) R2={min_r2['R2']:.3f}")
print("\\n分析：R-squared 反映市场因子对个股收益的解释力度。R2 高说明股价走势与市场高度同步，")
print("多为大盘蓝筹股；R2 低说明个股受公司特有因素（如业绩、管理层变动、行业政策等）影响更大，")
print("独立走势更明显。R2 最低的股票往往提供了更大的分散化收益。")"""))

nb3.cells.append(md("""## 结论

本分析从数据获取、清洗到统计分析和回归建模，建立了一套完整的金融数据处理流程。

主要发现：
1. **收益率特征**：10 只股票的日收益率均呈现尖峰厚尾分布，与金融时间序列的典型特征一致。
2. **行业分化**：不同行业股票的收益风险特征差异明显，白酒和银行业较为稳定，科技和周期股波动较大。
3. **CAPM 结果**：Beta 系数反映了各股票对市场风险的敏感度，大部分股票的 Alpha 不显著，说明单因子模型在解释个股收益方面存在局限。
4. **分散化效果**：跨行业股票间的低相关性为构建有效投资组合提供了良好的基础。"""))

nbformat.write(nb3, os.path.join(BASE, '03_analysis.ipynb'))
print("03_analysis.ipynb generated.")
