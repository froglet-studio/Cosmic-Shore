"""Trajectories in the game's style and the four baseline deformations. Body frame: forward +z, up +y (right-handed here)."""
import numpy as np
DT = 1/30.

def look(d, up=np.array([0., 1, 0])):
    z = d/np.linalg.norm(d); x = np.cross(up, z)
    if np.linalg.norm(x) < 1e-6: x = np.cross(np.array([1., 0, 0]), z)
    x /= np.linalg.norm(x); y = np.cross(z, x); return np.stack([x, y, z], 1)   # columns = body axes in world

def q_of(R):
    w = np.sqrt(max(1e-12, 1+R[0, 0]+R[1, 1]+R[2, 2]))/2
    if w > 1e-3:
        return np.array([w, (R[2, 1]-R[1, 2])/(4*w), (R[0, 2]-R[2, 0])/(4*w), (R[1, 0]-R[0, 1])/(4*w)])
    import scipy.spatial.transform as st
    x, y, z, w = st.Rotation.from_matrix(R).as_quat(); return np.array([w, x, y, z])

def R_of(q):
    w, x, y, z = q/np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                     [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])

def slerp(a, b, t):
    if np.dot(a, b) < 0: b = -b
    d = np.clip(np.dot(a, b), -1, 1)
    if d > 0.9995: q = a+t*(b-a); return q/np.linalg.norm(q)
    th = np.arccos(d); return (np.sin((1-t)*th)*a+np.sin(t*th)*b)/np.sin(th)

JOSTLE = 0.04
def trajectory(seed, seconds=8.0, warm=3.0, kind="wander", tau=0.0, head_smooth=False):
    # tau > 0: the body swims a low-pass of its steering (LightFauna's steeringSmoothingSeconds); head_smooth: and faces it
    """Root pose per frame like LightFauna: velocity steers to a goal, rotation Lerps toward the velocity at 5/s."""
    rng = np.random.default_rng(seed)
    n = int((seconds+warm)/DT); nw = int(warm/DT)
    speed = rng.uniform(0.6, 1.8); kv = rng.uniform(1.5, 6.0); kr = 5.0
    if kind == "uturn": kv = 4.0
    x = np.zeros(3); d = np.array([0., 0, 1]); q = q_of(look(d)); g = d.copy()
    X, Q, S = [], [], []; t_next = nw + int(rng.uniform(0.3, 1.0)/DT); sp = speed
    for i in range(n):
        if i == t_next:
            if kind == "uturn":
                ang = np.pi*rng.choice([-1, 1])*rng.uniform(0.85, 1.0); pitch = 0.0
            else:
                ang = rng.uniform(np.radians(30), np.pi)*rng.choice([-1, 1]); pitch = rng.normal(0, np.radians(25))
            yaw = np.arctan2(g[0], g[2]) + ang; el = np.clip(np.arcsin(np.clip(g[1], -1, 1))+pitch, -1.0, 1.0)
            g = np.array([np.sin(yaw)*np.cos(el), np.sin(el), np.cos(yaw)*np.cos(el)])
            t_next = i + int(rng.uniform(1.0, 3.0)/DT)
            sp = speed*rng.uniform(0.7, 1.3)
        a = min(1, DT*kv); d = d + (g-d)*a
        if kind == "jostle": d = d + rng.normal(0, JOSTLE, 3)                 # a school's neighbours and a flock tick nudge it every frame
        d /= np.linalg.norm(d)          # Vector3.Slerp-ish steer
        if i == 0: ds = d.copy()
        ds = ds + (d-ds)*(1-np.exp(-DT/tau)) if tau > 0 else d.copy()
        q = slerp(q, q_of(look(ds if head_smooth else d)), min(0.99, DT*kr))                       # Quaternion.Lerp(rot, LookRotation(v), dt*5)
        x = x + ds*sp*DT
        X.append(x.copy()); Q.append(q.copy()); S.append(sp)
    Q = np.array(Q); R = np.stack([R_of(qq) for qq in Q])
    return dict(X=np.array(X), Q=Q, R=R, S=np.array(S), nw=nw)

# ------------------------------------------------------------------ baselines: each returns world positions (T, N, 3)

def rigid(form, tr, pts):
    return tr["X"][:, None] + np.einsum("tij,nj->tni", tr["R"], pts)

def omega_body(tr):
    """Body-frame angular velocity per frame (rad/s)."""
    R = tr["R"]; W = np.zeros((len(R), 3))
    for t in range(1, len(R)):
        dR = R[t-1].T @ R[t]; a = np.array([dR[2, 1]-dR[1, 2], dR[0, 2]-dR[2, 0], dR[1, 0]-dR[0, 1]])/2
        W[t] = a/DT
    return W

