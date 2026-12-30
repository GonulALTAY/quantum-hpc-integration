"""Two-qubit hybrid variational model, with independent grouped measurements.
Ansatz Ry(theta) on q0 then CX, state cos(theta/2)|00>+sin(theta/2)|11>.
H=0.5 ZI + 0.4 IZ + 0.6 XX. ZI and IZ share one measurement basis
and are perfectly correlated within this ansatz (coefficient sum = 0.9).
"""
import numpy as np
COEFF=np.array([.9,.6])
H=np.array([[.9,0,0,.6],[0,.1,.6,0],[0,.6,-.1,0],[.6,0,0,-.9]])

def ansatz(t):
    return np.array([np.cos(t/2),0,0,np.sin(t/2)])
def exact(t):
    v=ansatz(t);return float(v@H@v)
def means(t):
    return np.array([np.cos(t),np.sin(t)])
def variances(t):
    return COEFF**2*(1-means(t)**2)
def allocation(total,weights,minimum=1):
    """Largest remainder rounding after reserving a minimum for each group."""
    w=np.asarray(weights,float)
    if w.shape!=(2,) or not np.all(np.isfinite(w)) or np.any(w<0) or not isinstance(total,int) or minimum<1 or total<2*minimum:
        raise ValueError("Invalid allocation")
    if w.sum()==0:w=np.ones(2)
    raw=(total-2*minimum)*w/w.sum()
    counts=np.floor(raw).astype(int)+minimum
    order=np.argsort(-(raw-np.floor(raw)),kind="stable")
    for i in order[:total-int(counts.sum())]:counts[i]+=1
    return counts

def measure(t,counts,rng):
    counts=np.asarray(counts,dtype=int)
    if counts.shape!=(2,) or np.any(counts<1): raise ValueError("Invalid shots")
    k=rng.binomial(counts,np.clip((1+means(t))/2,0,1))
    return 2*k/counts-1

def estimate(t,shots,rng,mode="uniform",pilot=16):
    """Unbiased production estimate conditional on separate pilot allocation.
    Pilot counts are discarded; all pilot shots count toward total budget.
    """
    if mode=="uniform":
        n=allocation(shots,[1,1]); spent=0
    elif mode in ("pilot","pilot-guarded"):
        if pilot<2 or shots<2*pilot+2: raise ValueError("Insufficient pilot budget")
        pilot_means=measure(t,[pilot,pilot],rng)
        # Sample variance corrected for the pilot size. Include a one-shot floor.
        std=np.sqrt(np.maximum(0,(1-pilot_means**2)*pilot/(pilot-1)))
        production=shots-2*pilot
        # Guarded variant prevents a noisy zero-variance pilot from starving a group.
        minimum=max(1,production//10) if mode=="pilot-guarded" else 1
        n=allocation(production,np.maximum(abs(COEFF)*std,1e-6),minimum=minimum)
        spent=2*pilot
    elif mode=="oracle":
        # Ideal diagnostic: uses known analytic variances; unavailable in general.
        n=allocation(shots,np.sqrt(variances(t)));spent=0
    else: raise ValueError("Unknown allocation mode")
    e=float(COEFF@measure(t,n,rng))
    return e,dict(production_z=int(n[0]),production_x=int(n[1]),pilot_shots=spent,total_shots=int(sum(n)+spent))

def gradient(t,shots_per_energy,rng,mode="uniform"):
    ep,ap=estimate(t+np.pi/2,shots_per_energy,rng,mode)
    em,am=estimate(t-np.pi/2,shots_per_energy,rng,mode)
    return (ep-em)/2,ap["total_shots"]+am["total_shots"]

def train(seed,steps=24,shots_per_energy=512,lr=.3,mode="uniform",initial=.4):
    rng=np.random.default_rng(seed);theta=initial;spent=0;rows=[]
    for k in range(steps):
        g,cost=gradient(theta,shots_per_energy,rng,mode)
        spent+=cost
        rows.append(dict(step=k,theta=theta,exact_diagnostic=exact(theta),gradient_estimate=g,cumulative_shots=spent))
        theta-=lr*g
    rows.append(dict(step=steps,theta=theta,exact_diagnostic=exact(theta),gradient_estimate=None,cumulative_shots=spent))
    # The exact diagnostic is for local analysis; no extra measurement budget, never used by optimiser.
    return rows
