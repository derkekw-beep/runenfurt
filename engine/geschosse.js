// Geschosse: gerenderte Einzelbilder (assets/fx/geschosse.webp, gebaut in werkstatt/effekte) als Tafeln.
//   art 'ziel'  liegt in der Flugrichtung auf dem Bild (Pfeil, Bolzen, Speer)     · 'dreh'  wirbelt in der Bildebene (Axt, Messer)
//   art 'roll'  Folge von n Bildern, taumelt (Stein, Kugel, Fass)                 · 'walze' rollt quer zur Bahn über den Boden, Breite aus den Spielregeln
//   kind 'orb'  braucht kein Bild: Zauberlicht aus Teilchen · 'fan' Fächer aus Glutkernen
import { THREE, UNITS, TEAM, ASSETS, RUNE, RUNE_TIEF, flyH } from './deps.js';
import { CELL } from './fx.js';
import { anchor } from './halten.js';
import { figScale, getUnit, SCALE } from './sprites.js';
import { PROJECTILES } from './registry.js';

const STANDARD = { arrow: 'pfeil', rock: 'stein', blade: 'messer', log: 'walze' };
const VERT = `uniform vec4 uRect; uniform vec4 uGr; varying vec2 vUv;
  void main(){ vec2 q = position.xy - 0.5; vUv = uRect.xy + position.xy * uRect.zw; vec2 p = q * uGr.xy; float c = cos(uGr.z), s = sin(uGr.z);
    gl_Position = projectionMatrix * (modelViewMatrix * vec4(0.0, 0.0, 0.0, 1.0) + vec4(p.x * c - p.y * s, p.x * s + p.y * c, 0.0, 0.0)); }`;
const FRAG = `uniform sampler2D map; uniform vec3 uTint; uniform vec4 uLeucht; varying vec2 vUv;
  void main(){ vec4 c = texture2D(map, vUv); if (c.a < 0.01) discard; gl_FragColor = vec4(c.rgb * uTint + uLeucht.rgb * uLeucht.a * c.a, c.a); }`;

