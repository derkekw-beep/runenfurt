// Weitere Rezepte: Nahkampf je Angreifer, die übrigen Ereignisse und alle Zauber. Ergänzt registry.js
// (dort stehen Aufbau, Farben und die kleinen Helfer); actors.js bindet diese Datei mit ein.
import { CELL } from './fx.js';
import { MELEE, HITS, EVENTS, SPELLS, FARBE as F, turn, wuerfeln, staub, welle, rauch, brocken, funken, glutpunkte, blitzkern, ankuendigen } from './registry.js';

const TAU = Math.PI * 2;
// wiederholt fn alle step Sekunden, dur Sekunden lang
const every = (fx, dur, step, fn) => { for (let i = 0, n = Math.max(1, Math.round(dur / step)); i < n; i++) fx.after(i * step, () => fn(i, n)); };
const around = (x, z, r) => { const a = Math.random() * TAU, q = Math.sqrt(Math.random()) * r; return [x + Math.cos(a) * q, z + Math.sin(a) * q]; };
const kranz = (x, z, r, i, n, a0 = 0.4) => [x + Math.cos(a0 + i / n * TAU) * r, z + Math.sin(a0 + i / n * TAU) * r * 0.9];
// Fläche, die eine Weile wirkt: dunkler Grund in der Farbe des Zaubers. Der Runenkreis der Ankündigung bleibt darum stehen, bis die Wirkung endet,
// in der Farbe der Seite: So sieht man jederzeit, wem sie gehört und wie weit sie reicht.
const bleibt = (fx, ev, C, dur, color, o = {}) => fx.zone({ x: ev.x, z: ev.y, r: ev.r, dur, color, rand: C.team.bar, fill: 0.22, hdr: 1.1, alpha: 0.66, ...o });
// weiches Licht, das kurz aufglimmt (kein Blitz)
const schein = (fx, x, y, z, r, c, o = {}) => fx.burst({ x, y, z, n: 1, cell: CELL.glow, color: c, color2: c, hdr: 1, alpha: 0.55, size: r * 1.9, size2: r * 1.4, life: 0.5, ...o });
// dunkler, langsam steigender Rauch aus kleinen Ballen
const schwaden = (fx, x, z, n, o = {}) => fx.burst({ x, y: 0.2, z, n, cell: CELL.smoke, add: 0, color: F.rauch, color2: F.russ, alpha: 0.5, size: [0.45, 0.7], size2: [1.0, 1.5], life: [0.8, 1.4], speed: [0.1, 0.4], up: [0.35, 0.9], drag: 1.3, spin: [0.2, 0.8], ...o });
// Glutpunkte, die nacheinander von a nach b wandern (Segen, Runen)
const strom = (fx, a, b, n, c, c2, dur = 0.35) => { for (let i = 0; i < n; i++) { const k = i / (n - 1 || 1); fx.after(k * dur, () => fx.burst({ x: a[0] + (b[0] - a[0]) * k, y: a[1] + (b[1] - a[1]) * k, z: a[2] + (b[2] - a[2]) * k, n: 1, cell: CELL.glow, color: c, color2: c2, hdr: 1.5, alpha: 0.85, size: [0.26, 0.38], size2: 0.05, life: [0.35, 0.55], up: [0.1, 0.4], spread: 0.08 })); } };

// ---- Nahkampf-Treffer je Angreifer (Klänge: slash, bite, slam, punch)
Object.assign(MELEE, {
  sturmbruder: 'slash', speerwache: 'stich', trommelschlaeger: 'punch', nebelschleicher: 'slash', feldheilerin: 'heilig', muellerbursche: 'punch', wegelagerin: 'slash', falterhueterin: 'slash', seilwerfer: 'punch',
  fasstraeger: 'slam', erzritter: 'slam', splitterjaeger: 'punch', marschall: 'slash', wurzelkoenig: 'slam', windlaeufer: 'slash', stollenmeister: 'slash', flussmoench: 'punch', leibwaechterin: 'slash',
  funkling: 'blitz', tauling: 'heilig', frostling: 'frost', glutling: 'bomb', sprengkaefer: 'bomb', wuehler: 'slash', kraftkloss: 'slam', kraftkloss_mittel: 'punch', kraftkloss_k: 'bite', irrwisch: 'bite', wanderbusch: 'bite', buschwicht: 'stich', pulverwicht_k: 'bomb',
  steinling: 'punch', eisbrocken: 'slam', basaltriese: 'slam', astriese: 'slam', dornenkoloss: 'slam', runenhuene: 'slam', stelzenkessel: 'slam', laternenfisch: 'glutsplitter',
  keiler: 'slam', zwingerwolf: 'bite', hornbulle: 'stich', panzerbaer: 'slam', rankenreiterin: 'slash', nachtfalter: 'bite', panzerhornisse: 'bite', donnerkaefer: 'shell', flugsamen: 'bomb', glutfalke: 'glutsplitter', gewitterrochen: 'blitz',
});

