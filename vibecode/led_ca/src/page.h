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
  h2 { margin: 2rem 0 .6rem; font-size: 1.1rem; }
  p { margin: .3rem 0 .8rem; color: #c9aea7; }
  button, input, textarea, select { box-sizing: border-box; font: inherit; color: inherit; background: #1b1211; border: 1px solid var(--line); border-radius: 6px; padding: .55rem .8rem; }
  button { cursor: pointer; }
  button:hover { border-color: var(--red); }
  button[aria-pressed=true], button.main { background: var(--red); border-color: var(--red); color: #180604; font-weight: 600; }
  :focus-visible { outline: 2px solid #ffb39f; outline-offset: 2px; }
  .row { display: flex; flex-wrap: wrap; gap: .5rem; }
  label { display: block; margin: .8rem 0 .2rem; }
  textarea { width: 100%; font: .9rem/1.4 ui-monospace, monospace; resize: vertical; }
  input[type=range] { width: 100%; padding: 0; accent-color: var(--red); }
  input[type=color] { width: 3.6rem; height: 2.6rem; padding: .2rem; }
  input[type=number] { width: 5.5rem; }
  #zone { width: 100%; }
  #said { position: sticky; top: 0; min-height: 1.5rem; margin: .6rem 0; padding: .4rem 0; background: #0f0a0a; color: #c9aea7; }
  #said.wrong { color: #ffc2b2; font-weight: 600; }
</style>
<h1>LED CA</h1>
<div id="said" role="status"></div>

<h2>Show</h2>
<div class="row">
  <button data-show="clock">Life clock</button>
  <button data-show="weave">Critters weave</button>
  <button data-show="square">Critters square</button>
</div>

<h2>Your own</h2>
<div class="row" id="samples"></div>
<label for="rule">Rule</label>
<textarea id="rule" rows="3" spellcheck="false" autocapitalize="off"></textarea>
<p>Such as B3/S23, B2/S/C3, M15,14,13&hellip; or a whole Golly .rule file, with up to five states. Leave it blank to use the one in the pattern.</p>
<label for="pattern">Pattern</label>
<textarea id="pattern" rows="6" spellcheck="false" autocapitalize="off"></textarea>
<p>RLE, up to 64 by 64. Or the word random, or random 4 for four colors.</p>
<label for="speed">Generations a second (0 for the usual)</label>
<div class="row"><input id="speed" type="number" min="0" max="60" step="any"><button class="main" id="run">Run it</button></div>

<h2>Colors</h2>
<p>For states 1 to 4. The clock uses the first.</p>
<div class="row">
  <input type="color" id="color1" aria-label="State 1"><input type="color" id="color2" aria-label="State 2">
  <input type="color" id="color3" aria-label="State 3"><input type="color" id="color4" aria-label="State 4">
  <button id="red">Back to red</button>
</div>

<h2>Brightness</h2>
<label for="day">By day</label><input type="range" id="day" min="1" max="255">
<label for="night">By night</label><input type="range" id="night" min="0" max="255">
<div class="row">
  <div><label for="nightstarts">Night starts</label><input type="number" id="nightstarts" min="0" max="23"></div>
  <div><label for="nightends">Night ends</label><input type="number" id="nightends" min="0" max="23"></div>
</div>

<h2>Time zone</h2>
<select id="zones" aria-label="Time zone"></select>
<label for="zone">In the chip's own form</label><input id="zone" spellcheck="false" autocapitalize="off">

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
const SAMPLES = {
  'Life soup': ['B3/S23', 'random'],
  'Four-color Life': ['B3/S23', 'random 4'],
  "Brian's Brain": ['B2/S/C3', 'random'],
  'Replicator': ['B36/S23', 'x = 5, y = 5, rule = B36/S23\n2b3o$bo2bo$o3bo$o2bo$3o!'],
  'WireWorld': [WIRES, 'x = 60, y = 60, rule = WireWorld\n.BA23CBA24CBA5C$C58.C$C58.C$C58.C$C58.C$C58.C$C58.C$C7.24CAB18C7.C$C6.B44.C6.C$C6.A44.C6.C$C6.C44.C6.C$C6.C44.C6.C$C6.C44.C6.C$C6.C44.A6.C$C6.C7.BA22CBA4C7.B6.C$C6.C6.C30.C6.C6.C$C6.C6.C30.C6.C6.C$C6.C6.C30.C6.C6.C$C6.C6.C30.C6.C6.C$C6.C6.C30.C6.C6.C$C6.C6.C30.C6.C6.B$C6.C6.C7.16C7.C6.C6.A$C6.C6.C6.B16.C6.C6.C6.C$C6.C6.C6.A16.C6.C6.C6.C$C6.C6.C6.C16.C6.C6.C6.C$A6.C6.C6.C16.C6.C6.C6.C$B6.C6.C6.C16.C6.C6.C6.C$C6.C6.C6.C6.BA2C6.C6.C6.C6.C$C6.C6.C6.C5.C4.C5.C6.C6.C6.C$C6.C6.C6.C5.C4.C5.C6.C6.C6.C$C6.C6.C6.C5.C4.C5.C6.C6.C6.C$C6.C6.C6.C5.C4.C5.C6.C6.C6.C$C6.C6.C6.C6.4C6.C6.C6.C6.C$C6.B6.C6.C16.C6.B6.C6.C$C6.A6.C6.C16.C6.A6.C6.C$C6.C6.C6.C16.C6.C6.C6.C$C6.C6.C6.C16.A6.C6.C6.C$C6.C6.A6.C16.B6.C6.C6.C$C6.C6.B7.16C7.C6.A6.C$C6.C6.C30.C6.B6.C$C6.C6.C30.C6.C6.C$C6.C6.C30.C6.C6.C$C6.C6.C30.C6.C6.C$C6.C6.C30.C6.C6.C$C6.C6.C30.C6.C6.C$C6.C7.16CAB12C7.C6.C$C6.C44.C6.B$C6.C44.C6.A$C6.C44.C6.C$C6.C44.C6.C$C6.C44.C6.C$A6.C44.C6.C$B7.6CBA23CBA11C7.C$C58.C$C58.C$C58.C$C58.C$C58.C$C58.C$.18CAB24CAB12C!'],
};
const ZONES = {
  'US Pacific': 'PST8PDT,M3.2.0,M11.1.0', 'US Mountain': 'MST7MDT,M3.2.0,M11.1.0', 'Arizona': 'MST7', 'US Central': 'CST6CDT,M3.2.0,M11.1.0',
  'US Eastern': 'EST5EDT,M3.2.0,M11.1.0', 'Alaska': 'AKST9AKDT,M3.2.0,M11.1.0', 'Hawaii': 'HST10', 'UK': 'GMT0BST,M3.5.0/1,M10.5.0',
  'Central Europe': 'CET-1CEST,M3.5.0,M10.5.0/3', 'India': 'IST-5:30', 'Japan': 'JST-9', 'Sydney': 'AEST-10AEDT,M10.1.0,M4.1.0/3', 'GMT': 'GMT0',
};
const FIELDS = ['rule', 'pattern', 'speed', 'color1', 'color2', 'color3', 'color4', 'day', 'night', 'nightstarts', 'nightends', 'zone'];
const NAMES = {clock: 'the Life clock', weave: 'the Critters weave', square: 'the Critters square', custom: 'your own'};
const say = (text, wrong) => { said.textContent = text; said.className = wrong ? 'wrong' : ''; };

function show(o) {
  for (const f of FIELDS) $(f).value = o[f];
  for (const b of document.querySelectorAll('[data-show]')) b.setAttribute('aria-pressed', b.dataset.show === o.show);
  const z = $('zones');
  z.value = o.zone;
  if (z.selectedIndex < 0) z.value = '';
  say('Showing ' + (NAMES[o.show] || o.show));
}
async function send(change) {
  say('Sending…');
  try {
    const r = await fetch('options', change ? {method: 'POST', headers: {'X-Panel': '1'}, body: new URLSearchParams(change)} : {});
    if (r.ok) { show(await r.json()); if (change && change.show === 'clock') say('Back to the Life clock. It’s dark while it catches up with the time.'); } else say(await r.text(), true);
  } catch { say('The panel isn’t answering. Is it on, and on the same Wi-Fi?', true); }
}
for (const [name, [rule, pattern]] of Object.entries(SAMPLES)) {
  const b = document.createElement('button');
  b.textContent = name;
  b.onclick = () => send({show: 'custom', rule, pattern, speed: 0});
  $('samples').append(b);
}
$('zones').add(new Option('Another one', ''));
for (const name in ZONES) $('zones').add(new Option(name, ZONES[name]));
for (const b of document.querySelectorAll('[data-show]')) b.onclick = () => send({show: b.dataset.show, speed: 0});
$('run').onclick = () => send({show: 'custom', rule: $('rule').value, pattern: $('pattern').value, speed: $('speed').value || 0});
$('red').onclick = () => send({color1: '#ff0000'});
for (const f of FIELDS.slice(3)) $(f).onchange = e => send({[f]: e.target.value});
$('zones').onchange = e => { if (e.target.value) send({zone: e.target.value}); else $('zone').focus(); };
send();
</script>
</html>
)html";
