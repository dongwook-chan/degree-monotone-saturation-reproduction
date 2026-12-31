"""Exact finite checks for the manuscript. Python 3.10+, standard library."""
import re
from pathlib import Path
from itertools import combinations, combinations_with_replacement as multisets

BLOCKS = {
    "F": "ab bc cd de ef fa ad",
    "Q": "01 02 03 04 12 15 53 26 64 37 74",
    "T": "01 12 20 34 45 53 06 63 17 74 28 85",
    "R": "03 34 40 01 02 15 56 62 17 78 82",
    "K": "01 02 03 12 13 23",
    "J": "01 02 03 04 15 25 16 26 37 78 84 39 9x x4",
}


def formulas(source):
    """Compare two controlled LaTeX statements, rejecting unsupported syntax."""
    text = " ".join(source.split())

    def section(start, end):
        if text.count(start) != 1:
            raise SystemExit(f"Expected one manuscript section starting with {start}")
        body, marker, _ = text.split(start)[1].partition(end)
        if not marker:
            raise SystemExit(f"Missing manuscript delimiter {end}")
        return body.strip()

    abstract = section(r"\textbf{Abstract.}", r"\noindent\textbf{Keywords.}")
    theorem = section(r"\begin{theorem}\label{main}", r"\end{theorem}")
    claim = re.fullmatch(
        r"[^$]*?Let \$h\(n,5\)\$ be the minimum number of edges "
        r"in an \$n\$-vertex graph with no such five-vertex path in which every "
        r"edge insertion creates one\. For \$n\\ge 6\$ "
        r"we recover that \$h\(n,5\)\$ equals "
        r"\$\\ceil\{7n/6\}\$ if \$n\\equiv ([0-5](?:,[0-5])*)\\pmod\{6\}\$"
        r" or \$n=(\d+)\$, and \$\\ceil\{7n/6\}\+1\$ otherwise\. "
        r"[^$]+the identity \$h\(n\+6,5\)=h\(n,5\)\+7\$ holds for all "
        r"\$n\\ge(\d+)\$ and fails at \$n=(\d+)\$\. Computation checks [^$]+", abstract)
    if not claim:
        raise SystemExit("Unrecognized abstract syntax in paper.tex")
    residues = set(map(int, (claim[1] or "0").split(",")))
    special, start, failure = map(int, claim.groups()[1:])
    result = re.fullmatch(
        r"For \$1\\le n\\le5\$ the values of \$\\hh\$ in order are "
        r"\$(\d+(?:,\d+){4})\$\. For \$t\\ge1\$, the values of "
        r"\$h\(6t\+i,5\)-7t\$ for \$i=0,1,\\ldots,5\$ are respectively "
        r"\$(\d+(?:,\d+){5})\$, with the single exception \$h\((\d+),5\)=(\d+)\$\.",
        theorem)
    if not result:
        raise SystemExit("Unrecognized Theorem 1 syntax in paper.tex")
    initial, offsets = [list(map(int, field.split(","))) for field in result.groups()[:2]]
    exception, value = map(int, result.groups()[2:])

    def h(n):
        if n < 6:
            return initial[n-1]
        t, i = divmod(n, 6)
        return value if n == exception else 7*t + offsets[i]

    # Both regular formulas increase by seven per period. Two periods
    # cover every regular class even if one representative is exceptional.
    errors = []
    for n in sorted(set(range(6, 18)) | {exception, special}):
        predicted = (7*n + 5)//6 + int(n % 6 not in residues and n != special)
        if predicted != h(n):
            errors.append(f"n={n}: abstract={predicted}, theorem={h(n)}")
    if errors:
        raise SystemExit("Abstract/Theorem 1 mismatch\n" + "\n".join(errors))
    if special != exception or exception < 6 or h(exception) == (
            7*(exception//6) + offsets[exception % 6]):
        raise SystemExit("Inconsistent exceptional order")
    last = max(n for n in range(1, exception+1) if h(n+6) != h(n)+7)
    if (start, failure) != (last+1, last):
        raise SystemExit("Abstract translation threshold disagrees with Theorem 1")
    # Independently recover the four regular upper bounds from the edge lists.
    def size(block):
        spec = BLOCKS[block]
        return len(set(spec.replace(" ", ""))), len(spec.split())

    order, edges = size("F")
    if (order, edges) != (6, 7) or size("R") != (exception, value):
        raise SystemExit("Block F or R disagrees with Theorem 1")
    rows = re.findall(
        r"\\valuerow\{\$6t\+(\d)\$\}\{\$([A-Z])\+(t|\(t-1\))F\$\}\{\$7t\+(\d+)\$\}",
        text)
    if [int(i) for i, *_ in rows] != list(range(2, 6)):
        raise SystemExit("Unrecognized construction table in paper.tex")
    for i, block, copies, offset in rows:
        count = int(copies == "t")
        v, e = size(block)
        if ((v + order*count, e + edges*count) != (6 + int(i), 7 + int(offset))
                or int(offset) != offsets[int(i)]):
            raise SystemExit(f"Construction row {i} disagrees with blocks or Theorem 1")
    print("equality residues", sorted(residues), "exception", special, "threshold", start)
    print("agreement", *(f"h({n},5)={h(n)}" for n in range(6, 18)))
    return initial


def has_path(n, edges):
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    degree = list(map(len, adj))
    paths = [(i,) for i in range(n)]
    for _ in range(4):
        paths = [p + (v,) for p in paths for v in adj[p[-1]]
                 if v not in p and degree[p[-1]] <= degree[v]]
    return bool(paths)


def saturated(n, edges):
    return not has_path(n, edges) and all(
        has_path(n, edges | {e}) for e in combinations(range(n), 2) if e not in edges)


def blocks(source):
    rows = re.findall(r"\\blockrow\{\$(\w)\$\}\{\\texttt\{([^}]+)\}\}", source)
    assert rows == list(BLOCKS.items())
    second = BLOCKS["F"].translate(str.maketrans("abcdef", "ghijkl"))
    expected = [(8, 52), (17, 73), (24, 86), (25, 87), (0, 32), (41, 115)]
    for (name, base), totals in zip(BLOCKS.items(), expected, strict=True):
        for more, count in enumerate(totals):
            spec = base
            if more:
                spec += " " + (second if name == "F" else BLOCKS["F"])
            labels = sorted(set(spec.replace(" ", "")))
            n = len(labels)
            edges = {tuple(sorted(map(labels.index, pair))) for pair in spec.split()}
            assert not has_path(n, edges)
            missing = set(combinations(range(n), 2)) - edges
            failed = sorted(labels[u] + labels[v] for u, v in missing
                            if not has_path(n, edges | {(u, v)}))
            assert len(missing) == count
            assert failed == (["3a", "3d", "4a", "4d"] if name == "R" and more else [])
            row = next(line for line in source.splitlines()
                       if line.startswith(r"\testrow{$" + name + "$}"))
            cells = re.findall(r"\{([^}]+)\}", row)
            if not more:
                assert cells[1:3] == [str(n), str(len(edges))]
            assert cells[3+more] == f"${count-len(failed)}/{count}$"
            print(name + "+F" * more, n, len(edges), count, failed)


def small(initial):
    for n, target in enumerate(initial, 1):
        pairs = list(combinations(range(n), 2))
        sizes = [k for k in range(len(pairs) + 1) for edges in combinations(pairs, k)
                 if saturated(n, set(edges))]
        assert min(sizes) == target
        assert len(sizes) == (10 if n == 5 else 1)
        print("small", n, 2**len(pairs), min(sizes), len(sizes))


def candidates(n):
    # e=n+2. Fix the high vertices first and the possible leaf last.
    for leaf in (0, 1):
        for b in range(1, 5):
            pairs = list(combinations(range(b), 2))
            for m in range(len(pairs) + 1):
                r = 4 + 3*b + leaf - 2*m - n
                p = 2 + b - m - r
                if min(r, p) < 0:
                    continue
                for high in combinations(pairs, m):
                    isolated = b - len(set().union(*high))
                    for single in multisets(pairs, r):
                        ends = list(multisets(range(b), 2))
                        if leaf:
                            ends = [e for e in ends if 0 not in e]
                        for double in multisets(ends, p):
                            edges = set(high)
                            if leaf:
                                edges.add((0, n-1))
                            i = b
                            for u, v in single:
                                edges.update([(u, i), (v, i)])
                                i += 1
                            for u, v in double:
                                edges.update([(u, i), (i, i+1), (v, i+1)])
                                i += 2
                            assert i == n-leaf and len(edges) == n+2
                            deg = [sum(v in e for e in edges) for v in range(b)]
                            if min(deg) < 3 or sorted(deg, reverse=True) != deg:
                                continue
                            if leaf and (deg[0] < 4 or deg.count(deg[0]) != 1):
                                continue
                            yield isolated, edges


def boundary():
    for n in range(8, 12):
        total = kept = passed = 0
        for isolated, edges in candidates(n):
            total += 1
            if isolated > 1:
                continue
            kept += 1
            if saturated(n, edges):
                passed += 1
                assert edges == {tuple(sorted(map(int, e))) for e in BLOCKS["R"].split()}
        print("boundary", n, total, kept, passed)
        assert (total, kept, passed) == [(374, 370, 0), (711, 664, 1),
                                          (1047, 804, 0), (1189, 587, 0)][n-8]


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without optimization so that assertions are enabled.")
    source = Path(__file__).with_name("paper.tex").read_text(encoding="utf-8")
    initial = formulas(source)
    blocks(source)
    small(initial)
    boundary()
