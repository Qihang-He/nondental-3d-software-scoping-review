"""Figure 3 (R3) - the software itself, drawn with three different visual idioms.

(a) lollipop: the fifteen most frequently used packages (overlapping categories -> no area chart)
(b) waffle:    how many packages a study used (a true partition of the 834 studies)
(c) bars with a percentage axis: software families as coverage of the 834 studies
Counts in (a) and (c) are numbers of studies and can overlap between categories.
"""
import os, sys, json, ast
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"~\.dsh\skills\publication-figures\scripts")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle
from figstyle import use_style, check_font_sizes

use_style("elsevier", sans=True)
plt.rcParams['pdf.fonttype'] = 42
plt.rcParams['savefig.bbox'] = None

ROOT = r'.'
ANA = os.path.join(ROOT, r'03_数据\08_分析用')
OUT = os.path.join(ROOT, r'05_图表\R3')

d = pd.read_csv(os.path.join(ANA, '分析数据集_final_v7.csv'))
S = json.load(open(os.path.join(ANA, '统计核心_v7.json'), encoding='utf-8'))
pl = lambda x: ast.literal_eval(x) if isinstance(x, str) else (x if isinstance(x, list) else [])
N = S['N']

INK = '#1C2B3A'
MUTED = '#5E6A75'
BLUE_D, BLUE_L = '#0B4F7E', '#A9CCE3'
WAFFLE = ['#0B4F7E', '#3D86B5', '#7FB3D5', '#C9CDD3']
GREY = '#C9CDD3'
F_AX, F_TICK, F_VAL, F_LET = 6.6, 6.2, 6.2, 7.4
blue_ramp = LinearSegmentedColormap.from_list('b', [BLUE_L, BLUE_D])


def bare(ax, grid=None, keep_left=True):
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    if keep_left:
        for s in ('left', 'bottom'):
            ax.spines[s].set_color('#9AA4AE')
            ax.spines[s].set_linewidth(0.6)
    else:
        for s in ('left', 'bottom'):
            ax.spines[s].set_visible(False)
    if grid:
        ax.grid(True, axis=grid, color='#EEF1F4', lw=0.6)
        ax.set_axisbelow(True)
    ax.tick_params(labelsize=F_TICK, length=2.2, width=0.6, color='#9AA4AE')


fig = plt.figure(figsize=(190 / 25.4, 98 / 25.4))

# ------------------------------------------------------------ (a) lollipop
ax_a = fig.add_axes([0.150, 0.135, 0.320, 0.800])
top = list(S['software_top'].items())[:15][::-1]
vals_a = np.array([v for _, v in top], dtype=float)
ypos = np.arange(len(top))
shade = 0.18 + 0.82 * (vals_a - vals_a.min()) / (vals_a.max() - vals_a.min())
for i, (v, s) in enumerate(zip(vals_a, shade)):
    ax_a.plot([0, v], [i, i], color='#D5DBE1', lw=0.9, zorder=2, solid_capstyle='round')
ax_a.scatter(vals_a, ypos, s=26 + 22 * shade, color=[blue_ramp(s) for s in shade],
             zorder=3, linewidths=0.5, edgecolors='white')
for i, v in enumerate(vals_a):
    ax_a.text(v + 5, i, '%d' % v, va='center', ha='left', fontsize=F_VAL, color=INK)
ax_a.set_yticks(ypos)
ax_a.set_yticklabels([k for k, _ in top], fontsize=F_TICK)
ax_a.set_xlabel('Studies', fontsize=F_AX)
ax_a.set_xlim(0, vals_a.max() * 1.18)
ax_a.set_ylim(-0.7, len(top) - 0.3)
bare(ax_a, grid='x')
fig.text(0.150 - 0.058, 0.952, '(a)', fontsize=F_LET, fontweight='bold', color=INK)

# -------------------------------------------------------------- (b) waffle
ax_b = fig.add_axes([0.575, 0.560, 0.240, 0.370])
npp = {}
for s in d['_soft2'].map(pl):
    npp[len(s)] = npp.get(len(s), 0) + 1
counts = [npp[1], npp[2], npp[3], sum(v for k, v in npp.items() if k >= 4)]
labels = ['1 package', '2 packages', '3 packages', '4 or more']
pct = [100.0 * c / N for c in counts]
cells = [int(round(p)) for p in pct]
cells[-1] += 100 - sum(cells)          # force 100 cells
colours = []
for k, c in enumerate(cells):
    colours += [WAFFLE[k]] * c
