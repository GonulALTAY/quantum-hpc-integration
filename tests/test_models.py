import unittest,tempfile,json
from pathlib import Path
import numpy as np
from hybrid.scheduling import *
from hybrid.variational import *
from hybrid.checkpoints import *
from hybrid.local_cpu import circuit_task,run

class Scheduling(unittest.TestCase):
    def setUp(self):self.work=[Work(str(i),.2+.02*i,.03,.1,256) for i in range(8)]
    def test_invalid_work(self):
        with self.assertRaises(ValueError):Work("x",-1,.2,0,12)
    def test_invalid_model(self):
        with self.assertRaises(ValueError):Model(cpu_workers=0)
    def test_resource_invariance(self):
        a=independent(self.work,batch=1)[1];b=independent(self.work,batch=4)[1]
        self.assertAlmostEqual(a["qpu_active_s"],b["qpu_active_s"]);self.assertEqual(a["total_shots"],b["total_shots"])
    def test_requests(self):
        self.assertEqual(independent(self.work,batch=3)[1]["requests"],3)
    def test_qpu_serial(self):
        rows,_=independent(self.work,batch=4)
        self.assertTrue(all(a["qpu_end"]<=b["qpu_start"] for a,b in zip(rows,rows[1:])))
    def test_dependencies(self):
        rows,s=independent(self.work,batch=3)
        for r in rows:
            self.assertLessEqual(r["prep_end"],r["qpu_start"]);self.assertLessEqual(r["qpu_end"],r["result_release"]);self.assertLessEqual(r["result_release"],r["post_start"])
        self.assertAlmostEqual(s["makespan_s"],max(r["post_end"] for r in rows))
    def test_worker_exclusion(self):
        rows,_=independent(self.work,Model(cpu_workers=2),batch=3)
        for phase in ("prep","post"):
            for worker in range(2):
                a=sorted([r for r in rows if r[phase+"_worker"]==worker],key=lambda r:r[phase+"_start"])
                self.assertTrue(all(x[phase+"_end"]<=y[phase+"_start"]+1e-12 for x,y in zip(a,a[1:])))
    def test_utilization_bounds(self):
        self.assertTrue(0<=independent(self.work)[1]["utilization"]<=1)
    def test_batch_hold(self):
        rows,_=independent(self.work,batch=8)
        self.assertEqual(len({r["result_release"] for r in rows}),1)
    def test_duplicate_reject(self):
        with self.assertRaises(ValueError):independent([self.work[0]]*2)
    def test_feedback_dependency(self):
        rows,_=feedback(6)
        self.assertTrue(all(a["qpu_end_s"]<=b["ready_s"] for a,b in zip(rows,rows[1:])))
    def test_feedback_amortization(self):
        m=Model(queue_per_request=.4)
        a=feedback(5,m,session=False)[1];b=feedback(5,m,session=True)[1]
        self.assertAlmostEqual(a["makespan_s"]-b["makespan_s"],4*.4)
        self.assertEqual(a["qpu_active_s"],b["qpu_active_s"])
    def test_memory(self):
        self.assertEqual(simulator_bytes(30,16,1),16*2**30)
    def test_budget(self):
        self.assertEqual(budget_limit(10,100,.1,.001,5),10)

