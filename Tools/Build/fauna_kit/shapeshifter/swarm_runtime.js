// The swarm's automaton in the page: one goal-conditioned Growing NCA on an h x w grid, stepped on the CPU.
// makeSwarmNCA(json) -> { state, setGoal(i), reset(), step(n, masks?), kill(row, col), alpha(row, col), cells() }
// json is swarm_nca.py's export. Held to PyTorch by `swarm_nca.py parity` (max difference 1e-4 over 20 steps).
(function (root) {
  function b64f32(s) {
    const bin = typeof atob === 'function' ? atob(s) : Buffer.from(s, 'base64').toString('binary');
    const u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
    return new Float32Array(u.buffer);
  }
  function makeSwarmNCA(json) {
    const H = json.h, W = json.w, C = json.channels, Hd = json.hidden, E = json.emb, N = H * W, IN = 3 * C + E;
    const fire = json.fire_rate, thr = json.alive_threshold;
    const W1 = b64f32(json.weights['w1.weight'].b64), B1 = b64f32(json.weights['w1.bias'].b64);
    const W2 = b64f32(json.weights['w2.weight'].b64), EMB = b64f32(json.weights['emb.weight'].b64);
    let x = new Float32Array(C * N), nx = new Float32Array(C * N), goal = 0;
    const per = new Float32Array(IN), hid = new Float32Array(Hd), pre = new Uint8Array(N), post = new Uint8Array(N);
    function alive(st, out) {
      for (let i = 0; i < H; i++) for (let j = 0; j < W; j++) { let m = -Infinity;
        for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const ii = i + a, jj = j + b; if (ii < 0 || jj < 0 || ii >= H || jj >= W) continue;
          const v = st[3 * N + ii * W + jj]; if (v > m) m = v; }
        out[i * W + j] = m > thr ? 1 : 0; }
    }
    const at = (c, i, j) => (i < 0 || j < 0 || i >= H || j >= W) ? 0 : x[c * N + i * W + j];
    function stepOnce(mask) {
      alive(x, pre);
      const ge = EMB.subarray(goal * E, goal * E + E);
      nx.set(x);
      for (let i = 0; i < H; i++) for (let j = 0; j < W; j++) { const p = i * W + j;
        if (!pre[p]) continue;                                  /* an update where nothing lives is zeroed below: skip it */
        if (!(mask ? mask[p] : Math.random() < fire)) continue;
        for (let c = 0; c < C; c++) { const tl = at(c, i - 1, j - 1), tc = at(c, i - 1, j), tr = at(c, i - 1, j + 1), ml = at(c, i, j - 1), mr = at(c, i, j + 1), bl = at(c, i + 1, j - 1), bc = at(c, i + 1, j), br = at(c, i + 1, j + 1);
          per[3 * c] = x[c * N + p]; per[3 * c + 1] = (-tl + tr - 2 * ml + 2 * mr - bl + br) / 8; per[3 * c + 2] = (-tl - 2 * tc - tr + bl + 2 * bc + br) / 8; }
        for (let e = 0; e < E; e++) per[3 * C + e] = ge[e];
        for (let h = 0; h < Hd; h++) { let s = B1[h]; const row = h * IN; for (let k = 0; k < IN; k++) s += W1[row + k] * per[k]; hid[h] = s > 0 ? s : 0; }
        for (let c = 0; c < C; c++) { let s = 0; const row = c * Hd; for (let h = 0; h < Hd; h++) s += W2[row + h] * hid[h]; nx[c * N + p] += s; } }
      alive(nx, post);
      for (let p = 0; p < N; p++) if (!(pre[p] && post[p])) for (let c = 0; c < C; c++) nx[c * N + p] = 0;
      const t = x; x = nx; nx = t;
    }
    const api = {
      h: H, w: W, get state() { return x; }, setState(a) { x.set(a); }, setGoal(i) { goal = i | 0; }, get goal() { return goal; },
      reset() { x.fill(0); for (let k = 3; k < C; k++) x[k * N + json.seed[0] * W + json.seed[1]] = 1; },
      step(n = 1, masks) { for (let s = 0; s < n; s++) stepOnce(masks ? masks[s] : null); },
      kill(i, j) { if (i < 0 || j < 0 || i >= H || j >= W) return; for (let c = 0; c < C; c++) x[c * N + i * W + j] = 0; },
      shift(dr, dc) {                    /* move every cell dr rows and dc columns; what leaves the grid is lost */
        nx.fill(0); for (let i = 0; i < H; i++) { const a = i + dr; if (a < 0 || a >= H) continue; for (let j = 0; j < W; j++) { const b = j + dc; if (b < 0 || b >= W) continue; for (let c = 0; c < C; c++) nx[c * N + a * W + b] = x[c * N + i * W + j]; } }
        const t = x; x = nx; nx = t; },
      alpha(i, j) { return x[3 * N + i * W + j]; },
      rgb(i, j) { const p = i * W + j; return [x[p], x[N + p], x[2 * N + p]]; },
      cells(t) { let n = 0; const th = t === undefined ? 0.5 : t; for (let p = 0; p < N; p++) if (x[3 * N + p] > th) n++; return n; },
    };
    api.reset();
    return api;
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = { makeSwarmNCA }; else root.makeSwarmNCA = makeSwarmNCA;
})(typeof window !== 'undefined' ? window : globalThis);
