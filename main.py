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


def solve(data):
    numbers = list(map(int, data.split()))
    vertices, edges = numbers[:2]
    if vertices == 1:
        return 0
    if edges < vertices - 1:
        return -1
    return kruskal(vertices, numbers[2::3], numbers[3::3], numbers[4::3])


def main():
    gc.disable()
    incoming, outgoing = sys.argv[1:3] or ('/input', '/output')
    name = os.listdir(incoming)[0]
    with open(os.path.join(incoming, name), 'rb') as source:
        answer = solve(source.read())
    with open(os.path.join(outgoing, name[:-3] + '.out'), 'w') as target:
        target.write(f'{answer}\n')


if __name__ == '__main__':
    main()