class Variational(unittest.TestCase):
    def test_matrix_and_formula(self):
        for t in np.linspace(-np.pi,np.pi,11):self.assertAlmostEqual(exact(t),.9*np.cos(t)+.6*np.sin(t))
    def test_ground(self):
        self.assertAlmostEqual(np.linalg.eigvalsh(H)[0],-np.sqrt(.9**2+.6**2))
    def test_shift_exact(self):
        for t in np.linspace(-3,3,9):self.assertAlmostEqual((exact(t+np.pi/2)-exact(t-np.pi/2))/2,-.9*np.sin(t)+.6*np.cos(t))
    def test_alloc_total(self):
        for n in [2,3,512]:
            for w in [[0,0],[1,3],[0,1],[1,0]]:
                v=allocation(n,w);self.assertEqual(v.sum(),n);self.assertTrue((v>=1).all())
    def test_alloc_variance(self):
        # Continuous optimum ratios; integer rounding only perturbs slightly.
        v=allocation(10000,[1,3]);self.assertLess(abs(v[1]/v[0]-3),.003)
    def test_invalid_alloc(self):
        with self.assertRaises(ValueError):allocation(1,[1,1])
    def test_shot_budgets(self):
        for mode in ("uniform","pilot","pilot-guarded","oracle"):
            _,info=estimate(.75,512,np.random.default_rng(1),mode)
            self.assertEqual(info["production_x"]+info["production_z"]+info["pilot_shots"],512)
    def test_guarded_minimum(self):
        for seed in range(20):
            _,info=estimate(.01,512,np.random.default_rng(seed),"pilot-guarded")
            self.assertGreaterEqual(min(info["production_x"],info["production_z"]),48)
    def test_seed_reproducibility(self):
        for mode in ("uniform","pilot","pilot-guarded"):
            self.assertEqual(estimate(.4,512,np.random.default_rng(9),mode),estimate(.4,512,np.random.default_rng(9),mode))
    def test_measured_mean_consistent(self):
        # Deterministic test of a statistical property, not a universal guarantee.
        rng=np.random.default_rng(79);vals=[estimate(.8,512,rng)[0] for _ in range(2000)]
        self.assertLess(abs(np.mean(vals)-exact(.8)),.009)
    def test_train_budget_and_diagnostics(self):
        rows=train(79,steps=20,shots_per_energy=256)
        self.assertEqual(rows[-1]["cumulative_shots"],20*2*256)
        self.assertLess(rows[-1]["exact_diagnostic"],-.95)
    def test_pilot_budget_error(self):
        with self.assertRaises(ValueError):estimate(.3,20,np.random.default_rng(1),"pilot")

class Resilience(unittest.TestCase):
    def test_order_independent_identity(self):
        self.assertEqual(task_id({"a":1,"b":2}),task_id({"b":2,"a":1}))
    def test_config_change_identity(self):
        self.assertNotEqual(task_id({"seed":1,"revision":"v1"}),task_id({"seed":1,"revision":"v2"}))
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            t={"seed":1};self.assertIsNone(load(d,t));commit(d,t,{"x":5})
            self.assertEqual(load(d,t),{"x":5})
    def test_tamper_detected(self):
        with tempfile.TemporaryDirectory() as d:
            t={"seed":1};p=commit(d,t,{"x":5})
            obj=json.loads(p.read_text());obj["task"]["seed"]=3;p.write_text(json.dumps(obj))
            with self.assertRaises(ValueError):load(d,t)
    def test_resume(self):
        with tempfile.TemporaryDirectory() as d:
            tasks=[{"seed":x} for x in range(4)]
            def fail(t):
                if t["seed"]==2:raise RuntimeError("injected")
                return {"seed":t["seed"]}
            with self.assertRaises(RuntimeError):run_tasks(tasks,d,fail)
            self.assertEqual(len(list(Path(d).glob("*.json"))),2)
            result=run_tasks(tasks,d,lambda t:t)
            self.assertEqual([s for s,_ in result],["reused","reused","computed","computed"])
    def test_no_checkpoint_when_failure(self):
        with tempfile.TemporaryDirectory() as d:
            t={"seed":1}
            def fail(x):raise RuntimeError()
            with self.assertRaises(RuntimeError):run_tasks([t],d,fail)
            self.assertIsNone(load(d,t))
    def test_local_cpu_normalization(self):
        v=circuit_task({"seed":42,"qubits":7,"layers":3})
        self.assertAlmostEqual(v["norm"],1);self.assertTrue(0<=v["p_lsb_one"]<=1)
    def test_cpu_parallel_matches_serial(self):
        specs=[{"seed":i,"qubits":6,"layers":2} for i in range(3)]
        a,_=run(specs,1);b,_=run(specs,2)
        self.assertEqual(a,b)

if __name__=="__main__":unittest.main()
