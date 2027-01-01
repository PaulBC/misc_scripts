// The web page that the panel serves. See web.h.
#pragma once

static const char PAGE[] = R"html(<!DOCTYPE html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LED CA</title>
<style>
  :root { color-scheme: dark; --red: #ff4a2e; --line: #4a2a26; }
  body { margin: 0 auto; max-width: 34rem; padding: 1.2rem; background: #0f0a0a; color: #f0dcd6; font: 1rem/1.5 system-ui, sans-serif; }
  h1 { margin: 0; color: var(--red); font: 700 1.5rem ui-monospace, monospace; letter-spacing: .08em; }
  p { margin: .3rem 0 .8rem; color: #c9aea7; }
  button, input, textarea, select { box-sizing: border-box; font: inherit; color: inherit; background: #1b1211; border: 1px solid var(--line); border-radius: 6px; padding: .55rem .8rem; }
  button { cursor: pointer; }
  button:hover { border-color: var(--red); }
  #shows button[aria-pressed=true], button.main { background: var(--red); border-color: var(--red); color: #180604; font-weight: 600; }
  :focus-visible { outline: 2px solid #ffb39f; outline-offset: 2px; }
  .row { display: flex; flex-wrap: wrap; gap: .5rem; }
  label { display: block; margin: .8rem 0 .2rem; }
  textarea { width: 100%; font: .9rem/1.4 ui-monospace, monospace; resize: vertical; }
  input[type=range] { width: 100%; padding: 0; accent-color: var(--red); }
  input[type=color] { width: 3.6rem; height: 2.6rem; padding: .2rem; }
  select, #zone { width: 100%; }
  .row select { width: auto; }
  .to { align-self: center; }
  canvas { display: block; width: 100%; aspect-ratio: 1; margin: .6rem 0; border-radius: 6px; touch-action: none; cursor: crosshair; }
  #inks { flex-basis: 100%; }
  .ink { width: 2.6rem; height: 2.6rem; padding: 0; border-width: 2px; }
  .ink[aria-pressed=true] { border-color: #fff; outline: 2px solid #fff; }
  .ink:disabled { opacity: .2; cursor: default; }
  details { margin: 1rem 0; border-top: 1px solid var(--line); padding-top: .8rem; }
  #pace { margin: 1.2rem 0; }
  summary { cursor: pointer; font-weight: 600; padding: .3rem 0; }
  #said { position: sticky; top: 0; z-index: 1; box-sizing: border-box; min-height: 2.3rem; margin: .6rem 0; padding: .4rem 0; background: #0f0a0a; color: #c9aea7; }
  body:has(#draw[open]) #said { min-height: 3.8rem; }
  #said.wrong { color: #ffc2b2; font-weight: 600; }
</style>
<h1>LED CA</h1>
<div id="said" role="status"></div>

<div class="row" id="shows"></div>

<div id="pace"><label for="speed">Speed</label>
<select id="speed">
  <option value="0">Normal</option><option value="1">1 step a second</option><option value="2">2 steps a second</option><option value="5">5 steps a second</option>
  <option value="10">10 steps a second</option><option value="20">20 steps a second</option><option value="40">40 steps a second</option>
</select></div>

<details id="draw"><summary>Draw on the panel</summary>
<canvas id="board" aria-label="The panel. Click or drag to draw on it."></canvas>
<div class="row" id="tools">
  <div class="row" id="inks" role="group" aria-label="Draw with"></div>
  <button id="stop">Stop</button><button id="step">Step</button><button id="clear">Clear</button><button id="save">Save</button>
</div>
</details>

<details id="paste"><summary>Your own rule and pattern</summary>
<label for="rule">Rule</label>
<textarea id="rule" rows="3" spellcheck="false" autocapitalize="off" placeholder="B3/S23"></textarea>
<p>Such as B36/S23 or B2/S/C3, or paste in a whole Golly .rule file with up to five states. If it's blank, this uses the rule named in the pattern, or else Life.</p>
<label for="pattern">Pattern</label>
<textarea id="pattern" rows="6" spellcheck="false" autocapitalize="off"></textarea>
<p>RLE, as Golly copies it, up to 64 by 64. Leave it blank for a random start.</p>
<button class="main" id="run">Show it</button>
</details>

<details><summary>Colors and brightness</summary>
<label for="color1">Main color</label>
<div class="row"><input type="color" id="color1"><button id="red">Back to red</button></div>
<label for="color2">The other three, for shows that use more than one</label>
<div class="row"><input type="color" id="color2"><input type="color" id="color3" aria-label="Third color"><input type="color" id="color4" aria-label="Fourth color"></div>
<label for="day">Brightness by day</label><input type="range" id="day" min="1" max="255">
<label for="night">Brightness at night</label><input type="range" id="night" min="0" max="255">
</details>

<details><summary>Time zone and night hours</summary>
<label for="zones">Time zone</label><select id="zones"></select>
<div id="other"><label for="zone">Time zone in POSIX form</label><input id="zone" spellcheck="false" autocapitalize="off"></div>
<label for="nightstarts">Dim for the night from</label>
<div class="row"><select id="nightstarts"></select><span class="to">to</span><select id="nightends" aria-label="Until"></select></div>
</details>

<script>
const $ = id => document.getElementById(id), said = $('said');
const WIRES = `@TABLE
n_states:4
neighborhood:Moore
symmetries:permute
var a={0,1,2,3}
var b={a}
var c={a}
var d={a}
var e={a}
var f={a}
var g={a}
var h={a}
var i={0,2,3}
var j={i}
var k={i}
var l={i}
var m={i}
var n={i}
var o={i}
1,a,b,c,d,e,f,g,h,2
2,a,b,c,d,e,f,g,h,3
3,1,i,j,k,l,m,n,o,1
3,1,1,i,j,k,l,m,n,1`;
// Each is a show that the program knows by name, or else a rule and a pattern
const SHOWS = {
  'Life clock': 'clock',
  'Random Life': ['B3/S23', 'random'],
  'Four-color Life': ['B3/S23', 'random 4'],
  "Brian's Brain": ['B2/S/C3', 'random'],
  'Replicator': ['B36/S23', 'x = 5, y = 5, rule = B36/S23\n2b3o$bo2bo$o3bo$o2bo$3o!'],
  'WireWorld': [WIRES, 'x = 60, y = 60, rule = WireWorld\n.BA23CBA24CBA5C$C58.C$C58.C$C58.C$C58.C$C58.C$C58.C$C7.24CAB18C7.C$C6.B44.C6.C$C6.A44.C6.C$C6.C44.C6.C$C6.C44.C6.C$C6.C44.C6.C$C6.C44.A6.C$C6.C7.BA22CBA4C7.B6.C$C6.C6.C30.C6.C6.C$C6.C6.C30.C6.C6.C$C6.C6.C30.C6.C6.C$C6.C6.C30.C6.C6.C$C6.C6.C30.C6.C6.C$C6.C6.C30.C6.C6.B$C6.C6.C7.16C7.C6.C6.A$C6.C6.C6.B16.C6.C6.C6.C$C6.C6.C6.A16.C6.C6.C6.C$C6.C6.C6.C16.C6.C6.C6.C$A6.C6.C6.C16.C6.C6.C6.C$B6.C6.C6.C16.C6.C6.C6.C$C6.C6.C6.C6.BA2C6.C6.C6.C6.C$C6.C6.C6.C5.C4.C5.C6.C6.C6.C$C6.C6.C6.C5.C4.C5.C6.C6.C6.C$C6.C6.C6.C5.C4.C5.C6.C6.C6.C$C6.C6.C6.C5.C4.C5.C6.C6.C6.C$C6.C6.C6.C6.4C6.C6.C6.C6.C$C6.B6.C6.C16.C6.B6.C6.C$C6.A6.C6.C16.C6.A6.C6.C$C6.C6.C6.C16.C6.C6.C6.C$C6.C6.C6.C16.A6.C6.C6.C$C6.C6.A6.C16.B6.C6.C6.C$C6.C6.B7.16C7.C6.A6.C$C6.C6.C30.C6.B6.C$C6.C6.C30.C6.C6.C$C6.C6.C30.C6.C6.C$C6.C6.C30.C6.C6.C$C6.C6.C30.C6.C6.C$C6.C6.C30.C6.C6.C$C6.C7.16CAB12C7.C6.C$C6.C44.C6.B$C6.C44.C6.A$C6.C44.C6.C$C6.C44.C6.C$C6.C44.C6.C$A6.C44.C6.C$B7.6CBA23CBA11C7.C$C58.C$C58.C$C58.C$C58.C$C58.C$C58.C$.18CAB24CAB12C!'],
  'Critters weave': 'weave',
  'Critters square': 'square',
};
const ZONES = {
  'US Pacific': 'PST8PDT,M3.2.0,M11.1.0', 'US Mountain': 'MST7MDT,M3.2.0,M11.1.0', 'Arizona': 'MST7', 'US Central': 'CST6CDT,M3.2.0,M11.1.0',
  'US Eastern': 'EST5EDT,M3.2.0,M11.1.0', 'Alaska': 'AKST9AKDT,M3.2.0,M11.1.0', 'Hawaii': 'HST10', 'UK': 'GMT0BST,M3.5.0/1,M10.5.0',
  'Central Europe': 'CET-1CEST,M3.5.0,M10.5.0/3', 'India': 'IST-5:30', 'Japan': 'JST-9', 'Sydney': 'AEST-10AEDT,M10.1.0,M4.1.0/3', 'GMT': 'GMT0',
};
const FIELDS = ['speed', 'color1', 'color2', 'color3', 'color4', 'day', 'night', 'nightstarts', 'nightends', 'zone'];
const say = (text, wrong) => { said.textContent = text; said.className = wrong ? 'wrong' : ''; };
const buttons = {};

function fill(o) {
  let now = 'your own pattern';
  for (const [name, what] of Object.entries(SHOWS)) {
    const on = o.show === 'custom' ? what[0] === o.rule && what[1] === o.pattern : what === o.show;
    buttons[name].setAttribute('aria-pressed', on);
    if (on) now = name;
  }
  for (const f of FIELDS) {
    const e = $(f);
    if (e.tagName === 'SELECT' && ![...e.options].some(x => x.value === o[f])) e.add(new Option(f === 'speed' ? o[f] + ' steps a second' : o[f], o[f]));
    e.value = o[f];
  }
  if (now === 'your own pattern') { $('rule').value = o.rule; $('pattern').value = o.pattern; $('paste').open = true; }
  const known = Object.values(ZONES).includes(o.zone);
  $('zones').value = known ? o.zone : '';
  $('other').hidden = known;
  $('pace').hidden = o.show === 'clock';
  setColors(o);
  say('Showing: ' + now);
}
async function send(change) {
  say('Sending…');
  try {
    const r = await fetch('options', change ? {method: 'POST', headers: {'X-Panel': '1'}, body: new URLSearchParams(change)} : {});
    if (!r.ok) return say(await r.text(), true);
    fill(await r.json());
    if (change && change.show === 'clock') say('Showing: Life clock. It’s dark while it catches up with the time.');
  } catch { say('The panel isn’t answering. Is it on, and on the same Wi-Fi?', true); }
}

// ---- The board: a live picture of the panel that can be drawn on ----
const N = 64, board = $('board'), g = board.getContext('2d'), cells = new Uint8Array(N * N);
let seen = '', state = '', ink = 1, colors = ['', '', '', '', ''], waiting = new Map(), sending = false, drawing = false;

function paint() {
  if (!$('draw').open) return;
  const n = board.width = board.height = Math.round(board.clientWidth * Math.min(devicePixelRatio || 1, 2)), z = n / N;
  g.fillStyle = '#0a0606'; g.fillRect(0, 0, n, n);
  for (let c = 0; c < 5; c++) {
    g.fillStyle = c ? colors[c] : '#2a1917';
    g.beginPath();
    for (let i = 0; i < N * N; i++) if (cells[i] === c) { const x = (i % N + .5) * z, y = ((i >> 6) + .5) * z; g.moveTo(x + .42 * z, y); g.arc(x, y, .42 * z, 0, 7); }
    g.fill();
  }
}
function setColors(o) {
  colors = ['#2a1917', o.color1, o.color2, o.color3, o.color4];
  [...$('inks').children].forEach((b, c) => b.style.background = colors[c]);
  paint();
}
function pick(c) { ink = c; [...$('inks').children].forEach((b, k) => b.setAttribute('aria-pressed', k === c)); }
for (let c = 0; c < 5; c++) {
  const b = document.createElement('button');
  b.className = 'ink';
  b.setAttribute('aria-label', c ? 'Color ' + c : 'Dark');
  b.onclick = () => pick(c);
  $('inks').append(b);
}
pick(1);

async function look() {
  if (drawing || waiting.size || sending) return;
  const t = await (await fetch('cells?seen=' + seen)).text();
  if (t === 'same' || drawing || waiting.size || sending) return;
  const [head, body] = t.split('\n'), [number, now, most] = head.split(' ');
  let at = 0;
  for (const [, n, c] of body.matchAll(/(\d*)([.A-D])/g)) { const m = +n || 1; cells.fill(c === '.' ? 0 : c.charCodeAt(0) - 64, at, at + m); at += m; }
  if (state === 'clock' && now !== 'clock') {
    buttons['Life clock'].setAttribute('aria-pressed', false);
    say('You drew on the clock, so now it’s ordinary Life. Press Life clock to get the time back.');
  }
  seen = number; state = now;
  $('stop').textContent = now === 'stop' ? 'Go' : 'Stop';
  [...$('inks').children].forEach((b, c) => b.disabled = c > most);
  if (ink > most) pick(1);
  paint();
}
async function tell(change) {
  sending = true;
  try {
    const r = await fetch('cells', {method: 'POST', headers: {'X-Panel': '1'}, body: new URLSearchParams(change)});
    if (!r.ok) say(await r.text(), true);
  } catch { say('The panel isn’t answering. Is it on, and on the same Wi-Fi?', true); }
  sending = false;
}
async function flush() {
  if (!waiting.size || sending) return;
  const draw = [...waiting].join(' ').replaceAll(',', ' ');
  waiting.clear();
  await tell({draw});
}
(async function follow() {
  for (;;) {
    try { await flush(); if ($('draw').open && !document.hidden) await look(); } catch {}
    await new Promise(r => setTimeout(r, 150));
  }
})();

let last, using;
const where = e => { const b = board.getBoundingClientRect(), f = v => Math.max(0, Math.min(N - 1, Math.floor(v * N / b.width))); return [f(e.clientX - b.left), f(e.clientY - b.top)]; };
function mark([x, y]) {
  const n = Math.max(1, Math.abs(x - last[0]), Math.abs(y - last[1]));      // fill in between, if it was a fast drag
  for (let k = 0; k <= n; k++) {
    const i = Math.round(last[1] + (y - last[1]) * k / n) * N + Math.round(last[0] + (x - last[0]) * k / n);
    if (cells[i] !== using) { cells[i] = using; waiting.set(i, using); }
  }
  last = [x, y];
  paint();
}
board.onpointerdown = e => {
  board.setPointerCapture(e.pointerId);
  drawing = true;
  last = where(e);
  using = cells[last[1] * N + last[0]] === ink ? 0 : ink;     // a cell that's already that color goes dark
  mark(last);
};
board.onpointermove = e => { if (drawing) mark(where(e)); };
board.onpointerup = board.onpointercancel = () => { drawing = false; };
$('stop').onclick = () => tell({do: state === 'stop' ? 'go' : 'stop'});
$('step').onclick = () => tell({do: 'step'});
$('clear').onclick = () => tell({do: 'clear'});
$('save').onclick = async () => { await tell({do: 'save'}); await send(); };
addEventListener('resize', paint);
$('draw').ontoggle = paint;

for (const [name, what] of Object.entries(SHOWS)) {
  const b = buttons[name] = document.createElement('button');
  b.textContent = name;
  b.onclick = () => send(typeof what === 'string' ? {show: what, speed: 0} : {show: 'custom', rule: what[0], pattern: what[1], speed: 0});
  $('shows').append(b);
}
for (const name in ZONES) $('zones').add(new Option(name, ZONES[name]));
$('zones').add(new Option('Somewhere else', ''));
for (let h = 0; h < 24; h++) for (const id of ['nightstarts', 'nightends']) $(id).add(new Option((h % 12 || 12) + (h < 12 ? ' AM' : ' PM'), h));
$('run').onclick = () => send({show: 'custom', rule: $('rule').value, pattern: $('pattern').value, speed: 0});
$('red').onclick = () => send({color1: '#ff0000'});
for (const f of FIELDS) $(f).onchange = e => send({[f]: e.target.value});
$('zones').onchange = e => { if (e.target.value) send({zone: e.target.value}); else { $('other').hidden = false; $('zone').focus(); } };
send();
</script>
</html>
)html";