let phaseZuletzt = -1e9;
// ---- Ereignisse der Spielregeln
Object.assign(EVENTS, {
  // Karte gespielt: nur ein Hauch Staub in einem dünnen Kreis der Seite (den Aufprall zeigt 'land'). Runenformen und Helden zeichnen kurz ihren Kreis in den Boden.
  deploy(fx, ev, C) {
    const x = ev.x, z = ev.y, gross = ev.hero || ev.rune, c = ev.rune ? F.bann : ev.hero ? '#cf9c4e' : C.team.bar;
    welle(fx, x, z, gross ? 1.9 : 1.2, { dur: 0.45, alpha: 0.6 });
    if (!gross) fx.sheet('kreis', { x, z, y: 0.05, r: 0.95, dur: 0.7, color: c, hdr: 0.9, add: 0.6, alpha: 0.65, fadeIn: 0.05, fadeOut: 0.5, grow: 1.08, rot: turn() });
    else { fx.sheet('kreis', { x, z, y: 0.05, r: 1.55, dur: 1.5, color: c, hdr: 1.05, add: 0.7, alpha: 0.85, spin: 0.5, fadeIn: 0.08, fadeOut: 0.9, flacker: 0.3, rot: turn() }); fx.sheet('saeule', { x, y: 0.02, z, r: 1.0, dur: 0.8, color: c, hdr: 0.8, add: 0.8, alpha: 0.5 }); glutpunkte(fx, x, z, 7, { color: c, color2: ev.rune ? F.bann2 : F.segen2, spread: 0.8 }); }
    if (ev.echo) { fx.ring({ x, z, r0: 0.4, r: 2.0, dur: 0.8, color: '#c9c4b8', hdr: 0.9, width: 0.09, alpha: 0.7, delay: 0.1 }); rauch(fx, x, 0.4, z, 0.6, { color: '#b9b6ae', dur: 0.9, alpha: 0.5 }); }
  },
  // etwas platzt (Todesschaden, Selbstzünder, Schildbruch): Feuer und Dreck über die Fläche – oder Frost
  burst(fx, ev, C) {
    const { x, y: z } = ev, r = ev.r || 1.5;
    if (ev.frost) {
      // riesige Fläche (Frostwelle im Überleben): der Kranz läuft über das Feld, statt ein Bild auf neun Felder zu ziehen
      const k = Math.min(r, 3.2); fx.sheet('eis', { x, y: 0.05, z, r: k * 0.62, dur: 0.8 }); fx.sheet('reif', { x, z, r, dur: 3.4, fadeIn: 0.1, fadeOut: 1.8, alpha: 0.8, rot: turn() }); welle(fx, x, z, r * 1.1, { color: '#dbe8ee', dur: ev.big ? 0.7 : 0.42 });
      brocken(fx, x, z, 9, { color: '#dcecf4', color2: '#7fa6bf', gr: 0.8 }); if (r > 4) for (let i = 0; i < 6; i++) { const [px, pz] = kranz(x, z, r * 0.6, i, 6); rauch(fx, px, 0.4, pz, 1.2, { color: '#dbe8ee', dur: 1.2, delay: 0.1 + i * 0.03 }); }
      C.shake(ev.big ? 0.35 : 0.14); return;
    }
    const k = Math.min(r, 3.4), gross = ev.big || r >= 2;
    blitzkern(fx, x, 0.7, z, k * 0.75); fx.sheet(gross ? 'explosion' : 'knall', { x, y: 0.05, z, r: k * (gross ? 0.74 : 0.84), dur: gross ? 1.1 : 0.8, flip: Math.random() < 0.5 }); welle(fx, x, z, r * 1.2, { dur: gross ? 0.5 : 0.38, alpha: 0.85 });
    funken(fx, x, 0.5, z, gross ? 10 : 6, { kraft: gross ? 1.4 : 1.1, floor: true }); brocken(fx, x, z, gross ? 10 : 5, { kraft: gross ? 1.15 : 0.9 });
    fx.decal({ x, z, r: k * 0.85, dur: gross ? 9 : 6, strength: 0.75 }); C.shake(ev.big ? 0.4 : 0.18);
  },
  // Waffe gegen Rüstung: Passt sie, reißt der Treffer hell auf und Stücke der Rüstung fliegen; passt sie nicht, bleibt ein matter Ring und die Waffe springt ab
  waffe(fx, ev) {
    const y = (ev.air ? 1.5 : 0.3) + Math.max(0.5, ev.r || 0.4), { x, y: z } = ev, [c1, c2] = { schwer: ['#c9ccd2', '#5d6068'], knochen: [F.knochen, '#7d7358'], stein: [F.stein, F.stein2], geist: [F.blitz, F.bann] }[ev.ruestung] || ['#a3342a', '#4c1512'];
    if (ev.gut) {
      fx.sheet('treffer', { x, y, z, r: 0.62, dur: 0.24, color: '#fff0cc', hdr: 1.5, add: 0.6, rot: turn() });
      fx.burst({ x, y, z, n: 7, cell: CELL.shard, add: 0, color: c1, color2: c2, size: [0.18, 0.36], size2: 0.14, life: [0.45, 0.8], speed: [2.2, 5], up: [2, 5], gravity: -16, spin: [6, 14], floor: true, fade: 0.3, spread: 0.12 });
    } else {
      fx.burst({ x, y, z, n: 1, cell: CELL.ring, add: 0, color: '#c4c0b6', color2: '#6a675f', alpha: 1, size: 0.6, size2: 1.7, life: 0.3 }); rauch(fx, x, y, z, 0.3, { color: '#8d8a83', dur: 0.4, alpha: 0.45 });
      fx.burst({ x, y, z, n: 3, cell: CELL.shard, add: 0, color: '#a19d93', color2: '#4a4741', size: [0.12, 0.2], life: [0.3, 0.45], speed: [1, 2.2], up: [2.4, 3.6], gravity: -14, spin: [8, 14], floor: true, fade: 0.4 });
    }
  },
  // Schild fängt den Schlag: Eisenspäne und ein matter Schimmer
  shield(fx, ev) {
    fx.burst({ x: ev.x, y: 0.8, z: ev.y, n: 1, cell: CELL.ring, color: '#d8d2c0', color2: '#8a8270', hdr: 1.1, alpha: 0.6, size: 0.7, size2: 1.4, life: 0.24 }); funken(fx, ev.x, 0.8, ev.y, 5, { size: [0.22, 0.42] });
    fx.burst({ x: ev.x, y: 0.8, z: ev.y, n: 3, cell: CELL.shard, add: 0, color: '#8d8f94', color2: '#4a4b4f', size: [0.07, 0.14], life: [0.35, 0.6], speed: [1.2, 3], up: [1, 3], gravity: -14, spin: [6, 14], floor: true });
  },
  // Kraft entsteht: blaue Glut steigt aus dem Brunnen
  kraft(fx, ev) { schein(fx, ev.x, 0.8, ev.y, 0.55, '#6f9cc8', { life: 0.6 }); glutpunkte(fx, ev.x, ev.y, 5, { y: 0.7, color: '#b8d6f0', color2: '#2f5a8a', size: [0.09, 0.17], up: [0.9, 1.7], spread: 0.3 }); },
  // Lunte brennt (ev.delay Sekunden bis zum Knall)
  fuse(fx, ev) {
    fx.warn({ x: ev.x, z: ev.y, r: ev.r || 1.5, dur: ev.delay || 1, color: '#c8481c', hdr: 1.2, fill: 0.34 });
    every(fx, ev.delay || 1, 0.09, i => { funken(fx, ev.x, 0.45, ev.y, 2, { size: [0.18, 0.34], life: [0.15, 0.3], speed: [0.4, 1.4], up: [0.8, 2.2] }); if (i % 3 === 0) schwaden(fx, ev.x, ev.y, 1, { y: 0.5, size: [0.16, 0.24], size2: [0.4, 0.6], alpha: 0.4, life: [0.5, 0.8] }); });
  },
  // Blitz springt von Ziel zu Ziel
  chain(fx, ev) {
    if (ev.from === 'sturmbruder' || ev.from === 'splitterjaeger') {   // Heldenformen: Speerwurf des Nordkriegers, Fangseil des Büchsenjägers
      const speer = ev.from === 'sturmbruder'; for (const h of ev.hits || []) fx.fall({ bild: speer ? 'wurfspeer' : 'bola', k: speer ? 1.05 : 1.2, schatten: 0, dur: Math.max(0.12, Math.hypot(h.x - ev.x, h.y - ev.y) / 16), arc: 0.3, from: [ev.x, 1.1, ev.y], to: [h.x, h.air ? 1.5 : 0.7, h.y], done: () => HITS[speer ? 'stich' : 'fessel'](fx, h) });
      return;
    }
    let von = [ev.x, ev.air ? 1.9 : 1.0, ev.y];
    (ev.hits || []).forEach((h, i) => { const y = h.air ? 1.5 : 0.8, nach = [h.x, y, h.y], t = i * 0.045; fx.bogen({ from: von, to: nach, color: '#eaf0ff', delay: t });
      if (i < 4) fx.sheet('funke', { x: h.x, y, z: h.y, r: 0.42, dur: 0.28, hdr: 1.1, add: 0.9, rot: turn(), delay: t }); if (i < 6) fx.after(t, () => funken(fx, h.x, y, h.y, 2, { color: '#f0f4ff', color2: F.blitz2 })); von = nach; });
  },
  // Splitterschuss aus der Büchse (ev.ang = Richtung, ev.cone = Öffnung, ev.reach = Weite): Mündungsfeuer, Pulverdampf, Schrotspuren
  scatter(fx, ev, C) {
    const y = ev.air ? 1.5 : 0.9, dx = Math.cos(ev.ang), dz = Math.sin(ev.ang), mx = ev.x + dx * 0.55, mz = ev.y + dz * 0.55;
    blitzkern(fx, mx, y, mz, 0.42, { life: 0.09 });
    for (let i = 0; i < 9; i++) { const a = ev.ang + (i / 8 - 0.5) * ev.cone, l = ev.reach * (0.75 + (i % 3) * 0.12); fx.burst({ x: mx, y, z: mz, n: 1, cell: CELL.spark, color: '#ffdfae', color2: '#8a4a1c', hdr: 1.5, size: [0.3, 0.4], size2: 0.2, life: l / 26, dir: [Math.cos(a), -0.03, Math.sin(a)], cone: 0.02, speed: 26 }); }
    fx.burst({ x: mx, y, z: mz, n: 4, cell: CELL.smoke, add: 0, color: '#b8b0a2', color2: '#7a746a', alpha: 0.6, size: [0.3, 0.45], size2: [0.9, 1.3], life: [0.6, 1.0], dir: [dx, 0.15, dz], cone: 0.5, speed: [1, 3], drag: 3.2, spin: [0.3, 1] });
    for (const h of (ev.hits || []).slice(0, 5)) HITS.arrow(fx, { x: h.x, y: h.y }, C);
  },
  hookcast(fx, ev) { if (ev.tx != null) fx.kette({ from: [ev.x, 1.0, ev.y], to: [ev.tx, 0.8, ev.ty], dur: 0.35 }); rauch(fx, ev.x, 0.2, ev.y, 0.3, { dur: 0.5, alpha: 0.5 }); funken(fx, ev.x, 1.1, ev.y, 2, { size: [0.18, 0.32] }); },
  // gespannte Kette zwischen Werfer und Beute
  hook(fx, ev) { fx.kette({ from: [ev.x, 1.0, ev.y], to: [ev.tx, ev.air ? 1.5 : 0.8, ev.ty], dur: 0.45 }); HITS.stich(fx, { x: ev.tx, y: ev.ty }); staub(fx, ev.tx, ev.ty, 0.6, { dur: 0.5, alpha: 0.6 }); },
  // Verwandlung: Staub verdeckt den Wechsel
  morph(fx, ev) { rauch(fx, ev.x, 0.6, ev.y, 0.75, { dur: 0.8, alpha: 0.9 }); staub(fx, ev.x, ev.y, 1.2, { dur: 0.8 }); if (ev.building) brocken(fx, ev.x, ev.y, 6, { color: F.holz, color2: F.holz2 }); else funken(fx, ev.x, 0.7, ev.y, 5); },
  // Heilschub an einer verletzten Figur: warmes, leises Licht, zwei, drei Glutpunkte steigen
  heal(fx, ev) { schein(fx, ev.x, 0.75, ev.y, 0.5, '#d89a4e', { life: 0.45, alpha: 0.5 }); glutpunkte(fx, ev.x, ev.y, 3, { y: 0.5, up: [0.8, 1.5], life: [0.6, 1.0] }); },
  // Heilkreis der Kriegspriesterin: der Boden glimmt bis an den Rand der Heilung
  healaura(fx, ev) {
    const r = ev.r || 1.5; fx.ring({ x: ev.x, z: ev.y, r0: 0.3, r, dur: 0.7, color: '#d8a050', hdr: 1.0, width: 0.2, alpha: 0.7 });
    fx.sheet('kreis', { x: ev.x, z: ev.y, r, dur: 1.2, color: F.segen, hdr: 0.9, alpha: 0.5, add: 0.8, fadeIn: 0.15, fadeOut: 0.7, spin: 0.3, rot: turn() }); glutpunkte(fx, ev.x, ev.y, 8, { spread: r * 0.8 });
  },
  // Überleben – Risswacht: dunkle Entladung aus dem Riss
  riftbolt(fx, ev) { const y = ev.air ? 1.5 : 0.8; fx.bogen({ from: [ev.x, 1.4, ev.y], to: [ev.tx, y, ev.ty], color: '#b08ae0', width: 1.2, dur: 0.3 }); fx.sheet('magie', { x: ev.tx, y, z: ev.ty, r: 0.4, dur: 0.35, color: F.bann, add: 0.6, rot: turn() }); rauch(fx, ev.tx, y, ev.ty, 0.32, { color: '#352844', dur: 0.7, alpha: 0.7 }); },
  // Überleben – Giftklinge
  poison(fx, ev) { const y = ev.air ? 1.5 : 0.55; fx.burst({ x: ev.x, y, z: ev.y, n: 3, cell: CELL.smoke, add: 0, color: '#8a944a', color2: '#434a1e', alpha: 0.5, size: [0.22, 0.34], size2: [0.5, 0.75], life: [0.5, 0.8], speed: [0.1, 0.4], up: [0.3, 0.9], drag: 1.6, spread: 0.22 }); },
  // Belagerung – ein Getreuer fällt: ein dunkler Kreis, aus dem noch eine Weile Glut steigt. Man soll sehen, wo es war.
  getreufall(fx, ev) { fx.puddle({ x: ev.x, z: ev.y, r: 0.9, color: '#8a5f1c', alpha: 0.28 }); fx.ring({ x: ev.x, z: ev.y, r0: 0.3, r: 2.2, dur: 0.9, color: '#c9a05a', hdr: 1.0, width: 0.1, alpha: 0.7 }); every(fx, 2.4, 0.3, () => glutpunkte(fx, ev.x, ev.y, 2, { spread: 0.4, up: [0.6, 1.3] })); },
  // Überleben – Wachstum: Staub unter den Füßen, warme Glut
  grow(fx, ev) { staub(fx, ev.x, ev.y, 1.0, { dur: 0.7, alpha: 0.7 }); schein(fx, ev.x, 0.7, ev.y, 0.7, '#c98a3c'); glutpunkte(fx, ev.x, ev.y, 6, { spread: 0.45, up: [1, 2] }); },
  // Überleben – Goldhand, Goldwicht: Münzen spritzen weg
  coin(fx, ev) { const n = ev.big ? 12 : 5; fx.burst({ x: ev.x, y: 0.7, z: ev.y, n, cell: CELL.ember, add: 0.25, color: '#e8bd5c', color2: '#8a5c1c', hdr: 1.2, size: [0.09, 0.15], size2: 0.08, life: [0.6, 1.1], speed: [0.8, ev.big ? 3.4 : 2], up: [2.4, 4.6], gravity: -12, spin: [8, 16], floor: true, fade: 0.4 }); schein(fx, ev.x, 0.8, ev.y, ev.big ? 0.8 : 0.45, '#c9963c', { life: 0.3 }); },
  // Aufwärtshaken: Wucht nach oben, Staub am Absprung
  launch(fx, ev, C) { fx.sheet('treffer', { x: ev.x, y: 0.8, z: ev.y, r: 0.6, dur: 0.2, color: '#ecd8b4', rot: turn() }); staub(fx, ev.x, ev.y, 1.2, { dur: 0.65 }); brocken(fx, ev.x, ev.y, 7, { gr: 0.8, up: [4, 7.5], speed: [0.4, 1.6] }); C.shake(0.2); },
  // Fluch legt sich auf jemanden
  curse(fx, ev) { fx.sheet('magie', { x: ev.x, y: 0.8, z: ev.y, r: 0.5, dur: 0.5, color: F.bann, hdr: 0.85, add: 0.5, rot: turn() }); schwaden(fx, ev.x, ev.y, 4, { color: '#3c2c52', color2: '#1c1428', alpha: 0.65, spread: 0.25 }); glutpunkte(fx, ev.x, ev.y, 2, { color: F.bann, color2: F.bann2, y: 0.5 }); },
  // Phönix schlüpft: Asche, Glut, Flammen
  hatch(fx, ev, C) { blitzkern(fx, ev.x, 0.7, ev.y, 0.8); fx.sheet('knall', { x: ev.x, y: 0.05, z: ev.y, r: 0.95, dur: 0.8 }); fx.sheet('brand', { x: ev.x, y: 0.04, z: ev.y, r: 0.55, dur: 1.4, fadeIn: 0.1, fadeOut: 0.8, add: 0.25, fps: 17 }); funken(fx, ev.x, 0.7, ev.y, 8, { up: [2, 5] }); fx.burst({ x: ev.x, y: 0.6, z: ev.y, n: 7, cell: CELL.ash, add: 0, color: '#5a534c', color2: '#2c2825', size: [0.09, 0.17], life: [0.8, 1.5], speed: [0.6, 1.8], up: [1, 2.6], gravity: -2.4, drag: 1.2, spin: [2, 6] }); fx.decal({ x: ev.x, z: ev.y, r: 0.9, dur: 6, strength: 0.7 }); C.shake(0.15); },
  // Runenhüne zeichnet einen Verbündeten
  rune(fx, ev) { strom(fx, [ev.fx, 2.0, ev.fy], [ev.x, 0.8, ev.y], 7, F.bann, F.bann2); fx.after(0.3, () => fx.sheet('kreis', { x: ev.x, z: ev.y, y: 0.05, r: 0.95, dur: 1.4, color: F.bann, hdr: 1.1, add: 0.65, fadeIn: 0.1, fadeOut: 0.8, flacker: 0.35, rot: turn() })); },
  // Schlag mit Runenkraft
  ench(fx, ev) { const y = ev.air ? 1.5 : 0.8; fx.sheet('magie', { x: ev.x, y, z: ev.y, r: 0.42, dur: 0.36, color: F.bann, hdr: 0.95, add: 0.6, rot: turn() }); funken(fx, ev.x, y, ev.y, 4, { color: '#d8c4f0', color2: '#5a2c9c' }); },
  // etwas steigt aus dem Boden (Geröllfeld, Wiedergänger): die Erde bricht auf
  rise(fx, ev) { fx.sheet('riss', { x: ev.x, z: ev.y, r: 0.5, dur: 3, fadeIn: 0.05, fadeOut: 1.5, alpha: 0.7, rot: turn() }); staub(fx, ev.x, ev.y, 0.65, { dur: 0.6, alpha: 0.7 }); brocken(fx, ev.x, ev.y, 4, { gr: 0.7, y: 0.1, up: [2, 4], speed: [0.4, 1.5] }); },
  // Stoß einer Dauerzone (Schlund): je weniger Ziele, desto härter
  pulse(fx, ev, C) {
    const allein = ev.n <= 1, r = ev.r || 2.5; schein(fx, ev.x, 0.4, ev.y, r * 0.7, '#6a3fb0', { life: 0.35, hdr: allein ? 1.5 : 1.1, alpha: 0.7 });
    fx.sheet('magie', { x: ev.x, y: 0.5, z: ev.y, r: r * (allein ? 0.62 : 0.48), dur: 0.5, color: '#6a48a0', hdr: allein ? 1.0 : 0.8, glut: allein ? 0.7 : 0.3, add: 0.45, rot: turn() }); fx.sheet('welle', { x: ev.x, z: ev.y, r: r * 1.05, dur: 0.45, color: '#8a78a4', alpha: 0.75, add: 0.2, rot: turn() });
    fx.burst({ x: ev.x, y: 0.2, z: ev.y, n: 9, cell: CELL.shard, add: 0, color: '#5a4c60', color2: '#2a2230', size: [0.09, 0.2], life: [0.5, 0.9], speed: [0.3, 1.2], up: [3, 6], gravity: -14, spin: [4, 12], spread: r * 0.7, floor: true }); C.shake(allein ? 0.24 : 0.1);
  },
  // Abbild löst sich vom Vorbild: blasser Dunst
  clone(fx, ev) { const y = ev.air ? 1.5 : 0.6, x = ev.x + 0.35; rauch(fx, x, y, ev.y, 0.55, { color: '#b8c4cc', dur: 0.8, alpha: 0.6 }); fx.sheet('magie', { x, y: y + 0.1, z: ev.y, r: 0.42, dur: 0.5, color: '#a9c0cf', hdr: 0.8, add: 0.6, alpha: 0.8, rot: turn() }); },
  // Segensturm stärkt eine Truppe: Glut wandert vom Turm herab, der Boden unter ihr schimmert golden
  bless(fx, ev) { strom(fx, [ev.fx, 3.2, ev.fy], [ev.x, 0.9, ev.y], 9, F.segen, F.segen2, 0.4); fx.after(0.35, () => { schein(fx, ev.x, 0.8, ev.y, 0.75, '#c98f40'); fx.sheet('kreis', { x: ev.x, z: ev.y, y: 0.05, r: 1.05, dur: 1.5, color: F.segen, hdr: 1.0, add: 0.65, alpha: 0.8, fadeIn: 0.1, fadeOut: 0.9, rot: turn() }); glutpunkte(fx, ev.x, ev.y, 6); }); },
  // Heldenfähigkeit (ev.id): jede mit eigener Wirkung, sonst Blitze auf die Getroffenen
  ability(fx, ev, C) {
    const { x, y: z } = ev, hits = ev.hits || [], kreis = (r, c, dur = 1.4) => fx.sheet('kreis', { x, z, y: 0.05, r, dur, color: c, hdr: 1.15, add: 0.65, fadeIn: 0.08, fadeOut: dur * 0.6, spin: 0.4, rot: turn() });
    if (ev.id === 'schleier') { rauch(fx, x, 0.8, z, 0.95, { color: '#3a3342', dur: 1.2, alpha: 0.95 }); schwaden(fx, x, z, 7, { color: '#4a4154', color2: '#1f1a26', alpha: 0.75, spread: 0.5, y: 0.5 }); }
    else if (ev.id === 'wurzelheer') { kreis(2.2, F.tod); staub(fx, x, z, 2.0, { alpha: 0.7 }); for (const h of hits) EVENTS.rise(fx, h); }
    else if (ev.id === 'sturmlauf') { let v = [x, z]; for (const h of hits) { const n = Math.min(6, Math.ceil(Math.hypot(h.x - v[0], h.y - v[1]) / 0.8)); for (let i = 0; i < n; i++) rauch(fx, v[0] + (h.x - v[0]) * i / n, 0.35, v[1] + (h.y - v[1]) * i / n, 0.38, { dur: 0.6, alpha: 0.6, delay: i * 0.015 }); HITS.slash(fx, { x: h.x, y: h.y }); v = [h.x, h.y]; } C.shake(0.12); }
    else if (ev.id === 'seitenwechsel') { for (const h of [...hits, ev]) { EVENTS.rise(fx, h); rauch(fx, h.x, 0.5, h.y, 0.7, { color: '#8a7a62', dur: 0.9, alpha: 0.85 }); } }
    else if (ev.id === 'stillewacht') { kreis(1.35, '#c4ccd0', 2); schein(fx, x, 0.8, z, 0.9, '#8a98a4', { life: 0.7 }); welle(fx, x, z, 1.5, { alpha: 0.5 }); }
    else if (ev.id === 'leibwache') { for (const h of hits) EVENTS.deploy(fx, { x: h.x, y: h.y, hero: true }, C); }
    else if (ev.id === 'schlachtruf') { const r = ev.r || 4; welle(fx, x, z, r, { dur: 0.7, alpha: 0.65 }); fx.ring({ x, z, r0: 0.4, r, dur: 0.75, color: '#d08a3c', hdr: 1.0, width: 0.12, alpha: 0.75 }); for (const h of hits.slice(0, 10)) glutpunkte(fx, h.x, h.y, 3, { y: 0.8 }); C.shake(0.12); }
    else if (ev.id === 'schildruf') { fx.ring({ x, z, r0: 0.4, r: 6.5, dur: 0.8, color: '#c8a45c', hdr: 0.9, width: 0.07, alpha: 0.7 }); kreis(1.5, F.segen); funken(fx, x, 1.2, z, 5); }
    else if (!hits.length) { kreis(1.5, F.segen); glutpunkte(fx, x, z, 7, { spread: 0.7 }); }   // Heldenformen ohne Ziel
    else { hits.forEach((h, i) => { const y = h.air ? 1.5 : 0.8; fx.bogen({ from: [x, 1.9, z], to: [h.x, y, h.y], color: '#eaf0ff', delay: i * 0.03 }); if (i < 6) HITS.blitz(fx, { x: h.x, y: h.y, air: h.air }, C); }); C.shake(0.12); }
  },
  // Fläche, die eine Einheit hinterlässt (Runenformen): kind = Funken, Gift, Frost, Sog, Raserei
  aura(fx, ev, C) {
    const { x, y: z } = ev, r = ev.r || 1.5, dur = Math.max(0.3, ev.dur || 0.4), c = { funken: '#c8641e', gift: '#7c8638', frost: '#9cc0d4', sog: '#a89c86', wut: '#a83a22' }[ev.kind] || '#a89c86';
    if (dur > 0.8) fx.zone({ x, z, r, dur, color: c, rand: r >= 2 && ev.side != null ? C.team.bar : c, rune: false, fill: 0.22, hdr: r >= 2 ? 1 : 0.6 }); else fx.ring({ x, z, r0: r * 0.4, r, dur: Math.max(0.35, dur), color: c, hdr: 1.0, width: 0.14, alpha: 0.75 });
    if (ev.kind === 'frost') fx.sheet('reif', { x, z, r, dur: dur + 0.8, fadeIn: 0.15, fadeOut: 0.8, alpha: 0.6, rot: turn() });
    else if (ev.kind === 'gift') { for (let i = 0; i < 2; i++) { const [px, pz] = kranz(x, z, r * 0.4, i, 2); fx.sheet('gift', { x: px, y: 0.02, z: pz, r: r * 0.42, dur: dur + 0.5, color: '#7c7e48', alpha: 0.75, fadeIn: 0.25, fadeOut: 0.6, fps: 10, flip: i > 0 }); } }
    else if (ev.kind === 'sog') fx.sheet('welle', { x, z, r, dur: Math.min(0.7, dur + 0.2), color: F.staub, alpha: 0.6, rot: turn() });
    else if (ev.kind === 'funken') funken(fx, x, 0.3, z, 6, { spread: r * 0.7, up: [1, 3] });
    else { if (dur > 0.8) fx.puddle({ x, z, r: r * 1.02, color: '#4a150c', hdr: 1, alpha: 0.75, dur, hold: 0.8, body: 1 }); every(fx, dur, 0.4, () => glutpunkte(fx, x, z, 3, { color: '#ff9a5a', color2: '#7a1c0c', size: [0.1, 0.18], spread: r * 0.8 })); }
  },
  // Banner der gefallenen Wichte (Heldenform): die Stelle glimmt fünf Sekunden, solange lässt sich der Bannerruf auslösen
  banner(fx, ev) { const { x, y: z } = ev; fx.zone({ x, z, r: 0.85, dur: 5, color: F.segen, hdr: 1.1, fill: 0.3 }); fx.sheet('glut', { x, z, r: 0.7, dur: 5, fadeIn: 0.4, fadeOut: 1, add: 0.9, flacker: 0.3 }); every(fx, 5, 0.4, () => glutpunkte(fx, x, z, 2, { up: [1, 2.2], spread: 0.3 })); },

  // ---- Belagerung (Überleben)
  // Brand frisst an einer Figur: eine Flamme leckt hoch, ein Rauchfaden
  brand(fx, ev) { const y = ev.air ? 1.3 : 0.3; fx.sheet('flamme', { x: ev.x + wuerfeln(-0.15, 0.15), y, z: ev.y + 0.05, r: 0.52, dur: 0.6, fadeIn: 0.08, fadeOut: 0.25, hdr: 0.75, glut: 0.35, add: 0.15, fps: 20 }); if (Math.random() < 0.5) schwaden(fx, ev.x, ev.y, 1, { y: y + 0.7, size: [0.2, 0.3], size2: [0.5, 0.8] }); },
  // Fallgrube bricht ein (den Knall dazu meldet 'burst')
  falle(fx, ev, C) { const r = ev.r || 2; staub(fx, ev.x, ev.y, r * 1.2, { dur: 1.1 }); brocken(fx, ev.x, ev.y, 9, { color: F.holz, color2: F.holz2, spread: r * 0.5, kraft: 1.1 }); fx.sheet('riss', { x: ev.x, z: ev.y, r: r * 0.95, dur: 10, fadeIn: 0.05, fadeOut: 3, alpha: 0.9, rot: turn() }); fx.decal({ x: ev.x, z: ev.y, r: r * 1.05, dur: 14, strength: 0.85, art: 'erde' }); C.shake(0.2); },
  // Wachtglocke schlägt: der Staub springt in zwei Wellen. gross (Geborstene Glocke, ein Relikt): drei Wellen, weit über den Hof
  glocke(fx, ev, C) { const n = ev.gross ? 3 : 2, r = ev.gross ? 6.5 : 3.2; for (let i = 0; i < n; i++) { welle(fx, ev.x, ev.y, r, { dur: ev.gross ? 1.1 : 0.8, delay: i * 0.32, alpha: 0.6 }); if (ev.gross) fx.ring({ x: ev.x, z: ev.y, r0: 0.6, r, dur: 1.1, delay: i * 0.32, color: '#c9a05a', hdr: 0.9, width: 0.09, alpha: 0.55 }); } funken(fx, ev.x, 1.6, ev.y, ev.gross ? 8 : 3); if (ev.gross) C.shake(0.16); },
  // Mündungsfeuer und Pulverdampf der Feuerwaffen (alle übrigen Schützen brauchen nichts)
  shoot(fx, ev) {
    const m = { brockenwerfer: [1.7, 1.0], weitschuetzin: [0.9, 0.55], steinschleuder: [0.9, 0.85], geschuetzturm: [2.0, 0.9], hauptturm: [3.1, 0.8] }[ev.from]; if (!m) return; const vor = ev.side === 1 ? 1 : -1, x = ev.x, z = ev.y + vor * 0.55, y = m[0], k = m[1];
    blitzkern(fx, x, y, z, 0.42 * k, { life: 0.09 }); fx.burst({ x, y, z, n: 4, cell: CELL.smoke, add: 0, color: '#a39b8d', color2: '#6b655c', alpha: 0.6, size: [0.35 * k, 0.55 * k], size2: [1.0 * k, 1.5 * k], life: [0.6, 1.1], dir: [0, 0.25, vor], cone: 0.7, speed: [0.8, 3.2], drag: 3, spin: [0.3, 1] });
  },
  // ---- Taktik und Feldzug
  // Runenstein wechselt den Besitzer (side -1 = verlischt)
  stein(fx, ev, C) {
    const { x, y: z } = ev;
    if (ev.side !== 0 && ev.side !== 1) { staub(fx, x, z, 1.3, { alpha: 0.7 }); rauch(fx, x, 0.9, z, 0.6, { color: F.russ, dur: 1.3, alpha: 0.8 }); schwaden(fx, x, z, 3, { y: 0.8 }); return; }
    const c = C.team.bar; welle(fx, x, z, 2.6, { dur: 0.6 }); fx.ring({ x, z, r0: 0.5, r: 2.8, dur: 0.9, color: c, hdr: 1.1, width: 0.14, alpha: 0.7 }); fx.sheet('kreis', { x, z, y: 0.05, r: 1.5, dur: 2.2, color: c, hdr: 1.0, add: 0.65, fadeIn: 0.1, fadeOut: 1.4, spin: 0.3, flacker: 0.3, rot: turn() });
    schein(fx, x, 1.0, z, 0.9, c, { hdr: 1.4, life: 0.8 }); glutpunkte(fx, x, z, 10, { y: 0.6, color: C.team.light, color2: C.team.main, size: [0.08, 0.16], up: [1.2, 2.6], spread: 0.5 }); C.shake(0.1);
  },
  // Beförderung: goldener Bodenring, ein paar Metallfunken
  rang(fx, ev) { const n = Math.min(3, ev.n || 1), y = ev.air ? 1.5 : 0.9; fx.ring({ x: ev.x, z: ev.y, r0: 0.25, r: 0.75 + n * 0.12, dur: 0.6 + n * 0.08, color: '#d8a850', hdr: 1.1, width: 0.16, alpha: 0.9 }); funken(fx, ev.x, y, ev.y, 2 + n * 2, { up: [1.5, 3.5], speed: [0.5, 1.8], size: [0.22, 0.4] }); if (n === 3) schein(fx, ev.x, y, ev.y, 0.6, '#c98f40'); },
  befehlbereit() {},   // meldet die Anzeige; auf dem Feld nichts
  // Befehl eines Feldherrn (ev.id), hits = betroffene Stellen
  befehl(fx, ev, C) {
    const hits = (ev.hits || []).slice(0, 14), { x, y: z } = ev;
    if (ev.id === 'fuchs') { for (let i = 0; i < 5; i++) { const [px, pz] = kranz(x, z, i ? 1.3 : 0, i, 5); rauch(fx, px, 0.7, pz, 1.15, { color: i % 2 ? '#3a3632' : '#4a4540', dur: 1.8, delay: i * 0.08, alpha: 0.9 }); } schwaden(fx, x, z, 8, { spread: 1.8, life: [1.4, 2.4], size: [0.8, 1.1], size2: [1.6, 2.2] }); return; }
    if (ev.id !== 'malachar') { welle(fx, x, z, 3.4, { dur: 0.7, alpha: 0.65 }); fx.ring({ x, z, r0: 1, r: 3.4, dur: 0.8, color: C.team.bar, hdr: 1.0, width: 0.08, alpha: 0.7 }); }
    hits.forEach((h, i) => { const t = i * 0.035, hx = h.x, hz = h.y, y = h.air ? 1.5 : 0.8; fx.after(t, () => {
      if (ev.id === 'borin') { staub(fx, hx, hz, 2.0, { dur: 0.9, color: '#aba08c' }); brocken(fx, hx, hz, 5, { color: F.stein, color2: F.stein2, spread: 1 }); fx.sheet('kreis', { x: hx, z: hz, y: 0.05, r: 1.9, dur: 7, color: '#c8964a', hdr: 0.85, add: 0.6, alpha: 0.6, fadeIn: 0.4, fadeOut: 1.2, spin: 0.15, flacker: 0.2, rot: turn() }); fx.ring({ x: hx, z: hz, r0: 0.6, r: 2.2, dur: 0.8, color: '#c89a50', hdr: 1.1, width: 0.14 }); }
      else if (ev.id === 'ysolde') { EVENTS.rise(fx, { x: hx, y: hz }); fx.sheet('gift', { x: hx, y: 0.02, z: hz, r: 0.55, dur: 1.8, color: '#9fae7c', alpha: 0.75, fadeIn: 0.2, fadeOut: 1, fps: 11 }); glutpunkte(fx, hx, hz, 3, { color: F.tod, color2: F.tod2 }); }
      else if (ev.id === 'grimma') { schein(fx, hx, y, hz, 0.85, '#b8301a', { hdr: 1.5, alpha: 0.75 }); fx.burst({ x: hx, y, z: hz, n: 4, cell: CELL.smoke, add: 0, color: '#7a2018', color2: '#2c100c', alpha: 0.75, size: [0.45, 0.7], size2: [1.0, 1.4], life: [0.5, 0.9], speed: [0.2, 0.7], up: [0.3, 0.9], drag: 2, spread: 0.2 }); glutpunkte(fx, hx, hz, 5, { y, color: '#ff8a4a', color2: '#7a1408', size: [0.1, 0.18] }); }
      else if (ev.id === 'malachar') { blitzkern(fx, hx, 0.8, hz, 0.8); fx.sheet('flamme', { x: hx, y: 0.02, z: hz, r: 1.5, hoch: 1.7, dur: 0.75, fadeIn: 0.06, fadeOut: 0.3, hdr: 0.9, add: 0.15, fps: 22 }); fx.sheet('knall', { x: hx, y: 0.05, z: hz, r: 0.85, dur: 0.75, flip: i % 2 > 0 }); fx.sheet('brand', { x: hx, y: 0.04, z: hz, r: 0.5, dur: 2.2, delay: 0.5, fadeIn: 0.3, fadeOut: 1, add: 0.25, fps: 16 }); funken(fx, hx, 0.8, hz, 6, { up: [2, 6], floor: true }); fx.decal({ x: hx, z: hz, r: 1.1, dur: 9, strength: 0.8 }); }
      else { staub(fx, hx, hz, 0.85, { dur: 0.6, alpha: 0.75 }); fx.ring({ x: hx, z: hz, r0: 0.2, r: 0.95, dur: 0.6, color: '#d09040', hdr: 1.0, width: 0.18, alpha: 0.8 }); glutpunkte(fx, hx, hz, 2, { y }); }
    }); });
    C.shake(ev.id === 'malachar' ? 0.45 : 0.18); if (ev.id === 'malachar') C.flash(0.06);
  },
  // Ankündigung eines Anführerschlags: der Warnkreis füllt sich in ev.dauer Sekunden bis an den Rand
  droh(fx, ev) {
    const d = ev.dauer || 1.2, r = ev.r || 2.5, tot = ev.art === 'erheben'; fx.warn({ x: ev.x, z: ev.y, r, dur: d, color: tot ? '#87975a' : ev.art === 'feuer' ? '#d85c1c' : '#c43a18', hdr: 1.4, fill: 0.4 });
    every(fx, d, 0.18, () => { const [px, pz] = around(ev.x, ev.y, r * 0.85); if (ev.art === 'feuer' || tot) glutpunkte(fx, px, pz, 1, { color: tot ? F.tod : '#ff9a4a', color2: tot ? F.tod2 : '#8a1c06' }); else brocken(fx, px, pz, 1, { gr: 0.5, y: 0.05, speed: [0, 0.4], up: [1, 2.4] }); });
  },
  // der Einschlag dazu
  schlag(fx, ev, C) {
    const { x, y: z } = ev, r = ev.r || 2.5;
    if (ev.art === 'feuer') { feuerschlag(fx, x, z, r, C); return; }
    if (ev.art === 'erheben') { staub(fx, x, z, r, { dur: 0.9 }); fx.sheet('gift', { x, y: 0.02, z, r: r * 0.6, dur: 2, color: '#9fae7c', alpha: 0.8, fadeIn: 0.15, fadeOut: 1.2, fps: 11 }); fx.sheet('riss', { x, z, r: r * 0.7, dur: 7, fadeIn: 0.05, fadeOut: 3, alpha: 0.8, rot: turn() }); brocken(fx, x, z, 8, { spread: r * 0.4 }); C.shake(0.25); return; }
    erdschlag(fx, x, z, r, C); if (ev.art === 'beben') { fx.sheet('glut', { x, z, r: r * 0.75, dur: 2.6, fadeIn: 0.1, fadeOut: 1.8, add: 0.9, alpha: 0.75, flacker: 0.35, rot: turn() }); glutpunkte(fx, x, z, 7, { color: '#ff9a4a', color2: '#7a1c0c', spread: r * 0.7, up: [1.4, 3] }); }
    C.shake(0.7); C.halt(0.04);
  },
  // Anführer wechselt in die nächste Phase
  phase(fx, ev, C) {
    const jetzt = performance.now(), dicht = jetzt - phaseZuletzt < 400; phaseZuletzt = jetzt; if (dicht) { const { x, y: z } = ev; staub(fx, x, z, 1.5); welle(fx, x, z, 2.0); schein(fx, x, 0.9, z, 0.8, '#b8401c', { hdr: 1.4, life: 0.35 }); funken(fx, x, 0.9, z, 6); rauch(fx, x, 0.9, z, 0.6, { color: F.russ, dur: 1.1 }); C.shake(0.2); return; }   // geraten mehrere zugleich in Raserei, bleibt es beim Nötigsten
    const { x, y: z } = ev; blitzkern(fx, x, 1.0, z, 1.4, { life: 0.16 }); welle(fx, x, z, 4.2, { dur: 0.65, alpha: 0.9 }); staub(fx, x, z, 2.8, { dur: 1.1 }); fx.ring({ x, z, r0: 0.6, r: 4.4, dur: 0.7, color: '#c8481c', hdr: 1.2, width: 0.12, alpha: 0.6 });
    funken(fx, x, 1.0, z, 12, { kraft: 1.6, floor: true }); for (let i = 0; i < 3; i++) { const [px, pz] = kranz(x, z, 0.8, i, 3); rauch(fx, px, 0.8, pz, 0.9, { color: F.russ, dur: 1.5, delay: i * 0.06, alpha: 0.85 }); } C.shake((ev.n || 1) > 1 ? 0.6 : 0.45); C.flash(0.05); C.halt(0.05);
  },
});

