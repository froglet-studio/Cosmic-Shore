// The learned ladder's runtime: one goal-conditioned Growing NCA, stepped on the CPU. No dependencies.
// makeLadderNCA(json, canvas) -> { setGoal(count), step(n, masks?), draw(), cutDisc(x, y, r), reset(), aliveCount() }
// json is /tmp/ladder/out/nca.json (nca.py export). canvas may be null (headless / tests).
(function (root) {
  function b64f32(s) {
    let bin;
    if (typeof atob === 'function') bin = atob(s);
    else bin = Buffer.from(s, 'base64').toString('binary');
    const u = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
    return new Float32Array(u.buffer);
  }

  function makeLadderNCA(json, canvas) {
    const S = json.size, C = json.channels, Hd = json.hidden, E = json.emb, N = S * S;
    const fire = json.fire_rate, thr = json.alive_threshold;
    const W1 = b64f32(json.weights['w1.weight'].b64);   // (Hd, 3C+E)
    const B1 = b64f32(json.weights['w1.bias'].b64);     // (Hd)
    const W2 = b64f32(json.weights['w2.weight'].b64);   // (C, Hd)
    const EMB = b64f32(json.weights['emb.weight'].b64); // (21, E)
    const IN = 3 * C + E;
    let x = new Float32Array(C * N), nx = new Float32Array(C * N);
    const per = new Float32Array(IN), hid = new Float32Array(Hd);
    const pre = new Uint8Array(N), post = new Uint8Array(N);
    let goal = json.goals[0];

    function alive(st, out) {
      for (let i = 0; i < S; i++) for (let j = 0; j < S; j++) {
        let m = -Infinity;
        for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) {
          const ii = i + a, jj = j + b;
          if (ii < 0 || jj < 0 || ii >= S || jj >= S) continue;
          const v = st[3 * N + ii * S + jj]; if (v > m) m = v;
        }
        out[i * S + j] = m > thr ? 1 : 0;
      }
    }
    const at = (c, i, j) => (i < 0 || j < 0 || i >= S || j >= S) ? 0 : x[c * N + i * S + j];

    function stepOnce(mask) {
      alive(x, pre);
      const ge = EMB.subarray(goal * E, goal * E + E);
      for (let i = 0; i < S; i++) for (let j = 0; j < S; j++) {
        const p = i * S + j;
        const fired = mask ? mask[p] : (Math.random() < fire ? 1 : 0);
        for (let c = 0; c < C; c++) nx[c * N + p] = x[c * N + p];
        if (!fired) continue;
        for (let c = 0; c < C; c++) {
          const tl = at(c, i - 1, j - 1), tc = at(c, i - 1, j), tr = at(c, i - 1, j + 1);
          const ml = at(c, i, j - 1), mc = at(c, i, j), mr = at(c, i, j + 1);
          const bl = at(c, i + 1, j - 1), bc = at(c, i + 1, j), br = at(c, i + 1, j + 1);
          per[3 * c] = mc;
          per[3 * c + 1] = (-tl + tr - 2 * ml + 2 * mr - bl + br) / 8;   // sobel x (cross-correlation)
          per[3 * c + 2] = (-tl - 2 * tc - tr + bl + 2 * bc + br) / 8;   // sobel y
        }
        for (let e = 0; e < E; e++) per[3 * C + e] = ge[e];
        for (let h = 0; h < Hd; h++) {
          let s = B1[h]; const row = h * IN;
          for (let k = 0; k < IN; k++) s += W1[row + k] * per[k];
          hid[h] = s > 0 ? s : 0;
        }
        for (let c = 0; c < C; c++) {
          let s = 0; const row = c * Hd;
          for (let h = 0; h < Hd; h++) s += W2[row + h] * hid[h];
          nx[c * N + p] += s;
        }
      }
      alive(nx, post);
      for (let p = 0; p < N; p++) if (!(pre[p] && post[p])) for (let c = 0; c < C; c++) nx[c * N + p] = 0;
      const t = x; x = nx; nx = t;
    }

    const api = {
      get state() { return x; },
      setState(a) { x.set(a); },
      setGoal(count) { goal = count | 0; },
      reset() { x.fill(0); const r = json.seed ? json.seed[0] : S >> 1, c = json.seed ? json.seed[1] : S >> 1;
        for (let k = 3; k < C; k++) x[k * N + r * S + c] = 1; },   // json.seed = [row, col] of the crystal (round 2)
      step(n = 1, masks) { for (let s = 0; s < n; s++) stepOnce(masks ? masks[s] : null); },
      cutDisc(cx, cy, r) {
        for (let i = 0; i < S; i++) for (let j = 0; j < S; j++)
          if ((j - cx) * (j - cx) + (i - cy) * (i - cy) < r * r) for (let c = 0; c < C; c++) x[c * N + i * S + j] = 0;
      },
      aliveCount() { let n = 0; for (let p = 0; p < N; p++) if (x[3 * N + p] > thr) n++; return n; },
      draw() {
        if (!canvas) return;
        const ctx = canvas.getContext('2d'), img = ctx.createImageData(S, S);
        for (let p = 0; p < N; p++) for (let c = 0; c < 3; c++)
          img.data[4 * p + c] = Math.max(0, Math.min(255, x[c * N + p] * 255));
        for (let p = 0; p < N; p++) img.data[4 * p + 3] = 255;
        if (canvas.width !== S) { const t = document.createElement('canvas'); t.width = t.height = S;
          t.getContext('2d').putImageData(img, 0, 0); ctx.imageSmoothingEnabled = false;
          ctx.drawImage(t, 0, 0, canvas.width, canvas.height); }
        else ctx.putImageData(img, 0, 0);
      },
    };
    api.reset();
    return api;
  }
  if (typeof module !== 'undefined') module.exports = { makeLadderNCA };
  else root.makeLadderNCA = makeLadderNCA;
})(typeof window !== 'undefined' ? window : globalThis);
