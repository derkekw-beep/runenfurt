// Musik und Wetter, vollständig im Browser erzeugt (keine Aufnahmen): Wind über der Furt, ein tiefer Bordun, Kriegstrommeln
// und eine Fiedel in d-Moll. Im Lager ruhig, im Kampf treiben die Trommeln – je später die Schlacht, desto dichter.
// Hängt am selben Ausgang wie die Klänge (audio.js ausgang()), eigener Regler: setMusik(0…1).
import { ausgang } from './audio.js';

// Skala d-Moll (natürlich) ab d; Töne der Weisen als [Stufe, Schläge], null = Pause
const SKALA = [0, 2, 3, 5, 7, 8, 10], ton = (st, okt = 0) => 146.83 * 2 ** ((SKALA[((st % 7) + 7) % 7] + 12 * (Math.floor(st / 7) + okt)) / 12);
const WEISEN = [
  [[0, 3], [4, 1], [3, 2], [2, 1], [1, 1], [0, 4], [null, 4]],
  [[4, 2], [5, 1], [4, 1], [3, 2], [1, 2], [2, 4], [null, 4]],
  [[7, 3], [6, 1], [4, 2], [5, 2], [4, 3], [3, 1], [4, 4], [null, 4]],
  [[2, 1], [3, 1], [4, 2], [2, 1], [1, 1], [0, 2], [-1, 2], [0, 6], [null, 4]],
];
const BORDUN = [0, 0, -2, 0, 0, 3, -2, 0];   // Grundton je vier Schläge: d d B d | d g B d
// Trommelmuster je acht Achtel: 2 = große Trommel, 1 = Rahmentrommel, 3 = beide
const TROMMEL = {
  lager: ['20000000', '00000000', '20000010', '00000000'],
  kampf: ['20012010', '20012011', '20012010', '20112111'],
  sturm: ['21012110', '21012111', '21212110', '31212131'],
};
const ARTEN = { lager: { bpm: 52, laut: 0.8, weise: 0.5 }, kampf: { bpm: 80, laut: 0.8, weise: 0.34 }, sturm: { bpm: 104, laut: 1, weise: 0.25 } };

let A = null, bus = null, wind = null, bordun = null, laut = 0.5, art = '', wetter = '', uhr = 0, naechster = 0, schritt = 0, weise = null, wi = 0, wt = 0, pause = 0;
const setzeLaut = () => { if (bus) bus.gain.setTargetAtTime(laut * laut * 1.1, A.ctx.currentTime, 0.4); };
export function setMusik(v) { laut = Math.min(1, Math.max(0, Number(v) || 0)); setzeLaut(); if (laut && art && !uhr) start(); if (!laut) halt(); }

