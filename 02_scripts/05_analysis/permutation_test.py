# -*- coding: utf-8 -*-
"""Study-level permutation test for the discipline-family and scenario-family associations.

Rationale: cells of the assignment matrix are not independent observations, so the
chi-square p-value is invalid. We therefore permute whole study profiles (discipline set
fixed, family set re-assigned across studies) and rebuild the assignment matrix each time.
"""
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')
import numpy as np
import pandas as pd

ROOT = r'.\03_数据'
D = pd.read_csv(ROOT + r'\08_分析用\分析数据集_final_v7.csv')
SW = pd.read_csv(ROOT + r'\09_软件表\软件类别与来源表.csv', low_memory=False)
name2fam = dict(zip(SW['规范名称'], SW['类别']))

SPEC8 = ['Prosthodontics', 'Oral and Maxillofacial Surgery', 'Oral Implantology', 'Orthodontics',
         'Oral and Maxillofacial Radiology', 'Endodontics', 'Periodontics', 'Forensic Odontology']
SCEN6 = ['Image Segmentation and 3D Reconstruction', 'Morphological and Phenotypic Analysis',
         'Surgical Planning and Precise Implementation', 'Digital Design and Manufacturing',
         'Biomechanical Analysis and Simulation', '3D Data Analysis and Accuracy Assessment']
FAM7 = ['MIP', 'RE', 'GEN3D', 'SIM', 'CAD', 'AM', 'SCI']
FAM5 = ['MIP', 'RE', 'GEN3D', 'SIM', 'CAD']

spec = [set(eval(x)) if isinstance(x, str) else set() for x in D['_spec']]
scen = [set(eval(x)) if isinstance(x, str) else set() for x in D['_scen']]
fam = [{name2fam.get(s, '') for s in eval(x)} - {''} if isinstance(x, str) else set() for x in D['_soft2']]
n = len(D)
print('研究数:', n, '| 平均学科数: %.2f | 平均场景数: %.2f | 平均家族数: %.2f'
      % (np.mean([len(s) for s in spec]), np.mean([len(s) for s in scen]), np.mean([len(f) for f in fam])))


def matrix(lab_rows, lab_cols, sets_rows, sets_cols):
    M = np.zeros((len(lab_rows), len(lab_cols)), dtype=int)
    for i in range(len(sets_rows)):
        for a, r in enumerate(lab_rows):
            if r in sets_rows[i]:
                for b, c in enumerate(lab_cols):
                    if c in sets_cols[i]:
                        M[a, b] += 1
    return M


def chi2_v(M):
    from scipy.stats import chi2_contingency
    chi2, p, dof, exp = chi2_contingency(M, correction=False)
    V = np.sqrt(chi2 / (M.sum() * (min(M.shape) - 1)))
    return chi2, dof, V, float((exp < 5).mean())


def perm_test(M_obs, sets_rows, sets_cols, lab_rows, lab_cols, n_perm=10000, seed=20261115):
    chi_obs, dof, V_obs, small = chi2_v(M_obs)
    rng = np.random.default_rng(seed)
    idx = np.arange(len(sets_cols))
    null = np.empty(n_perm)
    for k in range(n_perm):
        perm = rng.permutation(idx)          # re-assign whole family profiles across studies
        shuffled = [sets_cols[j] for j in perm]
        M = matrix(lab_rows, lab_cols, sets_rows, shuffled)
        null[k] = chi2_v(M)[0]
    p_emp = (np.sum(null >= chi_obs) + 1) / (n_perm + 1)
    return dict(chi2=float(chi_obs), df=int(dof), V=float(V_obs), p_asymptotic=float(chi2_v(M_obs)[0]),
                p_perm=float(p_emp), null_mean=float(null.mean()), null_q95=float(np.quantile(null, .95)),
                pct_cells_exp_lt5=float(small), n_assignments=int(M_obs.sum()))


out = {}

print('\n=== 学科 × 家族（8 × 5）===')
M_df = matrix(SPEC8, FAM5, spec, fam)
out['discipline_family'] = dict(table=M_df.tolist(), rows=SPEC8, cols=FAM5,
                                **perm_test(M_df, spec, fam, SPEC8, FAM5))
print('赋值合计:', M_df.sum(), '| 行边际:', M_df.sum(1).tolist(), '| 列边际:', M_df.sum(0).tolist())
r = out['discipline_family']
print('χ²=%.2f df=%d V=%.3f 渐近p=%.3g 置换p=%.5f' % (r['chi2'], r['df'], r['V'], r['p_perm'], r['p_perm']))
print('零分布均值 %.1f，95%% 分位 %.1f；期望<5 单元占比 %.1f%%' % (r['null_mean'], r['null_q95'],
                                                            100 * r['pct_cells_exp_lt5']))

print('\n=== 场景 × 家族（6 × 5）===')
M_sf = matrix(SCEN6, FAM5, scen, fam)
out['scenario_family'] = dict(table=M_sf.tolist(), rows=SCEN6, cols=FAM5,
                              **perm_test(M_sf, scen, fam, SCEN6, FAM5))
r2 = out['scenario_family']
print('赋值合计:', M_sf.sum(), '| 行边际:', M_sf.sum(1).tolist(), '| 列边际:', M_sf.sum(0).tolist())
print('χ²=%.2f df=%d V=%.3f 置换p=%.5f' % (r2['chi2'], r2['df'], r2['V'], r2['p_perm']))

print('\n=== 一致性 / 差异 ===')
print('V(场景×家族)=%.3f vs V(学科×家族)=%.3f → 比值 %.2f'
      % (r2['V'], r['V'], r2['V'] / r['V']))
print('Cohen w: 场景 %.2f / 学科 %.2f' % (r2['V'] * np.sqrt(min(M_sf.shape) - 1),
                                        r['V'] * np.sqrt(min(M_df.shape) - 1)))


print('\n=== 各学科内的家族构成（条件百分比，分母=该学科研究数）===')
for a, s in enumerate(SPEC8):
    denom = sum(1 for i in range(n) if s in spec[i])
    row = M_df[a]
    print('  %-32s n=%3d | %s' % (s, denom,
                                  ' '.join('%s %.0f%%' % (FAM5[b], 100 * row[b] / denom if denom else 0)
                                           for b in range(len(FAM5)))))

json.dump(out, open(ROOT + r'\08_分析用\permutation_results.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('\nsaved:', ROOT + r'\08_分析用\permutation_results.json')
