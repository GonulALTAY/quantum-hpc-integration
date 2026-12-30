# Technical references and further reading

This is an independent teaching repository. All code, diagrams, exercises and data were created for the repository, using public technical descriptions and standard methods. No external course content or private project code is distributed.

| ID | Source | Application |
|---|---|---|
| R1 | EuroHPC Joint Undertaking, [EuroQHPC-Integration project](https://www.eurohpc-ju.europa.eu/research-innovation/our-ri-projects/euroqhpc-i_en). | European hybrid infrastructure and integration objectives. |
| R2 | EuroHPC Joint Undertaking, [Our quantum computers](https://www.eurohpc-ju.europa.eu/eurohpc-quantum-computers/our-quantum-computers_en). | Publicly described Euro-Q-Exa and other facilities; site specifications must be checked before actual access. |
| R3 | IBM Quantum Documentation, [Compute execution modes](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/execution-modes) and [Choose the right execution mode](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/choose-execution-mode). | Real-world examples of independent batching, dependent feedback and service-side policies; our timing model is not an implementation. |
| R4 | Slurm Workload Manager, [Job arrays](https://slurm.schedmd.com/job_array.html) and [sbatch](https://slurm.schedmd.com/sbatch.html). | Classical array jobs, dependency semantics and site-specific scheduler parameters. |
| R5 | Schuld, M., Bergholm, V., Gogolin, C., Izaac, J., & Killoran, N. (2019). Evaluating analytic gradients on quantum hardware. [arXiv:1811.11184](https://arxiv.org/abs/1811.11184). | Parameter-shift gradient conditions and quantum circuit evaluations. |
| R6 | [SCIM MILQ: An HPC Quantum Scheduler](https://arxiv.org/abs/2404.03512). | Research context for hybrid resource scheduling and makespan evaluation. |

The mathematical examples are deliberately small, transparent and not vendor resource forecasts. Consult current platform/site documentation before running anything on physical hardware.
