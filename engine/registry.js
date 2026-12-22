// Was wie aussieht: Geschosse je Schütze, Treffer, Einschläge und Zauber als kurze Rezepte aus den Bausteinen
// in fx.js. Neue Karte = neuer Eintrag hier; fehlt einer, greift ein Standard, der aus den Kartenwerten gebaut wird
// (Radius, Seite, Art) – es bleibt also nie etwas ohne Effekt.
//
// Ein Rezept bekommt (fx, ev, C): fx = Bausteine, ev = Ereignis der Spielregeln (x, y = Ort auf dem Feld, r = Radius,
// side = Seite), C = { team: Farben der Seite, shake(n), flash(n), halt(sekunden) }. Auf dem Feld ist y die Tiefe: im Raum also z.
//
// Ton: Erde, Eisen, Ruß. Ein Einschlag ist ein kurzer heller Kern, danach Dreck, Rauch, Brocken und ein Fleck, der liegen bleibt.
// Bunt ist nichts; Zauber haben gedeckte Farben (Feuer orange-rot mit Rauch, Frost blassblau, Tod fahlgrün, Bann dunkelviolett,
// Blitz weißblau, Segen matt golden). Sparsam bleiben: je Treffer höchstens etwa 12 Teilchen und 2–3 Bildfolgen, bei Schwärmen 1–2.
import { CELL } from './fx.js';

export const turn = () => Math.random() * 6.283, wuerfeln = (a, b) => a + Math.random() * (b - a);
export const FARBE = { staub: '#a39274', erde: '#6b5237', erde2: '#3c2d1e', stein: '#97907f', stein2: '#4f4a42', holz: '#86643e', holz2: '#4a3520', rauch: '#6a645c', russ: '#3b3632', knochen: '#cfc4a4',
  frost: '#c4dcea', frost2: '#6f9cc0', tod: '#98b080', tod2: '#2f4a28', bann: '#8f6cc0', bann2: '#2f1c4a', blitz: '#dfe8ff', blitz2: '#7f9ae0', segen: '#e8c98a', segen2: '#a8742e', glut: '#ffb35a', glut2: '#a82c08' };
const F = FARBE;
export const ZAUBER = { feuer: [F.glut, F.glut2], frost: [F.frost, F.frost2], tod: [F.tod, F.tod2], bann: [F.bann, F.bann2], blitz: [F.blitz, F.blitz2], segen: [F.segen, F.segen2] };

// ---- Kleine Helfer, aus denen fast alles gebaut ist
// Staubkranz am Boden (r = Radius, bis zu dem er sich ausbreitet)
export const staub = (fx, x, z, r, o = {}) => fx.sheet('staub', { x, y: 0.04, z, r: r / 1.55, dur: 0.75, color: F.staub, alpha: 0.85, flip: Math.random() < 0.5, ...o });
// Druckwelle: Dreck, der flach über den Boden gejagt wird
export const welle = (fx, x, z, r, o = {}) => fx.sheet('welle', { x, z, r, dur: 0.42, color: F.staub, alpha: 0.75, add: 0.15, rot: turn(), ...o });
export const rauch = (fx, x, y, z, r, o = {}) => fx.sheet('rauch', { x, y, z, r, dur: 0.8, color: F.staub, alpha: 0.75, rot: wuerfeln(-0.5, 0.5), flip: Math.random() < 0.5, ...o });
// Brocken, die wegfliegen, aufschlagen und kurz liegen bleiben
export const brocken = (fx, x, z, n, o = {}) => { const k = o.kraft || 1, g = (o.gr || 1) * 1.25; fx.burst({ x, y: 0.3, z, n, cell: CELL.shard, add: 0, color: F.erde, color2: F.erde2, size: [0.12 * g, 0.34 * g], size2: 0.13 * g, life: [0.7, 1.4], speed: [1.4 * k, 5.6 * k], up: [2.4 * k, 7 * k], gravity: -18, spin: [4, 12], floor: true, fade: 0.35, spread: 0.3, ...o }); };
// Funken aus Metall oder Glut
export const funken = (fx, x, y, z, n, o = {}) => { const k = o.kraft || 1; fx.burst({ x, y, z, n, cell: CELL.spark, color: '#ffe2a8', color2: '#d0540e', hdr: 2.6, size: [0.26, 0.6], size2: 0.14, life: [0.22, 0.5], speed: [2.4 * k, 7.5 * k], up: [0.8 * k, 4.5 * k], gravity: -11, drag: 1.6, ...o }); };
// aufsteigende Glutpunkte (Segen, Heilung, Runen)
export const glutpunkte = (fx, x, z, n, o = {}) => fx.burst({ x, y: 0.15, z, n, cell: CELL.glow, color: '#ffd9a0', color2: '#a86420', hdr: 1.6, size: [0.07, 0.14], size2: 0.02, life: [0.7, 1.3], speed: [0.05, 0.3], up: [0.7, 1.7], drag: 0.7, spread: 0.35, ...o });
// kurzer heller Kern
export const blitzkern = (fx, x, y, z, r, o = {}) => fx.burst({ x, y, z, n: 1, cell: CELL.glow, color: '#ffe9c0', color2: '#d8691c', hdr: 2.2, alpha: 0.9, size: r * 2.4, size2: r * 1.1, life: 0.12, ...o });

