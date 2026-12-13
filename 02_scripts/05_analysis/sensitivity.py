# -*- coding: utf-8 -*-
"""Sensitivity analyses: (a) the expected missing studies without full text, (b) excluding conference papers."""
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')
import numpy as np
import pandas as pd

ROOT = r'.\03_数据'
D = pd.read_csv(ROOT + r'\08_分析用\分析数据集_final_v7.csv')
SW = pd.read_csv(ROOT + r'\09_软件表\软件类别与来源表.csv', low_memory=False)
name2fam = dict(zip(SW['规范名称'], SW['类别']))

D['spec_l'] = D['_spec'].map(lambda x: set(eval(x)) if isinstance(x, str) else set())
D['scen_l'] = D['_scen'].map(lambda x: set(eval(x)) if isinstance(x, str) else set())
D['fam_l'] = D['_soft2'].map(lambda x: {name2fam.get(s, '') for s in eval(x)} - {''}
                             if isinstance(x, str) else set())

SPEC = ['Prosthodontics', 'Oral and Maxillofacial Surgery', 'Oral Implantology', 'Orthodontics',
        'Oral and Maxillofacial Radiology', 'Endodontics', 'Periodontics', 'Forensic Odontology']
FAM = ['MIP', 'RE', 'GEN3D', 'SIM', 'CAD']

print('=== 基线（n=834）===')
base_spec = {s: sum(s in x for x in D['spec_l']) for s in SPEC}
base_fam = {f: sum(f in x for x in D['fam_l']) for f in FAM}
base_design = D['study_type'].value_counts()
for s in SPEC:
    print('  %-32s %3d (%.1f%%)' % (s, base_spec[s], 100 * base_spec[s] / 834))

# ---------------------------------------------------------------- (a) 168 missing studies
MISS = 168
rec = D[D['_来源'].astype(str).str.contains('补入')]
rng = np.random.default_rng(20261115)
sims = []
for _ in range(2000):
    idx = rng.choice(rec.index, size=MISS, replace=True)
    add_spec = {s: sum(s in rec.loc[i, 'spec_l'] for i in idx) for s in SPEC}
    add_fam = {f: sum(f in rec.loc[i, 'fam_l'] for i in idx) for f in FAM}
    sims.append(([add_spec[s] for s in SPEC], [add_fam[f] for f in FAM]))
arr_spec = np.array([s[0] for s in sims])
arr_fam = np.array([s[1] for s in sims])
print('\n=== (a) 补入 %d 篇后的学科占比（均值 95%% 区间）===' % MISS)
out_a = {}
for j, s in enumerate(SPEC):
    new_n = 834 + MISS
    pct = 100 * (base_spec[s] + arr_spec[:, j]) / new_n
    out_a[s] = dict(base=100 * base_spec[s] / 834, low=float(np.quantile(pct, .025)),
                    high=float(np.quantile(pct, .975)), mid=float(pct.mean()))
    print('  %-32s %.1f%% → %.1f%% (95%% CI %.1f–%.1f)'
          % (s, 100 * base_spec[s] / 834, pct.mean(), np.quantile(pct, .025), np.quantile(pct, .975)))
print('\n  家族占比变化:')
for j, f in enumerate(FAM):
    pct = 100 * (base_fam[f] + arr_fam[:, j]) / (834 + MISS)
    print('    %-6s %.1f%% → %.1f%%' % (f, 100 * base_fam[f] / 834, pct.mean()))

# ---------------------------------------------------------------- (b) conference papers
conf = D[D['Item Type'].astype(str) == 'conferencePaper']
J = D[D['Item Type'].astype(str) != 'conferencePaper']
print('\n=== (b) 排除 %d 篇会议论文（n=%d）===' % (len(conf), len(J)))
out_b = {}
for s in SPEC:
    b = sum(s in x for x in J['spec_l'])
    out_b[s] = dict(base_count=base_spec[s], base_pct=100 * base_spec[s] / 834,
                    new_count=int(b), new_pct=100 * b / len(J))
    print('  %-32s %3d (%.1f%%) → %3d (%.1f%%)  Δ%+.1f 点'
          % (s, base_spec[s], 100 * base_spec[s] / 834, b, 100 * b / len(J),
             100 * b / len(J) - 100 * base_spec[s] / 834))
print('\n  研究设计:')
for k in base_design.index:
    b = int((J['study_type'] == k).sum())
    print('    %-34s %3d (%.1f%%) → %3d (%.1f%%)'
          % (k, base_design[k], 100 * base_design[k] / 834, b, 100 * b / len(J)))
print('\n  家族:')
for f in FAM:
    b = sum(f in x for x in J['fam_l'])
    print('    %-6s %3d (%.1f%%) → %3d (%.1f%%)' % (f, base_fam[f], 100 * base_fam[f] / 834, b, 100 * b / len(J)))

json.dump({'missing': out_a, 'conference': out_b},
          open(ROOT + r'\08_分析用\sensitivity_results.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('\nsaved sensitivity_results.json')
