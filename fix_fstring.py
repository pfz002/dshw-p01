# -*- coding: utf-8 -*-
"""Fix the f-string issue in gen_all_notebooks.py"""
with open(r'D:\数据分析\第二次作业\dshw-p01\gen_all_notebooks.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
skip_next = False
for i, line in enumerate(lines):
    if skip_next:
        skip_next = False
        continue
    if "f'Pearson r = {r:.3f}" in line and "ax.text" not in line:
        # This is the broken f-string line, replace and skip next
        new_lines.append("    corr_text = f'Pearson r = {r:.3f}, p-value = {pval:.3f}'\n")
        skip_next = True
    elif "p-value = {pval:.3f}'," in line:
        # This is the continuation of the broken f-string, skip
        continue
    else:
        new_lines.append(line)

with open(r'D:\数据分析\第二次作业\dshw-p01\gen_all_notebooks.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)
print("Fixed f-string issue")
