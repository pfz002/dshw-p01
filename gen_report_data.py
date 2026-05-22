import os, json
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'WenQuanYi Micro Hei']
matplotlib.rcParams['axes.unicode_minus'] = False
import matplotlib.pyplot as plt
from scipy.stats import norm, pearsonr
import warnings
warnings.filterwarnings('ignore')

try:
    import statsmodels.api as sm
    HAS_SM = True
except ImportError:
    HAS_SM = False

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(BASE_DIR, 'output')
os.makedirs(output_dir, exist_ok=True)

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

industry_colors = {
    '银行':'#1f77b4', '汽车':'#ff7f0e', '房地产':'#2ca02c',
    '白酒':'#d62728', '能源':'#9467bd', '通信':'#8c564b', '物流':'#e377c2'
}

# Ensure code is string
stock_clean['code'] = stock_clean['code'].astype(str).str.zfill(6)
combined.columns = [str(c).zfill(6) if c.isdigit() or (isinstance(c, str) and len(c)==6 and c.isdigit()) else c for c in combined.columns]

# ========== 1. Descriptive Stats ==========
stats_list = []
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
        'name': s['name'], 'code': s['code'], 'industry': s['industry'],
        'ann_mean': round(ann_mean * 100, 2),
        'ann_vol': round(ann_vol * 100, 2),
        'skew': round(skew, 2),
        'kurt': round(kurt, 2),
        'max_dd': round(max_dd * 100, 2),
        'n': len(ret)
    })
    print(f"  {s['name']}: n={len(ret)}")

print("=== Descriptive stats done ===")

# ========== Fig 1: Normalized Price ==========
fig, ax = plt.subplots(figsize=(16, 8))
hs300_col = 'hs300_close'
if hs300_col in combined.columns:
    hs300_close = combined[hs300_col].dropna()
    if len(hs300_close) > 0:
        hs300_norm_price = hs300_close / hs300_close.iloc[0]
        ax.plot(hs300_norm_price.index, hs300_norm_price.values, 'k--', linewidth=2, alpha=0.7, label='沪深300')

for s in stocks:
    code = s['code']
    if code in combined.columns:
        price = combined[code].dropna()
        if len(price) > 0:
            norm_price = price / price.iloc[0]
            ax.plot(norm_price.index, norm_price.values, linewidth=1.5,
                    color=industry_colors.get(s['industry'], 'gray'),
                    label=f"{s['name']}({s['industry']})")

ax.set_title('归一化收盘价走势图（基准=1）', fontsize=14)
ax.set_xlabel('日期', fontsize=12)
ax.set_ylabel('归一化价格', fontsize=12)
ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left', fontsize=9)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'fig1_normalized_price.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Fig 1 saved.")

# ========== Fig 2: Return Distribution ==========
fig, axes = plt.subplots(2, 5, figsize=(22, 8))
axes = axes.flatten()
for i, s in enumerate(stocks):
    ax = axes[i]
    df = stock_clean[stock_clean['code'] == s['code']].sort_values('date')
    ret = np.log(df['close'] / df['close'].shift(1)).dropna()
    if len(ret) == 0:
        ax.set_title(s['name'] + '\nNo data')
        continue
    ax.hist(ret, bins=50, density=True, alpha=0.6,
            color=industry_colors.get(s['industry'], 'gray'), edgecolor='white')
    mu, sigma = ret.mean(), ret.std()
    x = np.linspace(ret.min(), ret.max(), 100)
    ax.plot(x, norm.pdf(x, mu, sigma), 'r-', linewidth=1.5)
    ax.set_title(f"{s['name']}\n$\mu$={round(mu,4)}  $\sigma$={round(sigma,4)}", fontsize=9)
    ax.set_xlabel('日收益率', fontsize=8)
    ax.set_ylabel('密度', fontsize=8)
    ax.grid(True, alpha=0.3)

plt.suptitle('日收益率分布图（含正态拟合曲线）', fontsize=14, y=1.02)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'fig2_return_distribution.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Fig 2 saved.")

# ========== Fig 3: Correlation Heatmap ==========
ret_wide = pd.DataFrame()
for s in stocks:
    code = s['code']
    if code in combined.columns:
        price = combined[code].dropna()
        r = np.log(price / price.shift(1)).dropna()
        ret_wide[f"{s['name']}({s['industry']})"] = r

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
        val = corr.values[i, j]
        ax.text(j, i, f'{val:.2f}', ha='center', va='center', fontsize=9,
                color='white' if abs(val) > 0.5 else 'black')
plt.colorbar(im, ax=ax, shrink=0.8)
ax.set_title('日收益率相关系数热力图', fontsize=14)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'fig3_correlation_heatmap.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Fig 3 saved.")

