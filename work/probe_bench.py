"""Compare candidate kernels in one process with CPU samples and exact checks."""

import gc
import sys
from itertools import repeat
from operator import itemgetter, lshift, or_
from pathlib import Path
from statistics import median
from time import process_time

from paired_bench import GENERATED, HIDDEN, KIT, ROOT

sys.path.insert(0, str(ROOT))
from main import kruskal, solve
from ref_fast import solve as fast_tuple


def numbers(data):
    values = list(map(int, data.split()))
    return values[0], values[1], values[2::3], values[3::3], values[4::3]


def scan(vertices, links, text_weights=False):
    parent = list(range(vertices))
    sizes = [1] * vertices
    need = vertices - 1
    total = 0
    for cost, a, b in links:
        while a != (above := parent[a]):
            parent[a] = a = parent[above]
        while b != (above := parent[b]):
            parent[b] = b = parent[above]
        if a == b:
            continue
        if sizes[a] < sizes[b]:
            a, b = b, a
        parent[b] = a
        sizes[a] += sizes[b]
        total += int(cost) if text_weights else cost
        need -= 1
        if not need:
            return total
    return -1


def indexed(vertices, left, right, cost):
    order = sorted(range(len(cost)), key=cost.__getitem__)
    parent = list(range(vertices))
    sizes = [1] * vertices
    need = vertices - 1
    total = 0
    for i in order:
        a, b = left[i], right[i]
        while a != (above := parent[a]):
            new = parent[above]
            parent[a] = a = new
        while b != (above := parent[b]):
            new = parent[above]
            parent[b] = b = new
        if a == b:
            continue
        if sizes[a] < sizes[b]:
            a, b = b, a
        parent[b] = a
        sizes[a] += sizes[b]
        total += cost[i]
        need -= 1
        if not need:
            return total
    return -1


def tuple_key(vertices, left, right, cost):
    return scan(vertices, sorted(zip(cost, left, right), key=itemgetter(0)))


def rank_by_index(vertices, left, right, cost):
    order = sorted(range(len(cost)), key=cost.__getitem__)
    parent = list(range(vertices))
    need = vertices - 1
    total = 0
    for i in order:
        a, b = left[i], right[i]
        while a != (ancestor := parent[a]):
            parent[a] = a = parent[ancestor]
        while b != (ancestor := parent[b]):
            parent[b] = b = parent[ancestor]
        if a == b:
            continue
        if a < b:
            parent[b] = a
        else:
            parent[a] = b
        total += cost[i]
        need -= 1
        if not need:
            return total
    return -1


def packed_map(vertices, left, right, cost):
    ordered = sorted(map(or_, map(lshift, cost, repeat(17)), range(len(cost))))
    return scan(vertices, ((key >> 17, left[key & 131071], right[key & 131071]) for key in ordered))


def with_parser(method):
    def run(data):
        vertices, edges, left, right, cost = numbers(data)
        if vertices == 1:
            return 0
        if edges < vertices - 1:
            return -1
        return method(vertices, left, right, cost)
    return run


def three_maps(data):
    tokens = data.split()
    vertices, edges = map(int, tokens[:2])
    if vertices == 1:
        return 0
    if edges < vertices - 1:
        return -1
    return kruskal(vertices, list(map(int, tokens[2::3])),
                   list(map(int, tokens[3::3])), list(map(int, tokens[4::3])))


def token_order(data):
    tokens = data.split()
    vertices, edges = map(int, tokens[:2])
    if vertices == 1:
        return 0
    if edges < vertices - 1:
        return -1
    rows = zip(map(bytes.zfill, tokens[4::3], repeat(19)),
               map(int, tokens[2::3]), map(int, tokens[3::3]))
    return scan(vertices, sorted(rows, key=itemgetter(0)), text_weights=True)


def isolated(vertices, left, right, cost):
    if len(set(left).union(right)) < vertices:
        return -1
    return indexed(vertices, left, right, cost)


def covered_rank(vertices, left, right, cost):
    seen = set(left)
    seen.update(right)
    if len(seen) < vertices:
        return -1
    return rank_by_index(vertices, left, right, cost)


