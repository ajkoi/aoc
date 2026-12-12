import re, sys, time
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra


def parse(path):
    t = open(path).read()
    parts = re.split(r'Room "(.)":', t)
    rooms = {}
    for n, b in zip(parts[1::2], parts[2::2]):
        bl = [x.split() for x in re.split(r"\n\s*\n", b.strip())]
        rooms[n] = (bl[0], bl[1])
    return rooms


def tables(rooms):
    names = sorted(rooms)
    idx = {c: i for i, c in enumerate(names)}
    T = np.array([[[idx[c] for c in r] for r in rooms[n][0]] for n in names], np.int32)
    S = np.array([[[c == "." for c in r] for r in rooms[n][1]] for n in names])
    return names, idx, T, S


NN = 19


def level0(rooms, names):
    h = NN // 2
    PORTS0 = [(h, 0), (h, NN - 1), (0, h), (NN - 1, h)]
    out = {}
    for n in names:
        fl = np.array([[c == "." for c in r] for r in rooms[n][1]])
        D = np.full((4, 4), np.inf)
        for a, (r0, c0) in enumerate(PORTS0):
            dist = np.full(fl.shape, -1)
            dist[r0, c0] = 0
            q = [(r0, c0)]
            for r, c in q:
                for dr, dc in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                    rr, cc = r + dr, c + dc
                    if (
                        0 <= rr < NN
                        and 0 <= cc < NN
                        and fl[rr, cc]
                        and dist[rr, cc] < 0
                    ):
                        dist[rr, cc] = dist[r, c] + 1
                        q.append((rr, cc))
            for b, (r1, c1) in enumerate(PORTS0):
                if dist[r1, c1] >= 0:
                    D[a, b] = dist[r1, c1]
        out[n] = D
    return out


INF = np.inf


def graph_of(tm, tab):
    ids = {}

    def get(key):
        v = ids.get(key)
        if v is None:
            v = ids[key] = len(ids)
        return v

    rows = []
    cols = []
    w = []
    for r in range(NN):
        for c in range(NN):
            ports, M = tab[tm[r, c]]
            n = len(ports)
            for a in range(n):
                ka = get((r, c) + ports[a])
                for b in range(n):
                    if a != b and np.isfinite(M[a, b]):
                        rows.append(ka)
                        cols.append(get((r, c) + ports[b]))
                        w.append(M[a, b])
    for r, c, s, i in list(ids):
        if s == 1 and c < NN - 1:
            k2 = (r, c + 1, 0, i)
            if k2 in ids:
                u, v = ids[(r, c, s, i)], ids[k2]
                rows += [u, v]
                cols += [v, u]
                w += [1, 1]
        if s == 3 and r < NN - 1:
            k2 = (r + 1, c, 2, i)
            if k2 in ids:
                u, v = ids[(r, c, s, i)], ids[k2]
                rows += [u, v]
                cols += [v, u]
                w += [1, 1]
    N = len(ids)
    G = csr_matrix((np.array(w, float), (rows, cols)), shape=(N, N))
    return ids, G


def border(ids):
    out = {0: [], 1: [], 2: [], 3: []}
    for (r, c, s, i), v in ids.items():
        if (
            (s == 0 and c == 0)
            or (s == 1 and c == NN - 1)
            or (s == 2 and r == 0)
            or (s == 3 and r == NN - 1)
        ):
            out[s].append(((r, c, s, i), v))
    return out


def next_level(tm_all, tab, P):
    new = []
    for t in range(len(tm_all)):
        ids, G = graph_of(tm_all[t], tab)
        bd = border(ids)
        allb = [x for s in range(4) for x in bd[s]]
        if not allb:
            new.append(([], np.zeros((0, 0))))
            continue
        src = [v for _, v in allb]
        d = dijkstra(G, directed=True, indices=src)[:, src]
        keys = []
        for (r, c, s, i), _ in allb:
            idx = r * P + i if s in (0, 1) else c * P + i
            keys.append((s, idx))
        n = len(keys)
        active = [
            a
            for a in range(n)
            if any(np.isfinite(d[a, b]) and a != b for b in range(n))
        ]
        ports = [keys[a] for a in active]
        M = d[np.ix_(active, active)] if active else np.zeros((0, 0))
        new.append((ports, M))
    return new


def root_answer(tm_root, tab):
    ids, G = graph_of(tm_root, tab)
    bd = border(ids)
    if not bd[0] or not bd[1]:
        return None
    src = [v for _, v in bd[0]]
    dst = [v for _, v in bd[1]]
    d = dijkstra(G, directed=True, indices=src, min_only=True)
    return d[dst].min()


def p1(path, NN=NN, target=8):
    rooms = parse(path)
    NN = len(rooms["T"][0])
    names, idx, T, _ = tables(rooms)
    D0 = level0(rooms, names)
    tab = []
    for n in names:
        D = D0[n]
        act = [
            s
            for s in range(4)
            if any(np.isfinite(D[s, b]) and b != s for b in range(4))
        ]
        tab.append(
            ([(s, 0) for s in act], D[np.ix_(act, act)] if act else np.zeros((0, 0)))
        )
    root = T[idx["T"]]
    P = 1
    res = []
    for n in range(target + 1):
        t0 = time.time()
        a = root_answer(root, tab)
        res.append(a)
        nports = [len(p) for p, _ in tab]
        print(
            f"n={n}: answer {None if a is None else int(a)}   (max active ports per type: {max(nports)}, {time.time() - t0:.1f}s)",
            flush=True,
        )
        if n < target:
            tab = next_level(T, tab, P)
            P *= NN
    return res
