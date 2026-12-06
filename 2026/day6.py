def parse(file):
    with open(file) as f:
        t = f.read()
    graph = {}
    for line in t.strip().splitlines():
        a, rest = line.split("-")
        a = int(a)
        for b in map(int, rest.split(",")):
            graph.setdefault(a, set()).add(b)
            graph.setdefault(b, set()).add(a)
    return graph


def dist_node(graph, start):
    """w/ bfs"""
    dist = {start: 0}
    queue = [start]
    i = 0
    while i < len(queue):
        u = queue[i]
        i += 1
        for v in graph[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                queue.append(v)
    return dist


def p1(graph):
    corners = [n for n, nb in graph.items() if len(nb) == 2]
    dists = [dist_node(graph, c) for c in corners]
    return min(graph, key=lambda n: max(d[n] for d in dists))


def local_coords(graph):
    m = round(len(graph) ** 0.5) - 1
    corners = [k for k, nb in graph.items() if len(nb) == 2]

    A = corners[0]
    dA = dist_node(graph, A)

    # coins adjacents à A
    B, C = [c for c in corners if dA[c] == m]
    dB = dist_node(graph, B)
    dC = dist_node(graph, C)

    return {k: ((dA[k] - dB[k] + m) // 2, (dA[k] - dC[k] + m) // 2) for k in graph}


def swap_fun():
    result = []
    for sx in (1, -1):
        for sy in (1, -1):
            result.append(lambda x, y, sx=sx, sy=sy: (sx * y, sy * x))
            result.append(lambda x, y, sx=sx, sy=sy: (sx * x, sy * y))
    return result


def p2(graph, targets, query):
    coords = local_coords(graph)
    for f in swap_fun():
        x1, y1 = f(*coords[1])
        # car les coordonnées swappés ne réaterissent pas au même endroit
        tx = targets[1][0] - x1
        ty = targets[1][1] - y1

        def place(k, f, tx, ty):
            x, y = f(*coords[k])
            return (x + tx, y + ty)

        if all(place(k, f, tx, ty) == targets[k] for k in targets):
            print(tx, ty)
            return place(query, f, tx, ty)