// ---- Geschosse: bild = Name im Geschossbild (assets/fx/geschosse.json, gebaut mit werkstatt/geschosse.py), k = Maßstab, arc = Bogenhöhe,
//      trail 'rauch' | 'glut' | 'feuer' | 'staub', leucht = Eigenlicht in dieser Farbe, hit = Rezept in HITS, eigen = der Treffer zeigt seine
//      Fläche selbst (sonst legt actors.js eine Druckwelle darunter), spin = wie schnell es taumelt. y0 nur, wenn die Mündung ungewöhnlich liegt.
//      kind bestimmt den Klang (main.js): 'arrow' Sehne, 'rock' Wurf und Kanone, 'blade' Klinge, 'orb' Zauber.
const pfeil = (arc = 0.45, k = 1, mehr = {}) => ({ kind: 'arrow', bild: 'pfeil', arc, k: k * 1.35, hit: 'arrow', ...mehr });
const bolzen = (arc = 0.12, k = 1, mehr = {}) => ({ kind: 'arrow', bild: 'bolzen', arc, k: k * 1.3, hit: 'arrow', ...mehr });
const wurf = (bild, arc, hit, mehr = {}) => ({ kind: 'rock', bild, arc, hit, ...mehr });
const zauber = (art, size, hit, mehr = {}) => ({ kind: 'orb', color: ZAUBER[art][0], glow: ZAUBER[art][1], size, arc: 0.35, hit, ...mehr });
export const PROJECTILES = {
  // Türme
  aussenturm: pfeil(0.35, 1.05), klingenturm: { kind: 'blade', bild: 'messer', k: 1.45, arc: 0.2, hit: 'stich' },
  hauptturm: wurf('kugel', 0.45, 'kugel', { k: 1.05, trail: 'rauch' }), geschuetzturm: wurf('kugel', 0.9, 'shell', { k: 1.35, trail: 'rauch' }),
  segensturm: bolzen(0.25, 1.05, { leucht: '#e0b25a', staerke: 0.7, hit: 'heilig' }), ballista: bolzen(0.1, 1.1),
  // Bogen, Armbrust, Speer, Messer
  waldlaeufer: pfeil(0.55), schattenjaegerin: pfeil(0.35, 1.1), dornwerfer: { kind: 'arrow', bild: 'wurfspeer', k: 1.05, arc: 0.5, hit: 'stich' }, segelwicht: { kind: 'arrow', bild: 'wurfspeer', k: 1.05, arc: 0.1, hit: 'stich' },
  bolzenschuetzin: bolzen(), jungfuerst: bolzen(0.12, 0.95), blasrohrwicht: { kind: 'arrow', bild: 'blaspfeil', k: 1.3, arc: 0.25, hit: 'giftpfeil' }, steinwerferin: { kind: 'blade', bild: 'messer', k: 1.25, arc: 0.35, hit: 'stich' },
  armbrustwagen: { kind: 'arrow', bild: 'speer', k: 0.72, arc: 0.15, hit: 'speer' }, armbrustwagen_w: { kind: 'arrow', bild: 'speer', k: 0.72, arc: 0.15, hit: 'speer' }, kurbelbogen: { kind: 'arrow', bild: 'speer', k: 0.95, arc: 0.4, hit: 'speer' },
  // geradeaus durch alles hindurch (Bahn-Geschosse der Spielregeln: line)
  sternschuetzin: { kind: 'arrow', line: true, bild: 'pfeil', k: 1.9, leucht: '#8fa07a', staerke: 0.35, hit: 'arrow' }, sichelwerfer: { kind: 'blade', line: true, bild: 'axt', k: 1.45, spin: 2.6, hit: 'axt' },
  kegler: { kind: 'rock', line: true, bild: 'fels', k: 1.8, y0: 0.7, spin: 1.5, trail: 'staub', hit: 'walze' },
  rollstein: { kind: 'log', line: true, bild: 'walze', y0: 0.5, trail: 'staub', hit: 'walze' }, hohlstamm: { kind: 'log', line: true, bild: 'fasswalze', y0: 0.55, trail: 'staub', hit: 'walze' },
  eiswurf: { kind: 'rock', line: true, bild: 'eisball', k: 2.4, y0: 0.6, spin: 1.8, trail: 'staub', hit: 'frost' },   // Runenform: die Frostkugel rollt weiter
  knallfrosch_kern: { kind: 'fan', line: true, y0: 0.9, color: '#ffb45a', glow: '#a82c08', hit: 'glutsplitter' },
  // Kugeln, Steine, Bomben
  brockenwerfer: wurf('kugel', 0.8, 'shell', { k: 1.75, trail: 'rauch' }), steinschleuder: wurf('kugel', 0.7, 'kugel', { k: 1.3, trail: 'rauch' }), weitschuetzin: wurf('kugel', 0.12, 'kugel', { k: 0.6, trail: 'rauch', eigen: true }),
  fernschleuder: wurf('fels', 4.2, 'felsbrocken', { k: 0.8, spin: 2, eigen: true }), kesselturm: wurf('stein', 1.8, 'pech', { k: 1.6, leucht: '#d8501a', staerke: 0.35, trail: 'feuer', eigen: true }),
  zuendler: wurf('bombe', 1.5, 'bomb', { k: 0.95, trail: 'glut', eigen: true }), pulverwicht: wurf('bombe', 1.6, 'bomb', { k: 0.9, trail: 'glut', eigen: true }), glutbrocken: wurf('bombe', 2.6, 'bomb', { k: 1.25, trail: 'glut', eigen: true }),
  knallfrosch: wurf('rakete', 0.7, 'bomb', { trail: 'glut', eigen: true }), ranke: wurf('bola', 0.7, 'fessel', { k: 1.1, spin: 4 }),
  // Zauber und Feueratem
  funkenweberin: zauber('feuer', 0.2, 'feuer', { arc: 0.6, trail: 'feuer', eigen: true }), rochen: zauber('feuer', 0.2, 'feuer', { arc: 0.15, trail: 'feuer', eigen: true }), kraehe: zauber('feuer', 0.1, 'glutsplitter', { arc: 0.05, trail: 'glut' }),
  aschenschwinge: zauber('feuer', 0.16, 'glutsplitter', { arc: 0.1, bild: 'stein', k: 1.3, leucht: '#ff5a14', staerke: 0.5, trail: 'feuer' }), aschenfunke: zauber('feuer', 0.1, 'glutsplitter', { arc: 0.1, trail: 'glut' }), glutofen: zauber('feuer', 0.16, 'glutsplitter', { arc: 0.6, bild: 'stein', k: 1.1, leucht: '#ff5a14', staerke: 0.5, trail: 'glut' }),
  frostschamane: zauber('frost', 0.12, 'frost', { arc: 0.45, bild: 'eisball', k: 0.62, eigen: true }), wurzelmutter: zauber('tod', 0.13, 'tod', { arc: 0.45, bild: 'seelenschaedel', k: 0.95, eigen: true }), jungrochen: zauber('tod', 0.16, 'tod', { arc: 0.15, eigen: true }),
  fluchweberin: zauber('bann', 0.15, 'bann', { arc: 0.5, trail: 'rauch', bild: 'giftblase', k: 0.7, leucht: '#5a2c9c', staerke: 0.5 }),
  blitzfaenger: zauber('blitz', 0.1, 'blitz', { arc: 0.1 }), sturmrufer: zauber('blitz', 0.14, 'blitz', { arc: 0.2 }), zitterling: zauber('blitz', 0.09, 'blitz', { arc: 0.2 }), funkenpfahl: zauber('blitz', 0.13, 'blitz', { arc: 0.08 }), gewitterkarren: zauber('blitz', 0.2, 'thunder', { arc: 0.25, eigen: true }),
  _: wurf('stein', 0.6, 'stone'),
};

