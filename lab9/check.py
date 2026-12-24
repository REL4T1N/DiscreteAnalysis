"""Black-box checks against an independent Floyd–Warshall oracle."""
from pathlib import Path
import random
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PROGRAM = str(Path(sys.argv[1]).resolve()) if len(sys.argv) > 1 else str(ROOT / 'main.out')


def run(n, edges):
    data = f'{n} {len(edges)}\n' + ''.join(f'{u+1} {v+1} {w}\n' for u, v, w in edges)
    return subprocess.check_output([PROGRAM], input=data, text=True, timeout=10).split()


def oracle(n, edges):
    d = [[None] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for u, v, w in edges:
        d[u][v] = w
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if d[i][k] is not None and d[k][j] is not None:
                    candidate = d[i][k] + d[k][j]
                    if d[i][j] is None or candidate < d[i][j]:
                        d[i][j] = candidate
    if any(d[i][i] < 0 for i in range(n)):
        return ['Negative', 'cycle']
    return [str(x) if x is not None else 'inf' for row in d for x in row]


def check(n, edges, expected=None):
    actual = run(n, edges)
    expected = oracle(n, edges) if expected is None else expected.split()
    assert actual == expected, (n, edges, expected, actual)


# These catch a wrong correction sign, unreachable handling and incorrect cycle detection.
check(5, [(0, 1, -1), (1, 2, 2), (0, 3, -5), (2, 0, 1)],
      '0 -1 1 -5 inf 3 0 2 -2 inf 1 0 0 -4 inf inf inf inf 0 inf inf inf inf inf 0')
check(2, [(0, 1, 7)], '0 7 inf 0')
check(4, [(0, 1, 2), (2, 3, -2), (3, 2, 1)], 'Negative cycle')
check(3, [(0, 1, -5), (1, 2, 2), (2, 0, 3)])
check(4, [(0, 1, 10**9), (1, 2, 10**9), (2, 3, 10**9)])
check(4, [(2, 3, -10**9), (1, 2, -10**9), (0, 1, -10**9)])
check(4, [(0, 1, 10), (0, 2, 1), (2, 1, 1), (1, 3, 1), (2, 3, 20)])
check(1, [], '0')  # Natural singleton boundary (m=0 is outside the stated input range).
check(2, [(0, 1, -1), (1, 0, -1)], 'Negative cycle')

rng = random.Random(20261211)
for case in range(400):
    n = rng.randint(2, 9)
    pairs = [(u, v) for u in range(n) for v in range(n) if u != v]
    rng.shuffle(pairs)
    pairs = pairs[:rng.randint(1, len(pairs))]
    if case % 2:
        # Nonnegative reduced costs guarantee no negative cycle; original costs may be negative.
        h = [rng.randint(-10**9, 10**9) for _ in range(n)]
        edges = [(u, v, rng.randint(0, 20) - h[u] + h[v]) for u, v in pairs]
        # Keep the generated input inside the problem's weight range.
        edges = [(u, v, w) for u, v, w in edges if abs(w) <= 10**9]
        if not edges:
            edges = [(0, 1, 0)]
    else:
        edges = [(u, v, rng.randint(-20, 20)) for u, v in pairs]
    check(n, edges)

# n=2000: reversed edge order requires all n-1 Bellman–Ford relaxation passes.
n = 2000
edges = [(i, i + 1, -10**9) for i in range(n - 2, -1, -1)]
answer = run(n, edges)
assert len(answer) == n * n
for i in range(n):
    for j in range(n):
        expected = str(-(j - i) * 10**9) if j >= i else 'inf'
        assert answer[i * n + j] == expected, (i, j)
print('OK: 409 small cases and the n=2000 negative chain')
