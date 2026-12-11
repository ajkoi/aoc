def bfs(grid, start):
    h, w = len(grid), len(grid[0])
    dist = {start: 0}
    queue = [start]
    i = 0
    while i < len(queue):
        r, c = queue[i]
        i += 1
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if (
                0 <= nr < h
                and 0 <= nc < w
                and grid[nr][nc] != "#"
                and (nr, nc) not in dist
            ):
                dist[(nr, nc)] = dist[(r, c)] + 1
                queue.append((nr, nc))
    return dist


def min_cost(cost):  # algorithme hongrois
    n, m = len(cost), len(cost[0])
    INF = 10**18
    u = [0 for _ in range(n + 1)]
    v = [0 for _ in range(m + 1)]
    p = [0 for _ in range(m + 1)]
    way = [0 for _ in range(m + 1)]
    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [INF] * (m + 1)
        used = [False] * (m + 1)
        while True:
            used[j0] = True
            i0, delta, j1 = p[j0], INF, 0
            for j in range(1, m + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j], way[j] = cur, j0
                    if minv[j] < delta:
                        delta, j1 = minv[j], j
            for j in range(m + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while j0:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
    return sum(cost[p[j] - 1][j - 1] for j in range(1, m + 1) if p[j])


def solve_region_p1(lines):
    robots = [
        (r, c) for r, row in enumerate(lines) for c, ch in enumerate(row) if ch == "@"
    ]
    shelters = [
        (r, c) for r, row in enumerate(lines) for c, ch in enumerate(row) if ch == "S"
    ]
    dists = [bfs(lines, s) for s in shelters]
    INF = 10**9
    cost = [[d.get(rb, INF) for d in dists] for rb in robots]
    return min_cost(cost)


def p1(inp):
    with open(inp) as f:
        text = f.read()
    total = 1
    for block in text.strip().split("\n\n"):
        v = solve_region_p1(block.split("\n"))
        print(v)
        total *= v

    return total


DIRS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


import heapq


def solve_region_p2(lines):  # w/ A*
    h, w = len(lines), len(lines[0])
    N = h * w
    walk = [lines[i // w][i % w] != "#" for i in range(N)]

    deltas = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
    tgt = {}
    for d, (dr, dc) in deltas.items():
        t = [-1] * N
        for i in range(N):
            if walk[i]:
                r, c = divmod(i, w)
                nr, nc = r + dr, c + dc
                if 0 <= nr < h and 0 <= nc < w and walk[nr * w + nc]:
                    t[i] = nr * w + nc
        tgt[d] = t
    reverse = {"U": False, "L": False, "D": True, "R": True}

    robots = tuple(i for i in range(N) if lines[i // w][i % w] == "@")
    shelters = [i for i in range(N) if lines[i // w][i % w] == "S"]

    INF = 10**9
    dist = [INF] * N
    queue = list(shelters)
    for s in shelters:
        dist[s] = 0
    i = 0
    while i < len(queue):
        p = queue[i]
        i += 1
        for d in "UDLR":
            q = tgt[d][p]
            if q >= 0 and dist[q] == INF:
                dist[q] = dist[p] + 1
                queue.append(q)

    def move(state, d):
        t = tgt[d]
        occ = set(state)
        seq = reversed(state) if reverse[d] else state
        for p in seq:
            q = t[p]
            if q >= 0 and q not in occ:
                occ.remove(p)
                occ.add(q)
        return tuple(sorted(occ))

    def heur(state):
        return max(dist[p] for p in state)

    best = {robots: 0}
    heap = [(heur(robots), 0, robots)]
    while heap:
        f, g, st = heapq.heappop(heap)
        if g > best.get(st, INF):
            continue
        if f == g:
            return g
        for d in "UDLR":
            ns = move(st, d)
            ng = g + 1
            if ng < best.get(ns, INF):
                best[ns] = ng
                heapq.heappush(heap, (ng + heur(ns), ng, ns))
    return None
