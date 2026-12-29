"""The fields the game ships (../field_<name>.json and their single-matrix twins ../field_<name>_matrix.json) in the
bench's model format (evaluate.field_run)."""
import json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))


def model(name):
    d = json.load(open(os.path.join(HERE, f"../field_{name}.json"))); W = d["W"]; M = d["M"]
    hid = len(W["b1"]); hz = len(W["z1"]) // 48
    P = {k: np.array(v, np.float64) for k, v in W.items()}
    P["p1"] = P["p1"].reshape(6, hid); P["p2"] = P["p2"].reshape(hid, hid); P["p3"] = P["p3"].reshape(hid, M)
    P["z1"] = P["z1"].reshape(48, hz); P["z2"] = P["z2"].reshape(hz, 6 * M)
    return dict(P=P, cfg=dict(param=d["param"], M=M))


def matrix(name):
    d = json.load(open(os.path.join(HERE, f"../field_{name}_matrix.json")))
    return np.array(d["Wz"], np.float64).reshape(48, 6 * d["M"])
