"""Build the lab's Hybrid Creatures page: hybrid3d model.pt -> weights.json -> nca_hybrid.js (window.NcaHybrid,
the same runtime as the lab's NCA lizard) -> inlined into hybrid_src.html -> hybrid.html.

    python3 Tools/NCA/hybrid_viewer/build_hybrid_viewer.py --model /mnt/project-files/hybrid3d/h1/model.pt --note "h1 step 3000"
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
NCA = os.path.dirname(HERE)
CREATURES = os.path.join(NCA, "..", "Ecology", "flight", "creatures")

ap = argparse.ArgumentParser()
ap.add_argument("--model", required=True)
ap.add_argument("--note", default="")
ap.add_argument("--lib", default=os.path.join(HERE, "library.json"), help="rule library: which models the page offers, their animals and surprises")
a = ap.parse_args()
sys.path.insert(0, NCA)
from hybrid3d import export, GENOME  # noqa: E402
from hybrid7 import load_targets  # noqa: E402
import torch  # noqa: E402
sys.path.insert(0, CREATURES)
from build_nca_creature import pack  # noqa: E402


def lib_entries(spec_path):
    """Pack every library rule (f16, same packed form the runtime embeds) with its animals' names, codes, colours."""
    spec = json.load(open(spec_path))
    _, codes, names = load_targets()
    out = []
    for r in spec["rules"]:
        mp = r["model"] if os.path.isabs(r["model"]) else os.path.normpath(os.path.join(HERE, r["model"]))
        sd = torch.load(mp, map_location="cpu")
        w = {"channel_n": 16, "hidden": int(sd["w1"].shape[0]), "fire_rate": 0.5, "D": 24, "H": 56, "W": 72, "period": 8, "frames": 8,
             "tensors": {k: pack(sd[k].numpy(), "f16") for k in ("w1", "b1", "w2", "b2")}}
        n = r.get("forms", 7)
        forms = [{"name": names[i], "code": [float(v) for v in codes[i]], "colour": spec["colours"][names[i]]} for i in range(n)]
        e = {k: v for k, v in r.items() if k not in ("model", "forms")}
        out.append({**e, "forms": forms, "weights": w})
    return out

export(a.model, os.path.join(HERE, "weights.json"), note=a.note)
subprocess.run([sys.executable, os.path.join(CREATURES, "build_nca_creature.py"), "--weights", os.path.join(HERE, "weights.json"),
                "--out", os.path.join(HERE, "nca_hybrid.js"), "--global", "NcaHybrid"], check=True)
src = open(os.path.join(HERE, "hybrid_src.html"), encoding="utf-8").read()
mods = [os.path.join(HERE, "nca_hybrid.js")] + [os.path.join(CREATURES, n) for n in ("nca_creature.js", "nca_whale.js", "nca_jelly.js")]
js = "\n".join(open(m, encoding="utf-8").read() for m in mods).replace("</script", "<\\/script")
for k in ("/*__NCA__*/", "/*__GENOME__*/", "/*__NOTE__*/", "/*__LIB__*/"):
    assert src.count(k) == 1, k
out = src.replace("/*__NCA__*/", js).replace("/*__GENOME__*/[13, 14, 15]", json.dumps(list(GENOME))).replace("/*__NOTE__*/''", json.dumps(a.note)).replace("/*__LIB__*/[]", json.dumps(lib_entries(a.lib)))
open(os.path.join(HERE, "hybrid.html"), "w", encoding="utf-8").write(out)
print(f"hybrid.html {len(out) // 1024} KB ({a.note})")
