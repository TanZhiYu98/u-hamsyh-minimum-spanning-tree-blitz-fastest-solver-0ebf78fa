"""Compare fresh Python processes in rotating order on the same case."""

import os
import shutil
import sys
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

from bench import run_once


ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT.parent / 'kit' / 'examples'
GENERATED = ROOT / 'work'
HIDDEN = ('s2a-', 's3-', 's4a-', 's4b-', 's5a-', 's5b-', 's5c-', 's5d-')


def run(specs):
    variants = [spec.split(':', 2) for spec in specs]
    with TemporaryDirectory(prefix='mst-paired-') as directory:
        scratch = Path(directory)
        source_dir = scratch / 'in'
        output_dir = scratch / 'out'
        source_dir.mkdir()
        output_dir.mkdir()
        control = [run_once([sys.executable, '-c', '']) for _ in range(9)]
        base = median(cpu for _, cpu, _ in control)
        print(f'null wall={median(w for w, _, _ in control):.2f} cpu={base:.2f}', flush=True)
        names = [name for name, _, _ in variants]
        totals = dict.fromkeys(names, 0.0)
        print('case variant wall_med wall_max cpu_med cpu_net spread_cpu (ms)', flush=True)
        for inputs, answers in ((KIT / 'input', KIT / 'reference'),
                                (GENERATED / 'cases', GENERATED / 'answers')):
            for original in sorted(inputs.glob('*.in')):
                source = source_dir / original.name
                output = output_dir / (source.stem + '.out')
                expected = (answers / output.name).read_bytes()
                shutil.copyfile(original, source)
                readings = {name: [] for name in names}
                for repeat in range(5):
                    offset = repeat % len(variants)
                    for name, mode, script in variants[offset:] + variants[:offset]:
                        args = (source_dir, output_dir) if mode == 'dir' else (source, output)
                        wall, cpu, status = run_once([sys.executable, script, *args])
                        assert status == 0 and output.read_bytes() == expected, (original, name, status)
                        output.unlink()
                        readings[name].append((wall, cpu))
                source.unlink()
                for name, runs in readings.items():
                    walls, cpus = zip(*runs)
                    net = max(0, median(cpus) - base)
                    if source.stem.startswith(HIDDEN):
                        totals[name] += net
                    print(f'{source.stem} {name} {median(walls):.2f} {max(walls):.2f} '
                          f'{median(cpus):.2f} {net:.2f} {min(cpus):.2f}–{max(cpus):.2f}', flush=True)
        print('HIDDEN8', ' '.join(f'{name}={net:.2f}' for name, net in totals.items()), flush=True)


if __name__ == '__main__':
    run(sys.argv[1:])
