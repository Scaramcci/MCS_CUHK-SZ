"""Run the supplied tutorial's development rounds locally, preserving its source notebook."""
import json
import os
from pathlib import Path

import torch
from transformers import set_seed

root = Path(__file__).resolve().parents[1]
cells = json.loads((root/"Ref_code_RSI_Baseline.ipynb").read_text())["cells"]
work = Path("tutorial-dev")
work.mkdir(exist_ok=True)
os.chdir(work)
os.environ["IMPROVER_API_KEY"] = ""
set_seed(42)
scope = {"torch": torch, "__name__": "__main__"}
for index in [4,6,8,9,12,13,14,16,17,19,20,21,22,23,25,29,30,31,32]:
    code = "".join(cells[index]["source"])
    if index == 6:
        code = code.replace('"Qwen/Qwen2.5-0.5B"',repr(str(root/"models/tutorial")))
    print("Running notebook cell",index,flush=True)
    exec(compile(code,f"tutorial-cell-{index}","exec"),scope)
    if index in [16,22,25,32]:
        for key in ["r0_records","r1_records","r2_records","r3_records","best_cfg"]:
            if key in scope:
                Path(key+".json").write_text(json.dumps(scope[key],default=str))