// ---- Nahkampf-Treffer je Angreifer (sonst 'punch'). slash, bite, slam und punch haben in main.js eigene Klänge.
export const MELEE = { torknacker: 'slam', steinhueter: 'slam', wicht: 'bite', raeuber: 'slash', wueterich: 'slash', eisenwaechter: 'slash', kiesel: 'bite', hammerschmied: 'slash', schildknappe: 'stich', klingentaenzerin: 'slash', stammlaeufer: 'slam', distelritter: 'slam' };   // Rundumschläge (ev.spin) nehmen stets HITS.spin

const H = 0.85;   // Höhe, in der ein Hieb eine Figur trifft
export const HITS = {
  // Faust, Knüppel, Pfoten: dumpfer Schlag, ein Hauch Staub
  punch(fx, ev) {
    fx.sheet('treffer', { x: ev.x, y: H, z: ev.y, r: 0.34, dur: 0.2, color: '#e6d2ae', alpha: 0.85, rot: turn() });
    rauch(fx, ev.x, 0.35, ev.y, 0.26, { dur: 0.5, alpha: 0.5 });
    brocken(fx, ev.x, ev.y, 2, { gr: 0.55, kraft: 0.6 });
  },
  // schwerer Schlag (Riese, Hammer, Sturmbock): der Boden springt, Dreck fliegt, die Kamera wackelt
  slam(fx, ev, C) {
    fx.sheet('treffer', { x: ev.x, y: 0.7, z: ev.y, r: 0.55, dur: 0.2, color: '#ecd8b4', rot: turn() });
    staub(fx, ev.x, ev.y, 1.15, { dur: 0.7 });
    fx.sheet('riss', { x: ev.x, z: ev.y, r: 0.7, dur: 5, fadeIn: 0.03, fadeOut: 2, rot: turn(), alpha: 0.75 });
    brocken(fx, ev.x, ev.y, 7, { kraft: 0.85 });
    C.shake(0.26);
  },
  // Schwert, Axt, Sense: verwischter Stahl, zwei, drei Funken
  slash(fx, ev) {
    fx.sheet('hieb', { x: ev.x, y: H, z: ev.y, r: 0.62, dur: 0.2, color: '#dfe3e6', hdr: 1.1, rot: wuerfeln(-1.3, 1.3), flip: Math.random() < 0.5 });
    funken(fx, ev.x, H, ev.y, 3, { size: [0.2, 0.4], life: [0.12, 0.26] });
  },
  // Speer, Dolch, Wurfmesser: ein Stich, sonst nichts
  stich(fx, ev) {
    fx.sheet('treffer', { x: ev.x, y: H, z: ev.y, r: 0.26, dur: 0.16, color: '#e2ddd2', alpha: 0.9, rot: turn() });
    funken(fx, ev.x, H, ev.y, 2, { size: [0.18, 0.34], life: [0.1, 0.22] });
  },
  // Schwarm (Goblin, Skelett, Fledermaus): winzig – davon gibt es viele zugleich
  bite(fx, ev) { fx.sheet('treffer', { x: ev.x + wuerfeln(-0.1, 0.1), y: H, z: ev.y, r: 0.22, dur: 0.15, color: '#d6c6a4', alpha: 0.8, rot: turn() }); },
  // geworfene Riesenaxt
  axt(fx, ev) {
    fx.sheet('hieb', { x: ev.x, y: H, z: ev.y, r: 0.85, dur: 0.22, color: '#dfe3e6', hdr: 1.1, rot: turn() });
    funken(fx, ev.x, H, ev.y, 4); brocken(fx, ev.x, ev.y, 2, { gr: 0.7, kraft: 0.7 });
  },
  // Pfeil und Bolzen: Splitter vom Schaft, ein Fetzen Staub
  arrow(fx, ev) {
    fx.sheet('treffer', { x: ev.x, y: H, z: ev.y, r: 0.2, dur: 0.14, color: '#d8cbb0', alpha: 0.85, rot: turn() });
    fx.burst({ x: ev.x, y: H, z: ev.y, n: 2, cell: CELL.shard, add: 0, color: F.holz, color2: F.holz2, size: [0.05, 0.1], life: [0.25, 0.45], speed: [0.8, 2.4], up: [1, 2.6], gravity: -14, spin: [6, 14] });
  },
  // Belagerungsbolzen
  speer(fx, ev, C) {
    fx.sheet('treffer', { x: ev.x, y: 0.7, z: ev.y, r: 0.42, dur: 0.18, color: '#e2d4b8', rot: turn() });
    rauch(fx, ev.x, 0.3, ev.y, 0.4, { dur: 0.6, alpha: 0.65 }); brocken(fx, ev.x, ev.y, 4, { color: F.holz, color2: F.holz2, gr: 0.7 }); C.shake(0.06);
  },
  giftpfeil(fx, ev) {
    fx.sheet('treffer', { x: ev.x, y: H, z: ev.y, r: 0.18, dur: 0.14, color: '#c8cfa0', alpha: 0.85, rot: turn() });
    fx.burst({ x: ev.x, y: H, z: ev.y, n: 2, cell: CELL.smoke, add: 0, color: '#7d8a3c', color2: '#3f4a1c', alpha: 0.4, size: [0.16, 0.24], size2: [0.4, 0.55], life: [0.4, 0.7], up: [0.2, 0.6], spread: 0.1 });
  },
  // geworfener Stein
  stone(fx, ev, C, d) {
    const k = Math.max(0.7, (d && d.k) || 1);
    fx.sheet('treffer', { x: ev.x, y: 0.6, z: ev.y, r: 0.24 * k, dur: 0.16, color: '#ddd2bc', alpha: 0.85, rot: turn() });
    rauch(fx, ev.x, 0.35, ev.y, 0.3 * k, { dur: 0.55, alpha: 0.6 }); brocken(fx, ev.x, ev.y, Math.round(3 * k), { color: F.stein, color2: F.stein2, gr: 0.65 });
  },
  // rollende Walze, rollender Fels: wird überfahren
  walze(fx, ev, C) {
    staub(fx, ev.x, ev.y, 0.75, { dur: 0.6, alpha: 0.75 }); fx.sheet('treffer', { x: ev.x, y: 0.6, z: ev.y, r: 0.42, dur: 0.18, color: '#e6d2ae', rot: turn() });
    brocken(fx, ev.x, ev.y, 4, { kraft: 0.8 }); C.shake(0.1);
  },
  // Kanonenkugel ohne Sprengladung: schlägt ein, wirft Erde auf
  kugel(fx, ev, C, d) {
    const k = Math.min(1.35, Math.max(0.75, (d && d.k) || 1));
    blitzkern(fx, ev.x, 0.5, ev.y, 0.42 * k); staub(fx, ev.x, ev.y, (ev.splash || 0.85) * (ev.splash ? 1 : k), { dur: 0.65, alpha: 0.8 }); rauch(fx, ev.x, 0.45, ev.y, 0.42 * k, { color: F.rauch, dur: 0.8, alpha: 0.7 });
    brocken(fx, ev.x, ev.y, Math.round(5 * k), { gr: 0.85, kraft: 0.9 }); fx.decal({ x: ev.x, z: ev.y, r: 0.5 * k, dur: 5, strength: 0.6, art: 'erde' }); C.shake(0.07);
  },
  // Sprengkugel (Kanonenturm, Kanonenriese)
  shell(fx, ev, C) {
    const r = ev.splash || 1.1;
    blitzkern(fx, ev.x, 0.6, ev.y, r * 0.75); fx.sheet('knall', { x: ev.x, y: 0.05, z: ev.y, r: r * 0.86, dur: 1.1, flip: Math.random() < 0.5 }); welle(fx, ev.x, ev.y, r * 1.25);
    funken(fx, ev.x, 0.5, ev.y, 5, { kraft: 1.2, floor: true }); brocken(fx, ev.x, ev.y, 6);
    fx.decal({ x: ev.x, z: ev.y, r: r * 0.85, dur: 7, strength: 0.75 }); C.shake(0.2);
  },
  // Bombe, Rakete: Feuer über die Fläche
  bomb(fx, ev, C) {
    const r = ev.splash || 1.2;
    blitzkern(fx, ev.x, 0.6, ev.y, r * 0.7); fx.sheet('knall', { x: ev.x, y: 0.05, z: ev.y, r: r * 0.84, dur: 1.0, flip: Math.random() < 0.5 }); welle(fx, ev.x, ev.y, r * 1.15, { dur: 0.36 });
    funken(fx, ev.x, 0.5, ev.y, 6, { kraft: 1.15, floor: true }); brocken(fx, ev.x, ev.y, 4, { gr: 0.8 });
    fx.decal({ x: ev.x, z: ev.y, r: r * 0.75, dur: 6, strength: 0.7 }); C.shake(0.15);
  },
  // Schleuderstein des Katapults
  felsbrocken(fx, ev, C) {
    const r = ev.splash || 1.6;
    blitzkern(fx, ev.x, 0.4, ev.y, r * 0.35, { color: '#e8dcc0', color2: F.staub, hdr: 1.2 }); staub(fx, ev.x, ev.y, r * 1.1, { dur: 0.9 }); rauch(fx, ev.x, 0.5, ev.y, r * 0.5, { dur: 1 }); welle(fx, ev.x, ev.y, r * 1.2);
    fx.sheet('riss', { x: ev.x, z: ev.y, r: r * 0.6, dur: 7, fadeIn: 0.03, fadeOut: 2.5, alpha: 0.8, rot: turn() });
    brocken(fx, ev.x, ev.y, 10, { color: F.stein, color2: F.stein2, gr: 1.25, kraft: 1.1 }); fx.decal({ x: ev.x, z: ev.y, r: r * 0.7, dur: 8, strength: 0.7, art: 'erde' }); C.shake(0.24);
  },
  // brennendes Pech
  pech(fx, ev, C) {
    const r = ev.splash || 1.2;
    blitzkern(fx, ev.x, 0.5, ev.y, r * 0.5); fx.sheet('brand', { x: ev.x, y: 0.04, z: ev.y, r: r * 0.72, dur: 1.5, fadeIn: 0.06, fadeOut: 0.7, hdr: 1.05, add: 0.25, fps: 18 }); rauch(fx, ev.x, 0.7, ev.y, r * 0.55, { color: F.russ, dur: 1.2, alpha: 0.7, delay: 0.08 });
    funken(fx, ev.x, 0.4, ev.y, 5, { floor: true }); fx.decal({ x: ev.x, z: ev.y, r: r * 0.95, dur: 7, strength: 0.8 }); C.shake(0.08);
  },
  // Feuerkugel (Feuermagier, Jungdrache)
  feuer(fx, ev, C) {
    const r = ev.splash || 1.1;
    blitzkern(fx, ev.x, 0.7, ev.y, r * 0.6); fx.sheet('knall', { x: ev.x, y: 0.06, z: ev.y, r: r * 0.72, dur: 0.85, hdr: 1.1, flip: Math.random() < 0.5 });
    if (Math.random() < 0.6) fx.sheet('brand', { x: ev.x, y: 0.04, z: ev.y, r: r * 0.42, dur: 0.9, fadeIn: 0.1, fadeOut: 0.5, add: 0.25, fps: 18, delay: 0.15 });
    funken(fx, ev.x, 0.6, ev.y, 5, { floor: true }); fx.decal({ x: ev.x, z: ev.y, r: r * 0.7, dur: 5, strength: 0.6 }); C.shake(0.06);
  },
  // Glutspritzer (Gargoyle, Lavabrut, Raketensplitter)
  glutsplitter(fx, ev) { fx.burst({ x: ev.x, y: H, z: ev.y, n: 1, cell: CELL.glow, color: '#ffc070', color2: '#a82c08', hdr: 1.8, size: 0.75, size2: 0.25, life: 0.16 }); funken(fx, ev.x, H, ev.y, 4); rauch(fx, ev.x, 0.8, ev.y, 0.26, { color: F.russ, dur: 0.6, alpha: 0.55 }); },
  // Entladung
  blitz(fx, ev, C, d) {
    const y = ev.air ? 1.6 : H; fx.sheet('funke', { x: ev.x, y, z: ev.y, r: 0.55, dur: 0.3, hdr: 1.1, add: 0.9, rot: turn() });
    fx.burst({ x: ev.x, y, z: ev.y, n: 1, cell: CELL.glow, color: F.blitz, color2: F.blitz2, hdr: 1.6, alpha: 0.7, size: 1.1, size2: 0.4, life: 0.14 }); funken(fx, ev.x, y, ev.y, 2, { color: '#f0f4ff', color2: F.blitz2 });
  },
  // Sturmkanone: Blitz vom Himmel und Druckwelle
  thunder(fx, ev, C) {
    const r = ev.splash || 1.8; fx.blitz({ x: ev.x, z: ev.y, r: 1.05 });
    fx.sheet('funke', { x: ev.x, y: 0.6, z: ev.y, r: r * 0.7, dur: 0.42, hdr: 1.2, add: 0.9, rot: turn() }); welle(fx, ev.x, ev.y, r * 1.15); rauch(fx, ev.x, 0.6, ev.y, 0.7, { color: F.rauch, dur: 1.1, delay: 0.08 });
    funken(fx, ev.x, 0.5, ev.y, 7, { color: '#f0f4ff', color2: F.blitz2, kraft: 1.3, floor: true }); brocken(fx, ev.x, ev.y, 5); fx.decal({ x: ev.x, z: ev.y, r: r * 0.6, dur: 7, strength: 0.75 }); C.shake(0.36); C.flash(0.05);
  },
  // Frost: Reif bleibt kurz liegen
  frost(fx, ev) {
    const r = ev.splash || 0.9;
    fx.sheet('magie', { x: ev.x, y: 0.6, z: ev.y, r: r * 0.5, dur: 0.4, color: F.frost, hdr: 0.9, add: 0.5, alpha: 0.85, rot: turn() }); fx.sheet('reif', { x: ev.x, z: ev.y, r: r * 0.95, dur: 2.2, fadeIn: 0.12, fadeOut: 1.2, alpha: 0.75, grow: 1.1, rot: turn() });
    fx.burst({ x: ev.x, y: 0.5, z: ev.y, n: 5, cell: CELL.shard, add: 0, color: '#dcecf4', color2: '#7fa6bf', size: [0.06, 0.15], life: [0.35, 0.65], speed: [1.2, 3.4], up: [1, 3], gravity: -14, spin: [6, 14], floor: true });
  },
  // Totenmagie: fahles Licht, kalter Rauch
  tod(fx, ev) {
    const r = ev.splash || 0.9;
    fx.sheet('magie', { x: ev.x, y: 0.7, z: ev.y, r: r * 0.55, dur: 0.45, color: F.tod, hdr: 0.95, add: 0.6, alpha: 0.9, rot: turn() });
    rauch(fx, ev.x, 0.5, ev.y, r * 0.6, { color: '#4c5a42', dur: 0.9, alpha: 0.7, delay: 0.05 }); glutpunkte(fx, ev.x, ev.y, 3, { color: '#d0e8b0', color2: F.tod2 });
  },
  // Bann und Fluch: dunkler Rauch mit violettem Kern
  bann(fx, ev) {
    const r = ev.splash || 0.95;
    fx.sheet('magie', { x: ev.x, y: 0.75, z: ev.y, r: r * 0.5, dur: 0.42, color: F.bann, hdr: 0.9, add: 0.55, alpha: 0.9, rot: turn() }); rauch(fx, ev.x, 0.5, ev.y, r * 0.55, { color: '#352844', dur: 0.95, alpha: 0.8 });
  },
  // Weihe (Segensturm, Kriegspriesterin): mattgoldener Schein
  heilig(fx, ev) {
    if (ev.splash >= 1) EVENTS.healaura(fx, { x: ev.x, y: ev.y, r: ev.splash });   // Seelenlicht: vergeht und heilt ringsum
    fx.sheet('treffer', { x: ev.x, y: H, z: ev.y, r: 0.32, dur: 0.18, color: '#f0dcae', rot: turn() }); fx.burst({ x: ev.x, y: H, z: ev.y, n: 1, cell: CELL.glow, color: F.segen, color2: F.segen2, hdr: 1.3, alpha: 0.75, size: 0.95, size2: 0.4, life: 0.22 }); glutpunkte(fx, ev.x, ev.y, 2, { y: 0.6 });
  },
  // Fangnetz, Bola, Wurzeln: Riemen schlagen um die Beine
  fessel(fx, ev) { rauch(fx, ev.x, 0.25, ev.y, 0.36, { dur: 0.55, alpha: 0.65 }); fx.burst({ x: ev.x, y: 0.3, z: ev.y, n: 4, cell: CELL.shard, add: 0, color: '#5a4630', color2: '#2e2216', size: [0.06, 0.13], life: [0.35, 0.6], speed: [0.8, 2], up: [1, 2.6], gravity: -13, spin: [6, 14], floor: true }); },
  // Rundumschlag (Axtkriegerin): zwei Schwünge schließen sich (ev.spin = Radius)
  spin(fx, ev) {
    const r = ev.spin, a = turn();
    for (const [w, t] of [[0, 0], [2.1, 0.03], [4.2, 0.06]]) fx.sheet('hieb', { x: ev.x, y: 0.6, z: ev.y, r: r * 1.0, dur: 0.24, color: '#dfe3e6', hdr: 1.05, rot: a + w, delay: t });
    staub(fx, ev.x, ev.y, r * 0.9, { dur: 0.6, alpha: 0.55 }); funken(fx, ev.x, 0.8, ev.y, 4, { spread: r * 0.7 });
  },
  orb(fx, ev, C, d) { HITS.blitz(fx, ev, C, d); },
};
HITS.klinge = HITS.slash; HITS.wucht = HITS.slam; HITS.biss = HITS.bite; HITS.magic = HITS.orb; HITS.spark = HITS.glutsplitter; HITS.heal = HITS.heilig;

