"""Assemble the R3 figure folder: canonical names + a single preview PDF."""
import os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')
import pymupdf

ROOT = r'.'
DIR = os.path.join(ROOT, r'05_图表\R3')

pairs = [('Figure_1', 'Figure_1'),
         ('Figure_2', 'Figure_2'),
         ('Figure_3', 'Figure_3'),
         ('Figure_4', 'Figure_4'),
         ('Figure_5', 'Figure_5')]
for src, dst in pairs:
    for ext in ('pdf', 'png'):
        a = os.path.join(DIR, '%s.%s' % (src, ext))
        b = os.path.join(DIR, '%s.%s' % (dst, ext))
        if os.path.abspath(a) != os.path.abspath(b):
            shutil.copy(a, b)

# combined preview (vector pages, in figure order)
out = pymupdf.open()
for _, name in pairs:
    d = pymupdf.open(os.path.join(DIR, name + '.pdf'))
    out.insert_pdf(d)
    d.close()
prev = os.path.join(DIR, '图件预览_Figure1-5.pdf')
out.save(prev)
out.close()
print('preview pages:', len(pymupdf.open(prev)))
print()
for f in sorted(os.listdir(DIR)):
    print('  %-32s %8.1f KB' % (f, os.path.getsize(os.path.join(DIR, f)) / 1024))
