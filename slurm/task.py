"""Array task entry point. Run from repo root as python -m slurm.task INDEX."""
import sys,os,json
from pathlib import Path
from hybrid.checkpoints import run_tasks
from hybrid.local_cpu import circuit_task

def main():
    index=int(sys.argv[1])
    manifest=json.loads(Path(os.environ.get("HYBRID_MANIFEST","slurm/manifest.json")).read_text())
    if not 0<=index<len(manifest):raise ValueError("Array index out of range")
    t=manifest[index]
    print(run_tasks([t],os.environ.get("HYBRID_OUTPUT","local_jobs"),circuit_task))
if __name__=="__main__":main()
