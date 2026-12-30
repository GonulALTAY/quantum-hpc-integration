# Solutions and rubric

## A
1. Host prepares inputs/parameters and circuits (2), scheduler/transport sends work to device or simulator (2), quantum controls drive hardware and optimizer consumes returned estimates (2). Simulator vector access is distinct from device counts.
2. Independent sweep has 12 independent circuit-task nodes followed by aggregation (3); feedback has an edge from measured result to next parameter generation; only within-iteration independent evaluations can be grouped safely (3).
3. At n=30: 16 GiB bare/48 GiB workspace. At n=32: 64 GiB bare/192 GiB workspace (4). Maximum n=30 because n=31 needs 96 GiB with three copies (2). Real intermediate allocations/communication/caches add memory (1).
4. Use three measured local repeats per condition, median T1 and T2 (2), ratio (1); process overhead and no cluster/device interpretation (1); CPU model, affinity, BLAS threads, RAM, process start method or OS (2). Numerical timing may change on rerun.

## B
5. Makespan final completion minus start (2); active time sum of serial QPU service intervals (2); utilization active/makespan (1); provider may account for a different resource boundary (1).
6. Filter CSV to two workers per pool and compare all six batch sizes for each queue-delay setting (3); identify minima and state that inputs and total modeled QPU active time are unchanged (2); discuss prep/result-release tradeoffs (2). Supplied run: 0.05 s: batch 4 (7.354 s); 0.4 s: batch 8 (8.749 s); 1 s: batch 12 (10.191 s). Verify using code, not guesswork.
7. Difference = (30−1)×0.4=11.6 s (3). Active round time 5×(0.1+100×0.001)=1 s; floor(10/1)=10 rounds (3).
8. Preparation before start; no overlapping QPU intervals; postprocessing after result release; worker exclusion (one point for each of any 3). Limits (3): real queues, concurrency, calibration, result transfer, dynamic circuits, or accounting policy.

## C
9. State cos(theta/2)|00>+sin(theta/2)|11> (2); E=0.9cos(theta)+0.6sin(theta) (2); ground −sqrt(1.17) ≈ −1.08166538 (1); shift rule and derivative −0.9sin(theta)+0.6cos(theta) (2).
10. Same Z measurement returns correlated signs, group coefficient 0.9 (3); independent-group variance 0.9²(1−cos²(theta))/nZ + 0.6²(1−sin²(theta))/nX (3).
11. Supplied CSV at 0.75, uniform RMSE 0.04641, naive pilot 0.22696, guarded 0.05103, analytic oracle 0.04693 (4); pilot can estimate zero variance by chance, starving one group (1); guard reserves >=10% of production shots for each group (1); uncertainty and no universal winning strategy (1).
12. 24×2×512 = 24,576 total shots (2). Compare repeated traces/final energy or dispersion (1); separately budget final validation shots, include raw counts and independent repeats (2).

## D
13. Manifest includes parameters, seed, revision, requested resources/backend where relevant (3). Hash change under revision and job attempt identifier distinction (3).
14. Three records after injected failure, 3 reused/9 computed after restart (3); match to fresh reference (2); single writer, atomic rename filesystem assumptions, no distributed locking or signed result (2).
15. Eight tasks, maximum two concurrent (2); success-dependent aggregation using array ID and afterok (2); CPU-only script, each process has independent vector, no QPU reservation or distributed vector (2).
16. Matched baseline and metrics (2); resource/timing/calibration metadata (2); retain failures and report repeats, appropriate bias mitigation (2).

Instructor feedback should specify the observed evidence, misconception, actionable correction and verification rerun. The assessment is unpiloted; timing and difficulty should be refined after a consented learner trial.