def short_find(vertices, left, right, cost):
    order = sorted(range(len(cost)), key=cost.__getitem__)
    parent = list(range(vertices))
    remaining = vertices - 1
    total = 0
    for edge in order:
        a, b = left[edge], right[edge]
        upper = parent[a]
        while upper != (higher := parent[upper]):
            parent[a] = a = higher
            upper = parent[higher]
        lower = parent[b]
        while lower != (higher := parent[lower]):
            parent[b] = b = higher
            lower = parent[higher]
        if upper < lower:
            parent[lower] = upper
        elif lower < upper:
            parent[upper] = lower
        else:
            continue
        total += cost[edge]
        remaining -= 1
        if remaining == 0:
            return total
    return -1


def decoded(data):
    return with_parser(rank_by_index)(data.decode('ascii'))


def digit_loop(data):
    values = []
    item = 0
    for byte in data:
        if byte >= 48:
            item = item * 10 + byte - 48
        else:
            values.append(item)
            item = 0
    vertices, edges = values[:2]
    if vertices == 1:
        return 0
    if edges < vertices - 1:
        return -1
    return rank_by_index(vertices, values[2::3], values[3::3], values[4::3])


def dense(vertices, left, right, cost, select=None, relax=None):
    if len(cost) * 8 < vertices**2 or vertices > 1500:
        return rank_by_index(vertices, left, right, cost)
    infinity = 2**62
    graph = [[infinity] * vertices for _ in range(vertices)]
    for a, b, w in zip(left, right, cost):
        if a != b and w < graph[a][b]:
            graph[a][b] = graph[b][a] = w
    remaining = list(range(1, vertices))
    scores = graph[0][1:]
    total = 0
    while remaining:
        pos = min(range(len(remaining)), key=scores.__getitem__) if select is None else select(scores)
        cost = scores[pos]
        if cost == infinity:
            return -1
        total += cost
        row = graph[remaining[pos]]
        remaining[pos] = remaining[-1]
        remaining.pop()
        scores[pos] = scores[-1]
        scores.pop()
        if relax is None:
            scores = list(map(min, scores, map(row.__getitem__, remaining)))
        else:
            scores = relax(row, remaining, scores)
    return total


def minimum_position(values):
    return values.index(min(values))


def compare_row(row, vertices, distances):
    return [candidate if (candidate := row[v]) < old else old
            for v, old in zip(vertices, distances)]


def dense_select(vertices, left, right, cost):
    return dense(vertices, left, right, cost, select=minimum_position)


def dense_relax(vertices, left, right, cost):
    return dense(vertices, left, right, cost, select=minimum_position, relax=compare_row)


def main():
    gc.disable()
    variants = {'packed': solve, 'fast_tuple': fast_tuple,
                'indexed': with_parser(indexed), 'three_maps': three_maps,
                'bytes_keys': token_order, 'tuple_key': with_parser(tuple_key),
                'rank_index': with_parser(rank_by_index), 'packed_map': with_parser(packed_map),
                'isolated': with_parser(isolated), 'dense': with_parser(dense),
                'covered_rank': with_parser(covered_rank), 'short_find': with_parser(short_find),
                'decoded': decoded, 'digits': digit_loop,
                'dense_select': with_parser(dense_select), 'dense_relax': with_parser(dense_relax)}
    if len(sys.argv) > 1:
        variants = {name: variants[name] for name in sys.argv[1:]}
    names = list(variants)
    totals = dict.fromkeys(names, 0.0)
    print('Median solver CPU milliseconds (five samples)', flush=True)
    print('case', *names, flush=True)
    for inputs, refs in ((KIT / 'input', KIT / 'reference'),
                         (GENERATED / 'cases', GENERATED / 'answers')):
        for source in sorted(inputs.glob('*.in')):
            data = source.read_bytes()
            expected = int((refs / (source.stem + '.out')).read_bytes())
            samples = {name: [] for name in variants}
            for variant in variants.values():
                assert variant(data) == expected, (source, variant)
            for trial in range(5):
                offset = trial % len(names)
                for name in names[offset:] + names[:offset]:
                    start = process_time()
                    answer = variants[name](data)
                    elapsed = (process_time() - start) * 1000
                    assert answer == expected, (source, name, answer, expected)
                    samples[name].append(elapsed)
            row = {name: median(times) for name, times in samples.items()}
            if source.stem.startswith(HIDDEN):
                for name, millis in row.items():
                    totals[name] += millis
            print(source.stem, *(f'{value:.2f}' for value in row.values()), flush=True)
    print('HIDDEN8', *(f'{value:.2f}' for value in totals.values()), flush=True)


if __name__ == '__main__':
    main()
