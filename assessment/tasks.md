# Applied assessment — 100 points

The core curriculum is 12 hours. This optional individual assessment uses open notes and local notebooks; suggested 120 minutes plus a take-home reproducibility report. No facility account is necessary. Each numerical claim should specify source (analytic, local measured, synthetic) and a matched comparison.

## A. Architecture — 25 points

1. H1 (6): Trace a hybrid variational workflow through host CPU, possible GPU simulation, scheduler, QPU and optimizer. Distinguish a physical device from statevector simulation and quantum control electronics.
2. H2 (6): Draw dependencies for a 12-point parameter sweep and for a 12-step classical feedback loop. Explain which jobs can be batched without knowing future outputs.
3. H3 (7): Compute bare complex128 statevector memory at n=30 and n=32, and three-copy workspace. Determine the maximum n under a 64 GiB budget with three copies. Describe why a real simulator may require more memory.
4. H4 (6): From measured local CPU CSV, compute median times and T1/T2. Explain why this is not HPC scaling or QPU advantage; list two additional metadata fields.

## B. Scheduling — 25 points

5. S1 (6): Define makespan, QPU active time and utilization. Explain why a service may have a different accounting boundary.
6. S2 (7): Using 2 preprocessing and 2 postprocessing workers, locate the best batch sizes for each queue-delay setting in scheduling_sweep.csv. Verify that total shots and modeled active time are fixed.
7. S3 (6): With 30 feedback rounds and 0.4 s modeled repeated queue delay, compute the change when repeated delay is removed after the first round. In a second budget case, B=10, K=5, g=0.1, shots=100, per-shot time=0.001 (seconds), compute full rounds.
8. S4 (6): Check three dependency/occupancy invariants using schedule traces or code. Explain two differences between the model and a physical execution service.

## C. Variational workflow — 25 points

9. V1 (7): Derive the expectation for the specified Bell-like ansatz and Hamiltonian, compute exact ground energy and derivative via parameter shift.
10. V2 (6): Explain why ZI and IZ are not independent measured variables in this ansatz. Derive the variance of the grouped estimator assuming separate independent Z and XX groups.
11. V3 (7): Compare all four allocation modes at theta=0.75 using 150 repeats and a fixed 512-shot budget. Explain naive pilot failure and minimum-guard heuristic. Report RMSE and acknowledge finite-replicate uncertainty.
12. V4 (5): Calculate optimization shot cost for 24 rounds, two shifted energies at 512 total shots each. Compare training traces with repeated seeds and specify an independent validation design.

## D. Reproducibility and deployment — 25 points

13. O1 (6): Write a minimal job manifest and show how changing the circuit revision changes its identity. Discuss identity vs job ID.
14. O2 (7): Inject a deterministic worker failure after 3 of 12 tasks, resume, compare retained/recomputed counts with fresh reference. Explain a limitation of atomic replacement.
15. O3 (6): Interpret the Slurm array concurrency and explain how a dependent aggregation job can be released on success. Explain why the script reserves CPUs, not QPU time, and why independent tasks are not distributed statevector simulation.
16. O4 (6): Design a backend-neutral experiment protocol with matched classical baseline, raw measurement/seed data, calibration, timing and failures. Identify one possible source of bias and its mitigation.

## Marking principles

Full credit requires reproducible evidence (correct computation or explicit derivation), sound explanation and a limitation where requested. Partial credit is awarded for correct reasoning with incomplete execution. A simulated output presented as hardware measurement, omitted pilot cost, or unsupported advantage claim loses interpretation credit.
