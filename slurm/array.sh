#!/usr/bin/env bash
#SBATCH --job-name=hybrid-local-cpu
#SBATCH --array=0-7%2
#SBATCH --cpus-per-task=1
#SBATCH --mem=1G
#SBATCH --time=00:10:00
#SBATCH --output=hybrid-%A_%a.out
set -euo pipefail
# Run from repository root, after activating environment before sbatch.
# Site-specific account/partition/modules may be required. This requests CPU, not QPU.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -m slurm.task "${SLURM_ARRAY_TASK_ID:?array task id missing}"
