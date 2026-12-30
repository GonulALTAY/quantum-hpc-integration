# Technical and pedagogical evaluation

This is a review record of the independently prepared repository, not an external-course review or proof of teaching outcomes. Practical checks have been executed locally. No peer-review panel, facility experiment, or classroom usability study was conducted.

| Review concern | Design correction | Evidence |
|---|---|---|
| Host, simulator and QPU treated interchangeably | Separate architecture and measurement contracts; no simulator-as-QPU claim | Module 1; local CPU vs synthetic evidence classification |
| Counting queue time as device usage | Define active seconds, makespan, utilization and provider accounting independently | Schedule CSV and feedback equations |
| Unfair batching comparison | Identical workloads/shots across all 54 scheduling cases | Unit tests verify invariant active time and shots |
| Dependency-free assumption for VQA | Explicit feedback edge between iterations; queue amortization models retain optimizer and request work | 24 feedback scenarios |
| Small pilot leads to unstable allocation | Include naive and guarded variants with matched total shot costs and independent production shots | 2,400 estimator replicates; 16 parameter/policy conditions |
| Correlated measurement outcomes counted independently | Group ZI/IZ and derive variance from sum of coefficients | Module 3 formulas and tests |
| Optimization claim based on single favorable seed or hidden exact feedback | Twenty seeds per policy, matched total shots; exact diagnostic not used by optimizer | 60 runs, 1,500 trajectory rows |
| Reported parallel speedup without identical tasks | Sequential vs two-process local measurement with same inputs and seeds | 6 timing observations, exact probability agreement |
| Failure silently drops work | Inject failure, retain completed tasks, resume and compare results | 3 reused, 9 recomputed; JSON record |
| Site-specific syntax assumed deployed | Provide site-neutral CPU array template and validate syntax/entrypoint only | Shell syntax and local checkpoint check; Slurm not executed |

## Review dimensions

- Learning objectives: each outcome maps to activity and scored item; prerequisites listed in README.
- Instructional design: prediction, demonstration, modification, diagnosis and reflection, not just copying a demo.
- Evaluation: 100-point assessment with analytic, computational and interpretation tasks; solution key and formative feedback prompts.
- Scientific validity: matched budgets, multiple seeds, known exact reference, clear separation between timing-model output and actual local measurement.
- Reproducibility: source, fixed seeds, CSV, plots, version metadata, validation tests and shell template.
- Usability: no cloud credentials required; lab code checked as Python cells. Interactive notebook rendering, accessibility tools and other operating systems have not been tested.
- Future classroom pilot: record completion/time and misconceptions by outcome, use matched pre/post items with appropriate consent, and revise low-performing activities. Software correctness alone cannot establish pedagogical effectiveness.

## Evidence limits
No physical QPU run, HPC cluster, MPI/GPU run, vendor runtime or Slurm scheduler submission. Modeled seconds are not measured service consumption, and local wall time includes process startup. The EuroHPC source is a real infrastructure reference, not an affiliation or claim that these experiments were run there.
