# Module 3 · Variational algorithms as hybrid workloads (3 hours)

## Learning objectives
- V1: design a closed-loop hybrid objective and parameter-shift evaluation, with a classical reference.
- V2: estimate observables using grouped quantum measurements and compute shot variance.
- V3: allocate a matched budget across measurement groups and diagnose unstable pilot allocation.
- V4: compare learning trajectories with repeated seeds, objective precision and total measurement cost.

## 1. A transparent two-qubit example

Prepare Ry(theta) on q0 followed by CX(q0,q1). The ideal state has only amplitudes cos(theta/2) for |00> and sin(theta/2) for |11>. Use the deliberately small real Hamiltonian

$$ H=0.5(Z\otimes I)+0.4(I\otimes Z)+0.6(X\otimes X). $$

The circuit gives ZI and IZ expectations both equal to cos(theta), and XX expectation equal to sin(theta). Therefore the objective is

$$ E(\theta)=0.9\cos\theta+0.6\sin\theta. $$

The even-parity subspace has eigenvalues ±sqrt(0.9²+0.6²); the odd subspace has ±sqrt(0.1²+0.6²). The global lowest eigenvalue is about -1.08166538, reachable by this ansatz. We compute it by NumPy eigendecomposition as a classical correctness baseline. A result on this trivial example is evidence of educational correctness, not advantage over a classical numerical method.

## 2. Measurement groups and covariance

ZI and IZ can be measured in the same Z-basis shots. In this ansatz their outcomes are perfectly correlated: the grouped random variable is 0.9Z rather than two statistically independent estimates. XX is measured after H on both qubits, using the product of outcomes, with a separate set of shots. The total estimator is

$$ \hat E=0.9\bar Z+0.6\overline{XX}. $$

For independent groups with nZ and nX shots and ideal outcome expectations mZ, mX, the estimator variance is

$$ \frac{0.9^2(1-m_Z^2)}{n_Z}+\frac{0.6^2(1-m_X^2)}{n_X}. $$

Neglecting covariance when grouping observables would understate uncertainty within a group. Cross-group independence assumes separately sampled shots and stable conditions. On hardware drift and correlation may violate that assumption.

## 3. Shot allocation at fixed budget

For a fixed total N and known variances vZ and vX, a continuous Lagrange multiplier calculation gives n_j proportional to sqrt(v_j). This is a useful *oracle* reference, but true variances are rarely known in practice. Use prior calibration or a small independent pilot; account for pilot shots in the total. Here a 16-shot pilot per group is discarded before unbiased production estimates (conditional on allocation) are computed, leaving 480 production shots out of 512.

A small pilot can accidentally observe only one outcome, falsely implying zero variance. A naive allocator then gives the affected group just one production shot, greatly increasing variance. The guarded variant reserves at least 10% of the production budget for **each** group, then distributes the remaining shots by estimated standard deviations. It is a heuristic, not a proof of global optimality.

![Matched-budget allocation](../figures/shot_allocation.png)

Across 150 seeded replicates for each setting, the naive pilot fails conspicuously at theta 0.20, 0.75 and 2.10 in the supplied run. At 0.75, for instance, RMSE is about 0.0464 for uniform, 0.2270 for naive pilot and 0.0510 for guarded pilot. At 0.20, guarded improves over uniform. These outcomes demonstrate a trade-off, not a universal empirical winner. The analytic oracle may not have lowest *observed* RMSE in a finite experiment. Compare mean error, sample standard deviation and RMSE, and inspect the allocation distribution. The raw rows and comparisons are in [estimate_replicates.csv](../results/estimate_replicates.csv) and [estimate_summary.csv](../results/estimate_summary.csv).

## 4. Parameter shift and host–QPU feedback

For the Ry generator with two eigenvalues ±1/2, an exact expectation gradient is

$$ \frac{dE}{d\theta}=\frac{E(\theta+\pi/2)-E(\theta-\pi/2)}{2}. $$

Each shifted objective uses a separate Z and XX measurement group. With 512 shots per energy, an iteration therefore consumes 1,024 **total** shots (pilot included if used). In 24 steps the optimizer consumes 24,576 shots, and the final simulated diagnostic exact energy is available only because this is a classical toy model; it is not a hardware observation or an additional objective evaluation. Parameter-shift assumptions depend on generator spectrum and circuit parameter sharing; do not generalize the formula uncritically ([R5](../REFERENCES.md)).

The local experiment uses gradient descent with fixed step 0.3 radians and 20 seeds per allocation policy, three policies. The next theta depends on measured gradients only. All policies use matched shot budgets and identical starting values. The exact diagnostic is plotted to expose actual progress without using unbudgeted exact information in the optimizer. For real hardware, use a separate final validation shot budget and report it.

![Feedback optimization](../figures/training.png)

## 5. Practical session (180 minutes)

| Time | Activity |
|---:|---|
| 35 | Derive state, Hamiltonian expectation and lowest eigenvalue. |
| 30 | Analyze grouping covariance and shot variance. |
| 45 | Run [lab 3](../labs/03-variational.ipynb), compare uniform, pilot and guarded allocation. |
| 35 | Run repeated gradient optimizations, compare exact diagnostics and shot budgets. |
| 20 | Propose a native-backend campaign with calibration and independent validation. |
| 15 | Explain one failure of an apparently optimal allocation rule. |

## Exercises
1. At theta=0, derive the grouped Z and XX variances. Why would known-variance allocation put almost all production shots in X? Why retain a minimum in a practical setting?
2. At theta=0.75, reproduce a replicate distribution. Report RMSE and an allocation histogram rather than only the mean.
3. Estimate active time of a 24-update hybrid loop using a per-shot and circuit overhead assumption; count two shifted energies and two measurement circuits per energy. Include any separate validation measurements.
4. Explain how optimizer trajectories, sampling costs and a matched classical baseline should be reported before claiming improved efficiency.
