"""Figure 5 (R3) - dental discipline x software family.

Each data cell prints the number of studies and is filled with the adjusted standardised
residual, so the count and the deviation from independence are read from the same cell; cells
with |residual| >= 2 are in bold. The right-hand column and the bottom row add the margins as
unique study counts (a study may use more than one family, so a row sums to more than its total).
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
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from figstyle import use_style, check_font_sizes

use_style("elsevier", sans=True)
plt.rcParams['pdf.fonttype'] = 42
plt.rcParams['savefig.bbox'] = None

ROOT = r'.'
ANA = os.path.join(ROOT, r'03_数据\08_分析用')
OUT = os.path.join(ROOT, r'05_图表\R3')

C = json.load(open(os.path.join(ANA, '补充统计_v5.json'), encoding='utf-8'))['contingency_full']
CNT = np.array(C['counts'], dtype=float)
RES = np.array(C['residuals'], dtype=float)
SPEC = C['spec']
FAM = {'MIP': 'Image processing', 'RE': 'Reverse engineering', 'SIM': 'Simulation',
       'GEN3D': '3D modelling', 'CAD': 'CAD'}
COLS = [FAM[f] for f in C['families']]
NICE = {'Oral and Maxillofacial Surgery': 'OMF surgery',
        'Oral and Maxillofacial Radiology': 'OMF radiology'}
ROWS = [NICE.get(s, s) for s in SPEC]

# ---- margins: unique studies (a study may carry more than one discipline or family)
d = pd.read_csv(os.path.join(ANA, '分析数据集_final_v7.csv'))
pl = lambda x: ast.literal_eval(x) if isinstance(x, str) else (x if isinstance(x, list) else [])
sw = pd.read_excel(os.path.join(ROOT, r'01_投稿文件\R2_Submission\Supplementary_File_5.xlsx'),
                   sheet_name='2_Software glossary')
cat = dict(zip(sw['Software'].astype(str).str.strip(), sw['Category'].astype(str).str.strip()))
FAMNAME = {'MIP': 'Medical image processing', 'RE': 'Reverse engineering and metrology',
           'SIM': 'Engineering simulation (FEA/CFD)',
           'GEN3D': 'General-purpose 3D modelling/rendering',
           'CAD': 'Engineering computer-aided design'}
TOP5 = set(FAMNAME.values())

row_tot = []
for s in SPEC:
    uniq = 0
    for specs, soft in zip(d['_spec'].map(pl), d['_soft2'].map(pl)):
        if s in specs and any(cat.get(x.strip()) in TOP5 for x in soft):
            uniq += 1
    row_tot.append(uniq)

col_tot = []
for f in C['families']:
    name = FAMNAME[f]
    col_tot.append(sum(1 for soft in d['_soft2'].map(pl)
                       if any(cat.get(x.strip()) == name for x in soft)))

INK = '#1C2B3A'
MARGIN_FILL = '#F2F4F6'
lim = np.ceil(max(abs(RES.min()), abs(RES.max())))
cmap = LinearSegmentedColormap.from_list('div', ['#2166AC', '#F7F7F7', '#B2182B'])
norm = TwoSlopeNorm(vmin=-lim, vcenter=0.0, vmax=lim)

NR, NC = len(ROWS), len(COLS)
fig = plt.figure(figsize=(190 / 25.4, 104 / 25.4))
ax = fig.add_axes([0.205, 0.215, 0.760, 0.680])
ax.set_xlim(0, NC + 1)
ax.set_ylim(NR + 1, 0)
ax.axis('off')

for i in range(NR):
    for j in range(NC):
        ax.add_patch(Rectangle((j, i), 1, 1, facecolor=cmap(norm(RES[i, j])),
                               edgecolor='white', linewidth=0.9, zorder=2))
        strong = abs(RES[i, j]) >= 2
        shade = cmap(norm(RES[i, j]))
        lum = 0.299 * shade[0] + 0.587 * shade[1] + 0.114 * shade[2]
        ax.text(j + 0.5, i + 0.5, '%d' % CNT[i, j], ha='center', va='center', fontsize=6.9,
                color='white' if lum < 0.45 else INK,
                fontweight='bold' if strong else 'normal', zorder=3)

for i in range(NR):
    ax.add_patch(Rectangle((NC, i), 1, 1, facecolor=MARGIN_FILL, edgecolor='white',
                           linewidth=0.9, zorder=2))
    ax.text(NC + 0.5, i + 0.5, str(row_tot[i]), ha='center', va='center', fontsize=6.8,
            color=INK, zorder=3)
for j in range(NC):
    ax.add_patch(Rectangle((j, NR), 1, 1, facecolor=MARGIN_FILL, edgecolor='white',
                           linewidth=0.9, zorder=2))
    ax.text(j + 0.5, NR + 0.5, str(col_tot[j]), ha='center', va='center', fontsize=6.8,
            color=INK, zorder=3)

for j, lab in enumerate(COLS):
    ax.text(j + 0.5, -0.30, lab, ha='center', va='bottom', fontsize=6.3, color=INK)
ax.text(NC + 0.5, -0.30, 'Total', ha='center', va='bottom', fontsize=6.3, color=INK,
        fontweight='bold')
for i, lab in enumerate(ROWS):
    ax.text(-0.10, i + 0.5, lab, ha='right', va='center', fontsize=6.4, color=INK)
ax.text(-0.10, NR + 0.5, 'Total', ha='right', va='center', fontsize=6.4, color=INK,
        fontweight='bold')

cax = fig.add_axes([0.395, 0.085, 0.330, 0.030])
cb = fig.colorbar(plt.cm.ScalarMappable(cmap=cmap, norm=norm), cax=cax, orientation='horizontal')
cb.ax.set_title('Adjusted standardised residual', fontsize=6.2, pad=2.0, color=INK)
cb.ax.tick_params(labelsize=6.2, length=1.8, width=0.5, pad=1.5)
cb.outline.set_linewidth(0.4)

os.makedirs(OUT, exist_ok=True)
probs = check_font_sizes(fig, journal='elsevier')
w, h = [v * 25.4 for v in fig.get_size_inches()]
print('figure 5: %.1f x %.1f mm | below 6 pt: %d %s'
      % (w, h, len(probs), sorted({round(p[1], 1) for p in probs})))
print('row totals:', row_tot)
print('col totals:', col_tot)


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


_save_robust(fig, os.path.join(OUT, 'Figure_5'))
