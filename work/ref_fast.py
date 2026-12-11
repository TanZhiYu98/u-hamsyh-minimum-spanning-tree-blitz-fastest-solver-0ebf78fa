"""Whole-file parsing reference with tuple Kruskal."""

import gc
import sys


def solve(data):
    values = list(map(int, data.split()))
    vertices, edges = values[:2]
    if vertices < 2:
        return 0
    if edges < vertices - 1:
        return -1

    links = sorted(zip(values[4::3], values[2::3], values[3::3]))
    leaders = list(range(vertices))
    sizes = [1] * vertices
    pending = vertices - 1
    weight = 0
    for cost, left, right in links:
        while left != leaders[left]:
            leader = leaders[leaders[left]]
            leaders[left] = leader
            left = leader
        while right != leaders[right]:
            leader = leaders[leaders[right]]
            leaders[right] = leader
            right = leader
        if left != right:
            if sizes[left] < sizes[right]:
                left, right = right, left
            leaders[right] = left
            sizes[left] += sizes[right]
            weight += cost
            pending -= 1
            if pending == 0:
                return weight
    return -1


if __name__ == '__main__':
    gc.disable()
    with open(sys.argv[1], 'rb') as source:
        answer = solve(source.read())
    with open(sys.argv[2], 'w') as target:
        target.write(f'{answer}\n')
