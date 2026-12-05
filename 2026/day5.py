import re


def santa_constructor(name):
    if name == "oct":
        return lambda v: int(format(v, "o"))
    if name == "bksp":
        return lambda v: v // 10
    if name.startswith("*"):
        a = int(name[1:])
        return lambda v: v * a
    if name.startswith("/"):
        a = int(name[1:])
        return lambda v: v // a
    m = re.fullmatch(r"(\d+)->(\d+)", name)
    if m:
        a, b = m.groups()
        return lambda v: int(str(v).replace(a, b))
    if name.isdigit():
        return lambda v: int(str(v) + name)


def p1(inp, presses=3):
    funcs = [santa_constructor(b) for b in inp]
    ans = {0}
    maintenant = {0}
    for _ in range(presses):
        nxt = set()
        for v in maintenant:
            for f in funcs:
                nxt |= {f(v)}
        ans |= nxt
        maintenant = nxt
    return sum(ans)


def p2(inp, limit=9999):
    funcs = [santa_constructor(b) for b in inp]
    ans = {0}
    stack = [0]
    while stack:
        v = stack.pop()
        for f in funcs:
            w = f(v)
            if w <= limit and w not in ans:
                ans |= {w}
                stack += [w]
    return sum(ans)


def parse(line):
    return re.findall(r"\[([^\]]+)\]", line)
