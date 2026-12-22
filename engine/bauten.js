// Türme und Gebäude: gerenderte Bilder in drei Zuständen (heil, beschädigt, Trümmer) mit beweglichem Oberteil (Schützen,
// Geschütze), das in acht Richtungen zielt. Gebaut in werkstatt/figuren (kit/bauwerk.py), Aufbau der Datei siehe dort (Feld 'bau').
import { THREE, UNITS } from './deps.js';
import { CELL } from './fx.js';
import { getUnit } from './sprites.js';

const cosP = Math.cos(58 * Math.PI / 180), sinP = Math.sin(58 * Math.PI / 180), C50 = Math.cos(50 * Math.PI / 180), S50 = Math.sin(50 * Math.PI / 180);
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
// Punkt am Bauwerk (Maße der Werkstatt: x rechts, y nach hinten, z hoch) → Ort im Raum, der auf dem Bild genau dort liegt
export function punkt(e, p) { const s = p[1] * S50 + p[2] * C50; return [(e._x ?? e.x) + p[0], Math.max(0.05, s * cosP), (e._y ?? e.y) - s * sinP]; }

export function createBauten(look, fx, sprites) {
  const ruinen = [];
  const hat = model => { const d = getUnit(model); return !!(d && d.info.bau); };
  function make(e) {
    const def = getUnit(e.model || e.type), B = def.info.bau, base = sprites.tafel(def, e.side), top = B.oben ? sprites.tafel(def, e.side) : null;
    const i = { bau: true, model: def.name, def, B, base, top, h: def.info.h, age: e.kind === 'tower' ? 1 : 0, hp: e.hp, flash: 0, kick: 0, ruck: 0, was: 0, strike: 1, yaw: e.side === 0 ? Math.PI : 0, idle: (e.id * 0.37) % 1, auf: e.buried ? 0 : 1, feuer: [], rauchT: 0, funkT: 0, kx: 0 };
    sprites.setFrame(base, B.heil); if (top) sprites.setFrame(top, B.oben.base);
    return i;
  }
  function update(e, i, g, dt, time) {
    const { B, base, top } = i, O = B.oben, part = e.hp / e.maxHp;
    i.age += dt;
    const x = e._x, z = e._y, order = 1000 + Math.round(z * 24);
    sprites.setFrame(base, part < 0.5 ? B.schaden : B.heil);
    if (e.hp < i.hp - Math.max(12, e.maxHp * 0.004)) {   // Treffer: der Bau erzittert, Splitter fliegen
      i.flash = 0.07; i.ruck = 1; const p = Math.min(1, (i.hp - e.hp) / e.maxHp * 14);
      if (p > 0.12) fx.burst({ x: x + (Math.random() - 0.5) * 0.9, y: 0.7 + Math.random(), z: z + 0.4, n: 2 + Math.round(p * 5), cell: CELL.shard, add: 0, color: '#6d675d', color2: '#3b3731', size: [0.06, 0.15], life: [0.4, 0.8], speed: [0.8, 2.6], up: [0.6, 2.6], gravity: -13, spin: [4, 10], floor: true });
    }
    i.hp = e.hp; i.flash = Math.max(0, i.flash - dt); i.ruck = Math.max(0, i.ruck - dt * 6);
    const wackel = Math.sin(time * 70 + e.id) * 0.028 * i.ruck, q = Math.min(1, i.age / 0.3);
    base.mesh.position.set(x + wackel, 0, z); base.mesh.renderOrder = order;
    const glut = 1.15 + 0.35 * Math.sin(time * 9.7 + e.id) * Math.sin(time * 5.3 + e.id * 2.1);   // Fackeln und Glut flackern über die Leuchtmaske
    for (const t of top ? [base, top] : [base]) { const u = t.u; u.uTint.value.copy(look.lightTint); u.uAlpha.value = q; u.uFlash.value = i.flash > 0 ? 0.35 : 0; u.uGlow.value = glut; u.uRune.value = e.rune ? 1 : 0; u.uFrost.value = e.iceT > 0 ? 0.9 : e.slowT > 0 ? 0.4 : 0; if (e.rune) u.uRim.value.set(0.6, 0.36, 0.95, 0.4); else u.uRim.value.w = 0; }
    if (top) {
      const A = O.anims, tg = e.targetId ? g.byId.get(e.targetId) : null;
      if ((e.anim || 0) > i.was + 0.05) { i.kick = 1; i.strike = 0; }
      i.was = e.anim || 0; i.kick = Math.max(0, i.kick - dt * 5); i.strike += dt / 0.3;
      if (tg) i.yaw += wrap(Math.atan2(tg.x - e.x, tg.y - e.y) - i.yaw) * Math.min(1, dt * 9);
      const step = Math.PI * 2 / O.dirs, d = O.dirs === 1 ? 0 : ((Math.round(i.yaw / step) % O.dirs) + O.dirs) % O.dirs;
      let an = 'idle', f = 0; i.idle += dt * (e.active === false ? 0.35 : 0.8);
      const wach = e.active !== false, will = e.buried ? 0 : 1; i.auf += Math.max(-dt * 4, Math.min(dt * 4, will - i.auf));
      if (A.auf && i.auf < 0.98) { an = 'auf'; f = Math.min(A.auf.n - 1, Math.floor(i.auf * A.auf.n)); }   // fährt aus dem Boden oder versinkt
      else if (A.strike && i.strike < 1) { an = 'strike'; f = Math.min(A.strike.n - 1, Math.floor(i.strike * A.strike.n)); }
      else if (A.windup && wach && e.inRange && e.cd > 0 && e.cd < 0.3) { an = 'windup'; f = Math.min(A.windup.n - 1, Math.floor((1 - e.cd / 0.3) * A.windup.n)); }
      else f = Math.floor(i.idle * A.idle.n) % A.idle.n;
      top.mesh.visible = !(A.auf && i.auf < 0.03);
      sprites.setFrame(top, O.base + d * O.per + A[an].start + f);
      const rk = O.dirs > 1 ? i.kick * i.kick * 0.05 : 0;
      top.mesh.position.set(x + wackel - Math.sin(i.yaw) * rk, 0, z - Math.cos(i.yaw) * rk); top.mesh.renderOrder = order + 1;
    }
    // Schaden: unter der Hälfte steigt Rauch auf, unter einem Drittel brennt es
    if (part < 0.5 && B.feuer.length) {
      i.rauchT -= dt;
      if (i.rauchT <= 0) { i.rauchT = 0.16 + 0.22 * part; const p = punkt(e, B.feuer[Math.floor(Math.random() * B.feuer.length)]); fx.burst({ x: p[0], y: p[1] + 0.2, z: p[2], n: 1, cell: CELL.smoke, add: 0, color: '#3a3632', color2: '#6b6660', alpha: 0.42, size: [0.25, 0.4], size2: [0.9, 1.4], life: [1.2, 2.0], up: [0.7, 1.2], speed: [0, 0.2], spin: [0.2, 0.8], drag: 0.3, spread: 0.12 }); }
    }
    const brennt = part < 0.34 ? B.feuer.length : 0;
    while (i.feuer.length < brennt) { const p = punkt(e, B.feuer[i.feuer.length]), s = fx.sheet('flamme', { x: p[0], y: p[1], z: p[2], r: 0.55, dur: 1e6, fadeIn: 0.5, hdr: 1.5, add: 0.6, fps: 15 }); i.feuer.push(s || { dead: true }); }
    if (brennt) { i.funkT -= dt; if (i.funkT <= 0) { i.funkT = 0.25; const p = punkt(e, B.feuer[Math.floor(Math.random() * brennt)]); fx.burst({ x: p[0], y: p[1] + 0.2, z: p[2], n: 1, cell: CELL.glow, color: '#ffb060', color2: '#a02a08', hdr: 2.2, size: [0.05, 0.09], size2: 0.01, life: [0.6, 1.1], up: [1, 2], speed: [0, 0.4], drag: 0.6, spread: 0.2 }); } }
    if (part >= 0.34 && i.feuer.length) { for (const s of i.feuer) s.dead = true; i.feuer.length = 0; }
  }
  function remove(i) { for (const s of i.feuer) s.dead = true; sprites.remove(i.base); if (i.top) sprites.remove(i.top); }
  // Zerstört: das Trümmerbild bleibt liegen – bei Türmen bis zum Ende des Kampfs
  function kill(i, dauerhaft) {
    for (const s of i.feuer) s.dead = true; i.feuer.length = 0;
    if (i.top) { sprites.remove(i.top); i.top = null; }
    sprites.setFrame(i.base, i.B.truemmer); i.base.u.uFlash.value = 0; i.base.u.uAlpha.value = 1; i.base.mesh.renderOrder = 700 + Math.round(i.base.mesh.position.z * 2);
    i.rest = dauerhaft ? Infinity : 9; i.ort = [i.base.mesh.position.x, i.base.mesh.position.z]; i.qualm = 6; i.rauchT = 0; ruinen.push(i);
  }
  function step(dt) {
    for (let k = ruinen.length - 1; k >= 0; k--) {
      const i = ruinen[k]; i.rest -= dt; i.qualm -= dt; i.rauchT -= dt;
      if (i.qualm > 0 && i.rauchT <= 0) { i.rauchT = 0.22; fx.burst({ x: i.ort[0], y: 0.4, z: i.ort[1], n: 1, cell: CELL.smoke, add: 0, color: '#34302c', color2: '#6b6660', alpha: 0.4 * Math.min(1, i.qualm / 3), size: [0.4, 0.6], size2: [1.3, 2.0], life: [1.4, 2.2], up: [0.6, 1.1], spin: [0.2, 0.6], spread: 0.5 }); }
      i.base.u.uAlpha.value = Math.min(1, i.rest / 2);
      if (i.rest <= 0) { sprites.remove(i.base); ruinen.splice(k, 1); }
    }
  }
  function clear() { for (const i of ruinen) sprites.remove(i.base); ruinen.length = 0; }
  // Mündung: von wo aus ein Bau schießt (Höhe des Oberteils)
  const muendung = model => { const d = getUnit(model), o = d && d.info.bau && d.info.bau.oben; return o && o.sitz ? (o.sitz[2] + 0.5) * C50 / cosP : d ? d.info.h * 0.85 * C50 / cosP : (UNITS[model] || {}).tower ? 3 : 1; };
  return { hat, make, update, remove, kill, step, clear, muendung, punkt };
}