// ---- Große Einschläge, die mehrere Rezepte teilen
// Feuerball über die ganze Fläche
function feuerschlag(fx, x, z, r, C) {
  blitzkern(fx, x, 0.9, z, r * 0.95, { life: 0.16, hdr: 2.6 });
  fx.sheet('explosion', { x, y: 0.05, z, r: r * 0.74, dur: 1.35 }); fx.sheet('explosion', { x: x - r * 0.45, y: 0.1, z: z + r * 0.25, r: r * 0.4, dur: 1.0, delay: 0.07, flip: true }); fx.sheet('knall', { x: x + r * 0.5, y: 0.05, z: z - r * 0.15, r: r * 0.45, dur: 0.9, delay: 0.11 });
  welle(fx, x, z, r * 1.55, { dur: 0.55, alpha: 0.95 }); staub(fx, x, z, r * 1.2, { dur: 1.2, delay: 0.08, color: '#8d7e68' });
  funken(fx, x, 0.6, z, 14, { kraft: 1.8, life: [0.35, 0.8], floor: true }); brocken(fx, x, z, 14, { kraft: 1.5, gr: 1.2, spread: r * 0.25 });
  fx.sheet('riss', { x, z, r: r * 0.75, dur: 9, fadeIn: 0.05, fadeOut: 3, alpha: 0.75, rot: turn() }); fx.decal({ x, z, r: r * 1.1, dur: 12, strength: 0.85 }); fx.sheet('glut', { x, z, r: r * 0.6, dur: 3, delay: 0.25, fadeIn: 0.3, fadeOut: 2, add: 0.9, flacker: 0.3, rot: turn() });
  for (let i = 0; i < 2; i++) { const [px, pz] = kranz(x, z, r * 0.45, i, 2, 0.6); fx.sheet('brand', { x: px, y: 0.04, z: pz, r: r * 0.2, dur: 2.6 - i * 0.5, delay: 0.55, fadeIn: 0.4, fadeOut: 1.2, add: 0.25, fps: 16, flip: i > 0 }); }
  fx.sheet('qualm', { x, y: 0.3, z, r: r * 0.42, dur: 3, delay: 0.7, color: F.russ, alpha: 0.6 }); C.shake(0.6); C.flash(0.1); C.halt(0.04);
}
// Gewaltiger Stoß in den Boden: Staubwand, Erdklumpen, Risse
function erdschlag(fx, x, z, r, C) {
  blitzkern(fx, x, 0.5, z, r * 0.45, { color: '#e8dcc0', color2: F.staub, hdr: 1.3 }); welle(fx, x, z, r * 1.5, { dur: 0.55, alpha: 0.95 }); staub(fx, x, z, r * 1.25, { dur: 1.15, alpha: 0.95 }); rauch(fx, x, 0.7, z, r * 0.55, { dur: 1.3, alpha: 0.85, delay: 0.04 });
  fx.sheet('riss', { x, z, r: r * 0.95, dur: 12, fadeIn: 0.04, fadeOut: 4, alpha: 0.9, rot: turn() }); brocken(fx, x, z, 16, { kraft: 1.4, gr: 1.35, spread: r * 0.35 }); fx.decal({ x, z, r: r * 1.05, dur: 14, strength: 0.75, art: 'erde' });
}

