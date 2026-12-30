# Module 1 · Hybrid quantum–HPC architecture (3 hours)

## Learning objectives
- H1: distinguish host-side CPU/GPU computation, classical simulation, quantum control electronics and an actual QPU.
- H2: map a hybrid algorithm to a directed dependency graph and explain coupling and communication overhead.
- H3: estimate memory footprints and distinguish logical qubits from physical and simulated qubits.
- H4: design a backend-neutral experimental record that separates measurements from modeled quantities.

## 1. Why integration matters

A QPU is an accelerator for selected quantum operations, not a replacement for an HPC system. An HPC host can generate circuits, transpile them to a hardware gate set, orchestrate runs, aggregate counts, optimize classical parameters and store results. Some workloads use a GPU or CPU statevector simulator instead of physical quantum hardware. A classical simulation is valuable for checking probabilities and controlled baselines, but its resource usage and numerical output are not QPU observations.

A common hybrid workflow is:

```mermaid
flowchart LR
    A[Input and classical preprocessing] --> B[Circuit generation and transpilation]
    B --> C[Resource manager and job submission]
    C --> D[QPU execution or classical simulator]
    D --> E[Counts or observable estimates]
    E --> F[Classical analysis or optimizer]
    F -->|Next parameter set| B
    F --> G[Provenance and saved results]
```

Read each interface as a contract. Circuit generation produces a versioned circuit and parameter values. The backend accepts supported instructions with shots and options. It returns counts, estimates and metadata, or a structured failure. The classical optimizer only receives the measurements it actually requests. An ideal simulator may expose all amplitudes as a debugging aid; a physical processor does not return a statevector on request.

## 2. Coupling models, scheduling and the control boundary

| Coupling | Workflow pattern | Main bottleneck to examine |
|---|---|---|
| Loosely coupled service | HPC job issues asynchronous quantum requests; separate service queue | Network/serialization, separate queues, repeated overhead |
| Integrated or co-scheduled resources | Classical and quantum jobs coordinate via local infrastructure or a broker | Allocation availability, data locality, scheduling and synchronization |
| Tight feedback within supported execution environment | Iterative work reuses a coordinated execution window or control interface | Feedback latency, idle resources, supported control capabilities |

These are architectural categories, not claims that every vendor implements a particular mode. Dedicated control electronics perform physical gate pulses, timing and readout; a host-side parameter update should not be confused with within-circuit feedforward. A backend must permit mid-circuit measurement and classical conditions for dynamic circuits. End-to-end deadlines include host processes, transport, queue and result handling, not just pulse durations.

European HPC integration provides concrete context: the EuroQHPC-Integration initiative coordinates coupling between quantum systems and supercomputers, and the publicly described Euro-Q-Exa installation illustrates a hybrid environment at LRZ. Read the official infrastructure and access documentation for actual facilities, backend availability and accounting rules ([R1, R2](../REFERENCES.md)). This repository does not access any of them.

## 3. Memory and data movement

An n-qubit pure state has 2^n complex amplitudes. With complex128 each is 16 bytes. A bare statevector needs:

$$ B = 16 \times 2^n \text{ bytes}. $$

| n | Bare statevector | Three full vectors (illustrative workspace) |
|---:|---:|---:|
| 20 | 16 MiB | 48 MiB |
| 28 | 4 GiB | 12 GiB |
| 30 | 16 GiB | 48 GiB |
| 32 | 64 GiB | 192 GiB |
| 36 | 1 TiB | 3 TiB |

MiB = 2^20 bytes, GiB = 2^30, TiB = 2^40. A dense density matrix requires 4^n complex entries; a tensor-network method can avoid full storage for certain low-entanglement structures but performance depends on circuit geometry and approximation. A distributed simulator may split vectors across ranks; some gates require data exchange, and interconnect performance matters. The memory model is a lower-bound estimate plus a chosen number of copies, not a measured simulator memory profile. A physical QPU's qubit count does not imply that it stores a classical amplitude array.

## 4. Classical task parallelism versus distributed simulation

A parameter sweep with independent circuits is embarrassingly parallel: assign each task its own parameter set and seed, compute, and aggregate. In contrast, distributed statevector simulation partitions *one* exponentially large vector and requires communication for certain gate operations. The former is tested with local Python processes in this repo; the latter is discussed, not implemented. Parallel workers may be slower for small circuits because process startup, IPC and contention can exceed useful work. Avoid reporting "HPC speedup" from a two-process local experiment.

Amdahl's idealized model for serial fraction s and P identical workers is:

$$ S(P)=\frac{1}{s+(1-s)/P}. $$

This excludes overhead and contention. The measured speedup is instead T1/TP for matched workloads and the same timing boundary. Strong scaling keeps total work fixed; weak scaling grows work with resources and evaluates whether work per resource remains constant. Both need repeated measurements, CPU configuration and a clear baseline. A job-array demonstration in module 4 is for independent classical tasks, not MPI communication or QPU scheduling.

## 5. Practical session (180 minutes)

| Time | Activity |
|---:|---|
| 30 min | Trace a variational and parameter-sweep workflow on paper. |
| 35 min | Compare coupling patterns and classify timing components. |
| 35 min | Calculate memory scenarios; explain statevector versus hardware. |
| 40 min | Run [lab 1](../labs/01-architecture.ipynb); examine actual local CPU timings. |
| 25 min | Design a timing/provenance schema and compare strong vs weak scaling. |
| 15 min | Exit assessment: choose a suitable coupling and defend the assumptions. |

## Independent exercise

A researcher compares a 30-qubit statevector with an actual 30-qubit QPU. Identify the differences in storage, returned information and observability. Calculate a bare and three-copy memory estimate. Explain why a benchmark using direct amplitude access is not a fair comparison with measured hardware counts. Propose how to use a smaller statevector baseline and hardware measurements without implying equivalence.
