"""THROWAWAY independent cross-check: lazy Prim with heapq over adjacency
lists plus a component count. Shares no code with ref_kruskal.py.

Usage: python3.13 xcheck_prim.py IN_PATH  -> prints the answer
"""
import heapq
import sys


def main():
    data = open(sys.argv[1], "rb").read().split()
    n, m = int(data[0]), int(data[1])
    adj = [[] for _ in range(n)]
    for i in range(m):
        u = int(data[2 + 3 * i])
        v = int(data[3 + 3 * i])
        w = int(data[4 + 3 * i])
        if u != v:
            adj[u].append((w, v))
            adj[v].append((w, u))
    done = [False] * n
    total = 0
    reached = 0
    heap = [(0, 0)]
    while heap:
        w, x = heapq.heappop(heap)
        if done[x]:
            continue  # mark on pop, never on push
        done[x] = True
        reached += 1
        total += w
        for item in adj[x]:
            if not done[item[1]]:
                heapq.heappush(heap, item)
    print(total if reached == n else -1)


main()
