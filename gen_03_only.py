# -*- coding: utf-8 -*-
"""Generate 03_analysis.ipynb - clean version, no f-string escaping issues."""
import nbformat
import os

BASE = os.path.dirname(os.path.abspath(__file__))

def md(source):
    return nbformat.v4.new_markdown_cell(source)

def code(source):
    return nbformat.v4.new_code_cell(source)

nb = nbformat.v4.new_notebook()

# ===== Title =====
nb.cells.append(md("""# 03 描述统计与回归分析

本 Notebook 完成以下分析：
- 基本统计量（日收益率描述性统计）
- 可视化（归一化走势、收益率分布、相关系数热力图、宏观指标散点图、ROE 对比）
- CAPM 回归分析

---
作者：潘福璋（25210218）"""))

# ===== Setup =====
nb.cells.append(code("""import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'WenQuanYi Micro Hei']
matplotlib.rcParams['axes.unicode_minus'] = False
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

BASE_DIR = os.getcwd()
output_dir = os.path.join(BASE_DIR, 'output')
os.makedirs(output_dir, exist_ok=True)

# 加载数据
stock_clean = pd.read_csv(
    os.path.join(BASE_DIR, 'data', 'clean', 'stock_clean.csv'),
    parse_dates=['date']
)
combined = pd.read_csv(
    os.path.join(BASE_DIR, 'data', 'combined', 'combined_data.csv'),
    parse_dates=['date'], index_col='date'
)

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

industry_colors = {
    '银行':'#1f77b4','汽车':'#ff7f0e','房地产':'#2ca02c',
    '白酒':'#d62728','能源':'#9467bd','通信':'#8c564b','物流':'#e377c2'
}

print(f"个股数据: {stock_clean.shape}")
print(f"综合数据: {combined.shape}")"""))

# ===== 4.1 Stats =====
nb.cells.append(md("""## 4.1 基本统计量

计算日对数收益率 $r_t = \\ln(P_t / P_{t-1})$ 的描述性统计。"""))

nb.cells.append(code("""stats_list = []
for s in stocks:
    df = stock_clean[stock_clean['code'] == s['code']].sort_values('date').copy()
    ret = np.log(df['close'] / df['close'].shift(1)).dropna()
    ann_mean = ret.mean() * 252
    ann_vol = ret.std() * np.sqrt(252)
    skew = ret.skew()
    kurt = ret.kurtosis()
    cum = (1 + ret).cumprod()
    peak = cum.cummax()
    dd = (cum - peak) / peak
    max_dd = dd.min()
    stats_list.append({
        '股票': s['name'], '代码': s['code'], '行业': s['industry'],
        '年化均值(%)': ann_mean * 100,
        '年化波动率(%)': ann_vol * 100,
        '偏度': skew, '峰度': kurt, '最大回撤(%)': max_dd * 100,
    })

stats_df = pd.DataFrame(stats_list)
print(stats_df.to_string(index=False))"""))

# ===== Fig 1 =====
nb.cells.append(md("""### 图 1：归一化收盘价走势图

以 2020-01-02 为基准，所有股票和沪深300 归一化为 1。"""))

nb.cells.append(code("""fig, ax = plt.subplots(figsize=(16, 8))

# 沪深300
hs300_close = combined['hs300_close'].dropna()
if len(hs300_close) > 0:
    hs300_norm = hs300_close / hs300_close.iloc[0]
    ax.plot(hs300_norm.index, hs300_norm.values, 'k--', linewidth=2, alpha=0.7, label='沪深300')

for s in stocks:
    code = s['code']
    if code in combined.columns:
        price = combined[code].dropna()
        if len(price) > 0:
            norm = price / price.iloc[0]
            ax.plot(norm.index, norm.values, linewidth=1.5,
                       color=industry_colors.get(s['industry'], 'gray'),
                       label=f"{s['name']}({s['industry']})")

ax.set_title('归一化收盘价走势图（基准=1）', fontsize=14)
ax.set_xlabel('日期', fontsize=12)
ax.set_ylabel('归一化价格', fontsize=12)
ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left', fontsize=9)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'fig1_normalized_price.png'), dpi=150, bbox_inches='tight')
plt.show()
print("图1已保存。")"""))

nb.cells.append(md("""**图1解读**：从归一化走势可以看到，不同股票在2020年以来的表现差异显著。
贵州茅台作为白酒龙头前期表现突出；新能源相关个股波动较大；银行股走势相对平稳。
沪深300指数作为市场基准，整体走势在大部分个股的中间位置。"""))

# ===== Fig 2 =====
nb.cells.append(md("""### 图 2：日收益率分布图

10 只股票收益率分面直方图（2行 x 5列），每个子图叠加正态分布曲线。"""))

