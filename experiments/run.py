from pathlib import Path
import csv,json,platform,tempfile,os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from hybrid.scheduling import *
from hybrid.variational import *
from hybrid.checkpoints import *
from hybrid.local_cpu import run,circuit_task

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/"results";FIG=ROOT/"figures"
OUT.mkdir(exist_ok=True);FIG.mkdir(exist_ok=True)
SEED=20261230
plt.rcParams.update({"font.size":10,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.18})

def write(name,rows):
    with (OUT/name).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def save(fig,name):
    fig.tight_layout();fig.savefig(FIG/name,dpi=150,bbox_inches="tight");plt.close(fig)

def main():
    rng=np.random.default_rng(SEED)
    # SAME workload across all timing model conditions.
    workload=[Work(f"c{i:02d}",float(rng.uniform(.08,.45)),float(rng.uniform(.02,.07)),float(rng.uniform(.03,.15)),int(rng.choice([256,512,1024]))) for i in range(24)]
    write("synthetic_workload.csv",[vars(w) for w in workload])
    sched=[]; traces=[]
    for workers in [1,2,4]:
        for batch in [1,2,4,8,12,24]:
            for delay in [.05,.4,1.0]:
                model=Model(cpu_workers=workers,queue_per_request=delay)
                events,summary=independent(workload,model,batch)
                sched.append(dict(batch=batch,queue_per_request_s=delay,**summary))
                if workers==2 and delay==.4 and batch in [1,4,24]:
                    traces.extend(dict(batch_size=batch,**r) for r in events)
    write("scheduling_sweep.csv",sched);write("schedule_traces.csv",traces)
    fig,ax=plt.subplots(figsize=(7.5,4))
    for d in [.05,.4,1.]:
        a=[r for r in sched if r["cpu_workers_per_pool"]==2 and r["queue_per_request_s"]==d]
        ax.plot([r["batch"] for r in a],[r["makespan_s"] for r in a],marker="o",label=f"queue/request {d:g} s")
    ax.set(xlabel="Circuits per request",ylabel="Model makespan (s)",title="Batching trades repeated overhead against waiting for preparation")
    ax.legend();save(fig,"batching.png")
    fig,axs=plt.subplots(3,1,figsize=(8.2,6),sharex=True)
    for ax,b in zip(axs,[1,4,24]):
        a=[r for r in traces if r["batch_size"]==b]
        for r in a:
            for y,k1,k2,color in [(2,"prep_start","prep_end","#377eb8"),(1,"qpu_start","qpu_end","#e58635"),(0,"post_start","post_end","#329d84")]:
                ax.barh(y,r[k2]-r[k1],left=r[k1],height=.6,color=color,alpha=.75)
        ax.set(yticks=[0,1,2],yticklabels=["Post","QPU","Prep"],title=f"Batch size {b} (CPU bars may overlap on different workers)")
    axs[-1].set_xlabel("Synthetic time (s)");save(fig,"timeline.png")
    feedback_rows=[]
    for delay in [.05,.4,1.,2.]:
        for n in [5,15,30]:
            for sess in (False,True):
                _,s=feedback(n,Model(queue_per_request=delay),session=sess)
                feedback_rows.append(dict(iterations=n,queue_delay=delay,mode="amortized-queue model" if sess else "per-request queue model",**s))
    write("feedback_sweep.csv",feedback_rows)
    fig,ax=plt.subplots(figsize=(7.2,4))
    for sess in ("amortized-queue model","per-request queue model"):
        a=[r for r in feedback_rows if r["iterations"]==30 and r["mode"]==sess]
        ax.plot([r["queue_delay"] for r in a],[r["makespan_s"] for r in a],marker="o",label=sess)
    ax.set(xlabel="Synthetic queue per request (s)",ylabel="Model makespan (s)",title="Feedback loops cannot pre-submit future parameter values");ax.legend();save(fig,"feedback.png")
    # Estimator comparison; 150 independent replicates per setting, matched total budget.
    est=[];summary=[]
    for ti,t in enumerate([.2,.75,1.35,2.1]):
        truth=exact(t)
        for mode in ["uniform","pilot","pilot-guarded","oracle"]:
            block=[]
            for seed in range(150):
                rr=np.random.default_rng(SEED+ti*1000+seed)
                e,info=estimate(t,512,rr,mode)
                block.append(e);est.append(dict(theta=t,mode=mode,replicate=seed,energy=e,exact=truth,error=e-truth,**info))
            a=np.array(block)-truth
            summary.append(dict(theta=t,mode=mode,replicates=len(a),mean_error=float(a.mean()),rmse=float(np.sqrt(np.mean(a*a))),sample_std=float(a.std(ddof=1))))
    write("estimate_replicates.csv",est);write("estimate_summary.csv",summary)
    fig,ax=plt.subplots(figsize=(7.4,4))
    x=np.arange(4)
    for i,mode in enumerate(["uniform","pilot","pilot-guarded","oracle"]):
        a=[r for r in summary if r["mode"]==mode]
        ax.bar(x+(i-1.5)*.20,[r["rmse"] for r in a],.18,label=mode)
    ax.set(xticks=x,xticklabels=["0.20","0.75","1.35","2.10"],xlabel="Ansatz angle (rad)",ylabel="Energy RMSE",title="Matched 512-shot budget; pilot measurements count");ax.legend();save(fig,"shot_allocation.png")
    # Gradient search; independent seeds; exact diagnostic is never used in updates.
    training=[]
    for mode in ["uniform","pilot","pilot-guarded"]:
        for seed in range(20):
            for row in train(SEED+seed,mode=mode):
                training.append(dict(mode=mode,seed=SEED+seed,**row))
    write("training.csv",training)
    fig,ax=plt.subplots(figsize=(7.2,4))
    for mode in ["uniform","pilot","pilot-guarded"]:
        a=np.array([[r["exact_diagnostic"] for r in training if r["mode"]==mode and r["seed"]==SEED+seed] for seed in range(20)])
        x=np.arange(a.shape[1]);ax.plot(x,np.median(a,axis=0),label=mode)
        ax.fill_between(x,np.quantile(a,.1,axis=0),np.quantile(a,.9,axis=0),alpha=.2)
    ground=float(np.linalg.eigvalsh(H)[0]);ax.axhline(ground,color="gray",ls="--",label="Exact lowest eigenvalue")
    ax.set(xlabel="Classical updates",ylabel="Exact diagnostic energy",title="Hybrid optimisation, 20 seeds; median and 10–90% range");ax.legend();save(fig,"training.png")
    # Measured local CPU independent task execution. No cluster or QPU.
    specs=[{"qubits":12,"layers":9,"seed":SEED+i,"revision":"teaching-v1"} for i in range(12)]
    baseline=[circuit_task(t) for t in specs]
    timed=[]
    for repeat in range(3):
        order=[1,2] if repeat%2==0 else [2,1]
        for workers in order:
            outputs,elapsed=run(specs,workers)
            err=max(abs(a["p_lsb_one"]-b["p_lsb_one"]) for a,b in zip(baseline,outputs))
            timed.append(dict(repeat=repeat,workers=workers,tasks=len(specs),qubits=12,layers=9,elapsed_s=elapsed,max_probability_difference=err,max_norm_error=max(abs(a["norm"]-1) for a in outputs)))
    write("local_cpu_timings.csv",timed)
    fig,ax=plt.subplots(figsize=(6.7,3.8))
    for j,w in enumerate([1,2]):
        a=[r["elapsed_s"] for r in timed if r["workers"]==w]
        ax.scatter([j-.07,j,j+.07],a,label=f"{w} worker(s)")
        ax.hlines(np.median(a),j-.18,j+.18,color="#222222")
    ax.set(xticks=[0,1],xticklabels=["Sequential","2 processes"],ylabel="Measured local elapsed (s)",title="Small independent CPU tasks: startup overhead included");save(fig,"local_cpu.png")
    # Failure/restart experiment in temporary directory; exact same deterministic results.
    with tempfile.TemporaryDirectory() as directory:
        events=[]
        def fail(task):
            if task["seed"]==specs[3]["seed"]: raise RuntimeError("Injected worker failure")
            return circuit_task(task)
        try:run_tasks(specs,directory,fail)
        except RuntimeError:events.append({"event":"injected_failure","completed":len(list(Path(directory).glob("*.json")))})
        resumed=run_tasks(specs,directory,circuit_task)
        events.append(dict(event="resumed",reused=sum(s=="reused" for s,_ in resumed),computed=sum(s=="computed" for s,_ in resumed),matches=all(x==y for (_,x),y in zip(resumed,baseline))))
    (OUT/"restart_evidence.json").write_text(json.dumps(events,indent=2)+"\n")
    metadata=dict(backend="local CPU NumPy; synthetic scheduler; ideal shot sampling; no QPU or Slurm execution",seed=SEED,python=platform.python_version(),numpy=np.__version__,matplotlib=matplotlib.__version__,logical_cpus_reported=os.cpu_count(),platform=platform.platform(),hardware_runs=0,local_cpu_observations=len(timed),scheduling_conditions=len(sched),feedback_conditions=len(feedback_rows),estimate_replicates=len(est),optimization_rows=len(training),ground_energy=ground)
    (OUT/"metadata.json").write_text(json.dumps(metadata,indent=2)+"\n")
    print(json.dumps(metadata,indent=2));print(events)
if __name__=="__main__": main()