// ---- Zauber. Die Ankündigung ist immer derselbe ruhige Runenkreis in der Farbe der Seite; was kommt, zeigt das fallende Ding oder der Einschlag.
Object.assign(SPELLS, {
  // Feuerball: stürzt brennend herab, der Boden darunter glimmt schon
  sternschlag: {
    cast(fx, ev, C) { ankuendigen(fx, ev, C); fx.fall({ feuer: true, k: 1.15, dur: Math.max(0.2, ev.delay), arc: ev.arc, schatten: 0.9, from: ev.src || [ev.x - 4.5, 14, ev.y - 3], to: [ev.x, 0.4, ev.y] }); },
    impact(fx, ev, C) { feuerschlag(fx, ev.x, ev.y, ev.r || 2.5, C); },
  },
  // Pfeilhagel: Pfeile prasseln schräg herab, wirbeln Staub auf und bleiben im Boden stecken
  hagelschauer: {
    cast(fx, ev, C) {
      ankuendigen(fx, ev, C); const spaet = ev.src ? Math.max(0, ev.delay - 0.3) : 0, n = ev.src ? 5 : Math.max(4, Math.round((ev.delay + 0.2) / 0.09));
      if (ev.src) for (let i = 0; i < 4; i++) fx.fall({ bild: 'pfeil', k: 1.1, schatten: 0, dur: ev.delay, arc: ev.arc, from: ev.src, to: [ev.x + (i - 1.5) * 0.7, 0.6, ev.y + (i % 2 - 0.5)] });
      for (let i = 0; i < n; i++) fx.after(spaet + i * 0.08, () => fx.burst({ x: ev.x - 0.9, y: 5.2, z: ev.y - 0.45, n: 7, cell: CELL.spark, add: 0.35, color: '#d9c8a4', color2: '#8a7350', hdr: 1.0, alpha: 0.9, size: [0.6, 0.85], size2: [0.6, 0.8], life: [0.38, 0.44], fade: 0.2, dir: [0.17, -1, 0.09], cone: 0.03, speed: [11.5, 13], spread: ev.r * 0.95 }));
    },
    impact(fx, ev, C) {
      const { x, y: z, r } = ev; welle(fx, x, z, r * 1.05, { dur: 0.45, alpha: 0.55 });
      for (let i = 0; i < 3; i++) { const [px, pz] = around(x, z, r * 0.7); staub(fx, px, pz, 0.8, { dur: 0.6, alpha: 0.7, delay: i * 0.03 }); }
      for (let i = 0; i < 5; i++) { const [px, pz] = around(x, z, r * 0.92); fx.steckt({ x: px, z: pz, k: 1.25, dur: wuerfeln(1.8, 2.8) }); }
      fx.burst({ x, y: 0.15, z, n: 14, cell: CELL.shard, add: 0, color: F.holz, color2: F.erde2, size: [0.06, 0.13], life: [0.35, 0.6], speed: [0.5, 2], up: [1.5, 3.4], gravity: -14, spin: [6, 14], spread: r * 0.9, floor: true }); C.shake(0.14);
    },
  },
  // Eiswurf: eine Eiskugel schlägt ein und zerspringt
  eiswurf: {
    cast(fx, ev, C) { ankuendigen(fx, ev, C); let acc = 0; fx.fall({ bild: 'eisball', k: 1.7, spin: 7, dur: Math.max(0.2, ev.delay), arc: ev.arc, from: ev.src || [ev.x + 3.5, 12, ev.y - 2.5], to: [ev.x, 0.5, ev.y], trail(p, dt) { acc += dt; while (acc > 0.035) { acc -= 0.035; fx.burst({ x: p.x, y: p.y, z: p.z, n: 1, cell: CELL.smoke, add: 0.2, color: '#c8dae4', color2: '#8aa2b0', alpha: 0.4, size: [0.4, 0.6], size2: [0.8, 1.1], life: [0.25, 0.45], spin: [0.3, 1], spread: 0.1 }); } } }); },
    impact(fx, ev, C) {
      const { x, y: z, r } = ev; blitzkern(fx, x, 0.6, z, r * 0.4, { color: '#e8f4fa', color2: '#6f9cc0', hdr: 1.5 }); fx.sheet('eis', { x, y: 0.05, z, r: r * 0.68, dur: 0.95 }); welle(fx, x, z, r * 1.25, { color: '#d5e2e8', dur: 0.45 }); rauch(fx, x, 0.5, z, r * 0.45, { color: '#cddbe2', dur: 1.1, alpha: 0.7, delay: 0.05 });
      fx.sheet('reif', { x, z, r: r * 1.0, dur: 4, fadeIn: 0.1, fadeOut: 2, alpha: 0.8, rot: turn() }); brocken(fx, x, z, 11, { color: '#dcecf4', color2: '#7fa6bf', kraft: 1.3 }); C.shake(0.3);
    },
  },
  // Funkenschlag: drei Blitze auf engem Raum
  funkenschlag: {
    cast(fx, ev, C) { ankuendigen(fx, ev, C, 0.12); },
    impact(fx, ev, C) {
      const { x, y: z, r } = ev; for (let i = 0; i < 3; i++) { const [bx, bz] = kranz(x, z, r * 0.48, i, 3, turn()), t = i * 0.05; fx.blitz({ x: bx, z: bz, r: 0.95, delay: t }); fx.sheet('funke', { x: bx, y: 0.5, z: bz, r: 0.75, dur: 0.4, hdr: 1.1, add: 0.9, rot: turn(), delay: t }); rauch(fx, bx, 0.4, bz, 0.4, { color: F.rauch, dur: 0.9, delay: t + 0.08 }); }
      welle(fx, x, z, r * 1.1); funken(fx, x, 0.4, z, 9, { color: '#f0f4ff', color2: F.blitz2, spread: r * 0.5, floor: true }); C.shake(0.25); C.flash(0.07);
    },
  },
  // Frostnacht: Reif überzieht die Fläche, Schnee sinkt, solange der Frost hält
  frostnacht: {
    cast(fx, ev, C) { ankuendigen(fx, ev, C); },
    impact(fx, ev, C) {
      const { x, y: z, r } = ev, dur = 4; schein(fx, x, 0.5, z, r * 0.8, '#8fb4cc', { life: 0.6, alpha: 0.45 }); fx.sheet('eis', { x, y: 0.05, z, r: r * 0.55, dur: 1.0 }); welle(fx, x, z, r * 1.08, { color: '#dbe8ee', dur: 0.5 }); fx.sheet('reif', { x, z, r: r * 1.02, dur: dur + 1.2, fadeIn: 0.2, fadeOut: 1.4, rot: turn() }); bleibt(fx, ev, C, dur, '#a9cadb', { fill: 0.12 });
      for (let i = 0; i < 4; i++) { const [px, pz] = kranz(x, z, r * 0.62, i, 4); if (i % 2) rauch(fx, px, 0.35, pz, r * 0.42, { color: '#b9cad3', dur: 1.7, delay: i * 0.05, alpha: 0.45 }); else fx.sheet('eis', { x: px, y: 0.05, z: pz, r: r * 0.28, dur: 0.9, delay: 0.06 + i * 0.03, alpha: 0.9, flip: i > 0 }); }
      every(fx, dur, 0.25, () => fx.burst({ x, y: 2.2, z, n: 6, cell: CELL.glow, add: 0.2, color: '#eef5f8', color2: '#b8ccd8', hdr: 1, alpha: 0.85, size: [0.06, 0.12], size2: 0.05, life: [1.1, 1.6], speed: [0.1, 0.5], up: [-1.7, -1.1], spread: r * 0.9, jitterY: 0.8 })); C.shake(0.15);
    },
  },
  // Felssturz: der Schatten wächst, dann schlägt der Brocken ein
  felssturz: {
    cast(fx, ev, C) { ankuendigen(fx, ev, C, 0.15, { fill: 0.44 }); let acc = 0; fx.after(ev.src ? 0 : Math.max(0, ev.delay - 0.8), () => fx.fall({ bild: 'fels', k: 1.9, spin: 5, dur: ev.src ? ev.delay : Math.min(0.8, ev.delay), arc: ev.arc, schatten: 1.1, from: ev.src || [ev.x - 2.2, 17, ev.y - 1.6], to: [ev.x, 0.7, ev.y], trail(p, dt) { acc += dt; while (acc > 0.04) { acc -= 0.04; fx.burst({ x: p.x, y: p.y, z: p.z, n: 1, cell: CELL.dust, add: 0, color: F.staub, alpha: 0.4, size: [0.5, 0.7], size2: [1, 1.4], life: [0.25, 0.45], spread: 0.35 }); } } })); },
    impact(fx, ev, C) { const { x, y: z, r } = ev; erdschlag(fx, x, z, r * 1.15, C); fx.wurf({ x, z, n: 4, bild: ['fels', 'stein'], k: 0.6, power: 0.85, dur: 6 }); brocken(fx, x, z, 9, { color: F.stein, color2: F.stein2, gr: 1.4, kraft: 1.3 }); C.shake(0.8); C.flash(0.05); C.halt(0.05); },
  },
  // Wurzelgriff: Wurzelwerk bricht aus dem Boden und hält fest
  wurzelgriff: {
    cast(fx, ev, C) { ankuendigen(fx, ev, C); },
    impact(fx, ev, C) {
      const { x, y: z, r } = ev, halt = 2.4; welle(fx, x, z, r * 1.05); staub(fx, x, z, r * 0.95, { dur: 0.9, alpha: 0.8 }); bleibt(fx, ev, C, halt, '#7f8a52', { fill: 0.26 }); fx.sheet('riss', { x, z, r: r * 0.95, dur: 6, fadeIn: 0.05, fadeOut: 2.5, alpha: 0.85, rot: turn() }); fx.decal({ x, z, r: r * 0.95, dur: 7, strength: 0.6, art: 'erde' });
      fx.sheet('wurzel', { x, y: 0.02, z, r: r * 0.98, dur: halt + 0.5, halt: 0.3, fadeOut: 0.25 });
      brocken(fx, x, z, 12, { spread: r * 0.8, y: 0.1 }); C.shake(0.2);
    },
  },
  // Heilquell: der Boden schimmert warm, Glutpunkte steigen fünf Sekunden lang
  heilquell: {
    cast(fx, ev, C) { ankuendigen(fx, ev, C, 0.15, { fill: 0.2 }); },
    impact(fx, ev, C) {
      const { x, y: z, r } = ev, dur = 5; schein(fx, x, 0.4, z, r * 0.85, '#c98f40', { life: 0.9, alpha: 0.4 }); bleibt(fx, ev, C, dur, '#d89c4c', { fill: 0.14 }); fx.sheet('kreis', { x, z, y: 0.05, r: r * 0.62, dur, color: '#d89c4c', hdr: 0.9, add: 0.75, alpha: 0.45, spin: -0.2, flacker: 0.3, fadeIn: 0.4, fadeOut: 1.2, rot: turn() });
      for (let i = 0; i < 4; i++) { const [px, pz] = kranz(x, z, i ? r * 0.55 : 0, i, 3); fx.sheet('heil', { x: px, y: 0.1, z: pz, r: r * 0.4, dur: dur - i * 0.15, delay: i * 0.12, color: '#f0c884', hdr: 1.1, add: 0.85, alpha: 0.75, fadeIn: 0.4, fadeOut: 0.9, fps: 10 }); }
      every(fx, dur, 0.7, i => { schein(fx, x, 0.3, z, r * 0.8, '#b87a34', { life: 1.4, alpha: 0.26 }); }); every(fx, dur, 0.35, () => glutpunkte(fx, x, z, 4, { spread: r * 0.88, size: [0.1, 0.2] }));
    },
  },
  // Donnerkeil: der Himmel verdunkelt sich über der Fläche; die Blitze selbst meldet EVENTS.bolts
  donnerkeil: {
    cast(fx, ev, C) { ankuendigen(fx, ev, C, 0.15, { fill: 0.5 }); every(fx, ev.delay, 0.12, () => { const [px, pz] = around(ev.x, ev.y, ev.r * 0.85); fx.bogen({ from: [px, 0.2, pz], to: [px + wuerfeln(-0.8, 0.8), wuerfeln(0.4, 1.1), pz + wuerfeln(-0.4, 0.4)], color: '#d5e0ff', dur: 0.14, hdr: 1 }); }); },
    impact(fx, ev, C) { const { x, y: z, r } = ev; schein(fx, x, 0.6, z, r * 0.8, F.blitz2, { life: 0.22, hdr: 1.2, alpha: 0.5 }); welle(fx, x, z, r * 1.12, { dur: 0.5 }); C.shake(0.4); C.flash(0.1); },
  },
  // Sumpfdunst: schmutzig-gelber Dunst hängt acht Sekunden über der Fläche
  sumpfdunst: {
    cast(fx, ev, C) { ankuendigen(fx, ev, C); },
    impact(fx, ev, C) {
      const { x, y: z, r } = ev, dur = 8; bleibt(fx, ev, C, dur, '#8a9440', { fill: 0.1 }); fx.puddle({ x, z, r: r * 1.03, color: '#1c200c', hdr: 0.9, alpha: 0.82, fill: 1.7, dur, hold: 0.88, body: 1 });
      for (let k = 0; k < 7; k++) { const [px, pz] = kranz(x, z, k ? r * 0.58 : 0, k, 6); fx.sheet('gift', { x: px, y: 0.02, z: pz, r: r * (0.38 + (k % 2) * 0.07), dur: dur - 0.2 - k * 0.1, delay: k * 0.09, color: k % 2 ? '#8a884c' : '#626c40', alpha: 0.78, fadeIn: 0.6, fadeOut: 1.2, fps: 8 + (k % 3), flip: k % 2 === 0 }); }
      every(fx, dur, 0.3, () => { const [px, pz] = around(x, z, r * 0.85); schwaden(fx, px, pz, 1, { color: '#7c7c4c', color2: '#3e4026', alpha: 0.4, size: [0.7, 1.0], size2: [1.4, 2.0], life: [1.2, 1.9] }); });
    },
  },
  // Kriegstrommel: ein dumpfer Schlag, der Staub springt; die Fläche glüht rostrot, solange die Raserei wirkt
  kriegstrommel: {
    cast(fx, ev, C) { ankuendigen(fx, ev, C, 0.12); },
    impact(fx, ev, C) {
      const { x, y: z, r } = ev, dur = 4.5; schein(fx, x, 0.5, z, r * 0.7, '#a83a1c', { life: 0.4 }); welle(fx, x, z, r * 1.12, { dur: 0.5 }); welle(fx, x, z, r * 1.0, { dur: 0.6, delay: 0.18, color: '#a8745a' }); bleibt(fx, ev, C, dur, '#c04a24', { fill: 0.1 }); fx.puddle({ x, z, r: r * 1.02, color: '#4a150c', hdr: 1, alpha: 0.6, fill: 1.3, dur, hold: 0.85, body: 1 });
      every(fx, dur, 0.28, () => glutpunkte(fx, x, z, 3, { color: '#ff9a5a', color2: '#7a1c0c', spread: r * 0.9 })); every(fx, dur - 0.6, 0.9, i => { if (i) welle(fx, x, z, r, { dur: 0.6, color: '#a87a60', alpha: 0.45 }); }); C.shake(0.3);
    },
  },
  // Wichtwurf: ein Fass fliegt im hohen Bogen heran und zerplatzt
  wichtwurf: {
    cast(fx, ev, C) { ankuendigen(fx, ev, C); fx.fall({ bild: 'fass', k: 1.15, spin: 8, dur: ev.delay, arc: ev.arc ?? 3, from: ev.src || [ev.x, 9, ev.y + (ev.side === 1 ? -9 : 9)], to: [ev.x, 0.4, ev.y] }); },
    impact(fx, ev, C) { const { x, y: z, r } = ev; HITS.punch(fx, ev, C); staub(fx, x, z, r * 1.1, { dur: 0.85 }); rauch(fx, x, 0.5, z, r * 0.5, { dur: 0.9 }); brocken(fx, x, z, 14, { color: F.holz, color2: F.holz2, gr: 1.2, kraft: 1.15 }); C.shake(0.2); },
  },
  // Stachelwalze und Sturmfass: die Walze selbst ist ein Bahn-Geschoss; hier nur der Aufschlag am Start
  rollstein: { cast(fx, ev, C) { ankuendigen(fx, ev, C); }, impact(fx, ev, C) { EVENTS.impact(fx, { x: ev.x, y: ev.y, r: ev.r }, C); } },
  hohlstamm: { cast(fx, ev, C) { ankuendigen(fx, ev, C); }, impact(fx, ev, C) { EVENTS.impact(fx, { x: ev.x, y: ev.y, r: ev.r }, C); brocken(fx, ev.x, ev.y, 4, { color: F.holz, color2: F.holz2 }); } },
  // Wirbelwind: eine Staubhose reißt alles zur Mitte
  wirbelwind: {
    cast(fx, ev, C) { ankuendigen(fx, ev, C, 0.12, { rune: false }); },
    impact(fx, ev) {
      const { x, y: z, r } = ev, dur = 1.1; fx.sheet('wirbel', { x, y: 0.02, z, r: 1.7, dur: dur + 0.35, color: '#b3a58c', alpha: 0.95, fadeIn: 0.14, fadeOut: 0.4, fps: 22, grow: 1.12 }); staub(fx, x, z, 2.2, { dur: 1.0 }); every(fx, dur, 0.36, () => fx.ring({ x, z, r0: r, r: r * 0.3, dur: 0.75, color: '#5f5442', hdr: 0.9, width: 0.5, alpha: 0.42, body: 1 }));
      // Staub- und Erdfetzen auf Bahnen, die kreisend nach innen und oben gezogen werden
      every(fx, dur, 0.05, i => { for (let k = 0; k < 2; k++) { const a = i * 0.9 + k * 3.1, q = r * (0.25 + ((i * 3 + k * 5) % 8) / 10), d = [-Math.sin(a) - Math.cos(a) * 0.55, 0.3, Math.cos(a) - Math.sin(a) * 0.55]; fx.burst({ x: x + Math.cos(a) * q, y: 0.2 + ((i + k) % 5) * 0.3, z: z + Math.sin(a) * q, n: 1, cell: CELL.smoke, add: 0, color: F.staub, color2: '#7a6e5a', alpha: 0.5, size: [0.4, 0.6], size2: [0.9, 1.3], life: [0.4, 0.7], dir: d, cone: 0.15, speed: [3.2, 5], drag: 1.4, spin: [0.5, 1.5] }); if (k) fx.burst({ x: x + Math.cos(a) * q, y: 0.2, z: z + Math.sin(a) * q, n: 1, cell: CELL.shard, add: 0, color: F.erde, color2: F.erde2, size: [0.08, 0.17], life: [0.4, 0.7], dir: d, cone: 0.2, speed: [4, 6], drag: 1, spin: [6, 14] }); } });
    },
  },
  // Trugbild: blasser Dunst; die Abbilder selbst meldet das Ereignis 'clone'
  trugbild: { cast(fx, ev, C) { ankuendigen(fx, ev, C); }, impact(fx, ev) { const { x, y: z, r } = ev; schein(fx, x, 0.5, z, r * 0.8, '#8a9ca8', { life: 0.7, alpha: 0.4 }); welle(fx, x, z, r * 1.08, { color: '#bcc6ca', dur: 0.6 }); fx.sheet('magie', { x, y: 0.6, z, r: r * 0.55, dur: 0.8, color: '#7f93a0', hdr: 0.7, glut: 0.2, add: 0.35, alpha: 0.8, rot: turn() }); for (let i = 0; i < 4; i++) { const [px, pz] = kranz(x, z, r * 0.55, i, 4); rauch(fx, px, 0.4, pz, r * wuerfeln(0.3, 0.42), { color: '#9aa8b0', dur: wuerfeln(1.1, 1.7), delay: i * 0.05, alpha: 0.42 }); } } },
  // Bodengrollen: drei Sekunden bebt die Erde
  bodengrollen: {
    cast(fx, ev, C) { ankuendigen(fx, ev, C); },
    impact(fx, ev, C) {
      const { x, y: z, r } = ev, dur = 3; welle(fx, x, z, r * 1.1, { dur: 0.6 }); bleibt(fx, ev, C, dur, '#a07c50', { fill: 0.3 }); fx.decal({ x, z, r: r * 1.05, dur: 11, strength: 0.75, art: 'erde' }); fx.sheet('riss', { x, z, r: r * 0.98, dur: 10, fadeIn: 0.15, fadeOut: 3, alpha: 0.9, rot: turn() });
      for (let k = 0; k < 4; k++) { const [px, pz] = kranz(x, z, r * 0.55, k, 4); fx.sheet('riss', { x: px, z: pz, r: r * 0.42, dur: 9 - k * 0.4, delay: 0.3 + k * 0.6, fadeIn: 0.12, fadeOut: 2.5, alpha: 0.85, rot: turn() }); }
      every(fx, dur, 0.3, i => { const [px, pz] = around(x, z, r * 0.75); staub(fx, px, pz, 1.0, { dur: 0.75, alpha: 0.8 }); brocken(fx, px, pz, 4, { y: 0.1, up: [2, 5], speed: [0.3, 1.6] }); if (i % 2 === 0) rauch(fx, px, 0.4, pz, 0.6, { dur: 1 }); C.shake(0.16); }); C.shake(0.45);
    },
  },
  // Wurzelfluch: dunkelvioletter Boden, aus dem sechs Sekunden lang schwarzer Rauch steigt
  wurzelfluch: {
    cast(fx, ev, C) { ankuendigen(fx, ev, C); },
    impact(fx, ev, C) {
      const { x, y: z, r } = ev, dur = 6; schein(fx, x, 0.4, z, r * 0.75, '#5a2c9c', { life: 0.6 }); fx.sheet('welle', { x, z, r: r * 1.08, dur: 0.55, color: '#7c6a94', alpha: 0.8, add: 0.2, rot: turn() }); fx.puddle({ x, z, r: r * 1.02, color: '#150b24', hdr: 1, alpha: 1, dur, hold: 0.86, body: 1 });
      for (let k = 0; k < 4; k++) { const [px, pz] = kranz(x, z, r * 0.5, k, 4); fx.sheet('gift', { x: px, y: 0.02, z: pz, r: r * 0.42, dur: dur - 0.1 * k, delay: 0.1 * k, color: k % 2 ? '#3d2f52' : '#2a2138', alpha: 0.62, fadeIn: 0.7, fadeOut: 1.2, fps: 9 + k, flip: k % 2 === 0 }); }
      bleibt(fx, ev, C, dur, '#7a4fb8', { fill: 0.1 }); fx.sheet('magie', { x, y: 0.5, z, r: r * 0.5, dur: 0.6, color: '#5a3c88', hdr: 0.8, glut: 0.3, add: 0.3, rot: turn() });
      every(fx, dur, 0.35, () => { const [px, pz] = around(x, z, r * 0.85); schwaden(fx, px, pz, 2, { color: '#3e2f54', color2: '#17101f', alpha: 0.7, spread: 0.4, size: [0.55, 0.8], size2: [1.2, 1.8] }); glutpunkte(fx, px, pz, 1, { color: F.bann, color2: F.bann2 }); });
    },
  },
  // Geröllfeld: neun Sekunden lang bricht der Boden auf (jeder Aufsteigende meldet sich mit 'rise')
  geroellfeld: { cast(fx, ev, C) { ankuendigen(fx, ev, C); }, impact(fx, ev, C) { const { x, y: z, r } = ev, dur = 9; welle(fx, x, z, r * 1.05, { dur: 0.6 }); bleibt(fx, ev, C, dur, '#8a9470', { fill: 0.3 }); fx.decal({ x, z, r: r * 1.0, dur: 12, strength: 0.7, art: 'erde' }); fx.sheet('riss', { x, z, r: r * 0.9, dur: 11, fadeIn: 0.3, fadeOut: 3, alpha: 0.75, rot: turn() }); every(fx, dur, 0.5, () => { const [px, pz] = around(x, z, r * 0.85); schwaden(fx, px, pz, 1, { color: '#8f9478', color2: '#4e5244', alpha: 0.4, size: [0.6, 0.9], size2: [1.2, 1.7] }); }); C.shake(0.15); } },
  // Widerhall: wiederholt die letzte Karte – die Wirkung zeigt deren eigenes Rezept
  widerhall: { cast() {}, impact() {} },
  // Wachkiste: eine eisenbeschlagene Kiste kracht vom Himmel
  wachkiste: {
    cast(fx, ev, C) { ankuendigen(fx, ev, C, 0.15, { fill: 0.4 }); fx.after(Math.max(0, ev.delay - 0.7), () => fx.fall({ bild: 'kiste', k: 1.15, spin: 2.5, schatten: 1.1, dur: Math.min(0.7, ev.delay || 0.7), from: [ev.x - 0.6, 16, ev.y - 0.4], to: [ev.x, 0.6, ev.y] })); },
    impact(fx, ev, C) { const { x, y: z, r } = ev; erdschlag(fx, x, z, r * 0.85, C); brocken(fx, x, z, 14, { color: F.holz, color2: F.holz2, gr: 1.4, kraft: 1.3 }); fx.wurf({ x, z, n: 3, bild: 'balken', k: 0.5, power: 0.75, dur: 5 }); funken(fx, x, 0.6, z, 5, { floor: true }); C.shake(0.6); C.halt(0.04); },
  },
  // Schlund: ein dunkler Strudel öffnet sich für vier Sekunden und zieht Staub hinein (die drei Stöße melden sich mit 'pulse')
  sternenschlund: {
    cast(fx, ev, C) { ankuendigen(fx, ev, C, 0.15, { fill: 0.5 }); },
    impact(fx, ev, C) {
      const { x, y: z, r } = ev, dur = 4; schein(fx, x, 0.4, z, r * 0.8, '#4a2488', { life: 0.6, alpha: 0.6 }); fx.puddle({ x, z, r: r * 1.05, color: '#0d0718', hdr: 1, alpha: 0.72, dur, hold: 0.85, body: 1 }); fx.sheet('schlund', { x, z, y: 0.04, r: r * 0.98, dur, spin: -1.5, fadeIn: 0.25, fadeOut: 0.8 }); fx.sheet('schlund', { x, z, y: 0.05, r: r * 0.66, dur, spin: -2.6, alpha: 0.6, add: 0.5, fadeIn: 0.4, fadeOut: 0.7, rot: 2 });
      bleibt(fx, ev, C, dur, '#7a52b8', { fill: 0.1 }); rauch(fx, x, 0.5, z, r * 0.5, { color: '#2c2140', dur: 1.2 });
      every(fx, dur, 0.13, i => { const a = i * 1.3, d = [-Math.cos(a) + Math.sin(a) * 0.5, 0.05, -Math.sin(a) - Math.cos(a) * 0.5]; fx.burst({ x: x + Math.cos(a) * r * 0.95, y: 0.2, z: z + Math.sin(a) * r * 0.95, n: 1, cell: i % 3 ? CELL.shard : CELL.smoke, add: 0, color: '#4a4050', color2: '#1c1524', alpha: 0.8, size: i % 3 ? [0.1, 0.2] : [0.5, 0.7], size2: 0.05, life: [0.45, 0.65], dir: d, cone: 0.1, speed: [r * 1.3, r * 1.8], drag: 0.5, spin: [3, 8] }); }); C.shake(0.2);
    },
  },
  // Stampfer des Anführers im Überleben: Warnkreis statt Runen
  stampf: { cast(fx, ev) { fx.warn({ x: ev.x, z: ev.y, r: ev.r, dur: ev.delay || 0.9, color: '#d03c18', hdr: 1.4 }); }, impact(fx, ev, C) { EVENTS.schlag(fx, { ...ev, art: 'stampfer' }, C); } },
});