nb.cells.append(code("""from scipy.stats import norm

fig, axes = plt.subplots(2, 5, figsize=(22, 8))
axes = axes.flatten()

for i, s in enumerate(stocks):
    ax = axes[i]
    df = stock_clean[stock_clean['code'] == s['code']].sort_values('date')
    ret = np.log(df['close'] / df['close'].shift(1)).dropna()
    ax.hist(ret, bins=50, density=True, alpha=0.6,
            color=industry_colors.get(s['industry'], 'gray'), edgecolor='white')
    mu, sigma = ret.mean(), ret.std()
    x = np.linspace(ret.min(), ret.max(), 100)
    ax.plot(x, norm.pdf(x, mu, sigma), 'r-', linewidth=1.5)
    ax.set_title(f"{s['name']}\\n$\\mu$={mu:.4f}  $\\sigma$={sigma:.4f}", fontsize=9)
    ax.set_xlabel('日收益率', fontsize=8)
    ax.set_ylabel('密度', fontsize=8)
    ax.grid(True, alpha=0.3)

plt.suptitle('日收益率分布图（含正态拟合曲线）', fontsize=14, y=1.02)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'fig2_return_distribution.png'), dpi=150, bbox_inches='tight')
plt.show()
print("图2已保存。")"""))

nb.cells.append(md("""**图2解读**：大部分股票的日收益率分布呈现"尖峰厚尾"特征（峰度大于正态分布的0），
即中心区域概率密度更高、尾部更厚。这与金融时间序列的典型特征一致。"""))

# ===== Fig 3 =====
nb.cells.append(md("""### 图 3：收益率相关系数热力图"""))

nb.cells.append(code("""ret_wide = pd.DataFrame()
for s in stocks:
    code = s['code']
    if code in combined.columns:
        price = combined[code].dropna()
        ret_wide[f"{s['name']}({s['industry']})"] = np.log(price / price.shift(1)).dropna()

corr = ret_wide.corr()

fig, ax = plt.subplots(figsize=(12, 10))
im = ax.imshow(corr.values, cmap='RdYlBu_r', vmin=-0.3, vmax=1)
labels = corr.columns.tolist()
ax.set_xticks(range(len(labels)))
ax.set_yticks(range(len(labels)))
ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=9)
ax.set_yticklabels(labels, fontsize=9)
for i in range(len(labels)):
    for j in range(len(labels)):
        ax.text(j, i, f'{corr.values[i,j]:.2f}', ha='center', va='center',
                fontsize=9, color='white' if abs(corr.values[i,j]) > 0.5 else 'black')
plt.colorbar(im, ax=ax, shrink=0.8)
ax.set_title('日收益率相关系数热力图', fontsize=14)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'fig3_correlation_heatmap.png'), dpi=150, bbox_inches='tight')
plt.show()
print("图3已保存。")"""))

nb.cells.append(md("""**图3解读**：同行业股票之间的相关性通常高于跨行业股票。
例如汽车行业的两只股票相关性较高。跨行业相关性整体偏低，体现了行业分散化投资的降风险效果。"""))

# ===== Fig 4 =====
nb.cells.append(md("""### 图 4：宏观指标与股市关系

选取 CPI 同比增速与沪深300 月度收益率的散点图。"""))

