# -*- coding: utf-8 -*-
"""Fix: replace the fig4 CPI merge block in gen_all_notebooks.py"""
with open(r'D:\数据分析\第二次作业\dshw-p01\gen_all_notebooks.py', 'r', encoding='utf-8') as f:
    content = f.read()

start_marker = "# 计算沪深300月度收益率"
end_marker = 'print("图4已保存。")'
start = content.find(start_marker)
end = content.find(end_marker) + len(end_marker)

new_block = r'''# 计算沪深300月度收益率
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
ax.text(0.05, 0.95, f'Pearson r = {r:.3f}\np-value = {pval:.3f}',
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
print("图4已保存。")'''

content = content[:start] + new_block + content[end:]
with open(r'D:\数据分析\第二次作业\dshw-p01\gen_all_notebooks.py', 'w', encoding='utf-8') as f:
    f.write(content)
print("Fixed successfully")
