"""Turn-history features z(t) of a root trajectory, in the body frame of t; z = 0 whenever it has swum straight."""
import numpy as np
ARCS = [0.15, 0.3, 0.5, 0.75, 1.0, 1.4]
LAGS = [3, 6, 12, 24]

def rotvec(R):
    c = np.clip((np.trace(R)-1)/2, -1, 1); th = np.arccos(c)
    a = np.array([R[2, 1]-R[1, 2], R[0, 2]-R[2, 0], R[1, 0]-R[0, 1]])
    return a*(0.5 if th < 1e-6 else th/(2*np.sin(th))) if th < np.pi-1e-4 else a*0.5

import os
SLERP = os.environ.get("SLERP", "0") == "1"
def rodrigues(w):
    th = np.linalg.norm(w)
    if th < 1e-9: return np.eye(3)
    k = w/th; Kx = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(th)*Kx + (1-np.cos(th))*(Kx @ Kx)

def zfeat(tr, L=1.0):
    X, R = tr["X"], tr["R"]; T = len(X)
    A = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))])
    Z = np.zeros((T, 6*len(ARCS)+3*len(LAGS)), np.float32)
    for t in range(T):
        Rt = R[t]; row = []
        for a in ARCS:
            aa = A[t]-a*L
            i = int(np.clip(np.searchsorted(A, aa, side="right")-1, 0, T-2)); fr = np.clip((aa-A[i])/max(A[i+1]-A[i], 1e-9), 0, 1)
            if aa < 0: xp = X[0] + (aa)*R[0][:, 2]; Rp = R[0]
            else:
                xp = X[i]*(1-fr)+X[i+1]*fr
                if SLERP: Rp = R[i] @ rodrigues(fr*rotvec(R[i].T @ R[i+1]))
                else: Rp = R[i] if fr < 0.5 else R[i+1]
            row += list(Rt.T @ (xp-X[t])/L + np.array([0, 0, a])); row += list(rotvec(Rt.T @ Rp))
        for k in LAGS: row += list(rotvec(Rt.T @ R[max(0, t-k)]))
        Z[t] = row
    return Z
