# Module 2 · Scheduling, batching and resource accounting (3 hours)

## Learning objectives
- S1: distinguish independent circuit tasks, feedback dependencies, queue time, active execution and end-to-end makespan.
- S2: compare batching and coordinated feedback under a transparent timing model.
- S3: compute utilization and shot/time budgets, including what is excluded from such estimates.
- S4: diagnose bottlenecks using a timeline and evaluate sensitivity without assuming a vendor accounting policy.

## 1. Define the timing boundary

For a single job define preprocessing time, submit overhead, queue residence, backend execution, result transfer and postprocessing. In a pipeline, these components may overlap; adding all task times double-counts overlap. The *makespan* of a collection is the final result completion minus the chosen start. QPU active time is the sum of modeled non-overlapping service intervals. Utilization is active time divided by the makespan for a single QPU within this boundary. A provider may bill a different unit (reserved windows, execution time, shots or service-specific consumption). Never treat the model's active time as an actual billing quantity.

Example: 24 independent circuits are first prepared by CPU workers, placed into batches, executed on one modeled serial QPU, then analyzed. In our model:

- There are P parallel preprocessing workers and a separate P-worker postprocessing pool, not 2P simultaneous tasks on a single P-worker pool.
- The QPU can process one circuit at a time. Request setup and queue-delay assumptions are explicitly serialized before each batch.
- A batch cannot be submitted until all its member circuits are prepared. Its results are released together after its last circuit.
- The first request pays an additional initial queue delay. Input times are generated using one random seed and held identical across strategies.
- No external users, actual calibrations, network jitter, native transpilation or preemption are simulated.

See [synthetic_workload.csv](../results/synthetic_workload.csv), [scheduling_sweep.csv](../results/scheduling_sweep.csv), and [schedule_traces.csv](../results/schedule_traces.csv). These are deterministic model outputs, not cluster telemetry.

![Batch sweep](../figures/batching.png)

The relationship need not be monotone. More batching amortizes request costs, but a larger batch can delay first QPU work until the slowest preparation completes and postpone the first results. More CPU workers may remove a host bottleneck while leaving the QPU service time unchanged. A real runtime may preprocess requests asynchronously or execute subcircuits differently; our model intentionally exposes assumptions rather than claiming an optimal production policy.

## 2. Read the timeline

![Model timeline](../figures/timeline.png)

For each circuit, check that preparation finishes before its QPU start, that the QPU does not overlap two service intervals, and postprocessing starts after batch result release. Preparation and postprocessing rows can show visually overlapping bars because each uses separate parallel workers. Use the worker columns in CSV to check per-worker exclusion. A timing model should satisfy causal invariants before its optimization results are interpreted.

## 3. Independent batches versus feedback

A parameter sweep can often submit multiple parameter points before any answer arrives. A variational loop cannot know the next parameters until it has estimates for the current update. Individual shifted evaluations within one gradient can be independent, but subsequent iteration dependencies remain. Reserve/co-schedule or maintain context where the backend permits it; never assume that request delay disappears automatically.

For I iterations, assume one request per round, classical update time c, request overhead r, initial wait w0, additional per-request wait w, each round with K circuits and modeled active time a. Then our non-overlapping feedback model is

$$ T_{ordinary}=w_0+I(c+r+w+a), $$
$$ T_{amortized}=w_0+I(c+r+a)+w. $$

This second equation removes the queue input after the first round only. It does **not** remove classical optimization, submission overhead, time spent idle or active execution. Real service session/batch semantics depend on policy and system; consult official documentation, e.g. IBM compute execution modes ([R3](../REFERENCES.md)), not the model as a specification.

![Feedback timing](../figures/feedback.png)

## 4. Shot and time budgeting

For teaching purposes, approximate active seconds per circuit by fixed preparation/readout setup g plus s shots each taking τ seconds. For K circuits per round, estimated active seconds = K(g+sτ). The integer number of full rounds in a budget B is floor(B/[K(g+sτ)]). This ignores resets, compiler-dependent times, failures, calibration and provider-defined accounting; report it as a sensitivity estimate only.

Example: B=10 seconds, g=0.1 seconds, s=100, τ=0.001 seconds, K=5. Each round costs 1 second of modeled active time, allowing ten rounds. If a 0.4-second queue is paid for every request, wall time increases without increasing model active QPU service. If the service instead charges an entire reservation window, an optimization based solely on active seconds is insufficient.

## 5. Practical session (180 minutes)

| Time | Activity |
|---:|---|
| 30 | Define independent and dependent workflows and timing boundaries. |
| 35 | Predict batching behavior and derive the feedback equations. |
| 40 | Run [lab 2](../labs/02-scheduling.ipynb): sweep batch sizes and queue delay. |
| 30 | Audit causality and workers against the timeline. |
| 30 | Solve a fixed-shot time-budget scenario, vary latency assumptions. |
| 15 | Report a justified strategy plus two limitations. |

## Exercises
1. Holding the 24-circuit workload fixed, identify the lowest modeled makespan by batch size for each of three queue delays at two workers. Explain why the conclusion is conditional on the model.
2. At I=30, compute the reduction predicted by the amortized queue model for w=0.4 s. Explain why this is not a promise about a real service.
3. Design an experiment to separately record job submission, queue, QPU execution and result latency on licensed access. Define which timestamps are host versus service timestamps and how to handle clock synchronization and failed jobs.
