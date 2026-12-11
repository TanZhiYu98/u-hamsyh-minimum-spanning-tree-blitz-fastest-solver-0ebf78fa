"""Run the entry on files and compare exact answers with two references."""

import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = Path(__file__).resolve().parent
KIT = ROOT.parent / 'kit' / 'examples'
sys.path.insert(0, str(ROOT))


class EntryTests(unittest.TestCase):
    def check_files(self, inputs, answers):
        with tempfile.TemporaryDirectory() as tmp:
            incoming, outgoing = Path(tmp) / 'in', Path(tmp) / 'out'
            incoming.mkdir()
            outgoing.mkdir()
            for original in sorted(inputs.glob('*.in')):
                with self.subTest(case=original.name):
                    case = incoming / original.name
                    output = outgoing / (original.stem + '.out')
                    expected = (answers / output.name).read_bytes()
                    shutil.copyfile(original, case)
                    for _ in range(2):
                        subprocess.run([sys.executable, ROOT / 'main.py', incoming, outgoing],
                                       stdin=subprocess.DEVNULL, check=True)
                        self.assertEqual(output.read_bytes(), expected)
                        output.unlink()
                    case.unlink()

    def test_examples(self):
        self.check_files(KIT / 'input', KIT / 'reference')

    def test_generated(self):
        self.check_files(WORK / 'cases', WORK / 'answers')

    def test_exact_edge_cases(self):
        from main import solve

        maximum = 2**62 - 1
        odd = 2**53 + 1
        cases = (
            (b'1 0\n', 0),
            (b'3 0\n', -1),
            (b'3 3\n0 0 3\n0 0 0\n1 1 6\n', -1),
            (f'1 1\n0 0 {maximum}\n'.encode(), 0),
            (b'3 4\n0 1 11\n1 0 2\n0 1 2\n2 1 0\n', 2),
            (f'4 3\n0 1 {maximum}\n1 2 {maximum}\n2 3 {odd}\n'.encode(), 2*maximum + odd),
            (b'4 4\n0 1 11\n1 2 3\n0 2 5\n2 3 17\n', 25),
        )
        for data, expected in cases:
            with self.subTest(graph=data):
                self.assertEqual(solve(data), expected)

    def test_seeded_fuzz(self):
        from main import solve

        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'graph.in'
            output = Path(tmp) / 'ref.out'
            for seed in range(320):
                rng = random.Random(seed)
                shape = seed % 8
                vertices = rng.randint(4, 35) if shape != 6 else 1
                ceiling = vertices - (shape == 3)
                counts = (vertices * 2, vertices**2 // 2, vertices * 4,
                          vertices * 3, vertices * 3, vertices * 4, rng.randrange(8), 0)
                edges = []
                for index in range(counts[shape]):
                    left, right = rng.randrange(ceiling), rng.randrange(ceiling)
                    if shape == 4 and index % 2 == 0:
                        right = left
                    if shape == 5 and index % 2:
                        right, left, _ = edges[-1]
                    cost = rng.randrange(4) if shape == 2 else rng.randrange(2**62)
                    edges.append((left, right, cost))
                data = (f'{vertices} {len(edges)}\n' + ''.join(
                    f'{left} {right} {cost}\n' for left, right, cost in edges)).encode()
                source.write_bytes(data)
                subprocess.run([sys.executable, WORK / 'ref_kruskal.py', source, output], check=True)
                prim = subprocess.check_output([sys.executable, WORK / 'xcheck_prim.py', source])
                with self.subTest(seed=seed):
                    self.assertEqual(f'{solve(data)}\n'.encode(), output.read_bytes())
                    self.assertEqual(output.read_bytes(), prim)

    def test_paths_agree(self):
        from main import dense_prim, kruskal

        cases = [
            (b'4 5\n0 0 0\n0 1 4\n0 1 2\n2 3 1\n3 3 0\n', -1),
            (b'4 6\n0 2 9\n0 2 3\n1 2 1\n3 3 0\n0 1 6\n2 3 0\n', 4),
        ]
        name = 's2a-dense-k447'
        source = WORK / 'cases' / (name + '.in')
        answer = WORK / 'answers' / (name + '.out')
        cases.append((source.read_bytes(), int(answer.read_bytes())))
        for data, expected in cases:
            values = list(map(int, data.split()))
            args = values[0], values[2::3], values[3::3], values[4::3]
            with self.subTest(vertices=values[0], edges=values[1]):
                self.assertEqual(dense_prim(*args), expected)
                self.assertEqual(kruskal(*args), expected)

    def test_long_descending_root_chain(self):
        from main import kruskal

        vertices = 50_000
        starts = list(range(vertices - 2, 0, -1))
        ends = [vertex + 1 for vertex in starts]
        distances = list(range(len(starts)))
        edge_count = len(distances)
        starts.extend((vertices - 1, 0))
        ends.extend((1, 1))
        distances.extend((edge_count, edge_count + 1))
        self.assertEqual(kruskal(vertices, starts, ends, distances),
                         sum(range(edge_count)) + edge_count + 1)


if __name__ == '__main__':
    unittest.main()