nb.cells.append(code("""# 计算沪深300月度收益率
hs300_monthly = combined['hs300_close'].resample('ME').last()
hs300_ret = np.log(hs300_monthly / hs300_monthly.shift(1)).dropna()
hs300_ret.name = 'hs300_ret'

# 加载CPI
cpi = pd.read_csv(os.path.join(BASE_DIR, 'data', 'macro', 'macro_cpi.csv'), parse_dates=['date'])
cpi = cpi.set_index('date')
cpi = cpi[cpi.index >= '2020-01-01']

# 按月聚合CPI（取月均值）
cpi_month = cpi.resample('ME').mean()

# 对齐
macro_ret = pd.DataFrame({'hs300_ret': hs300_ret})
macro_ret.index = macro_ret.index.to_period('M')
cpi_month.index = cpi_month.index.to_period('M')
macro_ret = macro_ret.join(cpi_month, how='inner').dropna()

from scipy.stats import pearsonr
r, pval = pearsonr(macro_ret['cpi_yoy'], macro_ret['hs300_ret'])

fig, ax = plt.subplots(figsize=(10, 6))
ax.scatter(macro_ret['cpi_yoy'], macro_ret['hs300_ret'], alpha=0.6, s=60, color='#1f77b4')
z = np.polyfit(macro_ret['cpi_yoy'], macro_ret['hs300_ret'], 1)
p = np.poly1d(z)
x_line = np.linspace(macro_ret['cpi_yoy'].min(), macro_ret['cpi_yoy'].max(), 100)
ax.plot(x_line, p(x_line), 'r-', linewidth=2, label='线性拟合')
ax.text(0.05, 0.95, f'Pearson r = {r:.3f}\np = {pval:.3f}',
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

nb.cells.append(md("""**图4解读**：CPI 与沪深300月度收益率的散点图显示两者之间的线性关系较弱（Pearson 相关系数较低）。
这说明短期内 CPI 的变动并非驱动股市收益的主导因素。从经济逻辑上看，CPI 过高会引发紧缩政策预期。"""))

# ===== Fig 5 =====
nb.cells.append(md("""### 图 5：财务指标跨公司对比（ROE）"""))

nb.cells.append(code("""fin = pd.read_csv(os.path.join(BASE_DIR, 'data', 'finance', 'finance_ratios.csv'))
roe = fin[fin['indicator'] == 'ROE'].copy()

fig, ax = plt.subplots(figsize=(14, 7))
for s in stocks:
    d = roe[roe['code'] == s['code']]
    ax.plot(d['year'], d['value'], 'o-', linewidth=2, markersize=6,
            color=industry_colors.get(s['industry'], 'gray'),
            label=f"{s['name']}({s['industry']})")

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

nb.cells.append(md("""**图5解读**：不同行业的 ROE 水平差异明显。白酒行业（贵州茅台）ROE 持续维持在高位，
体现出极强的盈利能力；银行股 ROE 相对稳定但近年有所下降。"""))

# ===== CAPM =====
nb.cells.append(md("""## 5.1 CAPM 回归分析

对 10 只股票分别估计 CAPM 模型：

$$r_{i,t} - r_f = \\alpha_i + \\beta_i (r_{m,t} - r_f) + \\varepsilon_{i,t}$$

其中 $r_f$ 统一设为年化 2.0%，日度换算为 $0.02/252$。"""))

nb.cells.append(code("""import statsmodels.api as sm

market_ret = np.log(combined['hs300_close'] / combined['hs300_close'].shift(1)).dropna()
rf_daily = 0.02 / 252

capm_results = []
for s in stocks:
    code = s['code']
    if code not in combined.columns:
        continue
    stock_price = combined[code].dropna()
    stock_ret = np.log(stock_price / stock_price.shift(1)).dropna()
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

nb.cells.append(code("""# Beta 系数点图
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

nb.cells.append(md("""### CAPM 讨论题

**问题 1：哪些股票 Beta > 1？属于哪些行业？是否吻合"周期性 vs 防御性"分类？"""))

nb.cells.append(code("""high_beta = capm_df[capm_df['beta_hat'] > 1][['股票','行业','beta_hat']]
print("Beta > 1 的股票：")
print(high_beta.to_string(index=False))
print("\n分析：Beta > 1 的股票通常属于周期性行业，其波动幅度大于市场平均水平。")"""))

nb.cells.append(md("""**问题 2：Alpha 是否显著异于零？Alpha 显著意味着什么？"""))

nb.cells.append(code("""alpha_sig = capm_df[capm_df['alpha_pval'] < 0.05][['股票','alpha_hat','alpha_pval']]
print("Alpha 显著（p < 0.05）的股票：")
if len(alpha_sig) > 0:
    print(alpha_sig.to_string(index=False))
else:
    print("  无股票的 Alpha 在 5% 水平下显著。")
print("\n分析：Alpha 显著意味着该股票的收益率中存在不能被市场风险解释的超额收益（正Alpha）或")
print("超额亏损（负Alpha），这可能来源于选股能力或信息优势。")"""))

nb.cells.append(md("""**问题 3：R-squared 最高和最低的股票？如何解释差异？"""))

nb.cells.append(code("""max_r2 = capm_df.loc[capm_df['R2'].idxmax()]
min_r2 = capm_df.loc[capm_df['R2'].idxmin()]
print(f"R-squared 最高: {max_r2['股票']}({max_r2['行业']}) R2={max_r2['R2']:.3f}")
print(f"R-squared 最低: {min_r2['股票']}({min_r2['行业']}) R2={min_r2['R2']:.3f}")
print("\n分析：R-squared 高说明股价走势与市场高度同步，多为大盘蓝筹股；")
print("R2 低说明个股受公司特有因素影响更大，独立走势更明显。")"""))

# ===== Conclusion =====
nb.cells.append(md("""## 结论

本分析从数据获取、清洗到统计分析和回归建模，建立了一套完整的金融数据处理流程。

主要发现：
1. **收益率特征**：10 只股票的日收益率均呈现尖峰厚尾分布。
2. **行业分化**：不同行业股票的收益风险特征差异明显。
3. **CAPM 结果**：Beta 系数反映了各股票对市场风险的敏感度。
4. **分散化效果**：跨行业股票间的低相关性为构建有效投资组合提供了良好基础。"""))

out_path = os.path.join(BASE, '03_analysis.ipynb')
nbformat.write(nb, out_path)
print(f"03_analysis.ipynb generated at {out_path}")