ax_b.set_xlim(0, 10)
ax_b.set_ylim(0, 10)
ax_b.set_aspect('equal')
ax_b.axis('off')
i = 0
for row in range(9, -1, -1):
    for col in range(10):
        ax_b.add_patch(Rectangle((col + 0.09, row + 0.09), 0.82, 0.82,
                                 facecolor=colours[i], edgecolor='white', linewidth=0.5))
        i += 1
ax_b.text(5, -0.55, '1 square = 1% of the 834 studies', ha='center', va='top',
          fontsize=6.0, color=MUTED)
fig.text(0.575 - 0.050, 0.945, '(b)', fontsize=F_LET, fontweight='bold', color=INK)

ax_leg = fig.add_axes([0.830, 0.560, 0.165, 0.370])
ax_leg.axis('off')
for k, (lab, c, p) in enumerate(zip(labels, counts, pct)):
    yy = 0.86 - k * 0.19
    ax_leg.add_patch(Rectangle((0.0, yy - 0.05), 0.10, 0.10, facecolor=WAFFLE[k],
                               edgecolor='white', linewidth=0.5, transform=ax_leg.transAxes))
    ax_leg.text(0.16, yy, lab, fontsize=6.2, va='center', color=INK, transform=ax_leg.transAxes)
    ax_leg.text(0.16, yy - 0.09, '%d studies (%.1f%%)' % (c, p), fontsize=6.0, va='center',
                color=MUTED, transform=ax_leg.transAxes)

# --------------------------------------------------- (c) families, % axis
ax_c = fig.add_axes([0.575, 0.135, 0.320, 0.325])
FAMILY = {'Medical image processing': 'Medical image processing',
          'Reverse engineering and metrology': 'Reverse engineering and metrology',
          'General-purpose 3D modelling/rendering': 'General-purpose 3D modelling',
          'Engineering simulation (FEA/CFD)': 'Engineering simulation',
          'Engineering computer-aided design': 'Computer-aided design'}
sw = pd.read_excel(os.path.join(ROOT, r'01_投稿文件\R2_Submission\Supplementary_File_5.xlsx'),
                   sheet_name='2_Software glossary')
cat = dict(zip(sw['Software'].astype(str).str.strip(), sw['Category'].astype(str).str.strip()))
fam_int, other = {}, 0
for s in d['_soft2'].map(pl):
    fams = {cat.get(x.strip()) for x in s if cat.get(x.strip()) in FAMILY}
    if fams:
        for f in fams:
            fam_int[f] = fam_int.get(f, 0) + 1
    else:
        other += 1
order = sorted(fam_int, key=lambda k: -fam_int[k])
labels_c = [FAMILY[k] for k in order] + ['Other families']
vals_c = np.array([fam_int[k] for k in order] + [other], dtype=float)
y = np.arange(len(vals_c))[::-1]
ax_c.barh(y, 100.0 * vals_c / N, height=0.62,
          color=list(blue_ramp(np.linspace(0.95, 0.35, len(order)))) + [GREY],
          edgecolor='white', linewidth=0.6)
for yy, v in zip(y, vals_c):
    ax_c.text(100.0 * v / N + 1.0, yy, '%d (%.1f%%)' % (v, 100.0 * v / N), va='center',
              ha='left', fontsize=F_VAL)
ax_c.set_yticks(y)
ax_c.set_yticklabels(labels_c, fontsize=F_TICK)
ax_c.set_xlabel('Share of the 834 studies (%)', fontsize=F_AX)
ax_c.set_xlim(0, max(100.0 * vals_c / N) * 1.30)
bare(ax_c, grid='x')
fig.text(0.575 - 0.050, 0.478, '(c)', fontsize=F_LET, fontweight='bold', color=INK)

os.makedirs(OUT, exist_ok=True)
probs = check_font_sizes(fig, journal='elsevier')
w, h = [v * 25.4 for v in fig.get_size_inches()]
print('figure 3: %.1f x %.1f mm | below 6 pt: %d %s'
      % (w, h, len(probs), sorted({round(p[1], 1) for p in probs})))
print('waffle cells:', cells, 'sum', sum(cells))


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


_save_robust(fig, os.path.join(OUT, 'Figure_3'))
