import csv, math
from pathlib import Path
from collections import Counter
D = Path(__file__).parent

def read(name):
    return list(csv.DictReader((D/name).open(encoding='utf-8-sig')))

def slope(y):
    n = len(y)
    t = [i - (n-1)/2 for i in range(n)]
    return sum(i*j for i,j in zip(t,y)) / sum(i*i for i in t)

evidence = read('Evidence.csv')
counts = read('Counts.csv')
assert len(evidence) == 42
by_key = {x['Record key']: x['period'] for x in evidence}
assert 'unknown' not in by_key.values()
periods = Counter(by_key.values())
assert periods['2026-H1'] == 10
assert all(int(x['expanded']) == int(x['archived']) + periods[x['period']] for x in counts)

for row in read('Stats.csv'):
    case = row['case']
    col = 'archived' if case == 'archive' else 'expanded'
    assert case in ('archive', 'expanded')
    values = [int(x[col]) for x in counts][:int(row['periods'])]
    assert sum(values) == int(row['n'])
    assert abs(slope(values) - float(row['slope'])) < 1e-10

primary = [int(x['expanded']) for x in counts]
sens = [int(x['archived']) for x in counts]
print('Primary (all verified half-years): n=%d, 2020-H2=%d, 2026-H1=%d, slopes %.4f/%.4f' % (sum(primary), primary[0], primary[-1], slope(primary), slope(primary[:-1])))
print('Sensitivity (original search dates only): n=%d, 2020-H2=%d, 2026-H1=%d, slopes %.4f/%.4f' % (sum(sens), sens[0], sens[-1], slope(sens), slope(sens[:-1])))
print('All 42 supplementary date assignments verified; no unknown half-year remains.')
