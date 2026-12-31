# Five-vertex degree-monotone path saturation

**An independent reproduction with finite checks** · [Read the paper](paper.pdf) · [Proof source](paper.tex) · [Insertion witnesses](witnesses.csv)

How few edges can a simple graph have if it avoids a five-vertex path of weakly increasing degrees, yet gains one after every possible edge insertion? Degrees are recomputed after insertion. The new path may use only old edges.

For orders 1 through 5 the minima are **0, 1, 3, 6, 9**. For $n=6t+i$ with $t\ge1$, add the offset below to $7t$, except that **$h(9,5)=11$**.

| $i$ | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| Offset | 0 | 2 | 4 | 5 | 6 | 7 |

The six-vertex shift adds seven edges from order 10 onward. From 9 to 15 the increase is eight. This threshold follows directly from the existing tables.

## What is reproduced

The paper gives a structural lower-bound argument using Davoodi's results and a block construction. Three public manuscripts already give the entire table. This record claims no new theorem or priority.

* [Caleshu, a951e12e](https://github.com/Caleshu/math-conjectures/blob/a951e12e85cbff414f3fae3189942cd69130a74b/ResearchNotes/DegreeMonotoneP5Saturation.tex#L22-L31) uses a charge argument. The [six blocks](https://github.com/Caleshu/math-conjectures/blob/a951e12e85cbff414f3fae3189942cd69130a74b/ResearchNotes/DegreeMonotoneP5Saturation.tex#L111-L124) H, E, R, T, L, K are F, R, Q, T, J, K here. Page 8 gives the relabellings.
* [Infinilux, 03428fc5](https://github.com/Infinilux/xiaoti-kuangzuo/blob/03428fc5242bc0e91a138600fdc0e7d6ccb4e6b5/adjacent-math/degree-monotone-saturation/paper/ExactFiveSaturation.md#L9-L23) separates the cases by residue. The constructions in [two](https://github.com/Infinilux/xiaoti-kuangzuo/blob/03428fc5242bc0e91a138600fdc0e7d6ccb4e6b5/adjacent-math/degree-monotone-saturation/paper/ResidueTwo.md), [three](https://github.com/Infinilux/xiaoti-kuangzuo/blob/03428fc5242bc0e91a138600fdc0e7d6ccb4e6b5/adjacent-math/degree-monotone-saturation/paper/ResidueThree.md), [four](https://github.com/Infinilux/xiaoti-kuangzuo/blob/03428fc5242bc0e91a138600fdc0e7d6ccb4e6b5/adjacent-math/degree-monotone-saturation/paper/ResidueFour.md) and [five](https://github.com/Infinilux/xiaoti-kuangzuo/blob/03428fc5242bc0e91a138600fdc0e7d6ccb4e6b5/adjacent-math/degree-monotone-saturation/paper/ResidueFive.md) use the same graphs. This proof groups the leafless cases by excess above degree three.
* [Matthew-Eucaristo, Q379, df9f5a51](https://github.com/Matthew-Eucaristo/math-problems/blob/df9f5a516ae7c174f5f73dd617b58a9418a1450f/problems/monotone-five/README.md) uses a finite reduction for part of the lower bound. Its R, X, K, D match F, R, K, J here. Its B and C differ from Q and T. The [C edge list](https://github.com/Matthew-Eucaristo/math-problems/blob/df9f5a516ae7c174f5f73dd617b58a9418a1450f/problems/monotone-five/blocks.txt#L5) has 12 edges, consistent with the formula, while the [summary row](https://github.com/Matthew-Eucaristo/math-problems/blob/df9f5a516ae7c174f5f73dd617b58a9418a1450f/problems/monotone-five/README.md#L105) says 13.

The full WRS texts of He's [WRS-P007679](https://worldresearchstate.com/research/papers/WRS-P007679/v/1/paper.pdf) and [WRS-P010255](https://worldresearchstate.com/research/papers/WRS-P010255/v/1/paper.pdf) were consulted. The first gives a general bound and insertion obstructions. Its construction requires threshold at least seven. The second proves the shift for $n\ge2700$ and reduces the calculation to finite sums without evaluating the terminal values. See Section 2 for hypotheses and scope.

## Reproduce the checks

Use Python 3.10 or later with the standard library. Run from the repository root in a POSIX shell. Both programs read the TeX source. The PDF is optional for computation.

```sh
set -e
out=$(mktemp -d)
python3 -IB check.py > "$out/results.txt"
python3 -IB certify.py > "$out/witnesses.csv" 2> "$out/certificates.txt"
for file in results.txt certificates.txt witnesses.csv
do
    cmp "$file" "$out/$file"
done
```

A successful comparison prints nothing. To rebuild the PDF separately, run `SOURCE_DATE_EPOCH=1798646400 tectonic paper.tex` (tested with Tectonic 0.17.0, which may download TeX resources on first use). PDF timestamps can vary.

* [check.py](check.py) compares the abstract, formula and tables, extends paths from every vertex and enumerates boundary configurations. [Results](results.txt) list block name, order, size, nonedge count and failures. Boundary rows give order, generated count, retained count and passing count. For $e=n+2$ at orders 8–11 the retained counts are 370, 664, 804 and 587. Only R passes. These are filtered labelled descriptions, with possible isomorphic repetitions.
* [certify.py](certify.py) independently enumerates five-tuples up to reversal. [Counts](certificates.txt) agree for every block test and all labelled graphs through order five. At order five, 10 of 1,024 graphs pass, each with nine edges.
* The CSV gives the inserted pair, a path, its updated degrees and a flag for use of the new edge. Each character denotes one vertex. For F+F the second copy uses g through l. Of 560 insertions, 556 have witnesses, including 138 displayed paths using only old edges. The four NONE rows are 3a, 3d, 4a and 4d in R+F. This union tests why the exceptional graph cannot simply be repeated with F.

The finite checks cover these instances only. They do not certify the general proof or the cited manuscripts.

## Provenance

A human specified only the goal and verification criteria. AI agents (OpenAI Codex) conducted the exploration, developed the proof, checked the literature, wrote the text and code, and ran the checks.
