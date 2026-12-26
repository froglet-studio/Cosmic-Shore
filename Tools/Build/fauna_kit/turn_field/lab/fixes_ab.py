"""A/B each remaining turn-field fix against the game as shipped (matrix field, balanced; 9 unseen bodies x 4 unseen
paths; the game's 0.1 s history low-pass and 0.2 s steering smoothing). Ribbon judder/pop in % body length."""
import os, sys, json, pickle, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from multiprocessing import Pool
from data import forms, TEST
from metrics import run, score
from evaluate import field_run
from sim import trajectory
from feats import zfeat
from shipped import model, matrix
LIN = matrix("balanced"); MOD = model("balanced")
ZMAX = np.array(json.load(open(os.path.join(HERE, "../field_balanced.json")))["zmax"])
def lin_mod(scale=None):
    m2 = dict(MOD); P = dict(m2["P"]); eps = 1e-5; P["z1"] = np.eye(48)*eps; P["z2"] = LIN/eps; m2["P"] = P; return m2
LM = lin_mod()
def ema_z(Z, tau=0.1, dt=1/30):
    a = 1-np.exp(-dt/tau); out = Z.copy()
    for i in range(1, len(Z)): out[i] = out[i-1] + (Z[i]-out[i-1])*a
    return out
def zs(tr): return np.clip(ema_z(zfeat(tr)), -ZMAX, ZMAX)
def run_with_A_scale(fm, tr, scale):
    """field_run with A scaled per frame (the cap): z is linear into A for the matrix, so scale z."""
    t2 = dict(tr); t2["Z"] = tr["Z"]*scale[:, None]; return field_run(LM, fm, t2)
def offsets(fm, tr):
    W = field_run(LM, fm, tr)[0]; R = run("rigid", fm, tr)[0]; return (W-R)/fm["L"]
KINDS = {"jostled+smooth": ("jostle", 0.2), "calm+smooth": ("wander", 0.2), "u-turns+smooth": ("uturn", 0.2)}
def job(args):
    name, kname = args; kind, tau = KINDS[kname]; fm = forms([name])[0]; out = {}
    for s in range(200, 204):
        tr = trajectory(s, kind=kind, tau=tau, head_smooth=tau > 0); tr["Z"] = zs(tr); nw = tr["nw"]
        base = score(fm, tr, field_run(LM, fm, tr)); rig = score(fm, tr, run("rigid", fm, tr))
        r = {"slip_ship": base["slip"]/rig["slip"], "stretch_ship": base["stretch"]}
        # BLEND: what is drawn at each sample time is the previous sample (one-sample delay)
        tb = dict(tr); tb["Z"] = np.concatenate([tr["Z"][:1], tr["Z"][:-1]]); b = score(fm, tb, field_run(LM, fm, tb))
        r["slip_blend"] = b["slip"]/rig["slip"]; r["stretch_blend"] = b["stretch"]
        # LATE SAMPLE: the shipped history is one 60 Hz frame stale = half a sample: late = half a sample fresher
        tl = dict(tr); tl["Z"] = np.concatenate([tr["Z"][1:], tr["Z"][-1:]])*0.5 + tr["Z"]*0.5; l = score(fm, tl, field_run(LM, fm, tl))
        r["slip_late"] = l["slip"]/rig["slip"]
        # CAP at 0.4 L: per frame, largest vertex offset; shrink A so it fits
        o = offsets(fm, tr); mx = np.linalg.norm(o, axis=2).max(1)
        sc = np.minimum(1, 0.4/np.maximum(mx, 1e-9)); r["capped_frames"] = float((mx[nw:] > 0.4).mean()*100); r["max_offset"] = float(mx[nw:].max())
        c = score(fm, tr, run_with_A_scale(fm, tr, sc)); r["slip_cap"] = c["slip"]/rig["slip"]; r["stretch_cap"] = c["stretch"]
        oc = offsets(fm, dict(tr, Z=tr["Z"]*sc[:, None])); r["max_offset_cap"] = float(np.linalg.norm(oc, axis=2).max(1)[nw:].max())
        # HITCH: a 0.25 s stall every 2 s. Shipped: the 7 owed samples are copies of the end pose. Fixed: placed along
        # the frame's motion (= the true path here). Pop = largest jump of a vertex's bend between drawn frames.
        X, R = tr["X"].copy(), tr["R"].copy(); hits = list(range(nw + 10, len(X) - 9, 60))
        for h in hits: X[h:h+7] = X[h+7]; R[h:h+7] = R[h+7]
        th = dict(tr, X=X, R=R); th["Z"] = zs(th)
        oh = offsets(fm, th); of = o
        def pop(oo):   # drawn frames during a stall: the frame before it, then the frame after it
            return float(np.mean([np.linalg.norm(oo[h+7]-oo[h-1], axis=1).max() for h in hits])*100)
        def settle(oo, ref):  # how far the bend is off the true path's bend in the 0.5 s after the stall
            return float(np.mean([np.abs(oo[h+7:h+22]-ref[h+7:h+22]).max() for h in hits])*100)
        r["pop_ship"] = pop(oh); r["pop_fix"] = pop(of); r["after_ship"] = settle(oh, of)
        # FADE SNAP: if a fade drops the rows mid-turn, the body snaps by its whole bend: its size while turning
        dev = np.linalg.norm(o, axis=2).max(1)[nw:]; turning = dev > 0.02
        r["snap_median"] = float(np.median(dev[turning])*100) if turning.any() else 0.0
        r["snap_p90"] = float(np.percentile(dev[turning], 90)*100) if turning.any() else 0.0
        for k, v in r.items(): out.setdefault(k, []).append(v)
    return name, kname, {k: float(np.mean(v)) for k, v in out.items()}
if __name__ == "__main__":
    with Pool(4) as p: R = p.map(job, [(n, k) for k in KINDS for n in TEST])
    res = {}
    for n, k, o in R: res.setdefault(k, {})[n] = o
    json.dump(res, open(os.path.join(os.environ.get("TMPDIR", "/tmp"), "fixes_ab.json"), "w"), indent=0)
    for k in KINDS:
        g = lambda q: np.mean([res[k][n][q] for n in TEST]); mx = lambda q: np.max([res[k][n][q] for n in TEST])
        print(f"{k}: slip ship {g('slip_ship'):.3f}x blend {g('slip_blend'):.3f}x late {g('slip_late'):.3f}x cap {g('slip_cap'):.3f}x | "
              f"stretch ship {g('stretch_ship'):.2f}% blend {g('stretch_blend'):.2f}% cap {g('stretch_cap'):.2f}% | capped frames {g('capped_frames'):.2f}% "
              f"max offset {mx('max_offset'):.2f}L -> {mx('max_offset_cap'):.2f}L | hitch pop ship {g('pop_ship'):.1f}% fix {g('pop_fix'):.1f}% after {g('after_ship'):.1f}% | "
              f"fade snap median {g('snap_median'):.1f}% p90 {g('snap_p90'):.1f}%", flush=True)
