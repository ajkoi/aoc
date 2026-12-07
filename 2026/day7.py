import re

AT = re.compile(r"([A-Z]+) is at (-?\d+),(-?\d+)")
FROM = re.compile(r"([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)")
BETWEEN = re.compile(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)")


def parse(input):
    with open(input) as f:
        text = f.read()
    dic = {}
    for line in text.strip().splitlines():
        line = line.strip()
        if m := AT.fullmatch(line):
            name, x, y = m.groups()
            dic[name] = ((), int(x), int(y))
        elif m := FROM.fullmatch(line):
            name, dx, dy, base = m.groups()
            dic[name] = ((base,), int(dx), int(dy))
        elif m := BETWEEN.fullmatch(line):
            name, a, b = m.groups()
            dic[name] = ((a, b), 0, 0)
    return dic


def p1(dic, target):
    known = {}
    stack = [target]

    while stack:
        name = stack[-1]
        deps, dx, dy = dic[name]

        missing = [d for d in deps if d not in known]
        if missing:
            stack.extend(missing)
            continue

        n = len(deps) or 1
        sx = sum(known[d][0] for d in deps)
        sy = sum(known[d][1] for d in deps)
        known[name] = (sx // n + dx, sy // n + dy)
        stack.pop()

    return known[target]


P = 2**61 - 1  # a large prime: exact division without fractions


def parse2(input):
    with open(input) as f:
        text = f.read()
    out = []
    for line in text.strip().splitlines():
        words = line.split()
        name = words[0]
        numbers = [int(n) for n in re.findall(r"[+-]?\d+", line)]

        if words[2] == "at":
            terms, rhs = [(name, 1)], numbers
        elif words[2] == "between":
            terms, rhs = [(name, 2), (words[3], -1), (words[5], -1)], [0, 0]
        else:
            terms, rhs = [(name, 1), (words[-1], -1)], numbers

        row = {}
        for var, c in terms:
            row[var] = (row.get(var, 0) + c) % P
        row = {var: c for var, c in row.items() if c}
        out.append((row, rhs[0] % P, rhs[1] % P))
    return out


def pivot(row, x, y, pivots):
    """pivote de manière gaussienne pour resoudre"""
    while hits := [v for v in row if v in pivots]:
        v = min(hits, key=lambda u: pivots[u][0])
        k = row.pop(v)
        _, prow, px, py = pivots[v]
        for u, c in prow.items():
            row[u] = (row.get(u, 0) - k * c) % P
            if row[u] == 0:
                del row[u]
        x = (x - k * px) % P
        y = (y - k * py) % P
    return row, x, y


def p2(equations, target):
    pivots = {}  # v -> (order, rest, x, y), meaning v + rest = (x, y)

    for row, x, y in equations:
        row, x, y = pivot(dict(row), x, y, pivots)
        if not row:
            continue
        v = next(iter(row))
        inv = pow(row.pop(v), -1, P)
        rest = {u: c * inv % P for u, c in row.items()}
        pivots[v] = (len(pivots), rest, x * inv % P, y * inv % P)

    row, x, y = pivot({target: 1}, 0, 0, pivots)

    # reducing the bare variable leaves minus its value
    signed = lambda a: a if a <= P // 2 else a - P
    return signed(-x % P), signed(-y % P)
