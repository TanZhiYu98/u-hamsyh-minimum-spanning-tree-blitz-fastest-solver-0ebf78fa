"""THROWAWAY reference probe: plain Kruskal (tuple sort + union-find by size,
path halving). Never part of the entry. Mirrors the house reference's
description in RULES.txt: "a plain Python 3.13 Kruskal (sort the edges by
weight, union-find)".

Usage: python3.13 ref_kruskal.py IN_PATH OUT_PATH
"""
import sys


def main():
    src, dst = sys.argv[1], sys.argv[2]
    with open(src) as f:
        n, m = map(int, f.readline().split())
        edges = []
        for _ in range(m):
            u, v, w = f.readline().split()
            edges.append((int(w), int(u), int(v)))
    edges.sort()
    parent = list(range(n))
    size = [1] * n

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    total = 0
    joined = 0
    for w, u, v in edges:
        a, b = find(u), find(v)
        if a != b:
            if size[a] < size[b]:
                a, b = b, a
            parent[b] = a
            size[a] += size[b]
            total += w
            joined += 1
            if joined == n - 1:
                break
    ans = total if joined == n - 1 else -1
    with open(dst, "w") as f:
        f.write(f"{ans}\n")


main()
