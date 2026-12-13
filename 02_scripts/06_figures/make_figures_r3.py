"""Figure 2 (R3) - trends and distributions of the included studies.

Four panels on a fixed grid; the panel letters are drawn as figure-level text at identical
offsets, so (a)/(b) and (c)/(d) line up exactly in both directions.
  (a) studies per half-year with the least-squares trend
  (b) geographic distribution
  (c) journal distribution (ring chart, as in the submitted version)
  (d) disciplines (study-speciality assignments)
"""
import os, sys, json, ast
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"~\.dsh\skills\publication-figures\scripts")
import numpy as np
import pandas as pd
import time
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from figstyle import use_style, COLORS, GREY, check_font_sizes

use_style("elsevier", sans=True)
plt.rcParams['pdf.fonttype'] = 42
plt.rcParams['savefig.bbox'] = None

ROOT = r'.'
ANA = os.path.join(ROOT, r'03_数据\08_分析用')
OUT = os.path.join(ROOT, r'05_图表\R3')

d = pd.read_csv(os.path.join(ANA, '分析数据集_final_v7.csv'))
S = json.load(open(os.path.join(ANA, '统计核心_v7.json'), encoding='utf-8'))

INK = '#1C2B3A'
GRID = '#E8ECF0'
BLUE, VERM, GREEN, PURPLE, ORANGE, SKY = COLORS[0], COLORS[1], COLORS[2], COLORS[3], COLORS[4], COLORS[5]
HALF = ['2020-H2', '2021-H1', '2021-H2', '2022-H1', '2022-H2', '2023-H1', '2023-H2',
        '2024-H1', '2024-H2', '2025-H1', '2025-H2', '2026-H1']

F_AX, F_TICK, F_VAL, F_LET = 6.6, 6.2, 6.2, 7.6

W, H = 190 / 25.4, 152 / 25.4
fig = plt.figure(figsize=(W, H))

COL_W, COL_GAP = 0.393, 0.101
X1, X2 = 0.078, 0.078 + COL_W + COL_GAP
ROW1 = dict(y=0.578, h=0.330)
ROW2 = dict(y=0.088, h=0.400)


def style(ax, grid=None):
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'):
        ax.spines[s].set_color('#9AA4AE')
        ax.spines[s].set_linewidth(0.6)
    ax.grid(False)
    ax.tick_params(labelsize=F_TICK, length=2.2, width=0.6, color='#9AA4AE')


def letter(x, y, s):
    fig.text(x - 0.052, y + 0.018, s, fontsize=F_LET, fontweight='bold', color=INK,
             ha='left', va='bottom')


# ---------------------------------------------------------------- (a) trend
ax = fig.add_axes([X1, ROW1['y'], COL_W, ROW1['h']])
vals = [S['trend'][h] for h in HALF]
x = np.arange(len(HALF))
ax.bar(x, vals, width=0.68, color=BLUE, edgecolor='white', linewidth=0.5)
k, b0 = np.polyfit(x, vals, 1)
ax.plot(x, k * x + b0, ls=(0, (4, 2)), lw=1.0, color=VERM, zorder=5)
ax.text(0.02, 0.97, 'Trend +%.2f per half-year' % k, transform=ax.transAxes,
        ha='left', va='top', fontsize=F_VAL, color=VERM)
ax.set_xticks(x)
ax.set_xticklabels(HALF, fontsize=F_TICK - 0.2, rotation=45, ha='right', rotation_mode='anchor')
ax.set_xlim(-0.7, len(HALF) - 0.3)
ax.set_ylim(0, max(vals) * 1.18)
ax.set_ylabel('Studies', fontsize=F_AX)
style(ax)
letter(X1, ROW1['y'] + ROW1['h'], '(a)')

# ------------------------------------------------------------ (b) geography
ax = fig.add_axes([X2, ROW1['y'], COL_W, ROW1['h']])
import geopandas as gpd
base = gpd.read_file(os.path.join(ROOT, r'05_图表\_basemap\ne_110m_admin_0_countries.geojson'))
cc = d['Region'].dropna().astype(str).value_counts().to_dict()
col = [c for c in base.columns if c.upper() in ('ISO_A3', 'ADM0_A3', 'SU_A3')][0]
base['n'] = base[col].map(lambda v: cc.get(v, 0))
cmap = LinearSegmentedColormap.from_list('b', ['#DCE6F2', '#7FA8CC', BLUE])
if base.crs is not None:
    base = base.to_crs(4326)
base[base['n'] == 0].plot(ax=ax, color='#F5F6F8', linewidth=0.12, edgecolor='white')
base[base['n'] > 0].plot(ax=ax, column='n', cmap=cmap, linewidth=0.12, edgecolor='white',
                         vmin=0, vmax=max(cc.values()))
ax.set_axis_off()
ax.set_xlim(-170, 182)
ax.set_ylim(-56, 80)
for iso, lab, dy in [('CHN', 'China', -9), ('TUR', 'Turkey', 9), ('USA', 'USA', -10)]:
    g = base[base[col] == iso]
    if len(g):
        p = g.geometry.representative_point().iloc[0]
        ax.annotate('%s %d' % (lab, cc.get(iso, 0)), xy=(p.x, p.y), xytext=(0, dy),
                    textcoords='offset points', ha='center', va='center', fontsize=6.0,
                    color='white', fontweight='bold', zorder=8,
                    bbox=dict(boxstyle='round,pad=0.16', fc=VERM, ec='none', alpha=0.95))
