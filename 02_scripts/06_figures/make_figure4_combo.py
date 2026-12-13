"""Figure 4 (R3) - what the software is used for, and how the uses combine.

(a) the six application scenarios, stacked by discipline, with the number of studies in each
    scenario in a separate column on the right;
(b) the four workflow archetypes and the share of each archetype's assignments contributed by
    each application scenario, with the dominant scenario of each archetype shaded.
"""
import os, sys, json, ast
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"~\.dsh\skills\publication-figures\scripts")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from figstyle import use_style, COLORS, check_font_sizes

use_style("elsevier", sans=True)
plt.rcParams['pdf.fonttype'] = 42
plt.rcParams['savefig.bbox'] = None

ROOT = r'.'
ANA = os.path.join(ROOT, r'03_数据\08_分析用')
OUT = os.path.join(ROOT, r'05_图表\R3')

d = pd.read_csv(os.path.join(ANA, '分析数据集_final_v7.csv'))
pl = lambda x: ast.literal_eval(x) if isinstance(x, str) else (x if isinstance(x, list) else [])
d['_spec_l'] = d['_spec'].map(pl)
d['_scen_l'] = d['_scen'].map(pl)
M = json.load(open(os.path.join(ANA, '工作流分型_方法参数.json'), encoding='utf-8'))

INK = '#1C2B3A'
BLUE, VERM, GREEN, PURPLE, ORANGE = COLORS[0], COLORS[1], COLORS[2], COLORS[3], COLORS[4]
HILITE = '#DCE9F5'
RULE = '#C9D2DB'
F_AX, F_TICK, F_VAL, F_LET = 6.6, 6.3, 6.2, 7.4

SCEN = ['Image Segmentation and 3D Reconstruction', 'Morphological and Phenotypic Analysis',
        'Surgical Planning and Precise Implementation', 'Digital Design and Manufacturing',
        'Biomechanical Analysis and Simulation', '3D Data Analysis and Accuracy Assessment']
ROWL = {'Image Segmentation and 3D Reconstruction': 'Image segmentation & 3D reconstruction',
        'Morphological and Phenotypic Analysis': 'Morphological & phenotypic analysis',
        'Surgical Planning and Precise Implementation': 'Surgical planning & implementation',
        'Digital Design and Manufacturing': 'Digital design & manufacturing',
        'Biomechanical Analysis and Simulation': 'Biomechanical analysis & simulation',
        '3D Data Analysis and Accuracy Assessment': '3D data analysis & accuracy assessment'}
TOP = ['Prosthodontics', 'Oral and Maxillofacial Surgery', 'Oral Implantology', 'Orthodontics',
       'Oral and Maxillofacial Radiology']
TLAB = {'Prosthodontics': 'Prosthodontics', 'Oral and Maxillofacial Surgery': 'OMF surgery',
        'Oral Implantology': 'Implantology', 'Orthodontics': 'Orthodontics',
        'Oral and Maxillofacial Radiology': 'OMF radiology', 'Other': 'Other disciplines'}
TCOL = {'Prosthodontics': BLUE, 'Oral and Maxillofacial Surgery': VERM, 'Oral Implantology': GREEN,
        'Orthodontics': ORANGE, 'Oral and Maxillofacial Radiology': PURPLE, 'Other': '#C9CDD3'}
ARCH = [(1, 'Segmentation and\nreconstruction'),
        (2, 'Measurement and\naccuracy'),
        (3, 'Biomechanical\nsimulation'),
        (4, 'Design and\nmanufacturing')]

fig = plt.figure(figsize=(190 / 25.4, 162 / 25.4))

# ===================================================== (a) scenarios x disciplines
ax = fig.add_axes([0.315, 0.615, 0.575, 0.270])
rows, grand = [], 0
for sc in SCEN:
    tally = {k: 0 for k in TOP + ['Other']}
    tot = 0
    for specs, scens in zip(d['_spec_l'], d['_scen_l']):
        if sc not in set(scens):
            continue
        tot += 1
        hit = [s for s in set(specs) if s in TOP]
        if hit:
            for s in hit:
                tally[s] += 1
        else:
            tally['Other'] += 1
    rows.append((sc, tally, tot))
    grand += sum(tally.values())

y = np.arange(len(rows))
left = np.zeros(len(rows))
for key in TOP + ['Other']:
    vals = np.array([r[1][key] for r in rows], dtype=float)
    ax.barh(y, vals, left=left, height=0.58, color=TCOL[key], edgecolor='white',
            linewidth=0.7, label=TLAB[key], zorder=3)
    left += vals
