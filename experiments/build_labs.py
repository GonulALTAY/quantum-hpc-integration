import json
from pathlib import Path
from textwrap import dedent
ROOT=Path(__file__).resolve().parents[1]
setup="""from pathlib import Path
import sys
root=Path.cwd()
if not (root/'hybrid').exists():root=root.parent
sys.path.insert(0,str(root))
import numpy as np
import matplotlib.pyplot as plt
from hybrid.scheduling import *
from hybrid.variational import *
from hybrid.local_cpu import circuit_task, run
from hybrid.checkpoints import *
"""
def md(s):return {"cell_type":"markdown","metadata":{},"source":dedent(s).strip().splitlines(keepends=True)}
def c(s):return {"cell_type":"code","metadata":{},"source":dedent(s).strip().splitlines(keepends=True),"execution_count":None,"outputs":[]}
def write(name,title,cells):
    obj={"cells":[md(f"# {title}\nPredict first, then run. All backend timing is modeled except explicitly labelled local CPU wall times."),c(setup),*cells],"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},"language_info":{"name":"python","version":"3.12"}},"nbformat":4,"nbformat_minor":4}
    (ROOT/"labs"/name).write_text(json.dumps(obj,indent=1)+"\n")
write("01-architecture.ipynb","Hybrid architecture and memory",[
md("## Memory budget\nFind the maximum statevector size within 64 GiB if three complex128 vectors are required."),
c("""for n in range(20,37,2):
    print(n,simulator_bytes(n,16,1)/2**30,simulator_bytes(n,16,3)/2**30)
limit=max(n for n in range(40) if simulator_bytes(n,16,3)<=64*2**30)
assert limit==30
print("Idealized maximum:",limit)"""),
md("## Compare a statevector marginal to an actual measurement-like sample"),
c("""spec={"qubits":12,"layers":9,"seed":20261230,"revision":"teaching-v1"}
v=circuit_task(spec)
rng=np.random.default_rng(20261230)
k=rng.binomial(1024,v["p_lsb_one"])
print("Exact simulated p:",v["p_lsb_one"],"synthetic counts",k,"norm:",v["norm"])
assert abs(v["norm"]-1)<1e-12"""),
md("## Matched task parallelism from actual local evidence\nUse the measured CSV. Do not equate local processes to HPC nodes."),
c("""import csv
rows=list(csv.DictReader((root/"results/local_cpu_timings.csv").open()))
for workers in ["1","2"]:
    times=[float(r["elapsed_s"]) for r in rows if r["workers"]==workers]
    print(workers,"median",np.median(times),"all",times)
assert max(float(r["max_probability_difference"]) for r in rows)<1e-12"""),
md("## Theoretical Amdahl speedup is not a measured speedup"),
c("""for s in [.1,.3,.7]:
    p=np.array([1,2,4,8,16]); speed=1/(s+(1-s)/p)
    print(s,speed);plt.plot(p,speed,marker='o',label=f"s={s}")
plt.xlabel("Workers");plt.ylabel("Ideal speedup");plt.legend();plt.show()
assert np.isclose(1/(.3+.7/1),1)"""),
md("**Task:** draw a dependency graph for a hybrid workflow and identify at least four possible delays. State the measurement boundary.")])
write("02-scheduling.ipynb","Batching, dependencies and feedback",[
md("## Load identical synthetic circuit tasks and compare request sizes."),
c("""import csv
work=[Work(r["name"],float(r["prep"]),float(r["qpu"]),float(r["post"]),int(r["shots"])) for r in csv.DictReader((root/"results/synthetic_workload.csv").open())]
summaries=[]
for b in [1,2,4,8,12,24]:
    events,s=independent(work,Model(cpu_workers=2),b)
    summaries.append(s);print(b,s)
assert len({round(r["qpu_active_s"],12) for r in summaries})==1
assert len({r["total_shots"] for r in summaries})==1"""),
md("## Check causal invariants and resource occupancy."),
c("""events,s=independent(work,Model(cpu_workers=2),4)
for r in events:
    assert r["prep_end"]<=r["qpu_start"]<=r["qpu_end"]<=r["result_release"]<=r["post_start"]<=r["post_end"]
assert all(a["qpu_end"]<=b["qpu_start"] for a,b in zip(events,events[1:]))
print("Validated",len(events),"tasks; utilization",s["utilization"])"""),
md("## Feedback timing with and without repeated modeled queue delay."),
c("""m=Model(queue_per_request=.4)
a,sa=feedback(30,m,session=False)
b,sb=feedback(30,m,session=True)
print(sa,sb,"difference",sa["makespan_s"]-sb["makespan_s"])
assert np.isclose(sa["makespan_s"]-sb["makespan_s"],29*.4)"""),
md("## Budget sensitivity is a model, not a service quote."),
c("""for tau in [.0005,.001,.002]:
    print(tau,budget_limit(10,100,.1,tau,5))
assert budget_limit(10,100,.1,.001,5)==10"""),
md("**Task:** compare the best batch size at low and high queue delay; specify what data a real scheduler must expose before selecting an operational strategy.")])
write("03-variational.ipynb","Shot allocation and hybrid variational optimization",[
md("## Exact reference and parameter-shift check."),
c("""ground=np.linalg.eigvalsh(H)[0]
print("Reference ground energy",ground)
for theta in [.2,.75,1.35,2.1]:
    shift=(exact(theta+np.pi/2)-exact(theta-np.pi/2))/2
    assert np.isclose(shift,-.9*np.sin(theta)+.6*np.cos(theta))
assert np.isclose(ground,-np.sqrt(.9**2+.6**2))"""),
md("## Compare a fixed total 512-shot budget. Pilot measurements are counted."),
c("""theta=.75
for mode in ["uniform","pilot","pilot-guarded","oracle"]:
    rows=[estimate(theta,512,np.random.default_rng(20261230+i),mode) for i in range(150)]
    e=np.array([r[0] for r in rows]);ns=[r[1]["production_z"] for r in rows]
    print(mode,"RMSE",np.sqrt(np.mean((e-exact(theta))**2)),"Z shots range",min(ns),max(ns))
    assert all(a["total_shots"]==512 for _,a in rows)"""),
md("## Example of the failure mode: inspect near-deterministic pilot and minimum allocation."),
c("""for mode in ["pilot","pilot-guarded"]:
    info=[estimate(.01,512,np.random.default_rng(i),mode)[1] for i in range(20)]
    minimum=min(min(a["production_z"],a["production_x"]) for a in info)
    print(mode,minimum)
    if mode=="pilot-guarded":assert minimum>=48"""),
md("## Closed-loop optimization. Exact diagnostics not used in updates."),
c("""for mode in ["uniform","pilot","pilot-guarded"]:
    a=train(20261230,mode=mode)
    plt.plot([r["exact_diagnostic"] for r in a],label=mode)
    assert a[-1]["cumulative_shots"]==24*2*512
plt.axhline(ground,ls="--");plt.xlabel("Update");plt.ylabel("Exact diagnostic energy");plt.legend();plt.show()"""),
md("**Task:** repeat over 20 seeds, plot median and 10–90% range, then explain why a hardware experiment needs separate validation shots and calibration metadata.")])
write("04-orchestration.ipynb","Manifest, checkpointing and failure recovery",[
md("## A scientifically changed task must have a different identity."),
c("""t={"qubits":8,"layers":3,"seed":1,"revision":"v1"}
assert task_id(t)==task_id(dict(reversed(list(t.items()))))
assert task_id(t)!=task_id(dict(t,revision="v2"))
print(task_id(t))"""),
md("## Fault injection and checkpoint reuse."),
c("""import tempfile
tasks=[{"qubits":8,"layers":3,"seed":i,"revision":"v1"} for i in range(5)]
def failing(t):
    if t["seed"]==2:raise RuntimeError("injected failure")
    return circuit_task(t)
with tempfile.TemporaryDirectory() as d:
    try:run_tasks(tasks,d,failing)
    except RuntimeError: print("failure injected")
    assert len(list(Path(d).glob("*.json")))==2
    resumed=run_tasks(tasks,d,circuit_task)
    assert [x for x,_ in resumed]==["reused","reused","computed","computed","computed"]
    assert [x for _,x in resumed]==[circuit_task(t) for t in tasks]
    print("Verified exact agreement after resume.")"""),
md("## Examine the actual pre-run local experiment and distinguish timing from correctness."),
c("""import csv
rows=list(csv.DictReader((root/"results/local_cpu_timings.csv").open()))
med={w:np.median([float(r["elapsed_s"]) for r in rows if r["workers"]==w]) for w in ["1","2"]}
print(med,"measured local speedup",med["1"]/med["2"])
assert max(float(r["max_norm_error"]) for r in rows)<1e-12"""),
md("## Validate manifest length against the educational Slurm array. No scheduler submission."),
c("""import json
manifest=json.loads((root/"slurm/manifest.json").read_text())
assert len(manifest)==8 and len({task_id(t) for t in manifest})==8
print("First task",manifest[0],task_id(manifest[0]))
print((root/"slurm/array.sh").read_text())"""),
md("**Task:** define a backend-neutral experiment manifest including calibration, transpilation, shots and timestamps. List cases where atomic file replacement is insufficient.")])
