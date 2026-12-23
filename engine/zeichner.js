// Der Zeichner des Spielfelds: setzt Bühne (look.js), Figuren (sprites.js), Bauten (bauten.js), Geschosse, Effekte und die
// Anzeige über dem Feld zusammen. Schnittstelle für main.js und die Kartenvorschau: siehe return ganz unten.
import { createSteine } from './steine.js';
import { THREE, W, H, CARDS, UNITS, RUNES, RUNE, GOLD, flyH } from './deps.js';
import { HERO_FORMS } from '../helden.js';
import { createLook } from './look.js';
import { warmBuiltins } from './halten.js';
import { createSprites, setTexMode, loadUnit, uploadUnit, renewUnits, getUnit, unitIndex, releaseUnits, bildpunkte, warmUnits } from './sprites.js';
import { createFx, CELL } from './fx.js';
import { createActors } from './actors.js';
import { createBauten } from './bauten.js';
import { createGeschosse } from './geschosse.js';
import { createAuswahl } from './auswahl.js';
import { createAnzeige } from './anzeige.js';

export function createRenderer(canvas, overlay) {
  const look = createLook(canvas, { maxDpr: 3 }), { renderer, world, camera } = look;
  const fx = createFx(look);
  const hooks = {}, sprites = createSprites(look, hooks), bauten = createBauten(look, fx, sprites), actors = createActors(look, fx, bauten); Object.assign(hooks, actors.hooks);
  const geschosse = createGeschosse(look, fx, bauten), auswahl = createAuswahl(look, fx, sprites), anzeige = createAnzeige(overlay, look);
  const opt = { shake: true, fxRate: 1 };
  warmBuiltins(world);
  // Das Gerät kann der App die Grafik entziehen. grafik(false) meldet das der Oberfläche, grafik(true), dass alles wieder da ist
  let grafik = () => {}, wieder = null;   // wieder: läuft, solange die Figuren nach einem Verlust neu geholt werden
  canvas.addEventListener('webglcontextlost', () => grafik(false));
  canvas.addEventListener('webglcontextrestored', () => { wieder = renewUnits(renderer).then(() => { if (!renderer.getContext().isContextLost()) grafik(true); }); });   // nach three.js selbst: dessen Lauscher hängt schon länger an der Fläche
  // Im Lager liegt die App im Hintergrund: Die Figuren des letzten Kampfs geben ihren Speicher her, sonst räumt das Handy die ganze App ab
  document.addEventListener('visibilitychange', () => { if (document.hidden && !opt.plain && !canvas.getClientRects().length) { reset(); releaseUnits(); } });
  const ready = Promise.race([Promise.allSettled([fx.loadSheets(), geschosse.load(), unitIndex().then(list => { setTimeout(() => warmUnits(list), 6000); })]), new Promise(r => setTimeout(r, 6000))]);

  let width = 300, height = 400, dpr = 1, arena = -1, last = 0, lastG = null;
  function resize(w, h, ratio, idx = 0) {
    look.resize(w, h, ratio); ({ width, height, dpr } = look.size()); anzeige.resize(width, height, dpr);
    if (idx !== arena) { arena = idx; look.setArena(arena); }
  }
  // Bildschirmpunkt → Feldpunkt (null außerhalb)
  const v3 = new THREE.Vector3(), ray = new THREE.Vector3();
  function toField(cx, cy) {
    const r = canvas.getBoundingClientRect(), nx = (cx - r.left) / r.width * 2 - 1, ny = 1 - (cy - r.top) / r.height * 2;
    if (ny < -1.02) return null;
    v3.set(nx, ny, 0.5).unproject(camera); ray.copy(v3).sub(camera.position); if (ray.y >= -1e-6) return null;
    const t = -camera.position.y / ray.y, x = camera.position.x + ray.x * t, y = camera.position.z + ray.z * t;
    return x >= -2 && x <= W + 2 && y >= -2 && y <= H + 0.8 ? { x, y } : null;
  }
  function toScreen(x, z, y = 1) { const [sx, sy] = look.project(x, y, z), r = canvas.getBoundingClientRect(); return { x: r.left + sx * r.width / width, y: r.top + sy * r.height / height }; }
  look.onStorm = x => { fx.beam({ from: [x, 13, -9 - Math.random() * 3], to: [x + (Math.random() - 0.5) * 4, 0.2, -4 - Math.random() * 4], color: '#dfe8ff', hdr: 3, width: 0.09, dur: 0.3 }); };

  // ---- Laden: alle Bildfolgen, die in diesem Kampf vorkommen können ------------------------------
  function namen(g) {
    const want = new Set(), done = new Set();
    const add = unit => {
      const u = UNITS[unit]; if (!u || done.has(unit)) return; done.add(unit); want.add(u.model || unit);
      for (const k of ['spawn', 'deathSpawn', 'morph', 'hatch', 'curse', 'hitSpawn']) if (u[k]) add(u[k].unit || u[k]);
      if (u.wreck) add(u.wreck);
    };
    for (const e of g.ents) if (!e.stub) add(e.type);
    for (const S of g.sides) for (const id of [...S.hand, S.next, ...S.queue]) {
      const c = CARDS[id]; if (!c) continue;
      if (c.type === 'spell') { for (const k of ['summon', 'summonOver', 'rollSpawn']) if (c[k]) add(c[k].unit); if (c.curse) add(c.curse.unit || c.curse); continue; }
      for (const [unit] of c.mix || [[c.unit]]) add(unit);
      if (RUNES[id]) { if (RUNES[id].unit) add(RUNES[id].unit); for (const [u] of RUNES[id].extra || []) add(u); }
      if (c.ability && c.ability.unit) add(c.ability.unit);
      if (S.forms && S.forms.has(id) && HERO_FORMS[id].ability.unit) add(HERO_FORMS[id].ability.unit);
    }
    if (g.takt) { if (g.takt.steine.length) want.add('furtstein'); if (g.takt.feld.some(F => F && F.id === 'ysolde')) add('kiesel'); }
    for (const u of g.vorrat || []) add(u);   // Wellen, Feldzug: was sonst noch auftreten kann
    return want;
  }
  const naechstesBild = () => new Promise(res => { const t = setTimeout(res, 80); requestAnimationFrame(() => { clearTimeout(t); res(); }); });
  // Handys und Tablets räumen eine App ab, die zu viel Speicher hält. So viel dürfen die Figuren eines Kampfs dort belegen: Ein gewöhnlicher Kampf
  // passt damit auf „Hoch“ in 0,75 (rund 150 MB), eine volle Nacht der Belagerung (bis 34 Figuren) nur kleiner.
  const HANDY = typeof matchMedia === 'function' && matchMedia('(pointer: coarse)').matches, FIGUREN_MB = 200;   // die Tafel der Teamfarben ist von Haus aus halb so breit und hoch
  async function prepare(g, onStep) {
    const want = namen(g), list = [...want], all = list.length * 2, lauf = ++ladung; releaseUnits(want);
    const px = renderer.domElement.width / 19.5;      // Bildpunkte je Feld auf diesem Gerät: danach richtet sich die Größe der Bildtafeln
    let scale = px >= 72 ? 1 : px >= 54 ? 0.75 : 0.5, mask = px >= 72 ? 1 : 0.5;
    if (HANDY && scale > 0.5) {
      const mp = await bildpunkte(list) * 4 / 1048576; if (lauf !== ladung) return;
      mask = 0.5; for (const s of [1, 0.75, 0.6, 0.5]) if (s <= scale) { if (mp * (s * s + mask * mask / 4) <= FIGUREN_MB || s === 0.5) { scale = s; break; } }
    }
    setTexMode({ scale, mask, mips: px < 30 }); for (const id of [...insts.keys()]) weg(id, false); steine.reset(); releaseUnits(want, scale);   // was in einer anderen Größe daliegt, kommt neu – nichts auf dem Feld darf es noch halten
    let n = 0, k = 0; const step = () => { if (onStep) onStep(++n, all); };
    // Vier Spuren: So liegen höchstens vier Figuren zugleich entpackt im Speicher (alle auf einmal wären mehrere hundert MB). Jede kommt sofort auf die Grafikkarte.
    const spur = async () => {
      while (k < list.length && lauf === ladung) {
        const nm = list[k++], d = await loadUnit(nm).catch(() => { ohne.set(nm, NIE); return null; }); step();
        if (d && !d.up) { uploadUnit(renderer, d); await naechstesBild(); } step();
      }
    };
    return Promise.all([wieder, spur(), spur(), spur(), spur()]);
  }
  let ladung = 0;   // zählt die Ladevorgänge: Ein neuer Kampf beendet das Laden des alten
  // Figuren ohne Bild: seit wann sie fehlen, NIE = nicht ladbar (ohne Netz und nie geladen). anzeige.js zeichnet dafür Scheiben in der Farbe der Seite
  const NIE = -1e9, ohne = new Map(); opt.ohne = ohne;

  // ---- Figuren auf dem Feld ----------------------------------------------------------------------
  const insts = new Map(), projs = new Map(), seen = new Set();
  const vorratVon = e => (e.cardId && e.souls && CARDS[e.cardId].ability && CARDS[e.cardId].ability.souls ? [e.souls, CARDS[e.cardId].ability.souls, '#a9c78e'] : e.formId === 'hammerschmied' && !e.abilityUsed ? [Math.min(3, Math.floor((e.pan || 0) / 22)), 3, GOLD] : null);
  function neu(e, model) {
    const i = bauten.hat(model) ? bauten.make(e) : sprites.make(getUnit(model), e.side, e.id);
    if (i.sprite && e.air) sprites.setFlier(i, flyH(model));
    i.airNow = !!e.air; i.vorrat = vorratVon;
    if ((e.hero || e.fuehrer) && !i.bau) i.ring = fx.marker({ width: 0.07, dash: 5, y: 0.035 });
    return i;
  }
  function weg(id, tod) {
    const i = insts.get(id); insts.delete(id);
    if (i.ring) i.ring.drop(); if (i.status) i.status.drop(); if (i.strahl) { world.remove(i.strahl); i.strahl.material.dispose(); }
    if (!tod) { if (i.bau) bauten.remove(i); else sprites.remove(i); }
    else if (i.bau) bauten.kill(i, i.turm); else sprites.kill(i);
  }
  const STATUS = { ward: '#e8dcc0', ice: '#cfe6f4', stun: '#e8d27a', root: '#6f8a4a', curse: '#8a58c0', slow: '#7fa8c4', haste: '#d8622a' };
  function status(e, i, time) {
    const k = e.wardT > 0 ? 'ward' : e.iceT > 0 ? 'ice' : e.stunT > 0 ? 'stun' : e.rootT > 0 ? 'root' : e.curseT > 0 || e.ampT > 0 ? 'curse' : e.slowT > 0 ? 'slow' : e.hasteT > 0 ? 'haste' : '';
    if (!k) { if (i.status) i.status.hide(); return; }
    if (!i.status) i.status = fx.marker({ width: 0.12, y: 0.04 });
    i.status.set(e._x, e._y, e.r * 1.45, STATUS[k], 1.1, 0.55 + 0.15 * Math.sin(time * 7));
    i.stT = (i.stT || 0) - 1;
    if (k === 'stun' && i.stT <= 0) { i.stT = 9; fx.sheet('funke', { x: e._x, y: (e.air ? 1.6 : 0) + 0.9, z: e._y, r: 0.42, dur: 0.24, color: '#e4ecff', hdr: 1.9, add: 0.9, rot: Math.random() * 6 }); }
    if (k === 'root' && i.stT <= 0) { i.stT = 14; fx.burst({ x: e._x, y: 0.15, z: e._y, n: 1, cell: CELL.shard, add: 0, color: '#4d5a30', size: [0.06, 0.1], life: [0.4, 0.6], up: [0.4, 1], speed: [0.2, 0.6], gravity: -4, spin: [2, 6], spread: e.r }); }
  }
  // Brennstrahl (Höllendrache, Flammenturm): steht, solange das Ziel getroffen wird, und wird sichtbar heißer
  const beamGeo = new THREE.CylinderGeometry(1, 1, 1, 6, 1, true).rotateX(Math.PI / 2), va = new THREE.Vector3(), vb = new THREE.Vector3();
  function strahl(e, i, g, time) {
    const t = e.inRange && e.targetId && e.deployT <= 0 && !(e.stunT > 0) ? g.byId.get(e.targetId) : null;
    if (!t) { if (i.strahl) i.strahl.visible = false; return; }
    if (!i.strahl) { i.strahl = new THREE.Mesh(beamGeo, new THREE.MeshBasicMaterial({ transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending })); i.strahl.renderOrder = 5100; world.add(i.strahl); }
    const hot = e.rampT >= e.d.ramp[1][0] ? 2 : e.rampT >= e.d.ramp[0][0] ? 1 : 0, b = i.strahl;
    va.set(e._x, e.air ? flyH(i.model) + 0.35 : i.bau ? bauten.muendung(i.model) : 1.2, e._y); vb.set(t._x ?? t.x, t.air ? 1.6 : t.kind === 'tower' ? 1.4 : 0.6, t._y ?? t.y);
    const w = [0.035, 0.07, 0.12][hot] * (1 + Math.sin(time * 40) * 0.18); b.visible = true; b.position.lerpVectors(va, vb, 0.5); b.lookAt(vb); b.scale.set(w, w, va.distanceTo(vb)); b.material.color.set(['#ff9a3a', '#ffb347', '#fff0c8'][hot]).multiplyScalar([1.4, 2, 3][hot]);
    if (Math.random() < 0.25 + hot * 0.25) fx.burst({ x: vb.x, y: vb.y, z: vb.z, n: 1, cell: CELL.spark, color: '#ffe0a0', color2: '#c0380a', hdr: 2.6, size: [0.06, 0.14], life: [0.2, 0.4], speed: [1, 3], up: [0.5, 2.5], gravity: -9 });
    if (hot) { const k = Math.random(); fx.burst({ x: va.x + (vb.x - va.x) * k, y: va.y + (vb.y - va.y) * k, z: va.z + (vb.z - va.z) * k, n: 1, cell: CELL.glow, color: '#ff8a2a', color2: '#7a1a04', hdr: 1.6, size: 0.2 + hot * 0.08, size2: 0.04, life: 0.16 }); }
  }
  // Helden, Feldherr und Runenformen: ruhiger Ring am Boden, einzelne aufsteigende Funken
  function zeichen(e, i, dt, time) {
    if (i.ring) i.ring.set(e._x, e._y, Math.max(0.6, e.r) * 1.5, e.fuehrer ? '#e8d6a8' : GOLD, 1.1, 0.55), i.ring.spin(time * 0.5);
    if (!e.hero && !e.rune) return;
    i.markT = (i.markT || 0) - dt; if (i.markT > 0 || e.deployT > 0) return; i.markT = 0.3 + Math.random() * 0.2;
    const a = Math.random() * 6.28, d = Math.max(0.5, e.r) * (0.4 + Math.random() * 0.8);
    fx.burst({ x: e._x + Math.cos(a) * d, y: 0.1, z: e._y + Math.sin(a) * d, n: 1, cell: CELL.glow, color: e.rune ? RUNE : GOLD, hdr: 1.9, size: [0.06, 0.11], size2: 0.01, life: [0.6, 1.0], up: [0.8, 1.5], drag: 0.6 });
  }
  // Runensteine an der Furt (sim.js: g.steine) – siehe steine.js
  const steine = createSteine({ look, fx, sprites });

  const tuerme = [];   // eigene Türme der Belagerung (Fackelschein in look.js)
  const eigeneTuerme = g => { tuerme.length = 0; for (const e of g.ents) if (e.kind === 'tower' && e.side === 0 && e.hp > 0) tuerme.push(e); return tuerme; };
  function draw(g, a, ui, now) {
    const steht = !!(ui && ui.paused);   // Pause: Effekte stehen mit den Regeln still, sonst liefen Giftwolken und Warnkreise ab, die danach noch wirken
    const roh = Math.min(0.1, last ? (now - last) / 1000 : 0), dt = steht ? 0 : actors.zeit(roh), time = now / 1000; last = now; lastG = g; look.setWetter(g.wetter, !!g.lager); if (g.lager) look.setFeuer(eigeneTuerme(g));
    for (const e of g.ents) {
      if (e.stub) continue;
      if (e.imNebel) { if (insts.has(e.id)) weg(e.id, false); continue; }   // Nebel: ungesehen, bis jemand nah genug ist
      e._x = e.ox + (e.x - e.ox) * a; e._y = e.oy + (e.y - e.oy) * a;
      const model = e.model || e.type; let i = insts.get(e.id);
      if (!getUnit(model)) { if (i) weg(e.id, false); if (!ohne.has(model)) { ohne.set(model, now); loadUnit(model).catch(() => ohne.set(model, NIE)); } continue; }
      if (i && i.model !== model) { weg(e.id, false); i = null; }   // verwandelt
      if (!i) { i = neu(e, model); i.turm = e.kind === 'tower'; insts.set(e.id, i); }
      if (i.bau) bauten.update(e, i, g, dt, time);
      else { if (i.airNow !== !!e.air) { i.airNow = !!e.air; sprites.setFlier(i, e.air ? flyH(model) : 0); } sprites.update(e, i, g, dt, time); }
      zeichen(e, i, dt, time); if (steht) continue;   // was je Bild Teilchen wirft, wartet das Ende der Pause ab
      status(e, i, time); if (e.d.ramp && !e.d.rampMelee) strahl(e, i, g, time);
    }
    for (const id of insts.keys()) if (!g.byId.has(id)) weg(id, true);
    sprites.stepDead(dt); bauten.step(dt);
    seen.clear();
    for (const p of g.projs) { seen.add(p); let o = projs.get(p); if (!o) { o = geschosse.make(p, g.byId.get(p.srcId)); projs.set(p, o); } geschosse.update(p, o, a); }
    for (const [p, o] of projs) if (!seen.has(p)) { geschosse.remove(o); projs.delete(p); }
    if (steine) steine.update(g, dt, time);
    const label = auswahl.update(g, ui, roh, time);
    actors.frame(dt * opt.fxRate, time, opt.shake, steht ? roh : undefined); look.render(time);
    anzeige.draw(g, insts, dt, time, opt, label);
  }
  function reset() {
    for (const id of [...insts.keys()]) weg(id, false);
    for (const o of projs.values()) geschosse.remove(o); projs.clear();
    sprites.clearDead(); bauten.clear(); auswahl.reset(); actors.reset(); if (steine) steine.reset(); ohne.clear(); arena = -1;   // arena: fehlte der Boden, versucht es der nächste Kampf noch einmal
  }
  // Grafik-Einstellungen: Auflösung, Wackeln, Blut
  function setOptions(o) {
    opt.shake = o.shake !== false; if (o.fxRate != null) opt.fxRate = o.fxRate; if (o.bars != null) opt.bars = o.bars; if (o.blut != null) actors.setBlut(!!o.blut);
    look.setQuality({ maxDpr: o.quality === 'niedrig' ? 1.5 : o.quality === 'mittel' ? 2 : 3, samples: 0 });
  }
  return { ready, look, fx, sprites, bauten, insts, resize, reset, draw, toField, toScreen, prepare, setOptions, figuren: namen, fehlend: () => [...ohne.values()].filter(t => t === NIE).length,
    onEvent: ev => actors.onEvent(ev, lastG, projs), shake: actors.shake, setPlain: v => { opt.plain = !!v; }, onGrafik: fn => { grafik = fn; }, setInset: (t, b) => look.setInset(t, b),
    figureNames: () => unitIndex(), warmFigures: onStep => unitIndex().then(list => warmUnits(list, { force: true, pause: 20, onStep })),   // alle Bildfolgen für den Betrieb ohne Netz laden
    info: () => ({ calls: renderer.info.render.calls, triangles: renderer.info.render.triangles }) };
}
