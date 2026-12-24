"""Scores for a turn. DRAG = resistive-force drag power of the skin moving through still water (normal motion of a
strand costs CN, motion along it CT), the quantity a slender swimmer's quasi-static motion minimises; reported as the
EXCESS over swimming straight, relative to the rigid turn. Plus stretch, head drift, smoothness."""
import numpy as np
from sim import DT, rigid, game_lag, path_follow, damped_chain, drag_chain
from decode import SIDES, RINGS
CN, CT = 1.0, 0.1

def neighbours(form):
    """index of the same-side vertex one ring up / down the strand (clamped)."""
    strand, ring = form["strand"], form["ring"]; k = np.array(SIDES)[strand]
    i = np.arange(len(strand)); up = np.where(ring < RINGS-1, i+k, i); dn = np.where(ring > 0, i-k, i)
    return up, dn

H = 0.02
def run(method, form, tr, **kw):
    """-> (W, Wf): world vertices, and world vertices nudged along the body's forward (for the local forward axis)."""
    V = form["V"]; f = np.array([0., 0, 1])*H*form["L"]
    if method == "rigid": return rigid(form, tr, V), rigid(form, tr, V+f)
    if method == "game_lag": return game_lag(form, tr, V, **kw), game_lag(form, tr, V+f, **kw)
    if method == "path": return path_follow(form, tr, V), path_follow(form, tr, V+f)
    if method == "drag": W, F = drag_chain(form, tr, **kw); return W, W+F*H*form["L"]
    raise ValueError(method)

def slip_of(W, Wf, S, xp=np):
    """speed of each vertex across its own local forward axis, over the swim speed: 0 = every piece of the body
    moves the way it faces (the head leads and the body follows its path); a rigid body swinging round its pivot
    sweeps its tail and head sideways."""
    v = (W[2:]-W[:-2])/(2*DT); F = (Wf-W)[1:-1]; F = F/(xp.sqrt((F**2).sum(-1, keepdims=True))+1e-12)
    p = v-(v*F).sum(-1, keepdims=True)*F
    return xp.sqrt((p**2).sum(-1)+1e-12)/S[1:-1, None]

def drag_terms(W, up, dn, S, xp=np):
    """(drag power per vertex, normal speed per vertex), both over the swim speed."""
    v = (W[2:]-W[:-2])/(2*DT)
    t = W[1:-1][:, up]-W[1:-1][:, dn]; t = t/(xp.sqrt((t**2).sum(-1, keepdims=True))+1e-12)
    vt = (v*t).sum(-1, keepdims=True)*t; vn = v-vt; n2 = (vn**2).sum(-1)
    return (CN*n2 + CT*(vt**2).sum(-1))/(S[1:-1, None]**2), xp.sqrt(n2+1e-12)/S[1:-1, None]

def straight_drag(form, up, dn):
    t = form["V"][up]-form["V"][dn]; t /= np.linalg.norm(t, axis=1, keepdims=True)+1e-12
    ft = t[:, 2]; return CN*(1-ft**2) + CT*ft**2

def score(form, tr, WW):
    W, Wf = WW
    nw = tr["nw"]; L = form["L"]; S = tr["S"]; up, dn = neighbours(form)
    D, Vn = drag_terms(W, up, dn, S); D = D[nw-1:]; Vn = Vn[nw-1:]
    trunk = form["strand"] == 16
    E = form["E"]; l0 = np.linalg.norm(form["V"][E[:, 0]]-form["V"][E[:, 1]], axis=1); ok = l0 > 1e-4*L
    l = np.linalg.norm(W[nw:, E[:, 0]]-W[nw:, E[:, 1]], axis=2)
    Rg = rigid(form, tr, form["V"]); o = (W-Rg)/L
    head = np.linalg.norm(o[nw:, form["head"]], axis=2)
    acc = np.linalg.norm(o[2:]-2*o[1:-1]+o[:-2], axis=2)/DT**2
    sl = slip_of(W, Wf, S)[nw-1:]
    ob = np.einsum("tji,tnj->tni", tr["R"], o)                       # offsets in the body frame
    k = 9; cs = np.cumsum(np.pad(ob, ((k//2+1, k//2), (0, 0), (0, 0)), mode="edge"), axis=0); sm = (cs[k:]-cs[:-k])/k
    hf = np.linalg.norm(ob-sm, axis=2)[nw:].mean()*100
    return dict(slip=float(sl.mean()), limb=float(D[:, ~trunk].mean()),
                stretch=float(np.abs(l/np.maximum(l0, 1e-9)-1)[:, ok].mean()*100), head=float(head.mean()*100),
                acc=float(acc[nw-1:].mean()), dev=float(np.linalg.norm(o[nw:], axis=2).mean()*100), hf=float(hf))
