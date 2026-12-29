"""Learn a turn field: offset(p, z) = A(z) @ phi(p). phi = per-vertex basis (bakeable into the mesh), A(z) = a
bias-free tanh MLP of the turn history (one small matrix per creature per frame; zero when swimming straight)."""
import os, sys, time, json, pickle, numpy as np
import jax, jax.numpy as jnp, optax
from data import forms, trajs, TRAIN, TEST
from metrics import neighbours
from sim import DT
jax.config.update("jax_platforms", "cpu")
cfg = dict(param="disp", M=24, hid=64, hz=64, steps=3000, lr=2e-3, bf=6, bt=12, w_st=0.3, w_h=0.3, w_a=0.05, w_d=0.02, w_limb=0.5,
           seed=0, H=0.02, out="runs/f0", w_hf=0.0, mix=0, init="", hw=4)
for a in sys.argv[1:]:
    k, v = a.split("="); cfg[k] = type(cfg[k])(v) if k in cfg else v
os.makedirs(cfg["out"], exist_ok=True)
FS = forms(TRAIN); TR = trajs(range(100, 124)) + (trajs(range(300, 324), kind="jostle") if cfg["mix"] else [])
up, dn = neighbours(FS[0]); E = FS[0]["E"]; trunk = FS[0]["strand"] == 16
FEAT = jnp.array(np.stack([f["feat"] for f in FS]))                  # (F,N,6)
VV = jnp.array(np.stack([f["V"] for f in FS]), jnp.float32)
LL = jnp.array([f["L"] for f in FS], jnp.float32)
HEAD = jnp.array(np.stack([f["head"] for f in FS]), jnp.float32)
L0 = jnp.array(np.stack([np.linalg.norm(f["V"][E[:, 0]]-f["V"][E[:, 1]], axis=1) for f in FS]), jnp.float32)
X = jnp.array(np.stack([t["X"] for t in TR]), jnp.float32); R = jnp.array(np.stack([t["R"] for t in TR]), jnp.float32)
S = jnp.array(np.stack([t["S"] for t in TR]), jnp.float32); Z = jnp.array(np.stack([t["Z"] for t in TR]))
NW = TR[0]["nw"]; T = X.shape[1]; DZ = Z.shape[2]

def init(key):
    k = jax.random.split(key, 6); M, h, hz = cfg["M"], cfg["hid"], cfg["hz"]
    g = lambda kk, a, b: jax.random.normal(kk, (a, b))*np.sqrt(1.0/a)
    return dict(p1=g(k[0], 6, h), b1=jnp.zeros(h), p2=g(k[1], h, h), b2=jnp.zeros(h), p3=g(k[2], h, M), b3=jnp.zeros(M),
                z1=g(k[3], DZ, hz), z2=g(k[4], hz, (6 if cfg["param"] == "rot" else 3)*M)*0.1)

def phi(P, feat):
    h = jnp.tanh(feat @ P["p1"] + P["b1"]); h = jnp.tanh(h @ P["p2"] + P["b2"]); return h @ P["p3"] + P["b3"]

def amat(P, z):
    return (jnp.tanh(z @ P["z1"]) @ P["z2"]).reshape(z.shape[:-1] + (-1, cfg["M"]))

def offsets(A, ph, p):
    """A (t,3|6,M), ph (N,M), p (N,3) in body units -> offsets (t,N,3)."""
    if cfg["param"] == "disp":
        return jnp.einsum("tkm,nm->tnk", A, ph)
    w = jnp.einsum("tkm,nm->tnk", A[:, :3], ph); d = jnp.einsum("tkm,nm->tnk", A[:, 3:], ph)
    th = jnp.sqrt((w**2).sum(-1, keepdims=True)+1e-12); k = w/th
    pp = jnp.broadcast_to(p[None], w.shape)
    rot = pp*jnp.cos(th) + jnp.cross(k, pp)*jnp.sin(th) + k*(k*pp).sum(-1, keepdims=True)*(1-jnp.cos(th))
    return rot - pp + d

def world(P, fi, feat, ti, ts):
    """vertices of form fi on trajectory ti at frames ts: (len(ts), N, 3), with the offsets."""
    ph = phi(P, feat)                                         # (N,M)
    A = amat(P, Z[ti, ts])                                    # (t,3,M)
    o = offsets(A, ph, feat[:, :3])*LL[fi]
    body = VV[fi][None] + o + (feat[None, :, :3]*LL[fi]-VV[fi][None])     # feat may be nudged forward
    return X[ti, ts][:, None] + jnp.einsum("tij,tnj->tni", R[ti, ts], body), o

