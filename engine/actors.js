// Ereignisse der Spielregeln → Effekte (Rezepte in registry.js und rezepte.js), Wucht: Wackeln, Aufblitzen, kurzer Halt.
import { TEAM, RUNE, RUNE_TIEF, GOLD, UNITS } from './deps.js';
import { CELL } from './fx.js';
import { PROJECTILES, MELEE, HITS, EVENTS, SPELLS, defaultSpell } from './registry.js';
import './rezepte.js';   // ergänzt die Rezepte um alle übrigen Karten
import { stoffVon, STOFFE } from './koerper.js';

export function createActors(look, fx, bauten) {
  let trauma = 0, flashV = 0, halt = 0, blut = true;
  const ctx = side => ({ team: TEAM[side === 1 ? 1 : 0], shake: n => { trauma = Math.min(1, Math.max(trauma, n)); }, flash: n => { flashV = Math.max(flashV, n); }, halt: s => { halt = Math.max(halt, s); }, slow() {} });

  function sideOf(ev, g, projs) {
    for (const p of projs.keys()) if (p.from === ev.from && Math.hypot(p.tx - ev.x, p.ty - ev.y) < 1.2) return p.side;
    if (g) { let best = null, bd = 9; for (const e of g.ents) { if ((e.model || e.type) !== ev.from) continue; const d = Math.hypot(e.x - ev.x, e.y - ev.y); if (d < bd) { bd = d; best = e; } } if (best) return best.side; }
    return 0;
  }
  // Treffer an Fliegern: dieselben Rezepte eine Flughöhe weiter oben. Was auf dem Boden liegt (Risse, Reif, Flecken), entfällt, nur die Druckwelle nicht.
  const HUB = 0.8, oben = { ...fx, burst: o => fx.burst({ ...o, y: (o.y || 0) + HUB }), decal() {}, puddle() {},
    sheet: (n, o) => (n !== 'welle' && fx.sheets[n] && fx.sheets[n].top ? null : fx.sheet(n, { ...o, y: (o.y || 0) + HUB })) };
  const STAT = new Set(['hit', 'die', 'deploy', 'cast', 'spell']);
  function onEvent(ev, g, projs) {
    const C = ctx(ev.side);
    if (ev.t === 'hit') {
      const known = Object.hasOwn(PROJECTILES, ev.from) && ev.from !== '_', P = known ? PROJECTILES[ev.from] : null;
      if (ev.spin) { HITS.spin(fx, ev, C); return; }
      const F = ev.air ? oben : fx; if (ev.air) ev = { ...ev, air: false };
      const art = P ? P.hit : MELEE[ev.from] || (UNITS[ev.from] && UNITS[ev.from].range >= 2 ? PROJECTILES._.hit : 'punch');
      (HITS[art] || HITS.punch)(F, ev, ctx(sideOf(ev, g, projs)), P);
      if (ev.heavy) { trauma = Math.max(trauma, 0.28); halt = Math.max(halt, 0.035); F.sheet('staub', { x: ev.x, y: 0.05, z: ev.y, r: 0.9, dur: 0.6, color: '#a39a86', alpha: 0.7 }); }
      if (ev.rune) F.burst({ x: ev.x, y: 0.7, z: ev.y, n: 4, cell: CELL.spark, color: RUNE, color2: RUNE_TIEF, hdr: 2.2, size: [0.07, 0.14], size2: 0.02, life: [0.25, 0.45], speed: [1, 2.6], up: [0.6, 2.2], gravity: -6, drag: 2 });
      if (ev.splash && !(P && P.eigen)) F.sheet('welle', { x: ev.x, z: ev.y, r: ev.splash * 1.05, dur: 0.36, color: ev.frost ? '#bcd8ea' : '#d8c4a0', hdr: 1.1, add: 0.6, alpha: 0.7, rot: Math.random() * 6 });
      return;
    }
    if (ev.t === 'die') {
      if (ev.kind === 'tower') EVENTS.die_tower(fx, ev, C);
      else if (ev.kind === 'building') EVENTS.die_building(fx, ev, C);
      else { EVENTS.die_unit(fx, ev, C); (STOFFE[stoffVon(ev.model || ev.type || ev.from)] || STOFFE.fleisch).tod(fx, ev, blut); }
      if (ev.rune || ev.hero) fx.puddle({ x: ev.x, z: ev.y, r: ev.kind === 'building' ? 1.3 : 0.95, color: ev.rune ? RUNE_TIEF : GOLD, alpha: 0.5 });
      return;
    }
    if (ev.t === 'deploy') { EVENTS.deploy(fx, ev, C); return; }
    if (ev.t === 'cast') {
      if (ev.fx != null) { ev.src = [ev.fx, 3.4, ev.fy]; ev.arc = Math.min(6, 1.2 + Math.hypot(ev.x - ev.fx, ev.y - ev.fy) * 0.2); }   // Wurfzauber: Abwurf am Bergfried, Bogenhöhe nach Entfernung
      (SPELLS[ev.spell] || defaultSpell(null)).cast(fx, ev, C); return;
    }
    if (ev.t === 'spell') { (SPELLS[ev.spell] || defaultSpell(null)).impact(fx, ev, C); return; }
    if (!STAT.has(ev.t) && EVENTS[ev.t]) EVENTS[ev.t](fx, ev, C);
  }
  // Rückmeldungen der Figuren (sprites.js)
  const hooks = {
    onLand: e => { EVENTS.land(fx, { x: e._x, y: e._y, r: e.r }, ctx(e.side)); trauma = Math.max(trauma, e.r >= 0.75 ? 0.24 : 0.05); },
    onStep: e => { trauma = Math.max(trauma, 0.10); fx.burst({ x: e._x, y: 0.08, z: e._y + e.r * 0.4, n: 3, cell: CELL.dust, add: 0, color: '#8d8068', alpha: 0.35, size: [0.2, 0.32], size2: [0.5, 0.75], life: [0.35, 0.6], speed: [0.3, 0.9], up: [0.1, 0.4], drag: 2, spread: e.r * 0.5 }); },
    onHurt: (e, inst, part) => { if (part > 0.12) (STOFFE[stoffVon(inst.model)] || STOFFE.fleisch).wunde(fx, e, part, blut); },
    onCrash: (x, z, n) => { fx.sheet('staub', { x, y: 0.05, z, r: 0.8, dur: 0.6, color: '#a39a86', alpha: 0.7 }); trauma = Math.max(trauma, 0.08); },
  };
  // Je Bild: Effekte weiterrechnen, Wackeln und Aufblitzen abklingen lassen
  // roh: Zeit für das Abklingen – läuft in der Pause weiter, wenn dt steht, sonst bliebe ein Aufblitzen stehen
  function frame(dt, time, on, roh = dt) {
    fx.update(dt, time);
    trauma = Math.max(0, trauma - roh * 1.6);
    const t = on ? trauma : 0, k = t * t * 0.5;
    look.update(dt, time, k > 0.0005 ? { x: Math.sin(time * 61) * k, y: Math.sin(time * 47 + 1.3) * k * 0.6, z: Math.sin(time * 53 + 2.1) * k } : null);
    flashV = Math.max(0, flashV - roh * 1.8); look.grade.uFlash.value = flashV * flashV * 1.2;
  }
  // kurzer Halt bei schweren Treffern: der Zeichner friert die Bewegung für ein, zwei Bilder ein
  function zeit(dt) { if (halt > 0) { halt -= dt; return dt * 0.12; } return dt; }
  function reset() { fx.clear(); trauma = flashV = halt = 0; }
  return { hooks, onEvent, frame, zeit, reset, setBlut: v => { blut = v; }, shake: n => { trauma = Math.max(trauma, n); } };
}
