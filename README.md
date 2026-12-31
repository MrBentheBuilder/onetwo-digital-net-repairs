# Sharp one- and two-column repairs of the OneTwo digital net table

MrBentheBuilder, Independent Researcher

[Read the preprint](Sampling.pdf) | [Zenodo DOI 10.5281/zenodo.25818806](https://doi.org/10.5281/zenodo.25818806) | Version 1.0.0

The paper, documentation and original data are available under [CC BY 4.0](LICENSE-DATA.md). The code is available under the [MIT License](LICENSE-CODE.txt). Third-party material retains its original terms.

Sampling.pdf is the preprint. Sampling.tex is its source. This directory includes mathematical checks only. No rendering results are needed for the claims. The two input files are publicly available from the [OneTwo repository](https://github.com/liris-origami/OneTwoSobolSequences/tree/163127a0c1731ffe2d43cd685067795c2689a308) and are not included as standalone files. The verification sources contain derived leading rows and initialization data from that revision. All data-dependent results apply to the pinned input and ordering.

## Reproduce the results

Use a fresh extraction. The scripts regenerate some derived files. Python 3.14, NumPy 2.5.3 and Numba 0.67.0 were used for the full replay. The standard-library-only programs can be run separately. Do not use Python -O. The first fetch downloads only the upstream source files and checks both hashes.

    cd phase2
    python -m pip install numpy numba
    python -B review.py

To verify the proof-assistant components use Lean 4.24.0 with Std. Set LEAN to an absolute path if lean is not on PATH. Allow several minutes, especially for compiler-assisted enumeration. The original kernel checks run before the additional formal3 modules.

    python -B formal.py

For an offline run put the following unchanged files in a directory named raw alongside phase2. Preserve upstream line endings.

| File | Upstream path | SHA-256 |
|---|---|---|
| raw/ot | sampler/onetwo_matrices.cpp | 6f865af6a63983188e1ef8a03adaaa54fc9826ef98f9d4ccda649b1683566e51 |
| raw/init | sampler/export_matrices/data/onetwo_init_tab.dat | 3a0ce0f9eca917df771f457613825e5ae9019f70a496f3d3c43131735b062483 |

A minimal review needs only the Python standard library. Run fetch.py, ref-depth/pair_depth.py, ref-cost/verify_cost.py --compare and ref-multi/verify.py from phase2. This checks the all-depth premise, one-column optima and multiplicities, all exhibited two-column witnesses and the 61-edge lower bound. Use the complete review to check both early cost orderings as well.

## Important indexing conventions

* Select a single file. Every witness is relative to the original generators. Generate the original direction numbers first. Do not feed a changed direction into the recurrence.
* Single-column files best16.json through best38.json describe horizons 16 through 38. bestcommon.json is the all-depth witness. The flips entries are [one-based dimension, zero-based output row]. Toggle the row's bit in column 16. For a packed 32-bit direction number toggle bit 31 minus the row index. For integer row words toggle bit 15. The patch field is a packed vector of changes in dimension-major, then row-major order. blocks gives inclusive zero-based pair indices and optimal weight. starts_excluded uses one-based window starts. bestlower38.json is a solution to a lower-bound relaxation.
* Two-column files use three one-based labels [dimension, column, row]. Toggle packed bit 32 minus row. Each masks entry [a,b] applies to both coordinates of one pair. XOR the earlier original directions selected by a into column 15, and those selected by b into column 16. Mask bit zero selects column one. Use the original column 15 throughout.
* ref-multi/pairs-tight.json minimizes the number of affected pairs in column 15 first, then the number of flips in that column. Its counts are 61 pairs, 170 early changes and 1,637 later changes. ref-multi/flips-tight.json reverses the first two priorities and gives 63, 166 and 1,621. These witnesses share the first 16,384 full samples with the original in ordinary binary index order. No minimum-total-flips claim is made.
* ref-multi/pairs.json, flips.json and six.json are construction intermediates. They have different column-16 costs. The six-row variant restricts the support of the early masks. The tight files are the recommended witnesses.
* Choosing 16 or 17 as a one-column horizon allows loss of pair quality at later depths. Use bestcommon.json for an all-depth one-column guarantee. It preserves the first 32,768 full samples.

## Guide to the checks

1. ref-depth/pair_depth.py tests the polynomial identities on the initialization and checks both the ordinary representative stacks and the residual maps for the finite reduction. It also checks the common witness.
2. repair.py constructs affine constraints and contradictions. span16.json through span33.json give local conflicts. Each label specifies a starting dimension, a depth and a weak composition. Later horizons inherit the exclusions. A span file's patch is an intermediate feasible assignment.
3. minimum.py runs the forward bit trellis. audit.py uses column spans and a reverse cost algorithm. ref-cost/verify_cost.py uses local pair kernels and counts optimal assignments. formal3/count.py independently counts the same paths by a forward bit trellis with a saturation guard. Both counts agree component by component.
4. ref-multi/build.py generates the initial two-column tables using dependency-space combinations and bitsets. polish.py fixes their early choices and reoptimizes the later column. ref-multi/verify.py checks all stacks, the explicit edits, and 61 disjoint obstructions. formal3/two.py independently enumerates all 5,652,480 cases by activating and solving binary systems one mask at a time.
5. To regenerate all search witnesses, run rerun.py, ref-multi/build.py and polish.py from phase2 before review.py. The replay overwrites derived files. For a different valid tie choice, compare objective values and validate the new assignments.

## Formal verification boundary

* Theory.lean and Checks.lean prove the binary shear properties and obstruction rule and kernel-check 1,349 contradiction instances. Some instances repeat across horizons.
* formal3/Bellman.lean proves a universal lower bound for every walk under the encoded edge and cost functions. Direct.lean constructs those functions from the original leading rows. Seal.lean instantiates the bound with score 821,301 and checks the original, single-column and initial two-column counts. Transfer.lean proves general stabilization given its premises and the two-shear permutation identities.
* Depth.lean evaluates the initialization recurrence, compares leading data, tests the reduced pair cases and checks both tight constructions. Bridge.lean checks the empty first edge system, the rank pattern at 38, the exclusions at 16, 17 and 25 and membership and spacing of the matching. The review command regenerates and compares the embedded inputs in Data.lean and DepthData.lean.
* The additional numerical Lean theorems use native_decide and depend on Lean.ofReduceBool and Lean.trustCompiler. The source-file binding, mathematical interpretation of elimination and state labels, reduction to the polynomial residue cases, edit multiplicities, intermediate horizon costs and the two-column lower-bound program remain partly or entirely outside Lean. These are not end-to-end kernel proofs of the manuscript.
* The logs are evidence of runs. Recheck using the supplied source. The preprint compiles with Tectonic. SHA256SUMS records the archive contents before any regeneration.