export function createGeschosse(look, fx, bauten) {
  let T = null; const geo = new THREE.PlaneGeometry(1, 1); geo.translate(0.5, 0.5, 0);
  const leer = new THREE.DataTexture(new Uint8Array(4), 1, 1); leer.needsUpdate = true;
  const baseMat = new THREE.ShaderMaterial({ uniforms: { map: { value: leer }, uRect: { value: new THREE.Vector4(0, 0, 1, 1) }, uGr: { value: new THREE.Vector4(1, 1, 0, 0) }, uTint: { value: new THREE.Color(1, 1, 1) }, uLeucht: { value: new THREE.Vector4(0, 0, 0, 0) } },
    vertexShader: VERT, fragmentShader: FRAG, transparent: true, premultipliedAlpha: true, depthTest: false, depthWrite: false });
  anchor(look.world, geo, baseMat);
  const blobMat = new THREE.MeshBasicMaterial({ color: '#000000', transparent: true, opacity: 0.32, depthTest: false, depthWrite: false }), blobGeo = new THREE.CircleGeometry(1, 14).rotateX(-Math.PI / 2);
  async function load() {
    try {
      const [info, tex] = await Promise.all([fetch(`${ASSETS}fx/geschosse.json`).then(r => r.json()), new THREE.TextureLoader().loadAsync(`${ASSETS}fx/geschosse.webp`)]);
      tex.colorSpace = THREE.SRGBColorSpace; tex.premultiplyAlpha = true; tex.generateMipmaps = true; tex.minFilter = THREE.LinearMipmapLinearFilter; tex.needsUpdate = true;
      try { look.renderer.initTexture(tex); } catch { /* lädt beim ersten Geschoss */ }
      T = { info, tex }; fx.bilder(T);   // dieselben Bilder nimmt fx.js für Fallendes und Trümmer
    } catch { /* ohne Bilder bleiben die Leuchtspuren */ }
  }
  const def = p => (Object.hasOwn(PROJECTILES, p.from) && !!p.line === !!PROJECTILES[p.from].line ? PROJECTILES[p.from] : p.line ? { kind: 'log', y0: 0.4 } : PROJECTILES._);
  function hoehe(p, d, luft) {
    if (d.y0 != null && !(UNITS[p.from] || {}).tower) { const m = (UNITS[p.from] && UNITS[p.from].model) || p.from, u = getUnit(m); return u && u.info.bau ? bauten.muendung(m) : d.y0 * (p.line ? 1 : figScale(m)); }
    const m = (UNITS[p.from] && UNITS[p.from].model) || p.from, u = getUnit(m);
    return (luft ? flyH(m) : 0) + (u ? (u.info.bau ? bauten.muendung(m) : u.info.h * 0.62) : 1.1 * SCALE);
  }
  // schuetze: die Einheit, von der es kommt (oder nichts) – ein Flieger schießt aus seiner Flughöhe
  function make(p, schuetze) {
    const d = def(p), name = d.bild || STANDARD[d.kind], c = T && name ? T.info.teile[name] : null, m = new THREE.Group(), y0 = hoehe(p, d, !p.line && schuetze && schuetze.air); m.renderOrder = 5200;
    const sx = p.sx ?? p.ox, sy = p.sy ?? p.oy;   // Splitter und Walzen kennen keinen Schützen: sie beginnen, wo sie entstehen
    const o = { m, d, c, y0, d0: Math.max(0.01, Math.hypot(p.tx - sx, p.ty - sy)), acc: 0, last: new THREE.Vector3(sx, y0, sy), rot: Math.random() * 6.28, weg: 0, tafel: null, blob: null };
    if (c) {
      const mat = baseMat.clone(), u = mat.uniforms; u.map.value = T.tex; u.uTint.value.copy(look.lightTint);
      const k = (d.k || d.scale || 1) / T.info.ppu; let b = c.w * k, h = c.h * k;
      if (c.art === 'walze') { const f = (p.w || 2) / b; b *= f; h *= Math.max(0.85, Math.min(1.25, f)) * (d.k || 1); }
      u.uGr.value.set(b, h, 0, 0); if (d.leucht) { const q = new THREE.Color(d.leucht); u.uLeucht.value.set(q.r, q.g, q.b, d.staerke || 1.2); }
      o.tafel = new THREE.Mesh(geo, mat); o.tafel.frustumCulled = false; o.tafel.renderOrder = c.art === 'walze' ? 1000 + Math.round(p.y * 24) : 5200; o.hb = h; m.add(o.tafel); bild(o, 0);
    }
    if (d.kind === 'fan') { o.kerne = []; for (let i = 0; i < 5; i++) o.kerne.push((i / 4 - 0.5) * (p.w || 1.5)); }
    if (!p.line) { o.blob = new THREE.Mesh(blobGeo, blobMat); o.blob.renderOrder = 7; o.blob.scale.setScalar(Math.max(0.09, Math.min(0.4, (o.hb || 0.2) * 0.45))); look.world.add(o.blob); }
    look.world.add(m);
    return o;
  }
  function bild(o, i) { const [W, H] = T.info.size, c = o.c, u = o.tafel.material.uniforms.uRect.value; u.set((c.x + (i % c.n) * c.w) / W, 1 - (c.y + c.h) / H, c.w / W, c.h / H); }
  const pv = new THREE.Vector3();
  function update(p, o, a) {
    const x = p.ox + (p.x - p.ox) * a, z = p.oy + (p.y - p.oy) * a, d = o.d;
    if (p.line) pv.set(x, o.y0, z);
    else { const left = Math.hypot(p.tx - x, p.ty - z), u = Math.min(1, left / o.d0), ty = p.air ? 1.6 : 0.6; pv.set(x, ty + (o.y0 - ty) * u + Math.sin(u * Math.PI) * (d.arc || 0), z); }
    const step = pv.distanceTo(o.last); o.weg += step;
    if (o.tafel) {
      const u = o.tafel.material.uniforms.uGr.value, art = o.c.art;
      if (art === 'ziel') { if (step > 1e-4) { const A = look.project(o.last.x, o.last.y, o.last.z), ax = A[0], ay = A[1], Bp = look.project(pv.x, pv.y, pv.z); u.z = Math.atan2(ay - Bp[1], Bp[0] - ax); } }
      else if (art === 'dreh') { o.rot -= step * (d.spin || 3.4); u.z = o.rot; }
      else if (art === 'roll') bild(o, Math.floor(o.weg * (d.spin || 3.2)) % o.c.n);
      else if (art === 'walze') { const vor = p.vy < 0; bild(o, (vor ? Math.floor(o.weg * 5) : 1e6 - Math.floor(o.weg * 5)) % o.c.n); o.tafel.renderOrder = 1000 + Math.round(z * 24); }
    }
    o.m.position.copy(pv);
    if (o.blob) o.blob.position.set(x + pv.y * 0.12, 0.03, z - pv.y * 0.08);
    o.acc += step;
    const ex = o.last.x, ey = o.last.y, ez = o.last.z; o.last.copy(pv);
    const stufe = p.line ? 0.24 : 0.17;
    while (o.acc > stufe) {
      o.acc -= stufe; const k = step > 0 ? Math.min(1, o.acc / step) : 0, X = pv.x + (ex - pv.x) * k, Y = pv.y + (ey - pv.y) * k, Z = pv.z + (ez - pv.z) * k;
      spur(p, d, X, Y, Z, o);
      if (p.rune) fx.burst({ x: X, y: Y, z: Z, n: 1, cell: CELL.glow, color: RUNE, color2: RUNE_TIEF, hdr: 1.8, size: 0.26, size2: 0.03, life: [0.18, 0.28], spread: 0.04 });
    }
  }
  function spur(p, d, x, y, z, o) {
    const t = d.trail;
    if (t === 'dust' || t === 'staub') { const w = (p.w || 0.6) * 0.5, q = (Math.random() - 0.5) * 2 * w; fx.burst({ x: x + (Math.abs(p.vy || 1) > Math.abs(p.vx || 0) ? q : 0), y: 0.1, z: z + (Math.abs(p.vy || 1) > Math.abs(p.vx || 0) ? 0 : q), n: 1, cell: CELL.dust, add: 0, color: '#8d8068', alpha: 0.42, size: [0.28, 0.42], size2: [0.7, 1.05], life: [0.35, 0.6], up: [0.2, 0.6], drag: 1 }); }
    else if (t === 'smoke' || t === 'rauch') fx.burst({ x, y, z, n: 1, cell: CELL.smoke, add: 0, color: '#5a5651', color2: '#8a857d', alpha: 0.38, size: [0.14, 0.2], size2: [0.4, 0.55], life: [0.35, 0.55], spread: 0.03, spin: [0.2, 1] });
    else if (t === 'fuse' || t === 'glut') { fx.burst({ x, y, z, n: 1, cell: CELL.spark, color: '#ffe0a0', color2: '#d0480a', hdr: 2.4, size: [0.05, 0.11], life: [0.15, 0.32], speed: [0.2, 0.9], up: [0.1, 0.9], gravity: -3 }); if (Math.random() < 0.6) fx.burst({ x, y, z, n: 1, cell: CELL.smoke, add: 0, color: '#4a4540', alpha: 0.3, size: 0.14, size2: 0.4, life: [0.3, 0.5] }); }
    else if (t === 'feuer') { fx.burst({ x, y, z, n: 1, cell: CELL.glow, color: '#ffc46a', color2: '#b02c06', hdr: 2.4, size: [0.3, 0.42], size2: 0.06, life: [0.2, 0.34], spread: 0.05, up: [0, 0.5] }); if (Math.random() < 0.5) fx.burst({ x, y, z, n: 1, cell: CELL.smoke, add: 0, color: '#3a3430', alpha: 0.35, size: 0.2, size2: 0.55, life: [0.4, 0.7], up: [0.2, 0.6] }); }
    else if (d.kind === 'fan') for (const q of o.kerne) fx.burst({ x: x + q, y, z, n: 1, cell: CELL.glow, color: d.color, color2: d.glow || d.color, hdr: 2.2, size: 0.26, size2: 0.03, life: 0.18 });
    else if (d.kind === 'orb' || (!o.tafel && d.kind !== 'arrow')) {
      const c = d.color === 'team' ? TEAM[p.side].light : d.color || '#ffe0b0', c2 = d.color === 'team' ? TEAM[p.side].main : d.glow || c;
      fx.burst({ x, y, z, n: 1, cell: CELL.glow, color: c, color2: c2, hdr: 2.2, size: (d.size || 0.16) * 3, size2: 0.05, life: [0.16, 0.26], spread: 0.03 });
      if (Math.random() < 0.35) fx.burst({ x, y, z, n: 1, cell: CELL.spark, color: c, color2: c2, hdr: 2, size: [0.04, 0.08], life: [0.2, 0.4], speed: [0.2, 0.8], drag: 2 });
    } else if (d.leucht) fx.burst({ x, y, z, n: 1, cell: CELL.glow, color: d.leucht, hdr: 1.8, size: 0.3, size2: 0.04, life: [0.16, 0.26] });
    else fx.burst({ x, y, z, n: 1, cell: CELL.glow, add: 0.3, color: '#cfc8ba', hdr: 1, alpha: 0.22, size: 0.09, size2: 0.02, life: 0.12 });
  }
  function remove(o) { look.world.remove(o.m); if (o.tafel) o.tafel.material.dispose(); if (o.blob) look.world.remove(o.blob); }
  return { load, make, update, remove, def };
}
