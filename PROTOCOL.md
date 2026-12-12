# Prospective global time-step ordering diagnostic

The initial version preceded every validator execution. This amended version follows the preserved three-control failure and arithmetic-only verification in AMENDMENT_01.md, and still precedes every selected source-query execution. Source-paper results and examples were read; this is not a claim of blindness to published outcomes.

## Question and scope

Can a fixed boundary/time probe ordering reduce the subdivision work needed to find a global conservative step, compared with a stronger paper-inspired initial constant-term ordering, while returning the same minimum as independently completed per-query checks? This is a bounded adaptation/extension of Sichetti et al., High-Order Continuous Geometrical Validity, TOG2025, not a full simulation or historical timing reproduction.

Original code pin56d8cf8ac14e27cd10a1621692bdfa8be9c4d878. ArchiveSHA c2304adb00d11db741e4f539b90231bee2ed88bd669439fe96e7f0dc39141dcb,785363741bytes. All14 HDF files are inventoried. Select256 source rows per file by ascending SHA256 of `denis-global-ordering-v1|member|zero_based_row`; selection was committed at90787f6 before validator execution. Total3584queries, all11 available element-type/order families. Preserve exact raw-rational and converted-input hashes. All selected rational coordinates happen to be exactly representable in binary64; the acquisition still specifies GMP-compatible truncation toward zero for reproducibility.

Group each file's hash-ordered selection into16 authored blocks of16 queries:224 planned batches. These are authored batches of released records, not asserted simultaneous physical timesteps. The source files contain no grouping information that would establish that claim. Queries across files, especially orders of the same model, can be dependent.

## Adapted kernel and failure bounds

The original README targets x86/Linux/GCC. We use macOS arm64/Clang, our explicit portable directed-rounding interval arithmetic, C++20, -O2, -fno-fast-math, -frounding-math, -ffp-contract=off, one serial process, existing GMP. Record compiler/Python/library/binary versions and hashes.

Four overlay files leave the acquired checkout unchanged: the scalar interval layer uses explicit directed rounding and restores the caller mode; a pragma-following brace moves to its own line for serial compilation; the single-element dynamic API is exposed; Info records queue pops; both static/dynamic paths stop conservatively/undecided on queue size above100000 or200000visited domains. This resource guard is our addition. It is not the original implementation unchanged. The original depth cap7 and dynamic precision0.01 are fixed. All ordering methods use precisely the same adapted kernel and caps. No unbounded or non-robust floating-point mode is used.

First perform a static initial-validity check on every query. Preserve invalid/undecided/error dispositions. Only confirmed-initial-valid records enter dynamic comparisons. A batch with no eligible records is excluded from cost comparison and counted explicitly. Resource/depth/no-split statuses remain separate from completed/target-accuracy statuses. The dynamic conservative lower cutoff can remain useful without resolving an inversion time to requested precision. Do not call a depth/budget cutoff a precise root.

A driver response timeout of60seconds or nonfinite/protocol error halts the first run with partial saved evidence. Do not silently discard a slow case or restart with a favorable selection. Repairing infrastructure requires a documented amendment and preserves the first failure. Do not tune ranking or thresholds after observing benchmark outcomes.

## Methods and costs

For each eligible query, first complete a dynamic reference with cutoff1 and save lower, upper/sentinel, status, space/time depths, visited domains and measured kernel nanoseconds. Feature computation then uses the same generated Lagrange polynomial and Bernstein transform.

1. Original order: ascending source row within each authored block.
2. Constant: ascending initial Lagrange coefficient at reference origin, the polynomial's initial constant term; source row breaks ties. This is an explicitly implemented paper-inspired baseline. The inspected upstream mesh kernel itself does not sort.
3. Boundary: for each spatial corner, evaluate its temporal Bernstein polynomial at t=0.5 and t=1; divide each value by max(abs(initial corner value),1e-30), and sort by the minimum score, ties by source row. This is solely a scheduling heuristic. It never certifies a step. Midpoint/corner probes may miss interior or transient inversions.

For each method, initialize running cutoff1; pass it as upstream earlyStop to each query; update cutoff=min(previous,returned lower). Save the entire order and every cutoff/response. Require final global lower to equal the minimum completed per-query reference lower exactly; any mismatch halts analysis rather than being promoted as an improvement.

Primary outcome: pooled relative queue-work change `(sum_boundary_pops - sum_constant_pops) / sum_constant_pops` on eligible authored batches. Negative values indicate fewer visited domains. Report absolute totals, paired wins/ties/losses and all14 file breakdowns. No population-level significance test or general speedup claim is registered; this is a finite, dependent source subset.

Secondary: original-order cost and per-batch ratios; measured kernel time, feature time and Python sorting time. Constant feature cost includes generating the Lagrange vector; boundary includes that cost plus the Bernstein transform/probes. Features are deliberately recomputed separately from the validator's own polynomial preparation; no cross-call cache saving is claimed. Their recorded sum is a cost accounting, not an end-to-end simulator wall time. Python IPC, acquisition and compilation are outside these cost sums. Do not call fewer queue pops a runtime speedup unless the cost accounting also supports that bounded description, with its limitations.

## Controls and validation

47 independently authored controls: four affine maps for each of11 families (identity, translation, single flip at t=0.5, double flip with first zero t=1/3), plus exactly representable spatially curved boundary-inversion controls for quadratic/quartic triangles and biquadratic quads with first zero t=0.5. Node ordering comes from the pinned source; expected times follow separately derived analytic maps. Double flips are positive at both endpoints and show why endpoint checks alone are insufficient. Execute controls first; all must have confirmed valid initial states and constant/translation maps must return1. For invalid maps, any returned lower bound above the analytic first zero fails. A completed/target-accuracy result must provide a bracket containing the known time within width0.01; depth/no-split/budget-limited statuses remain conservative-unresolved and are counted explicitly. Do not claim bracket accuracy for those statuses. Other statuses fail. Gate failure stops before source queries. See AMENDMENT_02.md for the correction of the original overstrict bracket gate before source execution. Roundoff comparison tolerance1e-12 is only for comparing the analytic non-dyadic root with an output number, not a positivity threshold.

The separate checker imports neither runner nor its response parser. It checks controls against analytic expectations, independently reconstructs every running minimum/queue total from saved records, verifies batch membership and equal global reference bounds, and replays every eligible source reference in a fresh process. Replay uses the same adapted kernel and is not an independent numerical algorithm or formal proof of the port. Do not overstate this validation as certifying the original missing simulation, global collision freedom or material accuracy. Source benchmark provides no symbolic roots in the acquired HDF files; none are invented.

Freeze all executable source/overlay/driver binary/cohort/checker/analysis hashes before execution. Preserve first outcomes and terminal/runtime metadata. No rerun/tuning to improve results.

## Application and disclosure

Build a visual step-length review desk from actual saved results, with motion scrubber, conservative brackets, ordering/work playback and exportable case rationale. Interpolated/rendered samples are illustrations, not certificates. Keep failed/initially-unconfirmed and budget/depth-limited cases visible. Original paper and complete archive remain private references; cite sources and preserve LGPL notices for derived code. Any displayed authored control stays distinct from released query evidence. No public production-safety certification is claimed. No Gmail access or outreach is authorized.