// ---- Allgemeine Ereignisse
export const EVENTS = {
  // Antriebskreis einer Runenform: Staub läuft bis zum Rand des Kreises, darin warme Glut
  trail(fx, ev) { fx.sheet('welle', { x: ev.x, z: ev.y, r: ev.r, dur: 0.6, color: '#d8a468', alpha: 0.7, add: 0.4, rot: turn() }); glutpunkte(fx, ev.x, ev.y, 4, { spread: ev.r * 0.7 }); },
  // Figur landet: Staubkranz und ein paar Klumpen Erde, bei schweren Figuren mehr. Kein Leuchten.
  land(fx, ev) {
    const r = ev.r || 0.4, schwer = r >= 0.7;
    staub(fx, ev.x, ev.y, Math.max(0.6, r * 1.9), { dur: schwer ? 0.85 : 0.6, alpha: schwer ? 0.85 : 0.65 }); brocken(fx, ev.x, ev.y, schwer ? 8 : 3, { gr: schwer ? 1 : 0.6, kraft: schwer ? 0.9 : 0.6, y: 0.1, spread: r });
    if (schwer) fx.sheet('riss', { x: ev.x, z: ev.y, r: r * 1.1, dur: 4, fadeIn: 0.03, fadeOut: 2, alpha: 0.6, rot: turn() });
  },
  // Figur fällt: sie kippt sichtbar um (Todesbilder), dazu nur aufgewirbelter Staub, wo sie aufschlägt
  die_unit(fx, ev) {
    if (ev.air) { rauch(fx, ev.x, 1.5, ev.y, 0.42, { color: F.rauch, dur: 0.7, alpha: 0.6 }); rauch(fx, ev.x, 0.25, ev.y, 0.4, { dur: 0.6, alpha: 0.6, delay: 0.38 }); return; }
    rauch(fx, ev.x, 0.18, ev.y, 0.36, { dur: 0.75, alpha: 0.55, delay: 0.22 });
  },
  // Gebäude stürzt ein: Staub, Bretter, Steine, Rauch, der noch eine Weile steht
  die_building(fx, ev, C) {
    const { x, y: z } = ev;
    staub(fx, x, z, 2.1, { dur: 1.1, alpha: 0.95 }); rauch(fx, x, 0.7, z, 1.0, { dur: 1.2, alpha: 0.9 }); rauch(fx, x - 0.6, 0.3, z + 0.3, 0.7, { dur: 1.1, delay: 0.1, color: '#9a8c74' });
    fx.sheet('qualm', { x, y: 0.2, z, r: 0.85, dur: 3.4, delay: 0.35, color: F.rauch, alpha: 0.7 });
    fx.wurf({ x, z, n: 5, bild: ['balken', 'stein', 'balken', 'stein', 'balken'], k: 0.75, power: 0.8 }); brocken(fx, x, z, 10, { color: F.holz, color2: F.holz2, y: 0.5, jitterY: 0.8, spread: 0.5 });
    fx.decal({ x, z, r: 1.25, dur: 12, strength: 0.7, art: 'erde' }); C.shake(0.3);
  },
  // Turm fällt: Feuerschlag, dann bricht alles in einer Staubwand zusammen; Balken und Quader fliegen, danach brennt es und raucht lange
  die_tower(fx, ev, C) {
    const { x, y: z } = ev, k = ev.main ? 1.35 : 1;
    blitzkern(fx, x, 1.6, z, 2.0 * k, { life: 0.18 });
    fx.sheet('explosion', { x, y: 0.5, z, r: 1.5 * k, dur: 1.35 }); fx.sheet('explosion', { x: x + 0.9 * k, y: 1.4, z: z - 0.3, r: 0.95 * k, dur: 1.1, delay: 0.16, flip: true }); if (ev.main) fx.sheet('explosion', { x: x - 1.4, y: 0.9, z: z + 0.2, r: 1.1, dur: 1.2, delay: 0.32 });
    welle(fx, x, z, 4.6 * k, { dur: 0.65, alpha: 0.9 }); staub(fx, x, z, 3.9 * k, { dur: 2.4, delay: 0.1, alpha: 0.95 }); staub(fx, x, z, 2.4 * k, { dur: 2.2, delay: 0.32, color: '#8d7e68' });
    for (let i = 0; i < 4; i++) { const a = i * 1.6 + 0.4; rauch(fx, x + Math.cos(a) * 1.1 * k, 0.5 + (i % 2) * 0.6, z + Math.sin(a) * 0.8 * k, 1.15 * k, { dur: 2.1 + i * 0.3, delay: 0.22 + i * 0.09, color: i % 2 ? '#a4957d' : '#857866', alpha: 0.9 }); }
    fx.wurf({ x, z, n: ev.main ? 12 : 8, bild: ['balken', 'fels', 'balken', 'stein'], k: 0.62, power: 1.25, y: 1.6, dur: 14 }); brocken(fx, x, z, 20, { color: F.stein, color2: F.stein2, gr: 1.6, kraft: 1.35, y: 0.8, jitterY: 1.8, spread: 0.7, life: [0.9, 2.0] });
    funken(fx, x, 1.4, z, 14, { kraft: 1.5, life: [0.4, 0.9], floor: true });
    for (let i = 0; i < 3; i++) { const a = i * 2.2 + 0.8; fx.sheet('brand', { x: x + Math.cos(a) * 0.85 * k, y: 0.15, z: z + Math.sin(a) * 0.6 * k, r: 0.6 * k, dur: 11 - i * 2, delay: 0.7 + i * 0.25, fadeIn: 0.7, fadeOut: 2.5, add: 0.25, fps: 15, flip: i === 1 }); }
    for (let i = 0; i < 7; i++) fx.sheet('qualm', { x: x + (i % 2 ? 0.65 : -0.45) * k, y: 0.4, z: z - 0.2 + (i % 3) * 0.2, r: (1.65 + (i % 3) * 0.2) * k, dur: 4.6, delay: 0.35 + i * 1.35, color: i % 2 ? '#403b36' : '#4f4942', alpha: 0.88, flip: i % 2 === 1 });
    fx.sheet('riss', { x, z, r: 2.6 * k, dur: 40, fadeIn: 0.05, fadeOut: 8, alpha: 0.85, rot: turn() }); fx.decal({ x, z, r: 2.7 * k, dur: 45, strength: 0.85 }); fx.sheet('glut', { x, z, r: 1.15 * k, dur: 9, delay: 0.4, fadeIn: 0.5, fadeOut: 5, add: 0.9, alpha: 0.75, flacker: 0.35, rot: turn() });
    C.shake(ev.main ? 1.0 : 0.75); C.flash(0.16); C.halt(0.06);
  },
  // Der Bergfried greift ein: Staub springt von den Mauern
  wake(fx, ev, C) { welle(fx, ev.x, ev.y, 3.2, { dur: 0.7 }); staub(fx, ev.x, ev.y, 2.4, { alpha: 0.7 }); fx.ring({ x: ev.x, z: ev.y, r0: 1.2, r: 2.9, dur: 0.8, color: C.team.bar, hdr: 1.0, width: 0.1, alpha: 0.7 }); },
  // Ansturm beginnt: Hufe reißen den Boden auf
  charge(fx, ev) { staub(fx, ev.x, ev.y, 0.85, { dur: 0.55, alpha: 0.75 }); brocken(fx, ev.x, ev.y, 4, { gr: 0.7, kraft: 0.7, y: 0.1 }); },
  // Wucht eines Ansturms, Sprungs oder Aufschlags (ev.r = Reichweite der Wucht)
  impact(fx, ev, C) {
    const r = ev.r || 1.5;
    fx.sheet('treffer', { x: ev.x, y: 0.6, z: ev.y, r: 0.6, dur: 0.2, color: '#ecd8b4', rot: turn() }); welle(fx, ev.x, ev.y, r * 1.1); staub(fx, ev.x, ev.y, r, { dur: 0.75 });
    brocken(fx, ev.x, ev.y, 7); fx.sheet('riss', { x: ev.x, z: ev.y, r: r * 0.55, dur: 4.5, fadeIn: 0.03, fadeOut: 2, alpha: 0.7, rot: turn() }); C.shake(0.18);
  },
  // Blitze eines Zaubers auf einzelne Ziele (ev.hits = [{ x, y, air }])
  bolts(fx, ev, C) {
    ev.hits.forEach((h, i) => { const y = h.air ? 1.5 : 0.4, t = i * 0.07; fx.blitz({ x: h.x, z: h.y, r: 1.05, delay: t });
      fx.sheet('funke', { x: h.x, y: y + 0.2, z: h.y, r: 0.85, dur: 0.4, hdr: 1.2, add: 0.9, rot: turn(), delay: t }); if (!h.air) { rauch(fx, h.x, 0.5, h.y, 0.55, { color: F.rauch, dur: 1.0, delay: t + 0.08 }); welle(fx, h.x, h.y, 1.3, { delay: t }); }
      fx.after(t, () => { funken(fx, h.x, y, h.y, 6, { color: '#f0f4ff', color2: F.blitz2, kraft: 1.2, floor: true }); brocken(fx, h.x, h.y, 3); }); });
    C.shake(0.36); C.flash(0.07);
  },
};

