// check.js -- compare hexnet.js with PyTorch on the cases export_js.py --check wrote.
//   node check.js hexnet.bin hexnet-cases.json
const fs = require("fs");
const HexNet = require("./hexnet.js");

const [bin, casesPath] = process.argv.slice(2);
const buf = fs.readFileSync(bin);
const net = HexNet.load(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.length));
const cases = JSON.parse(fs.readFileSync(casesPath, "utf8"));

let worst = 0, sameTop = 0;
const t0 = process.hrtime.bigint();
for (const c of cases) {
  const { logits, dist } = net.forward(c.bits, c.red);
  for (let i = 0; i < logits.length; i++) worst = Math.max(worst, Math.abs(logits[i] - c.logits[i]));
  worst = Math.max(worst, Math.abs(dist - c.dist));
  const argmax = (a) => a.indexOf(Math.max(...a));
  if (argmax(Array.from(logits)) === argmax(c.logits)) sameTop++;
}
const ms = Number(process.hrtime.bigint() - t0) / 1e6 / cases.length;
console.log(`${cases.length} cases: largest difference ${worst.toExponential(2)}, ` +
            `same top cell ${sameTop}/${cases.length}, ${ms.toFixed(2)} ms per board`);
