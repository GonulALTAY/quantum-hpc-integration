# Quantum–HPC Integration

**Hybrid workflows, resource orchestration, measurement budgeting and reproducible scientific evaluation**

An applied independent academic resource bridging quantum algorithms and high-performance classical computing. The work explores how quantum circuit workloads interact with preparation, data movement, scheduling, numerical simulation, finite-shot optimization and fault recovery.

**Repository maintainer:** Dr. Gönül Altay ([GitHub](https://github.com/GonulALTAY)). Review the educational material before public or classroom use.

## Curriculum

Prerequisites: basic quantum gates and statevectors, Python/NumPy, probability, elementary variational algorithms, and basic command-line computing. Designed for 12 hours, not previously delivered classroom hours.

| Module | Time | Practical focus |
|---|---:|---|
| [Hybrid quantum–HPC architecture](modules/01-architecture.md) · [Lab](labs/01-architecture.ipynb) | 3 h | Coupling, memory, CPU/quantum roles, local parallelism |
| [Scheduling and resource accounting](modules/02-scheduling.md) · [Lab](labs/02-scheduling.ipynb) | 3 h | Batched jobs, feedback latency, timing, active-time budgets |
| [Variational workflows](modules/03-variational-workflows.md) · [Lab](labs/03-variational.ipynb) | 3 h | Grouped expectation estimates, shot allocation and feedback optimization |
| [Orchestration and recovery](modules/04-orchestration.md) · [Lab](labs/04-orchestration.ipynb) | 3 h | Task manifests, local CPU workers, Slurm template, restart/failure checks |

## Reproducible study

- 54 independent-workload scheduling model conditions and 24 feedback timing conditions.
- 2,400 seeded shot-estimator replicates, including a demonstrated failure of naive pilot allocation and a guarded variant.
- 60 optimization runs across 3 policies and 20 seeds, with 1,500 trajectory records.
- 6 measured local CPU timings, matched task outputs; no real HPC speedup claim.
- Local injected failure recovered exactly: three tasks reused, nine recomputed.
- 34 passed unit tests and 20 executed notebook code cells.

![Independent batching timing model](figures/batching.png)

![Shot allocation comparison](figures/shot_allocation.png)

![Variational feedback optimization](figures/training.png)

**Evidence boundaries:** scheduling times are synthetic; shot counts are sampled from ideal analytic probabilities; CPU timings/restart tests are actual local experiments. No physical QPU, HPC cluster, MPI or Slurm submission was performed. We do not report device performance, provider allocation consumption or quantum advantage.

## Quick start

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m experiments.run
python -m experiments.check_labs
```

For interactive notebooks, install `requirements-notebooks.txt` and launch `jupyter lab`. See [reproduction and evidence](review/reproduction.md), [Slurm CPU array](slurm/array.sh), and [the manifest](slurm/manifest.json).

## Pedagogical and technical evaluation

- [Learning outcome map](review/learning-map.md): 16 observable outcomes, linked activities and assessment.
- [Technical/pedagogical review](review/technical-pedagogical-review.md): concrete misconceptions, test-based corrections and future classroom/backend validation.
- [Assessment](assessment/tasks.md) and [solutions](assessment/solutions.md): 100-point practical and theoretical evaluation.
- [Scientific and official references](REFERENCES.md).

## Repository structure

```text
modules/       Theory, derivations and teaching plans
labs/          Four practical notebooks
hybrid/        Scheduling, variational, CPU and checkpoint models
experiments/   Reproduction, notebook generation and verification
tests/         Automated tests and failure checks
slurm/         CPU-only array template, manifest and task entrypoint
results/       Synthetic and actual local data, metadata and logs
figures/       Generated graphs
assessment/    Assessment and answer key
review/        Outcome mapping, evaluation and reproduction
.github/       Suggested CI checks
```

The examples are original, self-contained teaching resource designs; no private project code, credentials or datasets are included. No license has been selected; the maintainer may choose one before redistribution or code reuse.
