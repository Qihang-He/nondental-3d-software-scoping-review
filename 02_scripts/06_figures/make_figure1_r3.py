"""Figure 1 (R3) - PRISMA-style flow diagram, designed for the printed page.

Visual grammar
  * one vertical phase rail on the left, a soft blue tint per phase;
  * white rounded cards for the flow, light grey cards for exclusions;
  * thin dark-grey arrows, all of the same length;
  * every exclusion carries its n, and the two exclusion stages of the eligibility
    step are shown as two labelled groups inside one card, which keeps the flow compact.
"""
import os, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"~\.dsh\skills\publication-figures\scripts")
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch
from figstyle import use_style, check_font_sizes

use_style("elsevier", sans=True)
plt.rcParams['pdf.fonttype'] = 42
plt.rcParams['savefig.bbox'] = None

OUT = r'.\05_图表\R3'
INK = '#000000'
EDGE = '#1A1A1A'
EXC_EDGE = '#1A1A1A'
EXC_FILL = '#FFFFFF'
RAIL_FILL = ['#A8C8E8'] * 4
RAIL_EDGE = '#3C6A96'
ARROW = '#1A1A1A'

F_H, F_B, F_S, F_TAB = 6.9, 6.5, 6.4, 7.0
LINE = 3.35
PAD = 3.2
GAP = 6.5
RAD = 1.3

A = [('Records identified from databases (n = 3,726)', F_H, 'bold'),
     ('PubMed (n = 1,727)', F_S, 'normal'),
     ('Web of Science (n = 1,695)', F_S, 'normal'),
     ('IEEE Xplore (n = 304)', F_S, 'normal')]
B = [('Records removed before screening', F_B, 'normal'),
     ('Duplicate records removed (n = 1,170)', F_S, 'normal')]
C = [('Records screened at title and abstract level (n = 2,556)', F_B, 'normal')]
D = [('Records excluded (n = 1,943)', F_H, 'bold'),
     ('No nondental 3D software identified (n = 1,132)', F_S, 'normal'),
     ('Outside the scope of dentistry (n = 572)', F_S, 'normal'),
     ('Not an original research report (n = 238)', F_S, 'normal'),
     ('Outside the prespecified date window (n = 1)', F_S, 'normal')]
E = [('Reports assessed for eligibility at full text', F_B, 'normal'),
     ('(n = 1,781)', F_S, 'normal'),
     ('613 carried forward + 1,168 excluded records re-assessed', F_S, 'normal')]
F = [('Reports excluded (n = 947)', F_H, 'bold'),
     ('After full-text assessment (n = 911)', F_B, 'bold'),
     ('Not eligible at full-text review (n = 864)', F_S, 'normal'),
     ('Excluded at full-text screening (n = 47)', F_S, 'normal'),
     ('(41 eligibility, 3 software, 3 date window)', F_S, 'normal'),
     ('Removed in the audits (n = 36)', F_B, 'bold'),
     ('Software scope or non-3D tool (n = 12); date window (n = 3)', F_S, 'normal'),
     ('Unsupported narrative (n = 2); no full text (n = 19)', F_S, 'normal')]
G = [('Studies included in the scoping review (n = 834)', F_H, 'bold')]

ROWS = [('Identification', A, B), ('Screening', C, D), ('Eligibility', E, F), ('Included', G, None)]

h = lambda lines: len(lines) * LINE + PAD if lines else 0.0
MAIN_H = max(h(x) for _, x, _ in ROWS)
X_RAIL, W_RAIL = 7.0, 15.0
X_MAIN, W_MAIN = 30.0, 74.0
X_RIGHT, W_RIGHT = 114.0, 69.0
MARGIN_TOP = 5.5

tops, y = [], 0.0
for _, main, right in ROWS:
    tops.append(y)
    y += max(MAIN_H, h(right)) + GAP
H_CANVAS = y - GAP + 2 * MARGIN_TOP
W_CANVAS = 190.0

fig = plt.figure(figsize=(W_CANVAS / 25.4, H_CANVAS / 25.4))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W_CANVAS)
ax.set_ylim(0, H_CANVAS)
ax.axis('off')


def card(x, w, top, height, lines, fill, edge, lw=0.8):
    y0 = H_CANVAS - MARGIN_TOP - top - height
    ax.add_patch(Rectangle((x, y0), w, height, facecolor=fill, edgecolor=edge,
                           linewidth=lw, zorder=2))
    block = len(lines) * LINE
    for i, (txt, fs, weight) in enumerate(lines):
        ax.text(x + w / 2, y0 + height / 2 + block / 2 - LINE * (i + 0.5), txt,
                ha='center', va='center', fontsize=fs, color=INK, fontweight=weight, zorder=3)
    return y0


def arrow(x0, y0, x1, y1):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle='-|>', mutation_scale=7.2,
                                 lw=0.9, color=ARROW, shrinkA=0, shrinkB=0, zorder=1))


mains = []
for i, ((phase, main, right), top) in enumerate(zip(ROWS, tops)):
    row_h = max(MAIN_H, h(right))
    m_top = top + (row_h - MAIN_H) / 2
    card(X_MAIN, W_MAIN, m_top, MAIN_H, main, 'white', EDGE)
    mains.append((m_top, MAIN_H))
    if right:
        r_h = h(right)
        r_top = top + (row_h - r_h) / 2
        card(X_RIGHT, W_RIGHT, r_top, r_h, right, EXC_FILL, EXC_EDGE, lw=0.8)
        ry = H_CANVAS - MARGIN_TOP - r_top - r_h / 2
        arrow(X_MAIN + W_MAIN, H_CANVAS - MARGIN_TOP - m_top - MAIN_H / 2, X_RIGHT, ry)
    rail_h = row_h
    rail_top = H_CANVAS - MARGIN_TOP - top - rail_h / 2
    ax.add_patch(FancyBboxPatch((X_RAIL, rail_top - rail_h / 2 + (0 if True else 0) * 0),
                                W_RAIL, rail_h,
                                boxstyle='round,pad=0,rounding_size=1.6',
                                facecolor=RAIL_FILL[i], edgecolor=RAIL_EDGE, linewidth=0.7,
                                zorder=2))
    ax.text(X_RAIL + W_RAIL / 2, rail_top, phase, rotation=90, ha='center', va='center',
            fontsize=F_TAB, color='#000000', fontweight='bold', zorder=3)

XC = X_MAIN + W_MAIN / 2
for i in range(len(mains) - 1):
    y_from = H_CANVAS - MARGIN_TOP - (mains[i][0] + mains[i][1])
    y_to = H_CANVAS - MARGIN_TOP - mains[i + 1][0]
    arrow(XC, y_from, XC, y_to)

os.makedirs(OUT, exist_ok=True)
probs = check_font_sizes(fig, journal='elsevier')
print('figure 1: %.1f x %.1f mm | main card %.1f mm | gap %.1f mm | below 6 pt: %d'
      % (W_CANVAS, H_CANVAS, MAIN_H, GAP, len(probs)))
fig.savefig(os.path.join(OUT, 'Figure_1.pdf'))
fig.savefig(os.path.join(OUT, 'Figure_1.png'), dpi=600)
plt.close(fig)
