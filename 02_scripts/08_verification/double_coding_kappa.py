# -*- coding: utf-8 -*-
"""Compute Cohen's kappa and percent agreement for the blinded double-coding workbook."""
import sys

sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
from sklearn.metrics import cohen_kappa_score

P = r'.\01_投稿文件\R5_三修\双人盲评核验包.xlsx'
STAGES = [
    ('1_题录筛选_256', ['ReviewerA (Include/Exclude/Unsure)', 'ReviewerB (Include/Exclude/Unsure)'], 'screening'),
    ('2_全文合格_178', ['ReviewerA (Eligible/Not eligible)', 'ReviewerB (Eligible/Not eligible)'], 'full text'),
]


def norm(x):
    if pd.isna(x):
        return ''
    return str(x).strip().lower()


for sheet, cols, label in STAGES:
    d = pd.read_excel(P, sheet_name=sheet)
    a, b = d[cols[0]].map(norm), d[cols[1]].map(norm)
    done = (a != '') & (b != '')
    if done.sum() == 0:
        print('%-12s 尚未填写' % label)
        continue
    k = cohen_kappa_score(a[done], b[done])
    agree = (a[done] == b[done]).mean()
    print('%-12s n=%3d  一致率 %.1f%%  Cohen κ = %.3f' % (label, done.sum(), 100 * agree, k))

# RQ3: multi-label, compare per study by set overlap; kappa on each code family
d = pd.read_excel(P, sheet_name='3_RQ3编码_84')
for fam in ('advantage', 'challenge', 'gap'):
    ca, cb = d['A_%s' % fam].map(norm), d['B_%s' % fam].map(norm)
    done = (ca != '') | (cb != '')
    if done.sum() == 0:
        print('RQ3 %-10s 尚未填写' % fam)
        continue
    exact = (ca[done] == cb[done]).mean()
    print('RQ3 %-10s n=%3d  完全一致 %.1f%%' % (fam, done.sum(), 100 * exact))
print('\n说明：RQ3 为多标签，建议先用代码集完全一致率，再对每个高频代码单独算 κ。')
