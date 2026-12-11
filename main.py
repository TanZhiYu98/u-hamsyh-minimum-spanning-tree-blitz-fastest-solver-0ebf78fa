import gc
import os
import sys


def kruskal(vertices, starts, ends, weights):
    ordered = [(weight << 17) | edge for edge, weight in enumerate(weights)]
    ordered.sort()
    parent = list(range(vertices))
    size = [1] * vertices
    remaining = vertices - 1
    total = 0
    for key in ordered:
        edge = key & 131071
        left = starts[edge]
        right = ends[edge]
        while left != parent[left]:
            rootward = parent[parent[left]]
            parent[left] = rootward
            left = rootward
        while right != parent[right]:
            rootward = parent[parent[right]]
            parent[right] = rootward
            right = rootward
        if left == right:
            continue
        if size[left] < size[right]:
            left, right = right, left
        parent[right] = left
        size[left] += size[right]
        total += key >> 17
        remaining -= 1
        if remaining == 0:
            return total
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
