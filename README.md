# Step Ledger

A completed bounded source-query study and an in-progress review desk for continuous high-order mesh validity, related to Denis Zorin and collaborators' **High-Order Continuous Geometrical Validity** (TOG2025).

[Paper](https://huangzizhou.github.io/assets/img/research/jacobian/positive_jacobian.pdf) · [Original implementation](https://gitlab.com/fsichetti/hocgv)

The selected cohort contains3584 queries across all14 released files and11 element-type/order families. The question is whether a fixed probe-based ordering reduces the work needed to find a global conservative step compared with a stronger constant-term baseline. The full protocol, selection, arithmetic/environment adaptations, independent audit and first failed controls are retained here. The native source study and replay are complete. The interactive website is not yet deployed. See [findings](FINDINGS.md) and the [successful native run](https://github.com/Harsh23Kashyap/step-ledger/actions/runs/48943482960).

The macOS/arm64 adaptation reached a control timeout before source queries. The completed native experiment used the original SIMD interval layer on x86/Linux via a dispatch-only workflow. See AMENDMENT_03_NATIVE.md. Query selection, resource caps and ranking are unchanged; no difficult family has been discarded. The frozen inputs are authored batches of released queries, not asserted original physical simulation timesteps.

The intended application will let a researcher scrub an actual element's motion, inspect conservative stopping bounds and unresolved statuses, compare processing orders, and export a review. Rendered samples do not certify positivity or global collision freedom. This is not a full physical simulation reproduction or a production-safety claim.

Original full archive/PDF and acquired source trees stay outside this repository. Acquisition scripts verify immutable public references and exact hashes. LGPL notices are retained under third_party/. No compiled library binaries are distributed here.

The probe ordering visited11.93% fewer domains than the constant-term baseline, while adding its feature/sort overhead raised accounted cost by15.15%. All224 batch cutoffs matched the completed per-query minima. Of3584 records,3542 had confirmed initial validity and42 were classified initially invalid by this checker; all remain in the accounting. Eight of47 authored controls remained unresolved at depth/resource caps. No runtime speedup or full simulator validation is claimed. The separate checker replayed all3542 eligible references. The first summary has a preserved stale ARM label; [the correction](FIRST_METADATA_CORRECTION.md) identifies the actual x86_64 run.

## Interactive review desk

The static website in `website/` loads the saved results and geometry on demand. It includes a time-stepped high-order wireframe, recorded stopping bounds, source/query filters, a comparison of the three recorded batch orderings, local review notes and JSON exports. The numerical rendering is illustrative; it does not replace the native validity predicate. Source views explicitly auto-fit the initial and current frame.

`node study/check_site.mjs` checks all 3,631 projected records, 14 geometry bundles, 672 method batches and 11,298 export/cursor states against the first outcomes. `node study/check_geometry.mjs` checks the viewer's interpolation against authored controls. The separate Pages workflow does not rerun the scientific experiment.
