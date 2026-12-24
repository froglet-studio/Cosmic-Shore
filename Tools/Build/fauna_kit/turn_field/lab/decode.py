"""Numpy port of eigen/genome.py's decoder for shapeshifter corpus npz files (relative genome)."""
import math, numpy as np, os
CORPUS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../shapeshifter/corpus")
NR, NT, NC, RINGS = 16, 16, 10, 36
NS = NR + NT
SIDES = [2]*NR + [3]*NT
TRUNK = NR
PARENT = [NR+i for i in range(NR)] + [-1] + [TRUNK]*(NT-1)

def bspline_matrix(n_ctrl=NC, n_out=RINGS, deg=3):
    k = deg
    knots = np.concatenate([np.zeros(k), np.linspace(0, 1, n_ctrl-k+1), np.ones(k)])
    u = np.linspace(0, 1, n_out); u[-1] -= 1e-9
    def N(i, p, x):
        if p == 0: return ((knots[i] <= x) & (x < knots[i+1])).astype(float)
        a = (x-knots[i])/(knots[i+p]-knots[i]) if knots[i+p] > knots[i] else 0*x
        b = (knots[i+p+1]-x)/(knots[i+p+1]-knots[i+1]) if knots[i+p+1] > knots[i+1] else 0*x
        return a*N(i, p-1, x) + b*N(i+1, p-1, x)
    return np.stack([N(i, k, u) for i in range(n_ctrl)], 1)
B = bspline_matrix()

def faces():
    T, base = [], 0
    for s, k in enumerate(SIDES):
        for j in range(RINGS-1):
            for c in range(k if k > 2 else 1):
                a0, a1 = base+j*k+c, base+j*k+(c+1) % k
                b0, b1 = base+(j+1)*k+c, base+(j+1)*k+(c+1) % k
                T += [(a0, a1, b1), (a0, b1, b0)]
        base += RINGS*k
    return np.array(T, np.int32)

def along(P, u):
    x = np.clip(np.nan_to_num(u, nan=0.5), 0, 1)*(RINGS-1)
    i0 = np.clip(np.floor(x), 0, RINGS-2).astype(int); f = (x-i0)[:, None]
    ar = np.arange(P.shape[0])
    return P[ar, i0]*(1-f) + P[ar, i0+1]*f

def absolute(trunk, u, off):
    ctrl = [None]*NS; ctrl[TRUNK] = trunk
    Pt = B @ trunk
    tubes = [s for s in range(NS) if PARENT[s] == TRUNK]
    a = along(np.repeat(Pt[None], len(tubes), 0), u[tubes])
    for k, s in enumerate(tubes): ctrl[s] = np.concatenate([a[k][None], a[k][None]+off[s]], 0)
    Ptube = np.stack([B @ ctrl[NR+i] for i in range(NR)])
    a = along(Ptube, u[:NR])
    for i in range(NR): ctrl[i] = np.concatenate([a[i][None], a[i][None]+off[i]], 0)
    return np.stack(ctrl)

def mesh(ctrl, width, roll):
    P = B @ ctrl                                     # (NS,RINGS,3)
    W = width @ B.T; A = roll @ B.T
    d = np.concatenate([P[:, 1:2]-P[:, 0:1], P[:, 2:]-P[:, :-2], P[:, -1:]-P[:, -2:-1]], 1)
    t = d/np.sqrt((d**2).sum(-1, keepdims=True)+1e-10)
    ref = np.array([0., 1, 0]); alt = np.array([1., 0, 0])
    r0 = np.where(np.abs(t[:, 0] @ ref)[:, None] > 0.9, alt, ref)
    n = np.cross(r0, t[:, 0]); n /= np.linalg.norm(n, axis=-1, keepdims=True)+1e-10
    ns = [n]
    for j in range(1, RINGS):
        n = n - (n*t[:, j]).sum(-1, keepdims=True)*t[:, j]; n /= np.linalg.norm(n, axis=-1, keepdims=True)+1e-10; ns.append(n)
    n1 = np.stack(ns, 1); n2 = np.cross(t, n1)
    out, strand, ring = [], [], []
    for s, k in enumerate(SIDES):
        ang = A[s][:, None] + np.arange(k)[None]*(2*math.pi/k)
        v = P[s][:, None] + W[s][:, None, None]*(np.cos(ang)[..., None]*n1[s][:, None] + np.sin(ang)[..., None]*n2[s][:, None])
        out.append(v.reshape(-1, 3)); strand += [s]*(RINGS*k); ring += list(np.repeat(np.arange(RINGS), k))
    return np.concatenate(out, 0), np.array(strand), np.array(ring), P

def load(name):
    d = np.load(os.path.join(CORPUS, name+".npz"), allow_pickle=True)
    ctrl = absolute(d["trunk"], d["u"], d["off"])
    V, strand, ring, P = mesh(ctrl, d["width"], d["roll"])
    return dict(name=name, V=V, strand=strand, ring=ring, P=P, ctrl=ctrl, T=faces(), u=d["u"])

if __name__ == "__main__":
    for nm in ["Shark", "Brittlestar", "Eel", "Manta", "Octopus"]:
        m = load(nm); V = m["V"]
        print(nm, V.shape, V.min(0).round(2), V.max(0).round(2), "trunk dir", (m["P"][TRUNK, -1]-m["P"][TRUNK, 0]).round(2))
