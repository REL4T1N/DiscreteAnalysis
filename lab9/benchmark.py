"""Linux: five fresh processes per point; wall time and GNU time peak RSS."""
import csv
from pathlib import Path
import platform
import statistics
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parent
raw, rows = [], []
for family in ('ring', 'chain'):
    for n in (100, 250, 500, 1000, 2000):
        if family == 'ring':
            edges = [(u, (u + step) % n,
                      step + 1000 * ((u + step) % n - u))
                     for u in range(n) for step in (1, 2)]
        else:
            edges = [(u, u + 1, -10**9) for u in range(n - 2, -1, -1)]
        data = f'{n} {len(edges)}\n' + ''.join(f'{u+1} {v+1} {w}\n' for u, v, w in edges)
        measurements = []
        for repeat in range(5):
            with tempfile.TemporaryDirectory() as directory:
                stats = Path(directory) / 'usage.txt'
                with tempfile.TemporaryFile(mode='w+') as source, tempfile.TemporaryFile(mode='w+') as output:
                    source.write(data)
                    source.seek(0)
                    start = time.perf_counter()
                    subprocess.run(['/usr/bin/time', '-f', '%M', '-o', str(stats), str(ROOT / 'main.out')],
                                   stdin=source, stdout=output, check=True)
                    elapsed = time.perf_counter() - start
                    rss = int(stats.read_text().strip())
                    # Validation is deliberately outside the timed interval.
                    output.seek(0)
                    for u in range(n):
                        actual = output.readline().split()
                        if family == 'ring':
                            expected = [str((v-u) % n + 1000 * (v-u)) for v in range(n)]
                        else:
                            expected = [str(-(v-u) * 10**9) if v >= u else 'inf' for v in range(n)]
                        assert actual == expected, (family, n, u)
                    assert not output.read().strip()
            sample = [family, n, len(edges), elapsed, rss]
            measurements.append(sample)
            raw.append([repeat + 1] + sample)
        row = [family, n, len(edges), statistics.median(x[3] for x in measurements),
               statistics.median(x[4] for x in measurements)]
        rows.append(row)
        print(row, flush=True)

for filename, header, values in (
        ('benchmark_raw.csv', ['repeat', 'family', 'n', 'm', 'seconds', 'rss_kib'], raw),
        ('benchmark_results.csv', ['family', 'n', 'm', 'seconds', 'rss_kib'], rows)):
    with (ROOT / filename).open('w', newline='') as output:
        writer = csv.writer(output)
        writer.writerow(header)
        writer.writerows(values)

names = {'ring': 'Цикл с хордами', 'chain': 'Отрицательная цепь'}
lines = [r'\begin{center}\small', r'\begin{tabular}{|l|r|r|r|r|}\hline',
         r'Граф & $n$ & $m$ & Время, с & RSS, МиБ \\ \hline']
for family, n, m, seconds, rss in rows:
    lines.append(f'{names[family]} & {n} & {m} & {seconds:.5f} & {rss/1024:.2f} ' + r'\\ \hline')
lines += [r'\end{tabular}\end{center}']
(ROOT / 'report/src/results.tex').write_text('\n'.join(lines) + '\n')
for name, index, scale, label in [('time', 3, 1, 'Время, с'), ('memory', 4, 1/1024, 'Пиковый RSS, МиБ')]:
    axis = 'loglogaxis' if name == 'time' else 'semilogxaxis'
    lines = [r'\begin{tikzpicture}', '\\begin{' + axis + '}[width=0.94\\textwidth,height=7cm,',
             'xlabel={$n$},ylabel={' + label + '},grid=both,legend pos=north west,',
             r'legend style={font=\small}' + (']' if name == 'time' else ',ymin=0,ymax=6,ytick={0,1,2,3,4,5,6}]')]
    for family in names:
        coords = ' '.join(f'({r[1]},{r[index]*scale:.9f})' for r in rows if r[0] == family)
        lines += [r'\addplot+[mark=*] coordinates {' + coords + '};',
                  r'\addlegendentry{' + names[family] + '}']
    if name == 'time':
        c = rows[4][3] / rows[4][1]**2
        lines += [r'\addplot[dashed,black] coordinates {' + f'(100,{c*100**2:.9f}) (2000,{c*2000**2:.9f})' + '};',
                  r'\addlegendentry{$cn^2$}']
    lines += ['\\end{' + axis + '}', r'\end{tikzpicture}']
    (ROOT / f'report/src/{name}_plot.tex').write_text('\n'.join(lines) + '\n')

cpu = next((line.split(':', 1)[1].strip() for line in Path('/proc/cpuinfo').read_text().splitlines()
            if line.startswith('model name')), 'unknown')
compiler = subprocess.check_output(['g++', '--version'], text=True).splitlines()[0]
(ROOT / 'benchmark_environment.txt').write_text(
    f'{platform.platform()}\n{cpu}\n{compiler}\nPython {platform.python_version()}\n'
    'g++ -std=c++17 -O2 -Wall -Wextra -Wpedantic\n'
    '5 repeats; median; wall includes process launch, input, file output\n'
    'Peak RSS: GNU time, KiB\n')
print('Wrote CSV, environment, LaTeX table and plots')
