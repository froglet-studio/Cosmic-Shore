"""Learned continuous controller core (copied verbatim into each species.py).
Shared tiny MLP: rotation-invariant scalar features -> coefficients on 5 egocentric basis vectors.
"""
import sys
sys.path.insert(0, '/mnt/project-files/murmuration_fauna')
import numpy as np
from flocklab import simulate, metrics

NFEAT, NBASIS = 7, 5
PERIOD = 120  # clock period in steps (scatterer)

def n_params(H):
    return NFEAT * H + H + H * NBASIS + NBASIS

def unpack(theta, H):
    i = 0
    W1 = theta[i:i + NFEAT * H].reshape(NFEAT, H); i += NFEAT * H
    b1 = theta[i:i + H]; i += H
    W2 = theta[i:i + H * NBASIS].reshape(H, NBASIS); i += H * NBASIS
    b2 = theta[i:i + NBASIS]
    return W1, b1, W2, b2

def make_force(theta, H, use_clock=False, gain=2.0):
    W1, b1, W2, b2 = unpack(np.asarray(theta, float), H)
    def extra_force(state, t, rng):
        pos, vel, idx, p = state['pos'], state['vel'], state['idx'], state['p']
        rel = pos[idx] - pos[:, None, :]
        coh = rel.mean(1)                                   # mean neighbour rel pos
        ali = state['vel'][idx].mean(1) - vel               # mean neighbour vel minus own
        sp = np.linalg.norm(vel, axis=1, keepdims=True) + 1e-9
        h = vel / sp
        r = np.linalg.norm(pos, axis=1, keepdims=True) + 1e-9
        home = -pos / r                                     # toward roost centre
        swirl = np.cross(h, home)                           # tangential (milling) direction
        swirl /= (np.linalg.norm(swirl, axis=1, keepdims=True) + 1e-9)
        nn = np.linalg.norm(rel, axis=-1).min(1, keepdims=True)
        N = len(pos)
        ph = 2 * np.pi * t / PERIOD
        clk = np.sin(ph) if use_clock else 0.0
        clk2 = np.cos(ph) if use_clock else 0.0
        F = np.concatenate([
            np.linalg.norm(coh, axis=1, keepdims=True) / 3.0,
            np.linalg.norm(ali, axis=1, keepdims=True) / 2.0,
            sp / 2.0 - 1.0,
            r / 25.0,
            nn,
            np.full((N, 1), clk), np.full((N, 1), clk2)], 1)
        hid = np.tanh(F @ W1 + b1)
        c = np.tanh(hid @ W2 + b2) * gain                   # (N,5) coefficients
        cn = coh / (np.linalg.norm(coh, axis=1, keepdims=True) + 1e-9)
        an = ali / (np.linalg.norm(ali, axis=1, keepdims=True) + 1e-9)
        return c[:, 0:1] * cn + c[:, 1:2] * an + c[:, 2:3] * h + c[:, 3:4] * home + c[:, 4:5] * swirl
    return extra_force

def spread_series(sim):
    return np.array([np.linalg.norm(p - p.mean(0), axis=1).mean() for p, v in sim['frames']])

def pol_series(sim):
    out = []
    for p, v in sim['frames']:
        u = v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9); out.append(np.linalg.norm(u.mean(0)))
    return np.array(out)

def gather_scatter(sim, record_every=2):
    """corr of spread(t) with scatter-phase clock sin, over the run after warmup; plus relative amplitude."""
    s = spread_series(sim); T = np.arange(len(s)) * record_every
    clk = np.sin(2 * np.pi * T / PERIOD)
    w = len(s) // 4
    s2, c2 = s[w:], clk[w:]
    if s2.std() < 1e-6: return 0.0, 0.0
    # spread responds with lag; take best of small lags
    best = max(np.corrcoef(s2[L:], c2[:len(c2) - L])[0, 1] for L in range(0, 12, 2))
    return float(best), float(s2.std() / (s2.mean() + 1e-9))

# ---- species: learned-shapeshifter ----
import os
PARAMS = {'N': 150, 'steps': 300, 'k': 10, 'w_coh': 0.6, 'w_align': 0.8, 'w_roost': 0.05, 'noise': 0.3, 'seed': 7}
_w = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'weights.npz'))
H = int(_w['H']); extra_force = make_force(_w['theta'], H, use_clock=False)

if __name__ == '__main__':
    from flocklab import render_gif
    sim = simulate(PARAMS, extra_force)
    print(metrics(sim))
    render_gif(sim, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'learned-shapeshifter.gif'),
               every=2, size=360, color=(120, 30, 120), bg=(240, 232, 244), title='learned-shapeshifter')