function klang(typ, f, t, dauer, stark, { an = 0.02, tief = 1600, q = 0.5, vib = 0, hall = 0 } = {}) {
  const c = A.ctx, o = c.createOscillator(), g = c.createGain(), l = c.createBiquadFilter(); o.type = typ; o.frequency.value = f; l.type = 'lowpass'; l.frequency.value = tief; l.Q.value = q;
  if (vib) { const v = c.createOscillator(), vg = c.createGain(); v.frequency.value = 4.6; vg.gain.setValueAtTime(0, t); vg.gain.linearRampToValueAtTime(f * vib, t + Math.min(0.8, dauer * 0.6)); v.connect(vg); vg.connect(o.frequency); v.start(t); v.stop(t + dauer + 0.3); }
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(stark, t + an); g.gain.setValueAtTime(stark, t + Math.max(an, dauer * 0.7)); g.gain.linearRampToValueAtTime(0, t + dauer + 0.18);
  o.connect(l); l.connect(g); g.connect(bus); if (hall && A.verb) { const h = c.createGain(); h.gain.value = hall; g.connect(h); h.connect(A.verb); } o.start(t); o.stop(t + dauer + 0.25);
}
function fell(t, gross, stark) {
  const c = A.ctx, o = c.createOscillator(), g = c.createGain(), d = gross ? 0.55 : 0.16; o.frequency.setValueAtTime(gross ? 92 : 210, t); o.frequency.exponentialRampToValueAtTime(gross ? 41 : 120, t + d * 0.5); g.gain.setValueAtTime(stark, t); g.gain.exponentialRampToValueAtTime(0.0001, t + d); o.connect(g); g.connect(bus); o.start(t); o.stop(t + d + 0.02);
  const s = c.createBufferSource(), f = c.createBiquadFilter(), n = c.createGain(); s.buffer = A.rauschen; f.type = 'bandpass'; f.frequency.value = gross ? 260 : 900; f.Q.value = 0.8; n.gain.setValueAtTime(stark * (gross ? 0.5 : 0.7), t); n.gain.exponentialRampToValueAtTime(0.0001, t + (gross ? 0.09 : 0.05)); s.connect(f); f.connect(n); n.connect(bus); s.start(t, Math.random() * 0.5, 0.12);
  if (gross && A.verb) { const h = c.createGain(); h.gain.value = 0.35; g.connect(h); h.connect(A.verb); }
}
// Dauerklänge: Wind (je Wetter anders gefärbt) und Bordun aus zwei schwebenden Stimmen
const WIND = { staub: [300, 0.5, 0.05], irrlicht: [210, 0.7, 0.045], schnee: [620, 0.9, 0.07], asche: [240, 0.6, 0.06], glut: [120, 0.5, 0.11], regen: [2400, 0.3, 0.035] };
function windAn() {
  const c = A.ctx, t = c.currentTime, [f, q, v] = WIND[wetter] || WIND.staub; if (wind) { const alt = wind; alt.g.gain.setTargetAtTime(0, t, 0.8); setTimeout(() => alt.k.forEach(k => { try { k.stop(); } catch { /* schon aus */ } }), 4000); }
  const s = c.createBufferSource(), b = c.createBiquadFilter(), g = c.createGain(), l = c.createOscillator(), lg = c.createGain(), l2 = c.createOscillator(), l2g = c.createGain(); s.buffer = A.rauschen; s.loop = true; b.type = 'bandpass'; b.frequency.value = f; b.Q.value = q; l.frequency.value = 0.09; lg.gain.value = f * 0.45; l2.frequency.value = 0.053; l2g.gain.value = v * 0.45;
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + 2.5); l.connect(lg); lg.connect(b.frequency); l2.connect(l2g); l2g.connect(g.gain); s.connect(b); b.connect(g); g.connect(bus); s.start(t, Math.random() * 0.5); l.start(t); l2.start(t); wind = { g, k: [s, l, l2] };
}
function bordunAn() {
  const c = A.ctx, t = c.currentTime, l = c.createBiquadFilter(), g = c.createGain(), k = []; l.type = 'lowpass'; l.frequency.value = 210; l.Q.value = 1.2; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.055, t + 3);
  const lf = c.createOscillator(), lg = c.createGain(); lf.frequency.value = 0.06; lg.gain.value = 90; lf.connect(lg); lg.connect(l.frequency); lf.start(t); k.push(lf);
  const o = [[1, 'sawtooth'], [1.004, 'sawtooth'], [1.5, 'triangle'], [0.5, 'sine']].map(([m, typ]) => { const x = c.createOscillator(); x.type = typ; x.frequency.value = 73.42 * m; x.connect(l); x.start(t); k.push(x); return [x, m]; }); l.connect(g); g.connect(bus); bordun = { g, k, o };
}
function takt() {   // plant Schläge eine Drittelsekunde voraus; läuft der Reiter im Hintergrund, setzt sie einfach neu an
  const c = A.ctx; if (c.state !== 'running') return; const a = ARTEN[art], acht = 30 / a.bpm; if (naechster < c.currentTime - 0.2) naechster = c.currentTime + 0.05;
  while (naechster < c.currentTime + 0.35) {
    const t = naechster, i = schritt % 8, m = TROMMEL[art][Math.floor(schritt / 8) % 4][i], bet = (i === 0 ? 1 : 0.72) * a.laut * (0.9 + Math.random() * 0.2); if (m === '2' || m === '3') fell(t, true, 0.30 * bet); if (m === '1' || m === '3') fell(t + Math.random() * 0.012, false, 0.10 * bet);
    if (i === 0 && bordun) { const gr = 73.42 * ton(BORDUN[Math.floor(schritt / 8) % BORDUN.length]) / 146.83; for (const [x, k] of bordun.o) x.frequency.setTargetAtTime(gr * k, t, 0.35); }
    if (schritt % 2 === 0) {   // Viertel: Weise fortsetzen
      if (!weise) { if (pause > 0) pause--; else if (i === 0 && Math.random() < 0.8) { weise = WEISEN[Math.floor(Math.random() * WEISEN.length)]; wi = 0; wt = 0; } }
      if (weise && wt <= 0) { const n = weise[wi++]; if (!n) { weise = null; pause = 8 + Math.floor(Math.random() * 12); } else { wt = n[1]; if (n[0] != null) { const d = n[1] * acht * 2 * 0.95, f = ton(n[0]); klang('sawtooth', f, t, d, 0.05 * a.weise * 2, { an: 0.09, tief: 1150, q: 1.4, vib: 0.006, hall: 0.6 }); klang('sawtooth', f * 1.003, t, d, 0.028 * a.weise * 2, { an: 0.13, tief: 900, vib: 0.005, hall: 0.4 }); } } }
      if (weise) wt--;
    }
    schritt++; naechster += acht;
  }
}
function start() {
  A = ausgang(); if (!A || !laut || uhr) return; const c = A.ctx; if (!bus) { bus = c.createGain(); bus.gain.value = 0; bus.connect(A.master); } setzeLaut(); if (!wind) windAn(); if (!bordun) bordunAn(); naechster = c.currentTime + 0.3; schritt = 0; uhr = setInterval(takt, 110);
}
function halt() { clearInterval(uhr); uhr = 0; for (const x of [wind, bordun]) if (x) x.k.forEach(k => { try { k.stop(); } catch { /* schon aus */ } }); wind = bordun = weise = null; }
// a: 'lager' | 'kampf' | 'sturm' | '' (Stille) · w: Wetter der Arena (engine/arenen.js staub.art). Darf bei jedem Bild gerufen werden.
export function spiele(a, w = wetter || 'staub') {
  if (w !== wetter) { wetter = w; if (uhr) windAn(); }
  if (a === art) { if (a && !uhr && laut) start(); return; }
  const neu = !art; art = a; if (!a) { halt(); return; } if (neu || !uhr) start(); else { schritt -= schritt % 8; }
}