// ---- Zauber: cast = Ankündigung beim Ausspielen (ev.delay Sekunden bis zum Einschlag), impact = Einschlag. Alle Rezepte stehen in rezepte.js.
export const SPELLS = {};
export const ankuendigen = (fx, ev, C, mind = 0.15, o = {}) => fx.zone({ x: ev.x, z: ev.y, r: ev.r, dur: Math.max(mind, ev.delay || 0), color: C.team.bar, hdr: 1.15, ...o });

// Standard für Zauber ohne eigenes Rezept: Art aus den Werten der Karte, Größe aus ihrem Radius
export function defaultSpell(card) {
  const art = card && card.freeze ? 'frost' : card && card.heal ? 'segen' : card && card.stun ? 'blitz' : null;
  return {
    cast(fx, ev, C) { ankuendigen(fx, ev, C); },
    impact(fx, ev, C) {
      const r = ev.r || 1.5;
      if (art) { const [c] = ZAUBER[art]; fx.sheet('magie', { x: ev.x, y: 0.6, z: ev.y, r: r * 0.7, dur: 0.6, color: c, add: 0.6, rot: turn() }); welle(fx, ev.x, ev.y, r * 1.1, { color: c }); glutpunkte(fx, ev.x, ev.y, 8, { color: c, spread: r * 0.7 }); }
      else EVENTS.impact(fx, { x: ev.x, y: ev.y, r }, C);
      C.shake(0.2);
    },
  };
}
