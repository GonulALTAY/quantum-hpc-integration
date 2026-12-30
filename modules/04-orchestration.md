# Module 4 · Reproducible HPC orchestration and fault recovery (3 hours)

## Learning objectives
- O1: build a manifest for independent tasks, preserve seed and configuration, and distinguish task identity from scheduler job ID.
- O2: implement checkpointing and resume with deliberate failure, and validate results after recovery.
- O3: interpret local multiprocessing and Slurm job arrays, distinguishing them from distributed simulation and QPU allocation.
- O4: design a reproducible hardware-facing benchmark protocol with provenance, independent runs and failure accounting.

## 1. Why a manifest is required

A reproducible workflow specifies inputs, parameters, exact circuit or generator revision, backend identity, software versions, calibration snapshot where relevant, optimizer and seeds, shot count, output schema and resource requests. A scheduler job ID identifies a particular execution attempt, not necessarily the scientific task. Two attempts of the same scientific task should not be counted twice. Changing an experimental setting or code revision must create a different task identity.

The teaching manifest uses canonical JSON serialization (sorted keys, compact separators) and a SHA-256 digest as a content-derived ID. It includes a seed, qubit count, layer count and generator revision. For a real backend add transpiled circuit hash or canonical OpenQASM where appropriate, exact backend/compilation settings, parameter values, shot budget and metadata. A hash is not a guarantee of physical reproducibility across calibrations. Do not store authentication tokens or private project data in a public manifest.

## 2. Checkpoint semantics and fault injection

The checkpoint record stores task ID, original config, and result. A temporary file is flushed and atomically renamed into the completed location. If evaluation raises an exception, no completed file is written. On restart, a matching completed result is reused; new tasks are evaluated. Our example requires a single writer per task ID, a filesystem with appropriate atomic rename semantics, and trusted local result files. Task identity is checked on load; result content is not independently signed. Atomic file replacement is not a distributed lock, transactional scheduler or guarantee against storage failure. Concurrent writers and network-filesystem consistency require site-specific measures.

In the supplied experiment, a deterministic worker fails at task 4. Three completed records remain. Restart reuses those three and computes the remaining nine; every result matches the no-failure reference. See [restart evidence](../results/restart_evidence.json). Treat this as local failure-injection verification, not as a real service-outage benchmark.

## 3. Local multiprocessing experiment

Twelve independent 12-qubit NumPy circuits, nine layers each, are evaluated using sequential Python and a two-process worker pool. Each circuit applies parameterized Ry operations using deterministic random angles and a CNOT pattern. Results are normalization and a selected marginal probability; active timing includes process-pool startup and result collection. Three repeats with alternating execution order are recorded. The tasks and seeds are exactly matched.

![Local CPU experiment](../figures/local_cpu.png)

The experiment is small, so process scheduling and communication overhead can dominate. Use the raw [local_cpu_timings.csv](../results/local_cpu_timings.csv) rather than inferring HPC scaling. Report the measured device/environment, run order and timing boundary. No HPC system, MPI, GPU or physical quantum processor is involved. An equivalent cluster experiment would include node allocations, CPU binding, memory, filesystem and interconnect; avoid claiming distributed statevector execution when each worker runs an independent full vector.

## 4. Slurm template and execution dependencies

The included [array script](../slurm/array.sh) is a classical CPU array example. It requests eight indices (0–7) with at most two active tasks and uses the [manifest](../slurm/manifest.json). The entrypoint reads one manifest row, evaluates it and saves/reuses the matching checkpoint. Activate the environment on the target site, adapt account, partition, time and resource requests, then:

```bash
# From repository root:
python -m slurm.task 0            # validated standalone task
bash -n slurm/array.sh           # validated shell syntax
sbatch slurm/array.sh             # illustrative only; not run here
```

Use a separate dependent aggregation job when all array tasks succeed, for example the site's supported `afterok` dependency on the returned array job ID. Distinguish `afterok` (success) and `afterany` (termination regardless of status), and verify exact semantics and version using official documentation ([R4](../REFERENCES.md)). The template **does not reserve QPU time**. Classical scheduler requests may not allocate a quantum resource; actual access depends on the hosting service. Scheduling one CPU process per array element does not make a multi-node distributed simulator.

## 5. Benchmark protocol for real future work

Before a backend run:
1. Define question, problem sizes, seed schedule, classical baselines, circuit family, success metric and acceptable uncertainty.
2. Record hardware/compile topology, calibration window, native gate counts, transpiled depth and execution service mode.
3. Set total shot and allocation-time budget. Distinguish optimization, pilot, mitigation and validation shots. Estimate with explicit optimistic/pessimistic assumptions.
4. Use independent task IDs and raw result records including unsuccessful attempts, timeouts, retries and reported backend consumption. Do not silently drop failed circuits.
5. Compare ideal and noisy simulator baselines with device data without confusing shot uncertainty, drift or systematic errors. Aggregate across seeds/calibrations as justified; avoid treating correlated shots as independent replicates.
6. Record timing boundary and resource accounting. Publish raw/summarized metrics and exact reproduction steps only when allowed by access/consent policies.

## Practical session (180 minutes)

| Time | Activity |
|---:|---|
| 30 | Design a manifest and explain data provenance. |
| 40 | Run [lab 4](../labs/04-orchestration.ipynb), inject failure and resume. |
| 30 | Analyze matched sequential/process-pool measurements. |
| 35 | Walk through a job array, dependencies and checkpointing limitations. |
| 30 | Draft a hardware-facing experiment and budget, including failures. |
| 15 | Review for reproducibility, scientific validity and clear claims. |

## Exercise

Change one circuit revision while keeping seed and parameters unchanged. Explain why identity must change. Make a report that compares checkpointed runs with a fresh baseline, describes concurrency assumptions, and separates actual local results from future hardware tests.
