"""Reference for the game's ShapeshifterRagdoll (harness bar B20): the lab's ragdoll chain (sim.py drag_chain,
stiffness 0.5, 30 Hz) on three corpus bodies over a jostled turn, as body-space vertices (every fourth) at two frames.
    python3 Tools/Build/fauna_kit/shapeshifter/turns_lab/ragdoll_ref.py > Tools/Build/shapeshifter_harness/ragdoll_reference.json"""
import json, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decode import load
from sim import trajectory, drag_chain

def main():
    out = []
    tr = trajectory(301, seconds=3.0, warm=1.0, kind="jostle")
    T = 90; tr = {k: (v[:T] if isinstance(v, np.ndarray) else v) for k, v in tr.items()}
    frames = [45, 89]
    for name in ["Tadpole", "Brittlestar"]:
        m = load(name); m["L"] = float(np.ptp(m["V"], 0).max())
        W, _ = drag_chain(m, tr, stiff=0.5)
        local = {str(f): np.einsum("ji,nj->ni", tr["R"][f], W[f]-tr["X"][f])[::4].round(5).ravel().tolist() for f in frames}
        out.append(dict(name=name, L=m["L"], local=local))
    print(json.dumps(dict(X=tr["X"].round(6).tolist(), R=[r.ravel().round(8).tolist() for r in tr["R"]], frames=frames, bodies=out)))
main()
