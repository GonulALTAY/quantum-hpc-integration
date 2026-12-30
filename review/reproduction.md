# Reproduction guide

From the repository root, create an isolated Python environment, install requirements, and run:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m experiments.run
python -m experiments.check_labs
bash -n slurm/array.sh
python -m slurm.task 0
python -m slurm.task 0
```

The second local task command should reuse its completed JSON. Change the task revision/seed to start a distinct task. Remove only your generated `local_jobs` directory if you intentionally want an uncached run. Do not place credentials in manifests.

Notebook viewing: install `requirements-notebooks.txt` and use `jupyter lab`. The checker executes Python cells in sequence with a non-interactive plotting backend; it does not validate notebook UI rendering. The notebooks are distributed without stored outputs; the pre-run results/figures provide actual evidence.

## Data provenance

| File | Type |
|---|---|
| synthetic_workload.csv, scheduling_sweep.csv, schedule_traces.csv, feedback_sweep.csv | Deterministic synthetic scheduling inputs/outputs |
| estimate_replicates.csv, estimate_summary.csv, training.csv | Ideal mathematical quantum-state expectation, seeded synthetic shot sampling |
| local_cpu_timings.csv | Actual local process/CPU wall-time observations, timings environment-dependent |
| restart_evidence.json | Actual local failure injection and recovery |
| metadata.json, unit_tests.txt, notebook_checks.txt | Actual run setup and validation logs |

The timing model, shot oracle and circuit CPU kernel are independent educational code. The timing model has a serial QPU; it is not a real scheduler. The variational simulator samples exact grouped expectations analytically rather than running a QPU. Local CPU circuits are independently generated with explicit gate operations. Python 3.12 and installed NumPy/Matplotlib versions are recorded or can be inspected; exact results may differ at floating-point precision. The optional Slurm template requires site-specific resources and has not been submitted to a scheduler. CI is supplied but external GitHub runs have not been observed.
