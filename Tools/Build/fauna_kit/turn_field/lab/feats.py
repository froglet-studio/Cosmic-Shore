"""Turn-history features z(t) of a root trajectory, in the body frame of t; z = 0 whenever it has swum straight."""
import numpy as np, os
VEL = int(os.environ.get("VEL", "0"))   # 0 none, 1 raw motion direction, 2 low-passed (tau 0.1 s)
VLAGS = [0, 3, 6, 12]
ARCS = [0.15, 0.3, 0.5, 0.75, 1.0, 1.4]
LAGS = [3, 6, 12, 24]

def rotvec(R):
    c = np.clip((np.trace(R)-1)/2, -1, 1); th = np.arccos(c)
    a = np.array([R[2, 1]-R[1, 2], R[0, 2]-R[2, 0], R[1, 0]-R[0, 1]])
    return a*(0.5 if th < 1e-6 else th/(2*np.sin(th))) if th < np.pi-1e-4 else a*0.5

def zfeat(tr, L=1.0):
    X, R = tr["X"], tr["R"]; T = len(X)
    A = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))])
    Z = np.zeros((T, 6*len(ARCS)+3*len(LAGS)+(3*len(VLAGS) if VEL else 0)), np.float32)
    if VEL:
        Dr = np.diff(X, axis=0, prepend=X[:1]-R[0][:, 2]*1e-3); Dr /= np.linalg.norm(Dr, axis=1, keepdims=True)+1e-12
        Dm = Dr.copy()
        if VEL == 2:
            a = 1-np.exp(-(1/30.)/0.1)
            for t in range(1, T): Dm[t] = Dm[t-1]+(Dr[t]-Dm[t-1])*a; Dm[t] /= np.linalg.norm(Dm[t])
    for t in range(T):
        Rt = R[t]; row = []
        for a in ARCS:
            aa = A[t]-a*L
            i = int(np.clip(np.searchsorted(A, aa, side="right")-1, 0, T-2)); fr = np.clip((aa-A[i])/max(A[i+1]-A[i], 1e-9), 0, 1)
            if aa < 0: xp = X[0] + (aa)*R[0][:, 2]; Rp = R[0]
            else:
                xp = X[i]*(1-fr)+X[i+1]*fr; Rp = R[i] if fr < 0.5 else R[i+1]
            row += list(Rt.T @ (xp-X[t])/L + np.array([0, 0, a])); row += list(rotvec(Rt.T @ Rp))
        for k in LAGS: row += list(rotvec(Rt.T @ R[max(0, t-k)]))
        if VEL:
            row += list(Rt.T @ Dm[t] - np.array([0, 0, 1.]))
            for k in VLAGS[1:]: row += list(Rt.T @ Dm[max(0, t-k)] - np.array([0, 0, 1.]))
        Z[t] = row
    return Z
