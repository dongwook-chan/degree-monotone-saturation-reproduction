"""Independent permutation certificates. Run with Python 3.10+."""
import csv
import re
import sys
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path

if not __debug__:
    raise SystemExit("Enable assertions.")
root = Path(__file__).resolve().parent
source = (root / "paper.tex").read_text(encoding="utf-8")
blocks = dict(re.findall(r"\\blockrow\{\$(.)\$\}\{\\texttt\{([^}]+)\}\}", source))
assert set(blocks) == set("FQTRKJ")
writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow(["graph", "insert", "path", "degrees", "uses_insertion"])


def classify(vertices, edges):
    """A potential path is missing zero or one edge before insertion."""
    universe = set(combinations(vertices, 2))
    missing = universe - edges
    degree = Counter(v for uv in edges for v in uv)
    witnesses = {}
    for p in permutations(vertices, 5):
        if p[0] > p[-1]:  # check both orientations by degree comparisons below
            continue
        required = None
        for u, v in zip(p, p[1:]):
            edge = (u, v) if u < v else (v, u)
            if edge in missing:
                if required is not None:
                    break
                required = edge
        else:
            trials = [required] if required else [None, *sorted(missing)]
            for addition in trials:
                if addition in witnesses:
                    continue
                seq = [degree[v] + (v in (addition or ())) for v in p]
                if seq == sorted(seq):
                    path = p
                elif seq == sorted(seq, reverse=True):
                    path, seq = p[::-1], seq[::-1]
                else:
                    continue
                witnesses[addition] = (path, seq, int(required is not None))
    return missing, witnesses


for name, base in blocks.items():
    for extra in (False, True):
        graph = name + "+F" * extra
        spec = base
        if extra:
            f = blocks["F"]
            spec += " " + (f.translate(str.maketrans("abcdef", "ghijkl")) if name == "F" else f)
        edges = {tuple(sorted(pair)) for pair in spec.split()}
        vertices = sorted(set().union(*edges))
        missing, found = classify(vertices, edges)
        assert None not in found
        failures = sorted("".join(e) for e in missing - found.keys())
        assert failures == (["3a", "3d", "4a", "4d"] if graph == "R+F" else [])
        for e in sorted(missing):
            if e not in found:
                writer.writerow([graph, "".join(e), "NONE", "", ""])
                continue
            p, seq, used = found[e]
            updated = edges | {e}
            assert len(set(p)) == 5
            assert all(tuple(sorted(pair)) in updated for pair in zip(p, p[1:]))
            assert [sum(v in pair for pair in updated) for v in p] == seq == sorted(seq)
            writer.writerow([graph, "".join(e), "".join(p), " ".join(map(str, seq)), used])
        print(graph, len(vertices), len(edges), len(missing), failures, file=sys.stderr)

for n in range(1, 6):
    pairs = list(combinations(range(n), 2))
    counts = Counter()
    for mask in range(1 << len(pairs)):
        edges = {e for j, e in enumerate(pairs) if mask & (1 << j)}
        missing, found = classify(range(n), edges)
        if missing == found.keys():
            counts[len(edges)] += 1
    assert counts == {(0, 1, 3, 6, 9)[n-1]: 10 if n == 5 else 1}
    print("small", n, 1 << len(pairs), min(counts), sum(counts.values()), file=sys.stderr)
