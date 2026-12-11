/* hexnet.js -- the Hex Connect hint model, in plain JavaScript.

   Runs a network trained by train.py and exported by export_js.py, with no
   library: the model is a stack of hex convolutions over the 61 cells of the
   radius-4 board, about 78,000 weights, and one evaluation is a few million
   multiply-adds -- a few milliseconds.

     const net = HexNet.load(arrayBuffer);        // the bytes of hexnet.bin
     const red = HexNet.redWalls(bits, lab);      // from tile bits + port labels
     const { logits, dist } = net.forward(bits, red);
     // logits[i]: how strongly the model likes flipping cell i
     // dist: its estimate of the flips still needed

   Cells are numbered as everywhere else in the project: by row (axial b,
   bottom first), then by column (axial a).  lab is the loop label of every
   port 6*i+k, as loopLabels() in hex-connect.html returns it.

   Works as a plain <script> (defines window.HexNet) or under node
   (module.exports), so it can be tested against PyTorch: see check.js.  */

(function (root) {
  "use strict";

  const R = 4;
  // neighbour k of cell (a,b), k = 0..5 counterclockwise from east
  const RING = [[1, 0], [1, 1], [0, 1], [-1, 0], [-1, -1], [0, -1]];

  // cells in the project's order, and for each cell its 7 taps: itself, then
  // its neighbours in directions 0..5 (-1 where the board ends)
  const CELLS = [];
  for (let b = -R; b <= R; b++)
    for (let a = -R; a <= R; a++)
      if (Math.abs(a - b) <= R) CELLS.push([a, b]);
  const N = CELLS.length;
  const INDEX = new Map(CELLS.map((c, i) => [c[0] + "," + c[1], i]));
  const TAPS = new Int32Array(N * 7);
  CELLS.forEach((c, i) => {
    TAPS[7 * i] = i;
    for (let k = 0; k < 6; k++) {
      const j = INDEX.get((c[0] + RING[k][0]) + "," + (c[1] + RING[k][1]));
      TAPS[7 * i + 1 + k] = j === undefined ? -1 : j;
    }
  });

  /* Red walls from tile bits and port labels: red[6i+k] = 1 when cell i has
     a wall to corner k (the tile does not wrap corner k) and the arcs on
     either side of it -- the ones carrying ports k-1 and k+1 -- lie on
     different loops. */
  function redWalls(bits, lab) {
    const red = new Uint8Array(6 * N);
    for (let i = 0; i < N; i++)
      for (let k = 0; k < 6; k++) {
        if (k % 2 === bits[i]) continue;
        if (lab[6 * i + (k + 5) % 6] !== lab[6 * i + (k + 1) % 6]) red[6 * i + k] = 1;
      }
    return red;
  }

  // out[o][i] = bias[o] + sum over input channels c and taps t of
  //             w[o][c][t] * inp[c][tap t of i]          (channels-major arrays)
  function hexConv(inp, cin, w, bias, cout, relu) {
    const out = new Float32Array(cout * N);
    for (let o = 0; o < cout; o++) {
      const ob = o * N;
      for (let i = 0; i < N; i++) out[ob + i] = bias[o];
      for (let c = 0; c < cin; c++) {
        const wb = (o * cin + c) * 7, ib = c * N;
        for (let t = 0; t < 7; t++) {
          const wt = w[wb + t];
          if (wt === 0) continue;
          for (let i = 0; i < N; i++) {
            const j = TAPS[7 * i + t];
            if (j >= 0) out[ob + i] += wt * inp[ib + j];
          }
        }
      }
      if (relu) for (let i = 0; i < N; i++) if (out[ob + i] < 0) out[ob + i] = 0;
    }
    return out;
  }

  function load(buffer) {
    const dv = new DataView(buffer);
    const magic = String.fromCharCode(dv.getUint8(0), dv.getUint8(1), dv.getUint8(2), dv.getUint8(3));
    if (magic !== "HXN1") throw new Error("not a hexnet weights file");
    const C = dv.getInt32(4, true), B = dv.getInt32(8, true), n = dv.getInt32(12, true);
    const all = new Float32Array(buffer.slice(16, 16 + 4 * n));
    let at = 0;
    const take = (len) => { const v = all.subarray(at, at + len); at += len; return v; };
    const IN = 8;
    const stem = { w: take(C * IN * 7), b: take(C) };
    const blocks = [];
    for (let k = 0; k < B; k++)
      blocks.push({ w1: take(C * C * 7), b1: take(C), w2: take(C * C * 7), b2: take(C) });
    const pw = take(C), pb = take(1)[0];
    const v1w = take(32 * C), v1b = take(32), v2w = take(32), v2b = take(1)[0];
    if (at !== n) throw new Error("weights file does not match its header");

    function forward(bits, red) {
      // input planes: on-board, tile bit, red wall to corner 0..5
      const x = new Float32Array(IN * N);
      for (let i = 0; i < N; i++) {
        x[i] = 1;
        x[N + i] = bits[i];
        for (let k = 0; k < 6; k++) x[(2 + k) * N + i] = red[6 * i + k];
      }
      let h = hexConv(x, IN, stem.w, stem.b, C, true);
      for (const bl of blocks) {
        const y = hexConv(h, C, bl.w1, bl.b1, C, true);
        const z = hexConv(y, C, bl.w2, bl.b2, C, false);
        for (let m = 0; m < C * N; m++) { const s = h[m] + z[m]; h[m] = s > 0 ? s : 0; }
      }
      const logits = new Float32Array(N);
      for (let i = 0; i < N; i++) {
        let s = pb;
        for (let c = 0; c < C; c++) s += pw[c] * h[c * N + i];
        logits[i] = s;
      }
      const pooled = new Float32Array(C);
      for (let c = 0; c < C; c++) {
        let s = 0;
        for (let i = 0; i < N; i++) s += h[c * N + i];
        pooled[c] = s / N;
      }
      let dist = v2b;
      for (let u = 0; u < 32; u++) {
        let s = v1b[u];
        for (let c = 0; c < C; c++) s += v1w[u * C + c] * pooled[c];
        if (s > 0) dist += v2w[u] * s;
      }
      return { logits, dist };
    }

    return { forward, channels: C, blocks: B };
  }

  const HexNet = { load, redWalls, N };
  if (typeof module !== "undefined" && module.exports) module.exports = HexNet;
  else root.HexNet = HexNet;
})(typeof window !== "undefined" ? window : this);
