import sys

S = {"|": "UD", "-": "LR", "F": "DR", "7": "DL", "L": "UR", "J": "UL"}
COST = dict(zip(S, (2, 3, 5, 7, 11, 13)))
D = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
OPP = dict(zip("UDLR", "DURL"))


def parse(inp):
    return {
        (r, c): set(S) if ch == "." else {ch}
        for r, line in enumerate(inp.split())
        for c, ch in enumerate(line)
    }


def near(p, cand):
    return [q for dr, dc in D.values() if (q := (p[0] + dr, p[1] + dc)) in cand]


def propagate(cand, todo):
    """Drop shapes that no neighbour can support. False = contradiction."""

    def ok(p, s):
        return all(
            any(
                (OPP[d] in S.get(t, "")) == (d in S.get(s, ""))
                for t in cand.get((p[0] + dr, p[1] + dc), {"#"})
            )
            for d, (dr, dc) in D.items()
        )

    while todo:
        p = todo.pop()
        keep = {s for s in cand[p] if ok(p, s)}
        if keep != cand[p]:
            if not keep:
                return False
            cand[p] = keep
            todo += near(p, cand)
    return True


def score(cand):
    return sum(
        COST[s] * (1 + r + 1000 * c)
        for (r, c), cs in cand.items()
        if len(cs) == 1
        for s in cs
        if s in COST
    )


def closed_loop(cand):
    par = {p: p for p, cs in cand.items() if "#" not in cs}
    size = dict.fromkeys(par, 1)

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    for p, cs in cand.items():
        if len(cs) == 1 and "#" not in cs:
            (s,) = cs
            for d in S[s]:
                if d in "DR":
                    a, b = find(p), find((p[0] + D[d][0], p[1] + D[d][1]))
                    if a == b:
                        return size[a] == len(par)
                    par[a] = b
                    size[b] += size[a]


def search(cand):
    r = closed_loop(cand)
    if r is not None:
        return cand if r else None
    p = next((p for p, cs in cand.items() if len(cs) > 1), None)
    for s in cand[p] if p else ():
        nxt = {q: set(cs) for q, cs in cand.items()}
        nxt[p] = {s}
        if propagate(nxt, near(p, nxt)) and (res := search(nxt)):
            return res


def p1(text):
    cand = parse(text)
    propagate(cand, list(cand))
    return score(cand)


sys.setrecursionlimit(1_000_000)

# direction indices: 0=Up 1=Down 2=Left 3=Right
DR = [-1, 1, 0, 0]
DC = [0, 0, -1, 1]
OPP = [1, 0, 3, 2]
SHAPES = {
    "|": (0, 1),
    "-": (2, 3),
    "F": (1, 3),
    "7": (1, 2),
    "L": (0, 3),
    "J": (0, 2),
}
BY_DIRS = {frozenset(v): k for k, v in SHAPES.items()}
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def p2(text):
    grid = [line.strip() for line in text.strip().splitlines()]
    H, W = len(grid), len(grid[0])
    N = H * W
    free = [grid[i // W][i % W] != "#" for i in range(N)]
    total_cells = sum(free)

    def neighbour(cell, d):
        r, c = divmod(cell, W)
        r += DR[d]
        c += DC[d]
        if 0 <= r < H and 0 <= c < W:
            return r * W + c
        return -1

    def set_edge(e, cell, d, val, queue):
        """Set one side of a tile (and the matching side of its neighbour)."""
        i = cell * 4 + d
        if e[i] != -1:
            return e[i] == val
        e[i] = val
        queue.append(cell)
        n = neighbour(cell, d)
        if n == -1:
            return val == 0  # nothing exists outside the board
        j = n * 4 + OPP[d]
        if e[j] != -1 and e[j] != val:
            return False
        e[j] = val
        queue.append(n)
        return True

    def propagate(e, queue):
        """Apply the 'exactly two connections per tile' rule until stable."""
        while queue:
            cell = queue.pop()
            if not free[cell]:
                continue
            ones = unknown = 0
            for d in range(4):
                v = e[cell * 4 + d]
                if v == 1:
                    ones += 1
                elif v == -1:
                    unknown += 1
            if ones > 2 or ones + unknown < 2:
                return False
            if unknown:
                if ones == 2:
                    forced = 0
                elif ones + unknown == 2:
                    forced = 1
                else:
                    continue
                for d in range(4):
                    if e[cell * 4 + d] == -1 and not set_edge(
                        e, cell, d, forced, queue
                    ):
                        return False
        return True

    def initial_state():
        e = [-1] * (N * 4)
        queue = []
        for cell in range(N):
            ch = grid[cell // W][cell % W]
            if ch == "#":
                for d in range(4):
                    if not set_edge(e, cell, d, 0, queue):
                        return None
            elif ch in SHAPES:
                for d in range(4):
                    if not set_edge(e, cell, d, 1 if d in SHAPES[ch] else 0, queue):
                        return None
            else:
                for d in range(4):
                    if neighbour(cell, d) == -1 and not set_edge(e, cell, d, 0, queue):
                        return None
        queue.extend(range(N))
        return e if propagate(e, queue) else None

    def loop_state(e):
        """Union-find over fixed edges -> 'bad', 'done' or 'ok'."""
        parent = list(range(N))
        size = [1] * N

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for cell in range(N):
            for d in (1, 3):  # each edge once: Down / Right
                if e[cell * 4 + d] == 1:
                    a, b = find(cell), find(neighbour(cell, d))
                    if a == b:
                        # closed a loop: only legal if it covers every trace
                        return "done" if size[a] == total_cells else "bad"
                    if size[a] < size[b]:
                        a, b = b, a
                    parent[b] = a
                    size[a] += size[b]
        return "ok"

    def search(e):
        state = loop_state(e)
        if state == "bad":
            return None
        if state == "done":
            return e
        # pick an unknown edge, preferring the open end of a partial path
        pick = None
        for cell in range(N):
            if not free[cell]:
                continue
            ones = sum(1 for d in range(4) if e[cell * 4 + d] == 1)
            for d in range(4):
                if e[cell * 4 + d] == -1:
                    if ones == 1:
                        pick = (cell, d)
                        break
                    if pick is None:
                        pick = (cell, d)
            if pick and ones == 1:
                break
        if pick is None:
            return None
        cell, d = pick
        for val in (1, 0):
            e2 = e[:]
            queue = []
            if set_edge(e2, cell, d, val, queue) and propagate(e2, queue):
                result = search(e2)
                if result is not None:
                    return result
        return None

    e = initial_state()
    if e is not None:
        e = search(e)
    if e is None:
        raise SystemExit("no solution")

    board, total = [], 0
    for r in range(H):
        row = ""
        for c in range(W):
            cell = r * W + c
            if not free[cell]:
                row += "#"
                continue
            dirs = frozenset(d for d in range(4) if e[cell * 4 + d] == 1)
            ch = BY_DIRS[dirs]
            row += ch
            total += COST[ch] * (1 + r + 1000 * c)
        board.append(row)
    return total


if __name__ == "__main__":
    text = open(sys.argv[1]).read()
    print(p1(text))
    print(p2(text))