def game_lag(form, tr, pts, lagSeconds=0.14, maxLag=0.45, springHz=1.3, damping=0.45, twistSeconds=0.12, maxTwist=0.35, sign=1.0):
    """GrownLimbDriver.AnswerTheTurn + SpindleGrownSway.hlsl (lag + aileron), reach = the body's radius."""
    reach = np.linalg.norm(form["V"], axis=1).max()
    W = omega_body(tr); om = np.zeros(3); lag = np.zeros(3); lv = np.zeros(3); w = springHz*2*np.pi
    out = []
    for t in range(len(W)):
        o = W[t]; n = np.linalg.norm(o)
        if n > 6: o = o*6/n
        om = om + (o-om)*(1-np.exp(-DT*10))
        tgt = -lagSeconds*om; n = np.linalg.norm(tgt)
        if n > maxLag: tgt *= maxLag/n
        lv = lv + (w*w*(tgt-lag) - 2*damping*w*lv)*DT; lag = lag + lv*DT
        n = np.linalg.norm(lag)
        if n > maxLag*1.5: lag *= maxLag*1.5/n
        tw = np.clip(-twistSeconds*om[2], -maxTwist, maxTwist)
        b = sign*lag/reach
        off = np.cross(b[None], pts)*np.linalg.norm(pts, axis=1, keepdims=True)
        off += np.cross(np.stack([tw/reach*pts[:, 0], 0*pts[:, 0], 0*pts[:, 0]], 1), pts)
        out.append(pts + off)
    B = np.stack(out)
    return tr["X"][:, None] + np.einsum("tij,tnj->tni", tr["R"], B)

def path_follow(form, tr, pts, s=None):
    """Shark / serpent style: the head leads on the commanded pose, every point sits on the head's own trail at its
    arc length behind the head, turned by the head's rotation there (ShapeshifterSerpent.Trace in spirit)."""
    s_h = form["s_h"]; f = np.array([0., 0, 1])
    s = pts @ f if s is None else s
    H = tr["X"] + np.einsum("tij,j->ti", tr["R"], s_h*f)
    A = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=1))])
    out = np.zeros((len(H), len(pts), 3))
    for t in range(len(H)):
        a = A[t] - (s_h - s)                          # arc on the head's trail
        idx = np.clip(np.searchsorted(A, a, side="right")-1, 0, len(A)-2)
        fr = np.clip((a - A[idx])/np.maximum(A[idx+1]-A[idx], 1e-9), 0, 1)
        P = H[idx]*(1-fr[:, None]) + H[idx+1]*fr[:, None]
        ahead = a > A[t]
        if ahead.any():                                 # ahead of the head: straight out along its heading
            idx[ahead] = t-1; fr[ahead] = 1.0
            P[ahead] = H[t] + np.outer(a[ahead]-A[t], tr["R"][t][:, 2])
        # rotation: nlerp of neighbouring quaternions
        q0 = tr["Q"][idx]; q1 = tr["Q"][idx+1].copy(); sg = np.sign((q0*q1).sum(1, keepdims=True)); q1 *= np.where(sg == 0, 1, sg)
        q = q0*(1-fr[:, None]) + q1*fr[:, None]; q /= np.linalg.norm(q, axis=1, keepdims=True)
        w, x, y, z = q.T
        Rm = np.stack([np.stack([1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], -1), np.stack([2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], -1),
                       np.stack([2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)], -1)], 1)
        local = pts - (s_h*f)[None] - ((s - s_h)[:, None]*f[None]) * 0   # keep the cross-section
        local = pts.copy(); local[:, 2] = pts[:, 2] - s          # cross-section relative to its spine point
        out[t] = P + np.einsum("nij,nj->ni", Rm, local) - np.einsum("nij,j->ni", Rm, np.zeros(3))
        # the spine point itself: s along the trail -> P already is the point at arc (s_h - s) behind the head
    return out

def damped_chain(form, tr, pts_C, alpha=0.45):
    """Brittlestar style (Animation Rigging DampedTransform chains): rotation at chain level k lags level k-1 by a
    per-frame slerp; world = x + R0*heart + sum_k R_k C_k."""
    K = form["K"]; T = len(tr["Q"]); qs = np.repeat(tr["Q"][:1], K, 0).copy()
    out = np.zeros((T, pts_C.shape[0], 3)); heart = form["heart"]
    for t in range(T):
        qs[0] = tr["Q"][t]
        for k in range(1, K): qs[k] = slerp(qs[k], qs[k-1], alpha)
        Rk = np.stack([R_of(q) for q in qs])
        out[t] = tr["X"][t] + tr["R"][t] @ heart + np.einsum("kij,nkj->ni", Rk, pts_C)
    return out

