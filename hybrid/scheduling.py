"""Deterministic timing model; all durations are synthetic seconds.
CPU preparation and CPU postprocessing each use their own worker pool.
One QPU serializes jobs; each batch waits for all its prep tasks.
"""
from dataclasses import dataclass
import heapq,math

@dataclass(frozen=True)
class Work:
    name: str
    prep: float
    qpu: float
    post: float
    shots: int
    def __post_init__(self):
        if not self.name or self.shots<=0 or any(not math.isfinite(x) or x<0 for x in (self.prep,self.qpu,self.post)):
            raise ValueError("Invalid workload")

@dataclass(frozen=True)
class Model:
    cpu_workers: int = 2
    request_overhead: float = .1
    initial_queue: float = 2.
    queue_per_request: float = .4
    per_shot: float = .0002
    def __post_init__(self):
        if not isinstance(self.cpu_workers,int) or self.cpu_workers<1 or any(not math.isfinite(x) or x<0 for x in (self.request_overhead,self.initial_queue,self.queue_per_request,self.per_shot)):
            raise ValueError("Invalid model")

def _assign(heap, ready, duration):
    available, worker=heapq.heappop(heap)
    start=max(available,ready); end=start+duration
    heapq.heappush(heap,(end,worker));return start,end,worker

def independent(work,model=Model(),batch=1):
    """One remote request per batch. Queue delays are explicit model inputs.
    Initial queue occurs after first batch is ready. The per-request delay is
    charged before each serial QPU batch (a simplifying conservative model).
    Prep and post pools are separate (not a shared pool).
    """
    work=list(work)
    if not work or not isinstance(batch,int) or batch<1 or len({w.name for w in work})!=len(work): raise ValueError("Invalid work or batch")
    prep=[(0.,i) for i in range(model.cpu_workers)]; post=prep.copy()
    prepared=[]
    for w in work:
        s,e,worker=_assign(prep,0,w.prep)
        prepared.append((w,s,e,worker))
    qend=0.;rows=[]
    for i in range(0,len(work),batch):
        block=prepared[i:i+batch]
        submit=max(x[2] for x in block)
        start=max(qend,submit)+model.request_overhead+model.queue_per_request+(model.initial_queue if i==0 else 0)
        qend=start
        for w,ps,pe,pw in block:
            run=w.qpu+w.shots*model.per_shot;qs=qend;qe=qs+run;qend=qe
            # The model releases results only when the batch finishes; set post later.
            rows.append(dict(name=w.name,batch=i//batch,prep_start=ps,prep_end=pe,prep_worker=pw,submit=submit,qpu_start=qs,qpu_end=qe,qpu_seconds=run,shots=w.shots,post_seconds=w.post))
        release=qend
        for row in rows[-len(block):]:
            s,e,wid=_assign(post,release,row["post_seconds"])
            row.update(result_release=release,post_start=s,post_end=e,post_worker=wid)
    span=max(r["post_end"] for r in rows)
    active=sum(r["qpu_seconds"] for r in rows)
    return rows,dict(makespan_s=span,qpu_active_s=active,utilization=active/span,requests=math.ceil(len(work)/batch),total_shots=sum(w.shots for w in work),cpu_workers_per_pool=model.cpu_workers)

def feedback(iterations,model=Model(),circuits_per_iteration=4,shots=256,circuit_overhead=.03,optimizer_s=.05,session=False):
    """Feedback-dependent rounds; no next iteration before current result.
    Session model removes subsequent per-request queue delay only, never
    eliminates classical work or request overhead. Not a vendor policy.
    """
    if not isinstance(iterations,int) or iterations<1 or circuits_per_iteration<1 or shots<1 or circuit_overhead<0 or optimizer_s<0: raise ValueError("Invalid feedback workflow")
    now=0.;rows=[]
    for k in range(iterations):
        ready=now+optimizer_s
        wait=model.request_overhead+(0 if session and k else model.queue_per_request)+(model.initial_queue if k==0 else 0)
        start=ready+wait
        active=circuits_per_iteration*(circuit_overhead+shots*model.per_shot)
        now=start+active
        rows.append(dict(iteration=k,ready_s=ready,qpu_start_s=start,qpu_end_s=now,wait_s=wait,qpu_active_s=active))
    return rows,dict(makespan_s=now,qpu_active_s=sum(x["qpu_active_s"] for x in rows),requests=iterations,shots=iterations*circuits_per_iteration*shots)

def simulator_bytes(qubits,complex_bytes=16,copies=3):
    if not isinstance(qubits,int) or qubits<0 or complex_bytes<=0 or copies<1: raise ValueError("Invalid memory parameters")
    return copies*(2**qubits)*complex_bytes

def budget_limit(seconds,shots,circuit_overhead,per_shot,circuits_per_iteration):
    cost=circuits_per_iteration*(circuit_overhead+shots*per_shot)
    if seconds<0 or shots<=0 or cost<=0 or circuits_per_iteration<=0: raise ValueError("Invalid budget")
    return math.floor(seconds/cost)
