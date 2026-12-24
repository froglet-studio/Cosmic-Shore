"""Per-form rest data for the turn bench: vertices, mesh edges, tree arc from the heart, chain levels, head."""
import numpy as np
from decode import load, NR, NT, NS, RINGS, SIDES, TRUNK, PARENT

F = np.array([0., 0., 1.])          # the game's forward (transform.forward = +z)

def _cum(P):  # (RINGS,3) -> cumulative arc (RINGS,)
    return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])

FLAT = {"Brittlestar_flat": ("Brittlestar", np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]))}   # disc in the swim plane, arm leading

def prepare(name, levels_per_L=12, K=16):
    if name in FLAT:
        base, Rm = FLAT[name]; m = load(base); m["name"] = name
        m["V"] = m["V"] @ Rm.T; m["P"] = m["P"] @ Rm.T; m["ctrl"] = m["ctrl"] @ Rm.T
    else:
        m = load(name)
    V, strand, ring, P, u = m["V"], m["strand"], m["ring"], m["P"], m["u"]
    L = float(np.ptp(V, 0).max())                     # body size (bounding box)
    # arc from heart along the strand tree, per strand ring
    arc = np.zeros((NS, RINGS)); base = np.zeros(NS)
    arc[TRUNK] = _cum(P[TRUNK])
    def at(par, uu):
        x = np.clip(np.nan_to_num(uu, nan=0.5), 0, 1)*(RINGS-1); i0 = int(min(np.floor(x), RINGS-2)); f = x-i0
        return arc[par, i0]*(1-f)+arc[par, i0+1]*f, i0, f
    order = [s for s in range(NS) if PARENT[s] == TRUNK] + list(range(NR))
    attach = {}
    for s in order:
        a0, i0, f = at(PARENT[s], u[s]); arc[s] = a0 + _cum(P[s]); attach[s] = (PARENT[s], i0, f)
    # chain decomposition: world(p) = x + R0*heart + sum_k R_k C_k ; segments ring->ring assigned to level by arc
    lev = lambda a: np.minimum((a/L*levels_per_L).astype(int), K-1)
    segs = {}   # strand -> (RINGS, K, 3) cumulative per-level sum from heart to ring j
    def strand_cum(s):
        if s in segs: return segs[s]
        C = np.zeros((RINGS, K, 3))
        if s == TRUNK:
            start = np.zeros((K, 3))
        else:
            par, i0, f = attach[s]; Cp = strand_cum(par)
            start = Cp[i0]*(1-f) + Cp[i0+1]*f
            # the bit along the parent's segment is approximated by interpolating cumulative sums (fine at 36 rings)
        C[0] = start
        for j in range(1, RINGS):
            d = P[s, j]-P[s, j-1]; k = lev(np.array([0.5*(arc[s, j]+arc[s, j-1])]))[0]
            C[j] = C[j-1]; C[j, k] += d
        segs[s] = C; return C
    for s in range(NS): strand_cum(s)
    heart = P[TRUNK, 0]
    cl = P[strand, ring]                                # centreline point of each vertex
    Cv = np.stack([segs[s][j] for s, j in zip(strand, ring)])     # (N,K,3)
    varc = arc[strand, ring]
    k_own = lev(varc)
    Cv[np.arange(len(V)), k_own] += V - cl               # cross-section offset rides the vertex's own level
    # sanity: heart + sum C = V
    err = np.abs(heart + Cv.sum(1) - V).max()
    # mesh edges
    T = m["T"]; E = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [0, 2]]]), 1), axis=0)
    s = V @ F; s_h = s.max()
    head = (s > s_h - 0.12*L) if np.ptp(s) > 0.4*L else (varc < 0.15*L)
    kind = (strand < NR).astype(float)                  # 1 ribbon, 0 tube
    feat = np.concatenate([V/L, varc[:, None]/L, (arc[strand, ring]-arc[strand, 0])[:, None]/L, kind[:, None]], 1)
    return dict(name=name, P=P, u=u, V=V, L=L, strand=strand, ring=ring, arc=varc, C=Cv, heart=heart, K=K, E=E, T=T,
                s=s, s_h=s_h, head=head, feat=feat.astype(np.float32), chain_err=err)

if __name__ == "__main__":
    for nm in ["Shark", "Brittlestar", "Manta", "Octopus"]:
        d = prepare(nm); print(nm, "L", round(d["L"], 3), "chain err", d["chain_err"], "max arc/L", round(d["arc"].max()/d["L"], 2),
                              "head verts", d["head"].sum(), "edges", len(d["E"]))