def _rot_between(a, b):
    """(n,3),(n,3) unit -> (n,3,3) minimal rotation taking a to b."""
    v = np.cross(a, b); c = (a*b).sum(1); s = np.linalg.norm(v, axis=1)
    K = np.zeros((len(a), 3, 3)); K[:, 0, 1] = -v[:, 2]; K[:, 0, 2] = v[:, 1]; K[:, 1, 0] = v[:, 2]; K[:, 1, 2] = -v[:, 0]; K[:, 2, 0] = -v[:, 1]; K[:, 2, 1] = v[:, 0]
    f = np.where(s > 1e-9, (1-c)/np.maximum(s*s, 1e-18), 0.5)
    return np.eye(3)[None] + K + K @ K * f[:, None, None]

def drag_chain(form, tr, extra=None, stiff=0.25):
    """Ragdoll / follow-through chain (the brittlestar's dangling arms, the shark's body behind its head): every ring of
    every strand is a node at its rest distance from the node before it; each frame it points between where it was
    dragged (follow-through) and its rest direction under the body's rotation (stiffness). Anchored at the heart."""
    from decode import NS, RINGS, TRUNK, PARENT, NR
    P = form["P"]; u = form["u"]; T = len(tr["X"])
    order = [TRUNK] + [s for s in range(NS) if PARENT[s] == TRUNK] + list(range(NR))
    seg = np.linalg.norm(np.diff(P, axis=1), axis=2)                  # (NS, RINGS-1)
    Nw = tr["X"][0] + np.einsum("ij,srj->sri", tr["R"][0], P)
    strand, ring, V = form["strand"], form["ring"], form["V"]
    cross = V - P[strand, ring]
    if extra is not None: cross = cross + extra
    tr_rest = np.zeros_like(P)
    tr_rest[:, 1:-1] = P[:, 2:]-P[:, :-2]; tr_rest[:, 0] = P[:, 1]-P[:, 0]; tr_rest[:, -1] = P[:, -1]-P[:, -2]
    tr_rest /= np.linalg.norm(tr_rest, axis=2, keepdims=True)+1e-12
    out = np.zeros((T, len(V), 3)); outF = np.zeros((T, len(V), 3))
    for t in range(T):
        R = tr["R"][t]
        if t > 0: Nw = Nw + (tr["X"][t]-tr["X"][t-1])          # carried by the swim, towed only by the turn
        new = Nw.copy()
        for s in order:
            if s == TRUNK: new[s, 0] = tr["X"][t] + R @ P[s, 0]
            else:
                x = np.clip(np.nan_to_num(u[s], nan=0.5), 0, 1)*(RINGS-1); i0 = int(min(np.floor(x), RINGS-2)); fr = x-i0
                new[s, 0] = new[PARENT[s], i0]*(1-fr) + new[PARENT[s], i0+1]*fr
            for j in range(1, RINGS):
                dr = R @ (P[s, j]-P[s, j-1]); L = seg[s, j-1]
                if L < 1e-9: new[s, j] = new[s, j-1] + dr; continue
                tcur = Nw[s, j]-Nw[s, j-1]; tcur /= np.linalg.norm(tcur)+1e-12
                Dl = new[s, j-1]-Nw[s, j-1]
                dd = Nw[s, j] + (Dl @ tcur)*tcur - new[s, j-1]; nd = np.linalg.norm(dd)   # carried along itself, towed sideways
                dd = dd/nd if nd > 1e-12 else dr/L
                dv = dd*(1-stiff) + dr/L*stiff; dv /= np.linalg.norm(dv)+1e-12
                new[s, j] = new[s, j-1] + dv*L
        Nw = new
        tc = np.zeros_like(Nw); tc[:, 1:-1] = Nw[:, 2:]-Nw[:, :-2]; tc[:, 0] = Nw[:, 1]-Nw[:, 0]; tc[:, -1] = Nw[:, -1]-Nw[:, -2]
        tc /= np.linalg.norm(tc, axis=2, keepdims=True)+1e-12
        a = (tr_rest[strand, ring] @ R.T); b = tc[strand, ring]
        M = _rot_between(a, b) @ R[None]
        out[t] = Nw[strand, ring] + np.einsum("nij,nj->ni", M, cross)
        outF[t] = np.einsum("nij,j->ni", M, np.array([0., 0, 1]))
    return out, outF
