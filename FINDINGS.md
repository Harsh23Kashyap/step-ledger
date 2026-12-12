# Query ordering reduced work; its extra computation outweighed that saving

Completed native run: https://github.com/Harsh23Kashyap/step-ledger/actions/runs/48943482960
Frozen head:e3d0e1982133ef536853b1a8f08cd2850d9d1b01. Downloaded artifact16604021395 contains17 files and is bound to that head. Actual execution uses the original SIMD arithmetic on x86_64 Linux; see NATIVE_EXECUTION.json and FIRST_METADATA_CORRECTION.md for the stale ARM label in the preserved first summary.

All3584 prospectively selected records were accounted for across14 source files and11 element-type/order combinations.3542 had confirmed valid initial states; the native static checker classified42 as initially invalid, and those records remain explicitly excluded from dynamic evaluation. This is the checker’s recorded disposition, not an independently adjudicated correction to the source publication. All224 authored batches retained at least one eligible query. These batches are not asserted simultaneous original physical timesteps.

The probe ordering visited9961 domains versus11310 for the initial constant-term baseline:11.9275% fewer. It won84 batches, lost6 and tied134. Every batch's final global cutoff matched the independently completed per-query minimum for all three orderings, and none had a zero cutoff.

Recorded kernel time was80.042ms for probe ordering versus83.603ms for constant ordering. Adding measured feature and sorting costs gives118.325ms versus102.759ms, or15.15% more accounted cost. This is not an end-to-end simulator wall time, and one serial run provides no reliable general timing comparison. No runtime speedup is claimed. A future implementation might reuse polynomial features already prepared by the validator, but no such cache or improvement has been tested here.

Forty-seven analytic controls were checked:22 completed,17 reached target precision,3 stopped at depth and5 at the resource budget. The8 unresolved controls are not precise-bracket successes. Among3542 eligible source references,2835 completed,706 reached target precision and1 stopped at depth. These termination modes must remain visible in the application.

The separate checker verified saved batch membership, running minima and visited-domain totals, checked analytic control expectations, and replayed all3542 eligible references in a fresh native process. Replay reproduced lower/upper bounds, queue counts and statuses. It uses the same kernel; this is not an independent algorithmic proof, full dataset reproduction, global self-intersection check or physical simulator validation.

Three earlier portable control attempts and their documented amendments remain preserved. No released source outcomes were inspected before the native protocol was frozen. No ranking, cohort selection, precision or resource cap was tuned after source outcomes.

Next deliverable: a visual review desk with actual high-order geometry, conservative cutoffs and unresolved statuses, ordering/work replay, input provenance and review exports. No website deployment is claimed yet. No outreach was sent.
