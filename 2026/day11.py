import re
import sys

PATTERN = re.compile(
    r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$"
)


def parse(lines):
    program = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        m = PATTERN.match(line)
        if not m:
            raise ValueError(f"Can't parse: {line!r}")
        add, sub, op, y = m.groups()
        if add is not None:
            kind, x = "add", int(add)
        else:
            kind, x = "sub", int(sub)
        cond = (op, int(y)) if op else None
        program.append((kind, x, cond))
    return program


def p1(inp, acc):
    with open(inp) as f:
        program = parse(f.read().splitlines())
    for kind, x, cond in program:
        if cond:
            if cond[0] == "<" and not acc < cond[1]:
                continue
            if cond[0] == ">" and not acc > cond[1]:
                continue
        acc = acc + x if kind == "add" else x - acc
    return acc


def merge(intervals):
    intervals.sort()
    out = []
    for lo, hi in intervals:
        if out and lo <= out[-1][1] + 1:  # overlapping or adjacent -> merge
            out[-1][1] = max(hi, out[-1][1])
        else:
            out.append([lo, hi])
    return out


def clip(intervals, low=None, high=None):
    res = []
    for lo, hi in intervals:
        if low is not None and lo < low:
            lo = low
        if high is not None and hi > high:
            hi = high
        if lo <= hi:
            res.append([lo, hi])
    return res


def p2(inp, target):
    with open(inp) as f:
        program = parse(f.read().splitlines())
    cur = [[target, target]]
    for kind, x, cond in program[::-1]:
        if kind == "add":
            ran = [[lo - x, hi - x] for lo, hi in cur]
        else:
            ran = [[x - hi, x - lo] for lo, hi in cur]
        skip = []
        if cond is not None:
            op, y = cond
            if op == "<":
                ran = clip(ran, high=y - 1)
                skip = clip(cur, low=y)
            else:
                ran = clip(ran, low=y + 1)
                skip = clip(cur, high=y)
        cur = merge(ran + skip)
    return sum(hi - lo + 1 for lo, hi in cur)
