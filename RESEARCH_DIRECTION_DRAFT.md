# Global time-step review and query ordering — draft

Preserve the full intended scope: actual source meshes and all available element families/orders, with an explicit registered subset if running the full release is impractical. Do not replace the source problem with only an easy linear-triangle animation. Authored analytic controls may supplement it and must be labelled separately.

Candidate contribution: order whole-element conservative checks so a tight safe global step is found earlier, then reuse that bound for upstream early termination. A paper-inspired constant-term baseline must be stronger than random/order-only comparisons. A boundary-probe candidate must account for its own cost and the possibility of intermediate inversions missed by endpoint probes. No heuristic may authorize a step by itself; only the conservative kernel can do so.

Before execution, freeze archive/file/row hashes, group-aware sample/block construction, kernel and portability modifications, all ordering rules, precision/depth/timeout budgets, initial-validity prechecks, primary work/cost statistic, wall-clock procedure, independent validation and failure policy. Do not inspect benchmark solver outcomes to tune the scoring rule. Label paper/raw release inspection and any known published examples honestly.

At minimum compare global bounds with a separately completed per-element reference; source-provided symbolic roots may add validation only where actually present and understood. Conservative cutoff from unresolved depth-limited cases must remain distinct from a root bracket satisfying precision. Arithmetic or comparator defects halt the study rather than being swept into a speedup average.

Website application: a source-bound line-search review desk with animated element motion, an inversion-time/step-length scrubber, processing-order playback, actual bounds/work charts and exportable per-case rationale. Visual animation samples do not certify positivity. Include limits on physical simulation, local versus global injectivity, floating-point adaptation and source filtering. No mail is authorized.
