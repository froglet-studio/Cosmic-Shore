import numpy as np, pickle, os
from forms import prepare
from sim import trajectory
from feats import zfeat
from metrics import neighbours
TRAIN = ["Basker", "Pike", "Marlin", "Manta", "Octopus", "Squid", "Turtle", "Crab", "Seahorse", "Axolotl", "Albatross",
         "Dragonfly", "Clawfish", "Narwhal"]
TEST = ["Shark", "Hammerhead", "Brittlestar_flat", "Brittlestar", "Ray", "Eel", "Nettle", "Tadpole", "Wolf"]
CACHE = os.environ.get("TURN_LAB_CACHE", os.path.join(os.environ.get("TMPDIR", "/tmp"), "turn_lab_cache"))

def forms(names):
    os.makedirs(CACHE, exist_ok=True); out = []
    for n in names:
        p = f"{CACHE}/form_{n}.pkl"
        if not os.path.exists(p): pickle.dump(prepare(n), open(p, "wb"))
        out.append(pickle.load(open(p, "rb")))
    return out

def trajs(seeds, kind="wander"):
    out = []
    for s in seeds:
        p = f"{CACHE}/tr_{kind}_{s}_v{os.environ.get('VEL','0')}.pkl"
        if not os.path.exists(p):
            tr = trajectory(s, kind=kind); tr["Z"] = zfeat(tr); pickle.dump(tr, open(p, "wb"))
        out.append(pickle.load(open(p, "rb")))
    return out
