"""Execute notebook Python code cells sequentially; no Jupyter kernel/UI test."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import json,contextlib,io
def main():
    total=0
    for p in sorted((Path(__file__).resolve().parents[1]/"labs").glob("*.ipynb")):
        doc=json.loads(p.read_text());env={"__name__":"__main__"};count=0
        for i,cell in enumerate(doc["cells"]):
            if cell["cell_type"]!="code":continue
            with contextlib.redirect_stdout(io.StringIO()):
                exec(compile("".join(cell["source"]),f"{p.name}:{i}","exec"),env)
            plt.close("all");count+=1
        print(f"PASS {p.name}: {count} cells");total+=count
    print(f"PASS {total} Python cells; no Jupyter UI validation")
if __name__=="__main__":main()
