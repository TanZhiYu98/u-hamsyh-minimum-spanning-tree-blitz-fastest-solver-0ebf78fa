import gc
import os
import sys


def kruskal(vertices, starts, ends, weights):
    order = sorted(range(len(weights)), key=weights.__getitem__)
    representative = list(range(vertices))
    joins_left = vertices - 1
    tree_weight = 0
    for edge in order:
        u = starts[edge]
        v = ends[edge]
        while (previous := representative[u]) != u:
            representative[u] = u = representative[previous]
        while (previous := representative[v]) != v:
            representative[v] = v = representative[previous]
        if u == v:
            continue
        if u > v:
            representative[u] = v
        else:
            representative[v] = u
        tree_weight += weights[edge]
        joins_left -= 1
        if joins_left == 0:
            return tree_weight
    return -1


def dense_prim(vertices, starts, ends, weights):
    missing = 1 << 62
    rows = [[missing] * vertices for _ in range(vertices)]
    for u, v, weight in zip(starts, ends, weights):
        from_u = rows[u]
        if u != v and weight < from_u[v]:
            from_u[v] = weight
            rows[v][u] = weight

    pending = list(range(1, vertices))
    best = rows[0][1:]
    total = 0
    while pending:
        pick = min(range(len(best)), key=best.__getitem__)
        connection = best[pick]
        if connection == missing:
            return -1
        total += connection
        next_row = rows[pending[pick]]
        pending[pick] = pending[-1]
        best[pick] = best[-1]
        pending.pop()
        best.pop()
        best = list(map(min, best, map(next_row.__getitem__, pending)))
    return total


def solve(data):
    numbers = list(map(int, data.split()))
    vertices, edges = numbers[:2]
    if vertices == 1:
        return 0
    if edges < vertices - 1:
        return -1
    starts, ends, weights = numbers[2::3], numbers[3::3], numbers[4::3]
    if vertices <= 1500 and vertices * vertices <= 8 * edges:
        return dense_prim(vertices, starts, ends, weights)

    endpoints = set(starts)
    endpoints.update(ends)
    if len(endpoints) < vertices:
        return -1
    return kruskal(vertices, starts, ends, weights)


def main():
    gc.disable()
    incoming, outgoing = sys.argv[1:3] or (
        os.environ.get('MAKEFUN_INPUT_DIR', '/input'),
        os.environ.get('MAKEFUN_OUTPUT_DIR', '/output'),
    )
    name = os.listdir(incoming)[0]
    with open(os.path.join(incoming, name), 'rb') as source:
        answer = solve(source.read())
    with open(os.path.join(outgoing, name[:-3] + '.out'), 'w') as target:
        target.write(f'{answer}\n')


if __name__ == '__main__':
    main()
    os._exit(0)