ax.set_yticks(y)
ax.set_yticklabels([ROWL[r[0]] for r in rows], fontsize=F_TICK)
ax.set_xlabel('Studies, split by discipline (total = %s)' % format(grand, ','), fontsize=F_AX)
ax.set_xlim(0, max(left) * 1.03)
ax.set_ylim(len(rows) - 0.45, -0.55)
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
for s in ('left', 'bottom'):
    ax.spines[s].set_color('#9AA4AE')
    ax.spines[s].set_linewidth(0.6)
ax.tick_params(labelsize=6.2, length=2.2, width=0.6, color='#9AA4AE')

ax_tot = fig.add_axes([0.905, 0.615, 0.070, 0.270])
ax_tot.set_xlim(0, 1)
ax_tot.set_ylim(len(rows) - 0.45, -0.55)
ax_tot.axis('off')
ax_tot.text(0.5, -0.50, 'Studies', ha='center', va='bottom', fontsize=6.3, fontweight='bold',
            color=INK)
for i, (_, _, tot) in enumerate(rows):
    ax_tot.text(0.5, i, str(tot), ha='center', va='center', fontsize=6.8, fontweight='bold',
                color=INK)

ax.legend(loc='upper center', bbox_to_anchor=(0.46, -0.285), ncol=6, fontsize=6.0,
          frameon=False, handlelength=0.85, handleheight=0.85, labelspacing=0.3,
          columnspacing=0.9, borderaxespad=0.0)
fig.text(0.255, 0.905, '(a)', fontsize=F_LET, fontweight='bold', color=INK)

# ============================================================ (b) archetype matrix
ax2 = fig.add_axes([0.315, 0.090, 0.575, 0.290])
ax2.set_xlim(0, len(ARCH))
ax2.set_ylim(len(SCEN) + 1.45, 0)
ax2.axis('off')

pct = np.zeros((len(SCEN), len(ARCH)))
n_arch = []
for j, (aid, _) in enumerate(ARCH):
    sub = d[d['Archetype'] == aid]
    n_arch.append(len(sub))
    cnt = {s: 0 for s in SCEN}
    for scens in sub['_scen_l']:
        for s in set(scens):
            if s in cnt:
                cnt[s] += 1
    tot = sum(cnt.values())
    for i, s in enumerate(SCEN):
        pct[i, j] = 100.0 * cnt[s] / tot if tot else 0.0

for j in range(len(ARCH)):
    dom = int(np.argmax(pct[:, j]))
    for i in range(len(SCEN)):
        ax2.add_patch(Rectangle((j, i), 1, 1,
                                facecolor=HILITE if i == dom else 'white',
                                edgecolor=RULE, linewidth=0.5, zorder=2))
        v = int(round(pct[i, j]))
        ax2.text(j + 0.5, i + 0.5, '\u2013' if v == 0 else str(v), ha='center', va='center',
                 fontsize=6.7, color=INK, fontweight='bold' if i == dom else 'normal', zorder=3)

for i, s in enumerate(SCEN):
    ax2.text(-0.10, i + 0.5, ROWL[s], ha='right', va='center', fontsize=F_TICK, color=INK)
for j, (aid, name) in enumerate(ARCH):
    ax2.text(j + 0.5, -0.10, name, ha='center', va='bottom', fontsize=6.2, color=INK,
             linespacing=1.2)
    ax2.text(j + 0.5, len(SCEN) + 0.20,
             'n = %d (%.1f%%)' % (n_arch[j], 100.0 * n_arch[j] / M['N']),
             ha='center', va='top', fontsize=6.1, color='#5E6A75')
fig.text(0.255, 0.398, '(b)', fontsize=F_LET, fontweight='bold', color=INK)

os.makedirs(OUT, exist_ok=True)
probs = check_font_sizes(fig, journal='elsevier')
w, h = [v * 25.4 for v in fig.get_size_inches()]
print('figure 4: %.1f x %.1f mm | below 6 pt: %d %s'
      % (w, h, len(probs), sorted({round(p[1], 1) for p in probs})))


def _save_robust(fig, stem):
    fig.savefig(stem + '.pdf')
    tmp = stem + '.__tmp.png'
    fig.savefig(tmp, dpi=600)
    for _ in range(3):
        try:
            os.replace(tmp, stem + '.png')
            break
        except OSError:
            import time
            time.sleep(0.6)
    plt.close(fig)


_save_robust(fig, os.path.join(OUT, 'Figure_4'))
