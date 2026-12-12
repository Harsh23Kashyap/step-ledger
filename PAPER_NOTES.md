# Denis Zorin — continuous element validity

Historical intake notes. The subsequent native source study is recorded in FINDINGS.md, with failed controls and amendments preserved.

Paper: Federico Sichetti, Zizhou Huang, Marco Attene, Denis Zorin, Enrico Puppo and Daniele Panozzo, *High-Order Continuous Geometrical Validity*, ACM Transactions on Graphics, 2025. The source README links DOI10.1145/3745763. The acquired 19-page author PDF has placeholder DOI/volume metadata, so its front matter must not be treated as final bibliographic metadata.

Author PDF: https://huangzizhou.github.io/assets/img/research/jacobian/positive_jacobian.pdf
Original publication code: https://gitlab.com/fsichetti/hocgv
Original pin:56d8cf8ac14e27cd10a1621692bdfa8be9c4d878
Maintained successor inspected separately: https://github.com/fsichetti/hocgv-miso, ddd0b3469efc2c0f26abd38ec4cb072801620d13. No explicit license file found there at intake; do not silently substitute or redistribute that implementation.

## Reading coverage

All1288 extracted layout lines of the19-page author PDF were read through EOF, including references and appendicesA–E. Initial combined reads truncated parts of the appendices; ranges1090–1200 and1200–1288 were read separately to close that gap. Rendered pages4,14,19 were inspected: Figure4's space-time refinement, Figures10–11's logarithmic histograms, and the exact/float counterexample and subdivision formulas. Other figures were read through captions/text, not yet all visually inspected. No paper figure digitization or historical simulation reproduction is claimed.

Original README and LGPL3 license read. The full312-line ContinuousValidator.hpp was read in two parts; Validator.hpp/Validator.cpp, arithmetic fallback, build options and selected generated function interfaces inspected. Interval.hpp was initially truncated; a subsequent explicit126–451 read completed all451lines, including scalar nextafter arithmetic and the experimental non-robust wrapper. The main HDF reader/dispatch was also read through its remaining95–235lines. Generated70MB sources have been inventoried and sampled, not manually read. The original tests were only sampled, not fully read or executed. Maintained successor build graph and first80testlines inspected, not run.

## Method and limitations

The central object is the determinant of a polynomial geometry map's Jacobian over space and continuous time. An element can be positive at both endpoints yet cross a nonpositive region between them. Positive determinant concerns local validity and does not by itself certify absence of global mesh self-intersection.

The method bounds the minimum using Bernstein coefficients and sampled domain corners. A positive lower bound certifies a subdomain; a nonpositive upper bound locates an invalidity; an interval containing zero remains undecided. It subdivides time alone after locating invalidity and space plus time when unresolved. A time-ordered queue advances a conservative lower bound. Rationally precomputed transforms and outward-rounded interval arithmetic are essential to its implementation claim. Maximum-depth termination can return a conservative lower bound without the requested accuracy; do not label it a fully resolved root.

Section6.3 discusses global-query pruning after a small conservative bound is available, plus constant-term ordering. The inspected original maxTimeStepMesh kernel uses a running minimum and the earlyStop condition, but does not itself sort; ordering may be outside that function. Any new ordering comparison must explicitly implement/describe the paper-inspired constant-term baseline rather than claim an unchanged upstream sorting path that was not observed.

The original code requires x86/Linux/GCC by its README. This laptop is arm64 macOS/Clang. The repository contains a scalar nextafter interval fallback, but the default build unconditionally attaches x86 flags when IPRED_ARITHMETIC is merely defined. A custom build that selects scalar arithmetic is an adapted environment, not the original x86 benchmark. We must validate its behavior and retain portability modifications separately. A first constructor/link probe compiled successfully; no benchmark queries were executed.

Simulation benefits in the paper require more than the validity predicate: invalidity-aware quadrature and a potential modification matter. Their discussion notes that a logarithmic singularity can have a finite integral, and that naive insertion of a conservative line-search check can stall the solver. Our future review app must not imply that the predicate alone reproduces a complete physically valid simulator.

The benchmark is filtered toward difficult queries, not representative of arbitrary FEM meshes. Symbolic ground truth covers only some element types/orders; expensive symbolic solvers failed on others. Historical hardware timings and reported dataset counts are not our measurements. Some prose counts differ from Table2; inspect actual files rather than picking convenient numbers.

## Intended extension, not an observed result

Test query ordering for global conservative time-step selection on a prospectively hash-selected subset of the actual released datasets, including all available element type/order groups. Compare original order, the paper-inspired initial constant-term sort, and a predeclared boundary/time probe score using exactly the same adapted conservative kernel and precision/depth settings. Account for scoring/sorting overhead separately; queue-work reduction is not automatically wall-clock speedup. Validate every returned global bound against independently evaluated per-element minima, and exact/symbolic checks where feasible. A slower or ineffective ordering remains a result.

A useful application would show the actual element motion, the conservative stopping bracket, why endpoint sampling can miss an inversion, and how processing order changes the accumulated bound/work. The main experience should be visual; assumptions, provenance and deeper tables remain available on demand. This is not yet frozen, executed or published.

## Acquisition and rights

The785,363,741-byte benchmark archive is represented by an LFS pointer in the clone, but no .gitattributes declares it. `git lfs pull --include=meshes.zip` exited without replacing the pointer. The explicit standard LFS download completed with785,363,741bytes and matched pointerSHA c2304adb00d11db741e4f539b90231bee2ed88bd669439fe96e7f0dc39141dcb before inventory/extraction. Acquisition is established by the saved hash/size proof, not command success alone. No complete archive is publicly republished by this project. Keep original LGPL notices for derived patches or copied library code; the paper stays a privately acquired reference with a public link.

Current NYU Courant and lab pages confirm Denis Zorin's faculty role. Literal name/email checks found no match in the owner-reported294-contact exclusion register; this is not an independent Gmail check. No outreach was sent or requested here.
