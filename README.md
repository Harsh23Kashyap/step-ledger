# Step Ledger

An in-progress source-query study and planned review desk for continuous high-order mesh validity, related to Denis Zorin and collaborators' **High-Order Continuous Geometrical Validity** (TOG2025).

[Paper](https://huangzizhou.github.io/assets/img/research/jacobian/positive_jacobian.pdf) · [Original implementation](https://gitlab.com/fsichetti/hocgv)

The selected cohort contains3584 queries across all14 released files and11 element-type/order families. The question is whether a fixed probe-based ordering reduces the work needed to find a global conservative step compared with a stronger constant-term baseline. The full protocol, selection, arithmetic/environment adaptations, independent audit and first failed controls are retained here. **No completed source-study result or deployed website is claimed yet.**

The macOS/arm64 adaptation reached a control timeout before source queries. The native experiment uses the original SIMD interval layer on x86/Linux via a dispatch-only workflow. See AMENDMENT_03_NATIVE.md. Query selection, resource caps and ranking are unchanged; no difficult family has been discarded. The frozen inputs are authored batches of released queries, not asserted original physical simulation timesteps.

The intended application will let a researcher scrub an actual element's motion, inspect conservative stopping bounds and unresolved statuses, compare processing orders, and export a review. Rendered samples do not certify positivity or global collision freedom. This is not a full physical simulation reproduction or a production-safety claim.

Original full archive/PDF and acquired source trees stay outside this repository. Acquisition scripts verify immutable public references and exact hashes. LGPL notices are retained under third_party/. No compiled library binaries are distributed here.