# ========== Fig 4: CPI vs HS300 ==========
if hs300_col in combined.columns:
    hs300_monthly = combined[hs300_col].resample('ME').last()
    hs300_ret = np.log(hs300_monthly / hs300_monthly.shift(1)).dropna()
    hs300_ret.name = 'hs300_ret'

    cpi_path = os.path.join(BASE_DIR, 'data', 'macro', 'macro_cpi.csv')
    if os.path.exists(cpi_path):
        cpi = pd.read_csv(cpi_path, parse_dates=['date'])
        cpi = cpi.set_index('date')
        cpi = cpi[cpi.index >= '2020-01-01']
        cpi_month = cpi.resample('ME').mean()
        hs300_df = hs300_ret.to_frame()
        hs300_df['ym'] = hs300_df.index.to_period('M')
        cpi_month.index = cpi_month.index.to_period('M')
        macro_ret = hs300_df.join(cpi_month, on='ym', how='inner').dropna()

        if 'cpi_yoy' in macro_ret.columns and len(macro_ret) > 0:
            r_val, pval = pearsonr(macro_ret['cpi_yoy'], macro_ret['hs300_ret'])
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.scatter(macro_ret['cpi_yoy'], macro_ret['hs300_ret'], alpha=0.6, s=60, color='#1f77b4')
            z = np.polyfit(macro_ret['cpi_yoy'], macro_ret['hs300_ret'], 1)
            p = np.poly1d(z)
            x_line = np.linspace(macro_ret['cpi_yoy'].min(), macro_ret['cpi_yoy'].max(), 100)
            ax.plot(x_line, p(x_line), 'r-', linewidth=2, label='线性拟合')
            ax.text(0.05, 0.95, f'Pearson r = {r_val:.3f}\np-value = {pval:.3f}',
                    transform=ax.transAxes, fontsize=11, verticalalignment='top',
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
            ax.set_xlabel('CPI 同比增速 (%)', fontsize=12)
            ax.set_ylabel('沪深300月度收益率', fontsize=12)
            ax.set_title('CPI 同比增速 vs 沪深300月度收益率', fontsize=14)
            ax.legend()
            ax.grid(True, alpha=0.3)
            plt.tight_layout()
            plt.savefig(os.path.join(output_dir, 'fig4_macro_scatter.png'), dpi=150, bbox_inches='tight')
            plt.close()
            print(f"Fig 4 saved. Pearson r={r_val:.3f}, p={pval:.3f}")
            pearson_info = f'{r_val:.3f}'
            pval_info = f'{pval:.3f}'
        else:
            print("Fig 4 skipped: no CPI data matched")
            pearson_info = 'N/A'
            pval_info = 'N/A'
    else:
        print("Fig 4 skipped: no CPI file")
        pearson_info = 'N/A'
        pval_info = 'N/A'
else:
    pearson_info = 'N/A'
    pval_info = 'N/A'

# ========== Fig 5: ROE Comparison ==========
fin_path = os.path.join(BASE_DIR, 'data', 'finance', 'finance_ratios.csv')
if os.path.exists(fin_path):
    fin = pd.read_csv(fin_path)
    fin['code'] = fin['code'].astype(str).str.zfill(6)
    roe = fin[fin['indicator'] == 'ROE'].copy()

    fig, ax = plt.subplots(figsize=(14, 7))
    plotted = 0
    for s in stocks:
        d = roe[roe['code'] == s['code']]
        if len(d) > 0:
            ax.plot(d['year'], d['value'], 'o-', linewidth=2, markersize=6,
                    color=industry_colors.get(s['industry'], 'gray'),
                    label=f"{s['name']}({s['industry']})")
            plotted += 1
    ax.set_title('各股票净资产收益率（ROE）趋势对比', fontsize=14)
    ax.set_xlabel('年度', fontsize=12)
    ax.set_ylabel('ROE (%)', fontsize=12)
    ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left', fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.axhline(y=0, color='black', linewidth=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'fig5_roe_comparison.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Fig 5 saved. Plotted {plotted} stocks.")

# ========== CAPM ==========
capm_results = []
if HAS_SM and hs300_col in combined.columns:
    market_ret = np.log(combined[hs300_col] / combined[hs300_col].shift(1)).dropna()
    rf_daily = 0.02 / 252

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
        ci = model.conf_int()
        xvar = list(model.params.index)
        beta_var = xvar[-1]
        capm_results.append({
            'name': s['name'], 'code': s['code'], 'industry': s['industry'],
            'alpha_hat': round(model.params['const'] * 252 * 100, 2),
            'alpha_pval': round(model.pvalues['const'], 3),
            'beta_hat': round(model.params[beta_var], 3),
            'beta_ci_lower': round(ci.loc[beta_var, 0], 3),
            'beta_ci_upper': round(ci.loc[beta_var, 1], 3),
            'R2': round(model.rsquared, 3),
        })
    print(f"CAPM: {len(capm_results)} stocks regressed.")

    # Fig 6: Beta
    if capm_results:
        capm_df = pd.DataFrame(capm_results)
        fig, ax = plt.subplots(figsize=(12, 6))
        for _, row in capm_df.iterrows():
            color = industry_colors.get(row['industry'], 'gray')
            ax.errorbar(row['beta_hat'], row['name'],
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
        plt.close()
        print("Fig 6 saved.")
else:
    capm_results = []

# ========== Output JSON for report generation ==========
result = {
    'stats': stats_list,
    'capm': capm_results,
    'pearson_r': pearson_info,
    'pval': pval_info,
}
print("\n===JSON_OUTPUT===")
print(json.dumps(result, ensure_ascii=False))
