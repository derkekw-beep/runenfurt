// Woraus eine Figur besteht: danach richtet sich, was bei Treffern und beim Fallen fliegt.
import { CELL } from './fx.js';
const LISTE = {
  knochen: ['kiesel', 'schildknappe', 'zuendler', 'sprengkaefer', 'fasstraeger', 'wurzelkoenig', 'jungrochen', 'glutling', 'frostling', 'funkling', 'flugsamen'],
  stein: ['basaltriese', 'steinling', 'kraehe', 'panzerhornisse', 'kegler', 'glutei', 'aschenschwinge', 'aschenfunke'],
  eis: ['eisbrocken'],
  eisen: ['eisenwaechter', 'erzritter', 'distelritter', 'leibwaechterin', 'glutofen', 'stelzenkessel', 'stollenmeister'],
  holz: ['stammlaeufer', 'gewitterkarren', 'armbrustwagen', 'wanderbusch', 'segelwicht', 'donnerkaefer'],
  geist: ['nebelschleicher', 'tauling', 'zitterling', 'irrwisch', 'nachtfalter', 'glutfalke', 'kraftkloss', 'kraftkloss_mittel', 'kraftkloss_k'],
};
const MAP = new Map(); for (const [k, l] of Object.entries(LISTE)) for (const m of l) MAP.set(m, k);
export const setStoffe = o => { for (const [m, k] of Object.entries(o)) MAP.set(m, k); };
export const stoffVon = m => MAP.get(m) || 'fleisch';
const splitter = (farbe, farbe2) => ({
  wunde(fx, e, part) { fx.burst({ x: e._x, y: (e.air ? 1.6 : 0) + 0.7, z: e._y, n: 1 + Math.round(part * 4), cell: CELL.shard, add: 0, color: farbe, color2: farbe2, size: [0.04, 0.10], life: [0.35, 0.6], speed: [0.8, 2.4], up: [0.8, 2.4], gravity: -13, spin: [5, 12], floor: true }); },
  tod(fx, ev) { fx.burst({ x: ev.x, y: ev.air ? 1.5 : 0.6, z: ev.y, n: 9, cell: CELL.shard, add: 0, color: farbe, color2: farbe2, size: [0.06, 0.14], life: [0.6, 1.1], speed: [0.8, 2.8], up: [1, 3.4], gravity: -13, spin: [5, 12], floor: true, spread: 0.2 }); },
});
export const STOFFE = {
  fleisch: {
    wunde(fx, e, part, blut) { if (blut) fx.burst({ x: e._x, y: (e.air ? 1.6 : 0) + 0.75, z: e._y, n: 2 + Math.round(part * 5), cell: CELL.shard, add: 0, color: '#6e0f0c', color2: '#2e0605', alpha: 0.85, size: [0.03, 0.08], size2: 0.02, life: [0.25, 0.5], speed: [0.8, 2.6], up: [0.4, 2], gravity: -11, spin: [2, 8], floor: true }); },
    tod(fx, ev, blut) { if (blut && !ev.air) fx.decal({ x: ev.x, z: ev.y, r: 0.55 + Math.random() * 0.25, dur: 9, strength: 0.55, blut: true }); },
  },
  knochen: splitter('#cfc4a4', '#7c725a'), stein: splitter('#8d877a', '#4a463e'), eis: splitter('#dcecf4', '#6f98b4'), eisen: { wunde(fx, e, part) { fx.burst({ x: e._x, y: 0.8, z: e._y, n: 2 + Math.round(part * 4), cell: CELL.spark, color: '#ffe6b0', color2: '#c0540e', hdr: 2.2, size: [0.05, 0.1], life: [0.15, 0.3], speed: [1.5, 4], up: [0.4, 2], gravity: -9, drag: 2 }); }, tod: splitter('#6e6f72', '#2f3033').tod },
  holz: splitter('#8a6a44', '#4a3520'),
  geist: { wunde(fx, e, part) { fx.burst({ x: e._x, y: 0.8 + (e.air ? 1 : 0), z: e._y, n: 2, cell: CELL.smoke, add: 0.5, color: '#b8c8d0', alpha: 0.35, size: 0.2, size2: 0.6, life: [0.4, 0.7], up: [0.4, 0.9] }); }, tod(fx, ev) { fx.burst({ x: ev.x, y: 0.7, z: ev.y, n: 6, cell: CELL.smoke, add: 0.5, color: '#b8c8d0', alpha: 0.4, size: [0.25, 0.4], size2: [0.8, 1.2], life: [0.6, 1.1], up: [0.5, 1.4], speed: [0.2, 0.7] }); } },
};