def sample_loss(P, fi, ti, t):
    hw = cfg["hw"]; ts = jnp.array([-1, 0, 1]) + t
    feat = FEAT[fi]; featf = feat.at[:, 2].add(cfg["H"])
    W, o = world(P, fi, feat, ti, ts); Wf, _ = world(P, fi, featf, ti, ts)
    Wr = X[ti, ts][:, None] + jnp.einsum("tij,nj->tni", R[ti, ts], VV[fi])
    Wrf = Wr + R[ti, ts][:, None, :, 2]*cfg["H"]*LL[fi]
    s = S[ti, ts]
    def slipdrag(W, Wf):
        v = (W[2]-W[0])/(2*DT); F = Wf[1]-W[1]; F = F/jnp.sqrt((F**2).sum(-1, keepdims=True)+1e-12)
        p = v-(v*F).sum(-1, keepdims=True)*F; sl = jnp.sqrt((p**2).sum(-1)+1e-10)/s[1]
        tg = W[1][up]-W[1][dn]; tg = tg/jnp.sqrt((tg**2).sum(-1, keepdims=True)+1e-12)
        vt = (v*tg).sum(-1, keepdims=True)*tg; vn = v-vt
        dr = ((vn**2).sum(-1)+0.1*(vt**2).sum(-1))/s[1]**2
        return sl, dr
    sl, dr = slipdrag(W, Wf); slr, drr = slipdrag(Wr, Wrf)
    l = jnp.sqrt(((W[1][E[:, 0]]-W[1][E[:, 1]])**2).sum(-1)+1e-12); l0 = L0[fi]
    st = jnp.where(l0 > 1e-4, jnp.abs(l/jnp.maximum(l0, 1e-9)-1), 0.).mean()*100
    on = o/LL[fi]
    head = (jnp.sqrt((on[1]**2).sum(-1)+1e-12)*HEAD[fi]).sum()/HEAD[fi].sum()*100
    acc = jnp.sqrt(((on[2]-2*on[1]+on[0])**2).sum(-1)+1e-12).mean()/DT**2
    dev = jnp.sqrt((on[1]**2).sum(-1)+1e-12).mean()*100
    if cfg["w_hf"] > 0:
        tw = jnp.arange(-hw, hw+1) + t
        ph = phi(P, feat); A = amat(P, Z[ti, tw]); ow = offsets(A, ph, feat[:, :3])      # body-frame offsets / L
        hf = jnp.sqrt(((ow[hw]-ow.mean(0))**2).sum(-1)+1e-12).mean()*100
    else: hf = jnp.float32(0)
    return dict(hf=hf, sl=sl.mean(), slr=slr.mean(), dr=dr[~trunk].mean(), drr=drr[~trunk].mean(), st=st, head=head, acc=acc, dev=dev)

def batch_loss(P, fis, tis, tts):
    r = jax.vmap(lambda f, ti, t: sample_loss(P, f, ti, t))(fis, tis, tts)
    m = {k: v.mean() for k, v in r.items()}
    loss = (m["sl"]/m["slr"] + cfg["w_limb"]*m["dr"]/m["drr"] + cfg["w_st"]*m["st"] + cfg["w_h"]*m["head"]
            + cfg["w_a"]*m["acc"] + cfg["w_d"]*m["dev"] + cfg["w_hf"]*m["hf"])
    return loss, m

if __name__ == "__main__":
    key = jax.random.PRNGKey(cfg["seed"]); P = init(key)
    if cfg["init"]: P = jax.tree_util.tree_map(jnp.asarray, pickle.load(open(cfg["init"]+"/model.pkl", "rb"))["P"])
    opt = optax.adam(optax.cosine_decay_schedule(cfg["lr"], cfg["steps"], 0.05)); st = opt.init(P)
    @jax.jit
    def step(P, st, fis, tis, tts):
        (l, m), g = jax.value_and_grad(batch_loss, has_aux=True)(P, fis, tis, tts)
        u, st = opt.update(g, st, P); return optax.apply_updates(P, u), st, l, m
    rng = np.random.default_rng(cfg["seed"]); t0 = time.time(); log = []
    for it in range(cfg["steps"]):
        n = cfg["bf"]*cfg["bt"]
        fis = jnp.array(rng.integers(0, len(FS), n)); tis = jnp.array(rng.integers(0, len(TR), n))
        tts = jnp.array(rng.integers(NW+cfg["hw"], T-1-cfg["hw"], n))
        P, st, l, m = step(P, st, fis, tis, tts)
        if it % 100 == 0 or it == cfg["steps"]-1:
            row = dict(it=it, loss=float(l), **{k: float(v) for k, v in m.items()}, sec=round(time.time()-t0))
            log.append(row); print(json.dumps(row), flush=True)
    pickle.dump(dict(P=jax.tree_util.tree_map(np.asarray, P), cfg=cfg), open(cfg["out"]+"/model.pkl", "wb"))
    json.dump(log, open(cfg["out"]+"/log.json", "w"))
