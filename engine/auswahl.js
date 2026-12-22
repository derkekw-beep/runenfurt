// Was beim Setzen einer Karte zu sehen ist: gesperrter Boden abgedunkelt mit feinem Rand, die Figuren selbst als
// durchscheinende Vorschau an ihrem Platz, Wirkungskreis und Reichweite.
import { THREE, W, H, CARDS, UNITS, TEAM, deployPlan, deployTiles, cardCost, flyH } from './deps.js';
import { getUnit } from './sprites.js';

export function createAuswahl(look, fx, sprites) {
  const { world } = look;
  // ---- Gesperrte Kacheln: dunkle Fläche mit weichem Rand (aus der Kachelkarte der Spielregeln) ----
  const daten = new Uint8Array((W + 2) * (H + 2)), karte = new THREE.DataTexture(daten, W + 2, H + 2, THREE.RedFormat); karte.minFilter = karte.magFilter = THREE.LinearFilter; karte.unpackAlignment = 1; karte.needsUpdate = true;
  const mat = new THREE.ShaderMaterial({
    uniforms: { map: { value: karte }, uT: { value: 0 }, uA: { value: 0 }, uZ: { value: 0 } },
    vertexShader: 'varying vec2 vP; void main(){ vP = position.xz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform sampler2D map; uniform float uT, uA, uZ; varying vec2 vP;
      void main(){ vec2 p = vP + vec2(${(W / 2).toFixed(1)}, ${(H / 2).toFixed(1)}), uv = (p + 1.0) / vec2(${(W + 2).toFixed(1)}, ${(H + 2).toFixed(1)});
        float m = texture2D(map, uv).r, zu = 1.0 - smoothstep(0.42, 0.58, m), rand = 1.0 - smoothstep(0.0, 0.10, abs(m - 0.5));
        float schraff = smoothstep(0.42, 0.5, abs(fract((p.x + p.y) * 0.9) - 0.5));
        vec3 c = mix(vec3(0.05, 0.02, 0.018), vec3(0.42, 0.07, 0.05), schraff * 0.35); float a = zu * (0.46 + schraff * 0.10);
        vec2 q = abs(fract(p) - 0.5); float netz = smoothstep(0.47, 0.5, max(q.x, q.y)) * (1.0 - zu) * 0.10;
        c = mix(c, vec3(0.92, 0.82, 0.62), max(rand, netz / 0.12 * 0.9)); a = max(a, max(rand * (0.55 + 0.15 * sin(uT * 3.0)), netz));
        gl_FragColor = vec4(c, a * uA * uZ); }`,
    transparent: true, depthTest: false, depthWrite: false });
  const flaeche = new THREE.Mesh(new THREE.PlaneGeometry(W, H).rotateX(-Math.PI / 2), mat); flaeche.position.set(W / 2, 0.03, H / 2); flaeche.renderOrder = 30; flaeche.frustumCulled = false; flaeche.visible = false; world.add(flaeche);
  let key = '', tiles = null, sicht = 0;
  function male(t) {
    daten.fill(0); for (let r = 0; r < H; r++) for (let c = 0; c < W; c++) if (t[r * W + c]) daten[(r + 1) * (W + 2) + c + 1] = 255;
    karte.needsUpdate = true;
  }
  // ---- Ringe und Kacheln ----
  const kreis = fx.marker({ width: 0.05, fill: 0.22, y: 0.05 }), weite = fx.marker({ width: 0.02, dash: 40, y: 0.05 }), plaetze = [];
  const platz = i => { while (plaetze.length <= i) plaetze.push(fx.marker({ width: 0.16, y: 0.045 })); return plaetze[i]; };
  const feld = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0.35, depthTest: false, depthWrite: false })); feld.renderOrder = 31; feld.visible = false; world.add(feld);
  // ---- Vorschau der Figuren ----
  let geister = [], gKey = '';
  const raeum = () => { for (const g of geister) if (g) { if (g.oben) sprites.remove(g.oben); sprites.remove(g); } geister = []; };   // auch die Besatzung oben auf einem Gebäude
  function geist(list, time, ok) {
    const k = list.map(s => s.unit).join();
    if (k !== gKey) { raeum(); gKey = k; }
    list.forEach((s, i) => {
      const u = UNITS[s.unit], def = getUnit(u.model || s.unit); if (!def) return;
      let g = geister[i]; if (!g) { g = geister[i] = sprites.tafel(def, 0); if (def.info.bau && def.info.bau.oben) { g.oben = sprites.tafel(def, 0); sprites.setFrame(g.oben, def.info.bau.oben.base + (def.info.bau.oben.dirs > 1 ? def.info.bau.oben.dirs / 2 : 0) * def.info.bau.oben.per); } sprites.setFrame(g, def.info.bau ? 0 : sprites.frameOf(def.info, def.info.dirs / 2, 'idle', 0)); }
      for (const t of g.oben ? [g, g.oben] : [g]) { t.mesh.position.set(s.x, u.air ? flyH(def.name) : 0, s.y); t.mesh.renderOrder = 2500 + Math.round(s.y * 24) + (t === g ? 0 : 1); t.u.uAlpha.value = 0.62 + 0.06 * Math.sin(time * 4); t.u.uTint.value.set(ok ? '#ffffff' : '#ff8a78'); }
    });
  }
  function leer() { raeum(); gKey = ''; kreis.hide(); weite.hide(); feld.visible = false; for (const p of plaetze) p.hide(); }

  // Liefert die Beschriftung { text, x, z, ok } oder null
  function update(g, ui, dt, time) {
    const S = g.sides[0], sel = ui && ui.sel != null ? S.hand[ui.sel] : null;
    if (sel) {
      const k = `${sel}|${Math.floor(g.time * 5)}|${g.ents.length}`;   // höchstens fünfmal je Sekunde neu rechnen
      if (k !== key) { key = k; tiles = deployTiles(g, 0, sel); male(tiles); }
    }
    const card = sel ? (CARDS[sel].mirror && S.last ? CARDS[S.last] : CARDS[sel]) : null, truppe = card && (card.ownSide || (card.type !== 'spell' && !card.anywhere));
    sicht += ((sel ? 1 : 0) - sicht) * Math.min(1, dt * 14); flaeche.visible = sicht > 0.02; mat.uniforms.uA.value = sicht; mat.uniforms.uT.value = time; if (sel) mat.uniforms.uZ.value = truppe ? 1 : 0.55;
    const plan = sel && ui.ghost ? deployPlan(g, 0, sel, ui.ghost.x, ui.ghost.y) : null;
    if (!plan) { if (geister.length || gKey || kreis.mesh.visible || feld.visible || (plaetze[0] && plaetze[0].mesh.visible)) leer(); return null; }
    const ok = S.kraft >= cardCost(g, 0, sel) && plan.ok !== false, farbe = ok ? TEAM[0].light : '#e0604a';
    let top = plan.y - 0.9, n = 0;
    if (plan.kind === 'spell') { const r = Math.max(0.9, plan.radius || (card.roll ? card.roll.w / 2 : 0)); kreis.set(plan.x, plan.y, r, farbe, 1.1, 0.9); top = plan.y - r; feld.visible = false; }
    else {
      kreis.hide();
      if (plan.tiles) { const t = plan.tiles; feld.visible = true; feld.material.color.set(farbe); feld.material.opacity = 0.22; feld.position.set(t.x0 + t.w / 2, 0.04, t.y0 + t.h / 2); feld.scale.set(t.w, 1, t.h); top = t.y0; } else feld.visible = false;
      for (const s of plan.spots) { if (!plan.tiles || plan.kind !== 'building') platz(n++).set(s.x, s.y, Math.max(0.3, s.r * 1.15), farbe, 1, 0.75); top = Math.min(top, s.y - s.r - 1.2); }
      geist(plan.spots, time, ok);
    }
    for (let i = n; i < plaetze.length; i++) plaetze[i].hide();
    const lead = plan.spots[0] && UNITS[plan.spots[0].unit];
    if (lead && lead.range >= 2) { weite.mesh.material.uniforms.uW.value = Math.min(0.02, 0.1 / (lead.range + lead.r)); weite.set(plan.x, plan.y, lead.range + lead.r, '#efe0bc', 0.8, 0.45); weite.spin(time * 0.1); } else weite.hide();
    return { text: CARDS[sel].mirror ? `${CARDS[sel].name}: ${card.name}` : card.name, x: plan.x, z: top - 0.2, ok };
  }
  function reset() { leer(); sicht = 0; flaeche.visible = false; key = ''; }
  return { update, reset };
}
