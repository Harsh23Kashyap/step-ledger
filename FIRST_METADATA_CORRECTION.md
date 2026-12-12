# First summary environment-label correction

The frozen analyzer was initially written for the macOS scalar experiment and its `limits` array contains the static string `Scalar ARM adaptation; reference replay reuses this kernel.` That label was not updated when the prospectively documented native environment was introduced. It is incorrect for the completed source run.

The actual completed source study is GitHub Actions48943482960 at e3d0e1982133ef536853b1a8f08cd2850d9d1b01, using x86_64 Linux/GNU G++ and the original SIMD interval implementation, as proved by the workflow, native build recipe and NATIVE_EXECUTION.json. The three earlier ARM attempts stopped during controls and evaluated no released source queries.

The first `results/summary.json` is preserved byte-for-byte, including the stale label, and protected by FIRST_RESULTS_SEAL.json. No numerical result, query order, input, first outcome or experiment has been rewritten/rerun to correct this description. The website and findings report must use the actual native execution binding and cite this correction. Reference replay still reuses the same native kernel; it is not an independent algorithmic proof.
