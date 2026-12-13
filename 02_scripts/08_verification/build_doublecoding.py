# -*- coding: utf-8 -*-
"""Build the blinded double-coding workbook (10% of records at each stage) and the kappa script."""
import sys

sys.stdout.reconfigure(encoding='utf-8')
import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = r'.'
OUT = ROOT + r'\01_投稿文件\R5_三修\双人盲评核验包.xlsx'
SEED = 20261115

corpus = pd.read_csv(ROOT + r'\03_数据\02_清洗后\筛选语料_唯一记录_2556.csv',
                     usecols=['Key', 'Title', 'Abstract', 'Publication Year'])
corpus['Key'] = corpus['Key'].astype(str)

# stage A: title/abstract screening, 10% of 2,556 = 256
rng = np.random.default_rng(SEED)
idxA = rng.choice(corpus.index, size=256, replace=False)
A = corpus.loc[idxA].reset_index(drop=True)

# stage B: full-text eligibility, 10% of 1,781 = 178 (1,168 re-assessed + 613 carried forward)
ft = pd.read_csv(ROOT + r'\03_数据\08_分析用\fulltext_pass\fulltext_parsed.csv', usecols=['Key', 'Title'])
carried = pd.read_excel(ROOT + r'\03_数据\05_审计与核验\纳排审核\613_纳排审核表.xlsx',
                        usecols=['Key', 'Title'])
pool = pd.concat([ft[['Key', 'Title']], carried[['Key', 'Title']]], ignore_index=True)
pool['Key'] = pool['Key'].astype(str)
pool = pool.drop_duplicates('Key')
idxB = rng.choice(pool.index, size=178, replace=False)
B = pool.loc[idxB].reset_index(drop=True)
B = B.merge(corpus[['Key', 'Abstract', 'Publication Year']], on='Key', how='left')

# stage C: RQ3 coding, 10% of 834 = 84
lock = pd.read_csv(ROOT + r'\03_数据\08_分析用\分析数据集_final_v7.csv', usecols=['Key', 'Title'])
lock['Key'] = lock['Key'].astype(str)
idxC = rng.choice(lock.index, size=84, replace=False)
Cc = lock.loc[idxC].reset_index(drop=True)
Cc = Cc.merge(corpus[['Key', 'Abstract']], on='Key', how='left')

wb = Workbook()
HEAD_FILL = PatternFill('solid', fgColor='DDEBF7')
HEAD_FONT = Font(bold=True, size=10)


def sheet(ws, headers, rows, widths, wrap_cols=()):
    ws.append(headers)
    for c in ws[1]:
        c.fill = HEAD_FILL
        c.font = HEAD_FONT
        c.alignment = Alignment(vertical='center', wrap_text=True)
    for r in rows:
        ws.append(r)
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2):
        for j, cell in enumerate(row, start=1):
            if j in wrap_cols:
                cell.alignment = Alignment(wrap_text=True, vertical='top')
    ws.freeze_panes = 'A2'


ws0 = wb.active
ws0.title = '0_说明'
notes = [
    ('双人盲评核验包（R5，2026-11）', ''),
    ('', ''),
    ('用途', '按三修审稿意见（R3-7）的要求，对三个环节各抽取 10% 记录，由两位作者独立、盲法判定，'
             '用于计算 Cohen\u2019s κ 作为一致性的证据。'),
    ('样本', 'A. 题录筛选 256 条（2,556 的 10%）；B. 全文合格性 178 条（1,781 的 10%）；'
             'C. RQ3 编码 84 条（834 的 10%）。抽样用固定随机种子 20261115，可复现。'),
    ('盲法要求', '两位评审人各自独立完成，不得查看模型/既往判定结果，也不得互相讨论；'
                 '完成后由第三人汇总，再用 _tools_double_coding_kappa.py 计算 κ。'),
    ('判定口径 A', 'Include / Exclude / Unsure。以“全文是否可能报告某一具名非牙科三维软件的使用”为准；'
                   '摘要不足以判断时选 Unsure。'),
    ('判定口径 B', 'Eligible / Not eligible。四条同时满足才算 Eligible：①牙科领域；'
                   '②明确使用具名第三方非牙科三维软件并描述其作用；③同行评议原始研究/技术报告/病例报告'
                   '（含同行评议全文会议论文）；④2020-07-01 至 2026-06-30 之间发表。'),
    ('判定口径 C', '按 4_Codebook 的多标签编码表，为每条记录勾选 advantage / challenge / gap 代码（可多选，无则留空）。'),
    ('填写方式', '在 ReviewerA / ReviewerB 两列（RQ3 为六列）直接填写代码或文字，不要改动其他列。'),
    ('汇总', '全部填完后把文件放回原路径并告知，我会计算三个阶段的 κ 与百分一致率，'
             '结果写入 Supplementary File 4 与正文 Methods/Results。'),
]
for k, v in notes:
    ws0.append([k, v])
ws0.column_dimensions['A'].width = 14
ws0.column_dimensions['B'].width = 100
ws0['A1'].font = Font(bold=True, size=13)
for row in ws0.iter_rows(min_row=2):
    row[1].alignment = Alignment(wrap_text=True, vertical='top')
    row[0].font = HEAD_FONT

wsA = wb.create_sheet('1_题录筛选_256')
rowsA = [[i + 1, r.Key, (r.Title or '')[:300], (str(r.Abstract) if pd.notna(r.Abstract) else '')[:1200],
          '', ''] for i, r in A.iterrows()]
sheet(wsA, ['No.', 'Key', 'Title', 'Abstract', 'ReviewerA (Include/Exclude/Unsure)',
            'ReviewerB (Include/Exclude/Unsure)'], rowsA, [5, 12, 55, 90, 20, 20], wrap_cols=(3, 4))

wsB = wb.create_sheet('2_全文合格_178')
rowsB = [[i + 1, r.Key, (r.Title or '')[:300], (str(r.Abstract) if pd.notna(r.Abstract) else '')[:1200],
          '', ''] for i, r in B.iterrows()]
sheet(wsB, ['No.', 'Key', 'Title', 'Abstract', 'ReviewerA (Eligible/Not eligible)',
            'ReviewerB (Eligible/Not eligible)'], rowsB, [5, 12, 55, 90, 20, 20], wrap_cols=(3, 4))

wsC = wb.create_sheet('3_RQ3编码_84')
rowsC = [[i + 1, r.Key, (r.Title or '')[:300], (str(r.Abstract) if pd.notna(r.Abstract) else '')[:1200],
          '', '', '', '', '', ''] for i, r in Cc.iterrows()]
sheet(wsC, ['No.', 'Key', 'Title', 'Abstract', 'A_advantage', 'A_challenge', 'A_gap',
            'B_advantage', 'B_challenge', 'B_gap'], rowsC,
      [5, 12, 50, 80, 14, 14, 14, 14, 14, 14], wrap_cols=(3, 4))

wsD = wb.create_sheet('4_Codebook')
code = pd.read_excel(ROOT + r'\01_投稿文件\R4_Submission\Supplementary_File_3.xlsx',
                     sheet_name='4_Codebook')
rowsD = [list(x) for x in code.itertuples(index=False)]
sheet(wsD, ['Category', 'Code', 'Definition'], rowsD, [22, 34, 90], wrap_cols=(3,))

wb.save(OUT)
print('saved:', OUT)
print('A:', len(A), '| B:', len(B), '| C:', len(Cc))
print('抽样种子:', SEED)