cax = fig.add_axes([X2 + COL_W * 0.30, ROW1['y'] - 0.040, COL_W * 0.40, 0.0110])
cb = fig.colorbar(plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(0, max(cc.values()))),
                  cax=cax, orientation='horizontal')
cb.ax.set_title('Studies per country', fontsize=6.0, pad=2.0, color=INK)
cb.ax.tick_params(labelsize=6.0, length=1.8, width=0.5, pad=1.5)
cb.outline.set_linewidth(0.4)

letter(X2, ROW1['y'] + ROW1['h'], '(b)')

# --------------------------------------------------------------- (c) journals
ax = fig.add_axes([X1 - 0.014, ROW2['y'] + 0.075, COL_W * 0.58, ROW2['h'] - 0.085])
jt = list(S['journal_top'].items())[:6]
named = sum(v for _, v in jt)
other = S['N'] - named
labels = ['%s  %d (%.1f%%)' % (j, v, 100.0 * v / S['N']) for j, v in jt]
labels.append('Other journals  %d (%.1f%%)' % (other, 100.0 * other / S['N']))
sizes = [v for _, v in jt] + [other]
palette = [BLUE, VERM, GREEN, ORANGE, SKY, PURPLE, '#C9CDD3']
wedges, _ = ax.pie(sizes, colors=palette, startangle=90, counterclock=False,
                   wedgeprops=dict(width=0.40, edgecolor='white', linewidth=0.9))
ax.text(0, 0.10, '%d' % S['N'], ha='center', va='center', fontsize=10.5, fontweight='bold',
        color=INK)
ax.text(0, -0.15, 'studies', ha='center', va='center', fontsize=6.2, color='#6A7480')
ax.text(0, -0.33, '%d journals' % S['n_journals'], ha='center', va='center', fontsize=6.0,
        color='#6A7480')
ax.set_xlim(-1.05, 1.05)
ax.set_ylim(-1.05, 1.05)
handles = [plt.Rectangle((0, 0), 1, 1, fc=c, ec='white') for c in palette]
ax.legend(handles, labels, loc='upper center', bbox_to_anchor=(0.52, -0.02), ncol=2,
          fontsize=6.0, frameon=False, handlelength=0.8, handleheight=0.8,
          labelspacing=0.35, columnspacing=0.9, borderaxespad=0.0)
letter(X1, ROW2['y'] + ROW2['h'], '(c)')

# ----------------------------------------------------------- (d) disciplines
ax = fig.add_axes([X2, ROW2['y'] + 0.012, COL_W, ROW2['h'] - 0.020])
sp = list(S['speciality'].items())[::-1]
NICE = {'Oral and Maxillofacial Surgery': 'OMF surgery',
        'Oral and Maxillofacial Radiology': 'OMF radiology',
        'Temporomandibular Joint Disorders': 'TMD',
        'Dental Education': 'Dental education',
        'Dental Sleep Medicine': 'Sleep medicine'}
vals_d = [v for _, v in sp]
gcol = LinearSegmentedColormap.from_list('teal', ['#8FCBC6', '#1F7F79'])
ax.barh(np.arange(len(sp)), vals_d, height=0.66,
        color=[gcol(0.28 + 0.72 * (v - min(vals_d)) / (max(vals_d) - min(vals_d))) for v in vals_d],
        edgecolor='white', linewidth=0.5)
for i, (_, v) in enumerate(sp):
    ax.text(v + 6, i, str(v), va='center', ha='left', fontsize=F_VAL)
ax.set_yticks(np.arange(len(sp)))
ax.set_yticklabels([NICE.get(k_, k_) for k_, _ in sp], fontsize=F_TICK)
ax.set_xlabel('Assignments (n = %s)' % format(S['speciality_assignments'], ','), fontsize=F_AX)
ax.set_xlim(0, max(v for _, v in sp) * 1.18)
style(ax)
letter(X2, ROW2['y'] + ROW2['h'], '(d)')


def _save_robust(fig, stem):
    """Save pdf + png, working around transient Windows locks on the png."""
    pdf = stem + '.pdf'
    png = stem + '.png'
    fig.savefig(pdf)
    tmp = stem + '.__tmp.png'
    fig.savefig(tmp, dpi=600)
    for attempt in range(3):
        try:
            os.replace(tmp, png)
            break
        except OSError:
            time.sleep(0.6)
    else:
        os.replace(tmp, stem + '.__unmoved.png')
    plt.close(fig)

os.makedirs(OUT, exist_ok=True)
probs = check_font_sizes(fig, journal='elsevier')
print('figure 2: %.1f x %.1f mm | below 6 pt: %d %s'
      % (190.0, 152.0, len(probs), sorted({round(p[1], 1) for p in probs})))
_save_robust(fig, os.path.join(OUT, 'Figure_2'))
