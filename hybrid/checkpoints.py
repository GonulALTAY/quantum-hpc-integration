"""Small offline job manifest/checkpoint example; no scheduler or QPU credentials.
Atomic replacement protects against partially written results, not concurrent races.
Single writer per task ID required.
"""
from pathlib import Path
import hashlib,json,os,tempfile

def task_id(task):
    return hashlib.sha256(json.dumps(task,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def result_path(directory,task):
    return Path(directory)/(task_id(task)+".json")

def commit(directory,task,result):
    dst=result_path(directory,task);dst.parent.mkdir(parents=True,exist_ok=True)
    payload={"task_id":task_id(task),"task":task,"result":result}
    fd,p=tempfile.mkstemp(dir=dst.parent,prefix=".pending-")
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as f:
            json.dump(payload,f,sort_keys=True,allow_nan=False);f.flush();os.fsync(f.fileno())
        os.replace(p,dst)
    finally:
        if os.path.exists(p):os.unlink(p)
    return dst

def load(directory,task):
    dst=result_path(directory,task)
    if not dst.exists():return None
    payload=json.loads(dst.read_text())
    if payload["task_id"]!=task_id(task) or task_id(payload["task"])!=task_id(task):
        raise ValueError("Checkpoint identity mismatch")
    return payload["result"]

def run_tasks(tasks,directory,evaluate):
    records=[]
    for task in tasks:
        old=load(directory,task)
        if old is not None:records.append(("reused",old));continue
        result=evaluate(task) # an exception must not create a completed record
        commit(directory,task,result)
        records.append(("computed",result))
    return records
