"""Local CPU statevector workload for parallel independent task experiments.
Small circuits, not a device or distributed simulator. Results are deterministic.
"""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import time,os

def circuit_task(spec):
    n=int(spec["qubits"]);seed=int(spec["seed"]);layers=int(spec["layers"])
    if not 1<=n<=18 or layers<1:raise ValueError("Invalid local circuit")
    rng=np.random.default_rng(seed);v=np.zeros(2**n,complex);v[0]=1
    for _ in range(layers):
        for q in range(n):
            angle=rng.uniform(0,2*np.pi); c,s=np.cos(angle/2),np.sin(angle/2)
            view=v.reshape(-1,2,1<<q)
            lo=view[:,0,:].copy();hi=view[:,1,:].copy()
            view[:,0,:]=c*lo-s*hi;view[:,1,:]=s*lo+c*hi
        if n>1:
            # CNOT q0 (LSB) to q1; swap amplitude pairs with q0 set.
            a=np.arange(1,len(v),4);b=a+2;v[a],v[b]=v[b].copy(),v[a].copy()
    norm=float(np.linalg.norm(v))
    p=float(np.sum(abs(v[1::2])**2))
    return {"norm":norm,"p_lsb_one":p,"seed":seed}

def run(specs,workers=1):
    t=time.perf_counter()
    if workers==1: values=list(map(circuit_task,specs))
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            values=list(pool.map(circuit_task,specs))
    return values,time.perf_counter()-t
