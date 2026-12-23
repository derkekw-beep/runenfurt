// Effekt-Bausteine: Teilchen (ein Zeichenaufruf für alle), Bodenringe und -scheiben, Brandflecken, Strahlen,
// Trümmer, zeitversetzte Schritte. Rezepte (registry.js) setzen daraus Treffer, Zauber und Einschläge zusammen.
// Farben dürfen heller als Weiß sein (hdr): solche Stellen leuchten in der Nachbearbeitung nach.
// Dazu Bildfolgen (sheet) aus kleinen Strömungssimulationen – ein Sammelbild, zwei Zeichenaufrufe. Gebaut in werkstatt/effekte.py:
//   stehend: explosion, knall (Erde statt Rauch), rauch, qualm (Säule), staub (Kranz), flamme, brand (Bodenfeuer), gift (Bodennebel), wirbel,
//            magie, eis, wurzel, treffer, hieb, funke, blitz (vom Himmel), bogen (Funke zwischen zwei Punkten), saeule, heil, glanz
//   liegend: welle (Druckwelle aus Staub), riss, kreis (Runenkreis), reif, glut (glimmender Boden), schlund
//   weiß gerechnet und mit color gefärbt: rauch, qualm, staub, welle, gift, wirbel, magie, kreis, saeule, heil; die übrigen tragen ihre Farbe selbst.
import { THREE, ASSETS } from './deps.js';
import { anchor } from './halten.js';

const TAU = Math.PI * 2;
// Zellen des Teilchenbilds (assets/fx/teilchen.webp): weiches Glühen, Funke (fliegt der Länge nach), Glutstück, Rauchballen, Staubring, Stein- oder
// Holzbrocken mit Licht- und Schattenseite, Staubwolke, Aschefetzen. Die alten Namen star und diamond meinen Glutstück und Asche.
export const CELL = { glow: 0, spark: 1, star: 2, ember: 2, smoke: 3, ring: 4, shard: 5, dust: 6, diamond: 7, ash: 7 };
const MAX = 1800;

// Notbehelf, bis teilchen.webp geladen ist (oder wenn es fehlt): weiche Flecken in jeder Zelle
function particleAtlas() {
  const S = 32, cv = document.createElement('canvas'); cv.width = S * 4; cv.height = S * 2;
  const c = cv.getContext('2d');
  for (let i = 0; i < 8; i++) { const x = (i % 4) * S + S / 2, y = Math.floor(i / 4) * S + S / 2, hart = i === 2 || i === 5 || i === 7, g = c.createRadialGradient(x, y, 0, x, y, S * 0.44);
    g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(hart ? 0.6 : 0.35, `rgba(255,255,255,${hart ? 0.9 : 0.5})`); g.addColorStop(hart ? 0.7 : 1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(x - S / 2, y - S / 2, S, S); }
  const t = new THREE.CanvasTexture(cv); t.premultiplyAlpha = true; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter;
  return t;
}
const PITCH_COS = Math.cos(58 * Math.PI / 180), PITCH_SIN = Math.sin(58 * Math.PI / 180);   // Blickwinkel der Kamera (engine/look.js)

const tmp = new THREE.Color();
// Farbe als linearer Dreier, mal Helligkeit (hdr > 1 leuchtet)
export function rgb(hex, hdr = 1) { tmp.set(hex); return [tmp.r * hdr, tmp.g * hdr, tmp.b * hdr]; }
const rand = (a, b) => a + Math.random() * (b - a);
const pick = v => (Array.isArray(v) ? rand(v[0], v[1]) : v);

export function createFx(look) {
  const { world } = look;
  // ---- Teilchen ----
  const P = { n: 0, x: new Float32Array(MAX * 3), v: new Float32Array(MAX * 3), age: new Float32Array(MAX), life: new Float32Array(MAX), s0: new Float32Array(MAX), s1: new Float32Array(MAX),
    rot: new Float32Array(MAX), vr: new Float32Array(MAX), c0: new Float32Array(MAX * 3), c1: new Float32Array(MAX * 3), al: new Float32Array(MAX), add: new Float32Array(MAX), cell: new Float32Array(MAX),
    fest: new Uint8Array(MAX), g: new Float32Array(MAX), drag: new Float32Array(MAX), fade: new Float32Array(MAX), floor: new Float32Array(MAX) };
  const geo = new THREE.InstancedBufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute([-0.5, -0.5, 0, 0.5, -0.5, 0, -0.5, 0.5, 0, 0.5, 0.5, 0], 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 1, 1], 2));
  geo.setIndex([0, 1, 2, 2, 1, 3]);
  const iPos = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 3), 3), iSR = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4), iCol = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4);
  for (const a of [iPos, iSR, iCol]) a.setUsage(THREE.DynamicDrawUsage);
  geo.setAttribute('iPos', iPos); geo.setAttribute('iSR', iSR); geo.setAttribute('iCol', iCol);
  geo.instanceCount = 0;
  // Nur hochladen, was gezeichnet wird: Der ganze Vorrat wären je Bild 80 KB, auch ohne ein einziges Teilchen
  const hoch = (a, n) => { a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true; };
  const DREIER = ['x', 'v', 'c0', 'c1'], EINER = ['age', 'life', 's0', 's1', 'rot', 'vr', 'fest', 'al', 'add', 'cell', 'g', 'drag', 'fade', 'floor'];
  const pMat = new THREE.ShaderMaterial({
    uniforms: { map: { value: particleAtlas() } },
    vertexShader: `attribute vec3 iPos; attribute vec4 iSR; attribute vec4 iCol; varying vec2 vUv; varying vec4 vCol; varying float vAdd;
      void main(){ float cell = floor(iSR.z); vAdd = fract(iSR.z) * 2.0; vCol = iCol;
        vUv = (uv + vec2(mod(cell, 4.0), 1.0 - floor(cell / 4.0))) / vec2(4.0, 2.0);
        float c = cos(iSR.y), s = sin(iSR.y); vec2 p = vec2(position.x * c - position.y * s, position.x * s + position.y * c) * iSR.x;
        vec4 mv = viewMatrix * vec4(iPos, 1.0); mv.xy += p; gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform sampler2D map; varying vec2 vUv; varying vec4 vCol; varying float vAdd;
      void main(){ vec4 t = texture2D(map, vUv); float a = t.a * vCol.a; if (a < 0.003) discard;
        vec3 g = t.rgb / t.a; gl_FragColor = vec4(vCol.rgb * g * g * a, a * (1.0 - vAdd)); }`,   // das Bild liegt vormultipliziert vor; seine Helligkeit ist die Licht- und Schattenseite
    transparent: true, premultipliedAlpha: true, depthTest: false, depthWrite: false,
  });
  const pMesh = new THREE.Mesh(geo, pMat); pMesh.frustumCulled = false; pMesh.renderOrder = 6000; world.add(pMesh);

  // o: { x, y, z, n, cell, add (0..1), color, color2, hdr, alpha, size, size2 (Endgröße), life, speed, up, spread (Startkreis), gravity, drag, spin, fade, dir: [x,y,z] + cone, floor }
  function burst(o) {
    const n = o.n || 1, c0 = rgb(o.color || '#ffffff', o.hdr || 1), c1 = o.color2 ? rgb(o.color2, o.hdr2 || o.hdr || 1) : c0;
    for (let k = 0; k < n && P.n < MAX; k++) {
      const i = P.n++, a = Math.random() * TAU, sp = pick(o.speed || 0), r = Math.sqrt(Math.random()) * (o.spread || 0);
      let dx = Math.cos(a), dz = Math.sin(a), dy = 0;
      if (o.dir) { const cone = o.cone ?? 0.3; dx = o.dir[0] + (Math.random() - 0.5) * cone; dy = o.dir[1] + (Math.random() - 0.5) * cone; dz = o.dir[2] + (Math.random() - 0.5) * cone; }
      P.x[i * 3] = o.x + Math.cos(a) * r; P.x[i * 3 + 1] = (o.y || 0) + (o.jitterY ? Math.random() * o.jitterY : 0); P.x[i * 3 + 2] = o.z + Math.sin(a) * r;
      P.v[i * 3] = dx * sp; P.v[i * 3 + 1] = dy * sp + pick(o.up || 0); P.v[i * 3 + 2] = dz * sp;
      P.age[i] = 0; P.life[i] = pick(o.life || 0.5); P.s0[i] = pick(o.size || 0.2); P.s1[i] = o.size2 != null ? pick(o.size2) : P.s0[i] * 0.2;
      P.fest[i] = o.rot != null || o.cell !== CELL.spark ? 1 : 0; P.rot[i] = o.rot != null ? o.rot : Math.random() * TAU; P.vr[i] = pick(o.spin || 0) * (Math.random() < 0.5 ? -1 : 1);
      P.c0.set(c0, i * 3); P.c1.set(c1, i * 3); P.al[i] = o.alpha ?? 1; P.add[i] = o.add ?? 1; P.cell[i] = o.cell ?? 0;
      P.g[i] = o.gravity || 0; P.drag[i] = o.drag || 0; P.fade[i] = o.fade || 1; P.floor[i] = o.floor ? 1 : 0;
    }
  }
  function stepParticles(dt) {
    let i = 0;
    while (i < P.n) {
      P.age[i] += dt;
      if (P.age[i] >= P.life[i]) {   // letztes Teilchen an diese Stelle holen
        const j = --P.n;
        if (i !== j) { for (const k of DREIER) P[k].copyWithin(i * 3, j * 3, j * 3 + 3); for (const k of EINER) P[k][i] = P[k][j]; }
        continue;
      }
      const d = Math.exp(-P.drag[i] * dt);
      P.v[i * 3] *= d; P.v[i * 3 + 1] = P.v[i * 3 + 1] * d + P.g[i] * dt; P.v[i * 3 + 2] *= d;
      P.x[i * 3] += P.v[i * 3] * dt; P.x[i * 3 + 1] += P.v[i * 3 + 1] * dt; P.x[i * 3 + 2] += P.v[i * 3 + 2] * dt;
      if (P.floor[i] && P.x[i * 3 + 1] < 0.05) { P.x[i * 3 + 1] = 0.05; P.v[i * 3 + 1] *= -0.4; P.v[i * 3] *= 0.6; P.v[i * 3 + 2] *= 0.6; }
      P.rot[i] += P.vr[i] * dt;
      if (!P.fest[i]) { const sx = P.v[i * 3], sy = P.v[i * 3 + 1] * PITCH_COS - P.v[i * 3 + 2] * PITCH_SIN; if (sx * sx + sy * sy > 0.04) P.rot[i] = Math.atan2(-sx, sy); }   // Funken fliegen der Länge nach
      const t = P.age[i] / P.life[i], a = P.al[i] * Math.pow(1 - t, P.fade[i]) * Math.min(1, t * 14);
      iPos.array[i * 3] = P.x[i * 3]; iPos.array[i * 3 + 1] = P.x[i * 3 + 1]; iPos.array[i * 3 + 2] = P.x[i * 3 + 2];
      iSR.array[i * 4] = P.s0[i] + (P.s1[i] - P.s0[i]) * t; iSR.array[i * 4 + 1] = P.rot[i]; iSR.array[i * 4 + 2] = P.cell[i] + Math.min(0.499, P.add[i] * 0.499);
      iCol.array[i * 4] = P.c0[i * 3] + (P.c1[i * 3] - P.c0[i * 3]) * t; iCol.array[i * 4 + 1] = P.c0[i * 3 + 1] + (P.c1[i * 3 + 1] - P.c0[i * 3 + 1]) * t; iCol.array[i * 4 + 2] = P.c0[i * 3 + 2] + (P.c1[i * 3 + 2] - P.c0[i * 3 + 2]) * t; iCol.array[i * 4 + 3] = a;
      i++;
    }
    geo.instanceCount = P.n; if (P.n) { hoch(iPos, P.n); hoch(iSR, P.n); hoch(iCol, P.n); }
  }

  // ---- Bildfolgen (assets/fx/fx.webp, Lage und Raster in fx.json; gebaut mit werkstatt/effekte.py) ----
  // Jede Folge ist ein Raster gleich großer Bilder; gezeichnet wird das aktuelle Bild, überblendet mit dem nächsten (wenige Bilder
  // wirken so flüssig). Stehende Folgen sind Tafeln zur Kamera, flache liegen auf dem Boden. glut (fx.json): so weit hebt der Shader volle Helligkeit über Weiß –
  // im selben Bild leuchtet dann das Feuer, während der Rauch daneben dunkel bleibt.
  // Weiße Folgen färbt color ein; add 1 = reines Leuchten, add 0 = deckend wie gemalt.
  const SMAX = 256, SHEETS = {};
  const blank = new THREE.DataTexture(new Uint8Array(4), 1, 1); blank.needsUpdate = true;
  const sMat = new THREE.ShaderMaterial({
    uniforms: { map: { value: blank }, uTex: { value: new THREE.Vector2(1, 1) } },
    vertexShader: `attribute vec3 iPos; attribute vec4 iA; attribute vec4 iB; attribute vec4 iC; attribute vec4 iD; attribute vec4 iCol; uniform vec2 uTex;
      varying vec2 vA; varying vec2 vB; varying float vBl; varying float vAdd; varying float vGlut; varying vec4 vCol;
      vec2 cellUv(float k, vec2 q){ vec2 px = iB.xy + vec2(mod(k, iB.z), floor(k / iB.z)) * iC.xy + q * iD.xy; return vec2(px.x * uTex.x, 1.0 - px.y * uTex.y); }
      void main(){ float lie = step(1.5, iB.w); vAdd = iB.w - lie * 2.0; vCol = iCol; vBl = fract(iC.z); vGlut = iC.w;
        vec2 q = clamp(vec2(uv.x, 1.0 - uv.y), vec2(0.5) / iD.xy, vec2(1.0) - vec2(0.5) / iD.xy);
        vA = cellUv(iA.w, q); vB = cellUv(floor(iC.z), q);
        vec2 p = (uv - vec2(iD.z, iD.w)) * iA.xy; float c = cos(iA.z), s = sin(iA.z); p = vec2(p.x * c - p.y * s, p.x * s + p.y * c);
        vec4 mv = viewMatrix * vec4(iPos + lie * vec3(p.x, 0.0, -p.y), 1.0); mv.xy += (1.0 - lie) * p;
        gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform sampler2D map; varying vec2 vA; varying vec2 vB; varying float vBl; varying float vAdd; varying float vGlut; varying vec4 vCol;
      void main(){ vec4 c = mix(texture2D(map, vA), texture2D(map, vB), vBl); float a = c.a * vCol.a; if (a < 0.004) discard;
        vec3 lin = pow(c.rgb / max(c.a, 0.0001), vec3(2.2)); float h = max(lin.r, max(lin.g, lin.b));      // das Bild liegt vormultipliziert in sRGB vor
        gl_FragColor = vec4(lin * (1.0 + vGlut * h * h) * vCol.rgb * a, a * (1.0 - vAdd)); }`,
    side: THREE.DoubleSide,   // gespiegelte Folgen (flip) zeigen ihre Rückseite
    transparent: true, premultipliedAlpha: true, depthTest: false, depthWrite: false,
  });
  function sheetLayer(order) {
    const g = new THREE.InstancedBufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 1, 0], 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 1, 1], 2));
    g.setIndex([0, 1, 2, 2, 1, 3]);
    const at = {};
    for (const [k, n] of [['iPos', 3], ['iA', 4], ['iB', 4], ['iC', 4], ['iD', 4], ['iCol', 4]]) { at[k] = new THREE.InstancedBufferAttribute(new Float32Array(SMAX * n), n); at[k].setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, at[k]); }
    g.instanceCount = 0;
    const m = new THREE.Mesh(g, sMat); m.frustumCulled = false; m.renderOrder = order; world.add(m);
    return { g, at, list: [] };
  }
  const sUp = sheetLayer(5990), sFlat = sheetLayer(22);
  const ladeBild = (name, farbraum) => new THREE.TextureLoader().loadAsync(`${ASSETS}fx/${name}`).then(t => { t.colorSpace = farbraum || THREE.NoColorSpace; t.premultiplyAlpha = true; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.needsUpdate = true;
    try { look.renderer.initTexture(t); } catch { /* dann lädt die Grafikkarte das Bild beim ersten Effekt */ }   // gleich hochladen: sonst stockt der erste Effekt des Kampfs
    return t; });
  let sheetsLoading = null;
  function loadSheets() {
    return sheetsLoading || (sheetsLoading = Promise.allSettled([
      Promise.all([fetch(`${ASSETS}fx/fx.json`).then(r => r.json()), ladeBild('fx.webp')]).then(([info, tex]) => { sMat.uniforms.map.value = tex; sMat.uniforms.uTex.value.set(1 / info.size[0], 1 / info.size[1]); Object.assign(SHEETS, info.sheets); }),
      ladeBild('teilchen.webp').then(t => { pMat.uniforms.map.value = t; }),
      ladeBild('boden.webp').then(t => { flecken = t; }),
    ]).then(l => l[0].status === 'fulfilled'));   // ohne Bildfolgen bleiben die Teilchen und Ringe
  }
  // o: { x, y, z, r (Maßstab: so viele Felder ist eine Einheit der Folge groß), dur, delay, color, hdr, alpha, add, rot, spin, grow (Größe am Ende),
  //      fadeIn, fadeOut (Sekunden), fps (Schleifen), vx, vy, vz (Drift), flip, flacker (0…1), hoch (Höhe je Breite, zieht das Bild in die Länge),
  //      halt (Sekunden: Folge läuft so lange vorwärts, bleibt am letzten Bild stehen und läuft zum Schluss zurück) }. Liefert das laufende Stück (x, y, z darf man nachführen, dead = true beendet es).
  function sheet(name, o) {
    const s = SHEETS[name]; if (!s) return null;
    const L = s.top ? sFlat : sUp; if (L.list.length >= SMAX) return null;
    const w = (o.r ?? 1) * s.units, loop = s.loop && s.n > 1;
    const it = { s, x: o.x, y: o.y ?? (s.top ? 0.05 : 0), z: o.z, w: w * (o.flip ? -1 : 1), h: w * s.ch / s.cw * (o.hoch ?? 1), glut: (o.glut ?? 1) * (s.glut || 0), flacker: o.flacker || 0, ph: Math.random() * 9, rot: o.rot || 0, spin: o.spin || 0, t: -(o.delay || 0), dur: o.dur || (s.n > 1 ? s.n / 26 : 1),
      loop, fps: o.fps || 16, f0: loop ? Math.random() * s.n : 0, c: rgb(o.color || '#ffffff', o.hdr || 1), alpha: o.alpha ?? 1, add: Math.min(0.999, o.add ?? 0), grow: o.grow ?? 1,
      halt: o.halt || 0, fin: o.fadeIn ?? 0, fout: o.fadeOut ?? (loop ? 0.25 : 0), vx: o.vx || 0, vy: o.vy || 0, vz: o.vz || 0, dead: false };
    L.list.push(it);
    return it;
  }
  function stepSheets(dt) {
    for (const L of [sUp, sFlat]) {
      const { list, at } = L;
      for (let i = list.length - 1; i >= 0; i--) { const it = list[i]; it.t += dt; if (it.dead || it.t >= it.dur) list.splice(i, 1); }
      if (L === sUp && list.length > 1) list.sort((a, b) => a.z - b.z);   // hinten zuerst
      let n = 0;
      for (const it of list) {
        if (it.t < 0) continue;
        const s = it.s, k = it.t / it.dur;
        let i0 = 0, i1 = 0, bl = 0;
        if (it.loop) { const f = (it.f0 + it.t * it.fps) % s.n; i0 = Math.floor(f); i1 = (i0 + 1) % s.n; bl = f - i0; }
        else if (s.n > 1) { const f = (it.halt ? Math.min(1, it.t / it.halt, (it.dur - it.t) / (it.halt * 1.5)) : k) * (s.n - 1); i0 = Math.floor(f); i1 = Math.min(s.n - 1, i0 + 1); bl = f - i0; }
        it.x += it.vx * dt; it.y += it.vy * dt; it.z += it.vz * dt; it.rot += it.spin * dt;
        let a = it.alpha; if (it.fin > 0) a *= Math.min(1, it.t / it.fin); if (it.fout > 0) a *= Math.min(1, (it.dur - it.t) / it.fout); if (it.flacker) a *= 1 - it.flacker * (0.5 + 0.28 * Math.sin(it.t * 13 + it.ph) + 0.22 * Math.sin(it.t * 31 + it.ph * 3));
        const g = 1 + (it.grow - 1) * (1 - (1 - k) * (1 - k)), j = n * 4;
        at.iPos.array[n * 3] = it.x; at.iPos.array[n * 3 + 1] = it.y; at.iPos.array[n * 3 + 2] = it.z;
        at.iA.array[j] = it.w * g; at.iA.array[j + 1] = it.h * g; at.iA.array[j + 2] = it.rot; at.iA.array[j + 3] = s.first + i0;
        at.iB.array[j] = s.x; at.iB.array[j + 1] = s.y; at.iB.array[j + 2] = s.cols; at.iB.array[j + 3] = (s.top ? 2 : 0) + it.add;
        at.iC.array[j] = s.step[0]; at.iC.array[j + 1] = s.step[1]; at.iC.array[j + 2] = s.first + i1 + Math.min(0.999, bl); at.iC.array[j + 3] = it.glut;
        at.iD.array[j] = s.cw; at.iD.array[j + 1] = s.ch; at.iD.array[j + 2] = s.ax; at.iD.array[j + 3] = s.ay;
        at.iCol.array[j] = it.c[0]; at.iCol.array[j + 1] = it.c[1]; at.iCol.array[j + 2] = it.c[2]; at.iCol.array[j + 3] = a;
        n++;
      }
      L.g.instanceCount = n;
      if (n) for (const k in at) hoch(at[k], n);
    }
  }

  // ---- Bodenringe und -scheiben (flach auf dem Boden) ----
  // Nichts davon ist ein sauberer Kreis: uRiss zerreißt Rand und Fläche mit Rauschen, wie Staub, Kreide oder Licht auf unebenem Grund.
  const flatGeo = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2);
  const ringMat = new THREE.ShaderMaterial({
    uniforms: { uCol: { value: new THREE.Vector3(1, 1, 1) }, uA: { value: 1 }, uW: { value: 0.12 }, uFill: { value: 0 }, uDash: { value: 0 }, uSpin: { value: 0 }, uBody: { value: 0 }, uRiss: { value: 0.4 }, uVoll: { value: 2 }, uSaat: { value: 0 }, uWeich: { value: 0 } },
    vertexShader: 'varying vec2 vP; void main(){ vP = position.xz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform vec3 uCol; uniform float uA, uW, uFill, uDash, uSpin, uBody, uRiss, uVoll, uSaat, uWeich; varying vec2 vP;
      float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), f.x), f.y); }
      void main(){ float d = length(vP); if (d > 1.0) discard; vec2 q = vP + uSaat;
        float n = vn(q * 5.0) * 0.6 + vn(q * 13.0) * 0.4, e = d + (n - 0.5) * 0.16 * uRiss, voll = 1.0 - smoothstep(uVoll - 0.03, uVoll + 0.01, e);
        float a1 = 1.0 - 0.04 * uRiss, a0 = max(0.96 - 0.05 * uRiss, a1 - 0.012 - uW * 1.6), i1 = min(1.0 - uW * 0.6, mix(a0, a1, 0.3)), i0 = min(1.0 - uW - 0.05 * uRiss, i1 - uW * 0.6 - 0.01);   // Außenkante a0–a1; die Innenkante liegt immer davor, sonst löschen sie sich bei dünnen Ringen gegenseitig aus. uW 0,001: nur Fläche, kein Ring
        float ring = uW < 0.004 ? 0.0 : smoothstep(i0, i1, e) * (1.0 - smoothstep(a0, a1, e)) * mix(1.0, smoothstep(0.18, 0.62, vn(q * 21.0) * 0.5 + n * 0.5), uRiss);
        if (uWeich > 0.5) { float b = (e - 1.0 + uW * 0.9) / (uW * 0.8); ring = exp(-b * b * 2.2) * (1.0 - smoothstep(0.9, 1.0, d)) * (0.35 + 0.9 * n); }   // weiches Band statt Linie
        if (uDash > 0.5) { float a = atan(vP.y, vP.x) + uSpin; ring *= smoothstep(0.35, 0.5, abs(fract(a * uDash / 6.2832) - 0.5) * 2.0 + 0.2); }
        float fill = uFill * (0.35 + 0.65 * d * d) * (1.0 - smoothstep(0.96 - 0.22 * uRiss, 1.0 - 0.04 * uRiss, e)) * mix(1.0, 0.55 + 0.9 * n, uRiss);
        if (uVoll < 1.5) fill = fill * voll + uFill * 1.1 * smoothstep(uVoll - 0.09, uVoll - 0.01, e) * voll;
        float a = min(1.0, max(ring, fill)) * uA;
        gl_FragColor = vec4(uCol * a, a * uBody); }`,   // uBody 0: leuchtet nur (Licht kommt dazu) · 1: deckt wie Farbe (kann den Boden auch abdunkeln) · uVoll: so weit ist die Fläche von der Mitte her gefüllt
    transparent: true, premultipliedAlpha: true, depthTest: false, depthWrite: false,
  });
  anchor(world, flatGeo, ringMat);   // der Ring-Shader bleibt übersetzt (engine/halten.js)
  const live = [];     // laufende Effekte: { t, d, update(k, dt), end() }
  const flats = [];
  function flat(o) {
    const m = new THREE.Mesh(flatGeo, ringMat.clone()); m.frustumCulled = false; m.renderOrder = 20;
    m.position.set(o.x, o.y ?? 0.04, o.z); m.material.uniforms.uSaat.value = Math.random() * 40; if (o.riss != null) m.material.uniforms.uRiss.value = o.riss; world.add(m); flats.push(m);
    return m;
  }
  const drop = m => { world.remove(m); m.material.dispose(); const i = flats.indexOf(m); if (i >= 0) flats.splice(i, 1); };
  // Zerrissener Ring, der sich ausbreitet und verblasst (Licht oder, mit body, Staub)
  function ring(o) {
    const m = flat({ riss: 1, ...o }), u = m.material.uniforms, c = rgb(o.color || '#ffffff', o.hdr || 1.5);
    u.uCol.value.set(c[0], c[1], c[2]); u.uW.value = Math.max(0.12, (o.width ?? 0.14) * 1.3); u.uWeich.value = 1; u.uBody.value = o.body || 0;
    const r0 = o.r0 ?? 0.2, r1 = o.r ?? 1;
    live.push({ t: -(o.delay || 0), d: o.dur || 0.4, update(k) { const e = 1 - (1 - k) * (1 - k); const r = r0 + (r1 - r0) * e; m.scale.set(r, 1, r); u.uA.value = 0.6 * (o.alpha ?? 1) * (1 - k) * (k < 0 ? 0 : 1); m.visible = k >= 0; }, end() { drop(m); } });
  }
  // Ankündigung eines Zaubers: der Boden verdunkelt sich, darauf ein dünner, leicht flackernder Runenkreis in der Farbe der Seite.
  // rune false: nur Schatten und ein dünner Rand (Flächen, die etwas anderes schon deutlich zeigt) · rand: Farbe von Kreis und Rand, wenn sie von der Fläche abweicht
  function zone(o) {
    const d = o.dur || 0.6, m = flat({ ...o, y: 0.03, riss: 0.5 }), u = m.material.uniforms, hell = Math.min(1.25, o.hdr || 1), saum = o.rand || o.color || '#ffffff', blend = Math.min(0.16, d * 0.3); m.renderOrder = 6;
    const c = rgb(o.color || '#ffffff', 0.10); u.uCol.value.set(c[0], c[1], c[2]); u.uBody.value = 1; u.uW.value = 0.001; u.uFill.value = o.fill ?? 0.34; m.scale.set(o.r, 1, o.r);
    if (o.rune !== false && SHEETS.kreis) sheet('kreis', { x: o.x, z: o.z, y: 0.045, r: o.r * 1.01, dur: d + 0.1, color: saum, hdr: hell, add: 0.55, alpha: o.alpha ?? 0.9, rot: Math.random() * TAU, spin: 0.12, flacker: 0.4, fadeIn: blend, fadeOut: 0.16 });
    else { const g = flat({ ...o, riss: 0.7 }), v = g.material.uniforms, q = rgb(saum, hell * 0.9); v.uCol.value.set(q[0], q[1], q[2]); v.uW.value = Math.max(0.025, 0.05 / o.r); g.scale.set(o.r, 1, o.r); live.push({ t: 0, d, update(k, dt, time) { v.uA.value = Math.min(1, k * 8, (1 - k) * 6) * (0.72 + 0.16 * Math.sin(time * 9)); }, end() { drop(g); } }); }
    live.push({ t: 0, d: d + 0.1, update(k) { u.uA.value = Math.min(1, k * d / blend, (1 - k) * 7); }, end() { drop(m); } });
  }
  // Warnkreis: Rand steht sofort, die Fläche füllt sich in dur Sekunden von der Mitte her bis an den Rand
  function warn(o) {
    const m = flat({ ...o, y: 0.035, riss: 0.35 }), g = flat({ ...o, y: 0.045, riss: 0.45 }), u = m.material.uniforms, v = g.material.uniforms, d = o.dur || 1, dunkel = rgb(o.color || '#c8401c', 0.55), hell = rgb(o.color || '#c8401c', o.hdr || 1.5);
    m.renderOrder = 6; u.uCol.value.set(...dunkel); u.uBody.value = 1; u.uW.value = 0.001; u.uFill.value = o.fill ?? 0.5; u.uVoll.value = 0; v.uCol.value.set(...hell); v.uW.value = Math.max(0.035, 0.09 / o.r); v.uFill.value = 0.05; m.scale.set(o.r, 1, o.r); g.scale.set(o.r, 1, o.r);
    live.push({ t: 0, d, update(k, dt, time) { const an = Math.min(1, k * d * 7); u.uVoll.value = Math.min(1.12, k * 1.12); u.uA.value = an; v.uA.value = an * (0.62 + 0.38 * k + (k > 0.7 ? 0.3 * Math.sin(time * 26) : 0.08 * Math.sin(time * 8))); }, end() { drop(m); drop(g); } });
  }
  // Pfütze: farbige Scheibe, die sich kurz ausbreitet und dann langsam verblasst (Tod einer Runenform: violett, eines Helden: gold).
  // Mit body: deckende Bodenfläche eines Zaubers (Gift, Schlund), hold = Anteil der Dauer, in dem sie voll steht; fill über 1 deckt auch die Mitte.
  function puddle(o) {
    const m = flat({ riss: 0.9, ...o, y: 0.03 }), u = m.material.uniforms, c = rgb(o.color || '#ffffff', o.hdr || 1.15);
    u.uCol.value.set(c[0], c[1], c[2]); u.uW.value = o.body ? 0.001 : 0.16; u.uFill.value = o.fill ?? 0.9; u.uBody.value = o.body ? 1 : 0; m.renderOrder = 6;
    live.push({ t: 0, d: o.dur || 2.8, update(k) { const g = Math.min(1, k * 10), r = (o.r || 0.9) * (0.3 + 0.7 * (1 - (1 - g) * (1 - g))); m.scale.set(r, 1, r * 0.9); const h = o.hold ?? 0.5; u.uA.value = (o.alpha ?? 0.8) * (k < h ? 1 : 1 - (k - h) / (1 - h)); }, end() { drop(m); } });
  }
  // Flecken, die den Boden abdunkeln und langsam verblassen: art 'russ' (Vorgabe) | 'erde' (aufgewühlt) | 'blut'
  let flecken = null;
  const FLECK = { russ: [0, 0.055, 0.045, 0.04], erde: [1, 0.24, 0.17, 0.11], blut: [2, 0.20, 0.018, 0.012] };
  const fleckNot = (() => { const cv = document.createElement('canvas'); cv.width = 96; cv.height = 32; const c = cv.getContext('2d'); c.fillStyle = '#fff'; c.fillRect(0, 0, 96, 32); for (let i = 0; i < 3; i++) { const g = c.createRadialGradient(i * 32 + 16, 16, 0, i * 32 + 16, 16, 15); g.addColorStop(0, 'rgba(0,0,0,.9)'); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(i * 32, 0, 32, 32); } return new THREE.CanvasTexture(cv); })();
  const fleckMat = new THREE.ShaderMaterial({ uniforms: { map: { value: fleckNot }, uK: { value: 1 }, uZelle: { value: 0 }, uFarbe: { value: new THREE.Vector3(0.10, 0.08, 0.07) } },
    vertexShader: 'uniform float uZelle; varying vec2 vUv; void main(){ vUv = vec2((clamp(uv.x, 0.01, 0.99) + uZelle) / 3.0, uv.y); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform sampler2D map; uniform float uK; uniform vec3 uFarbe; varying vec2 vUv; void main(){ float t = 1.0 - texture2D(map, vUv).r; gl_FragColor = vec4(mix(vec3(1.0), uFarbe, t * uK), 1.0); }',
    transparent: true, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.ZeroFactor, blendDst: THREE.SrcColorFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor });
  anchor(world, flatGeo, fleckMat);   // ein Vorbild für alle Flecken: sein Shader ist übersetzt, bevor der erste entsteht (engine/halten.js)
  let fleckN = 0;
  function decal(o) {
    if (fleckN > 26 && (o.dur || 6) < 12) return;      // im größten Gedränge fehlt ein Fleck niemandem
    const F = FLECK[o.blut ? 'blut' : o.art] || FLECK.russ, mat = fleckMat.clone(), u = mat.uniforms; u.map.value = flecken || fleckNot; u.uZelle.value = F[0]; u.uFarbe.value.set(F[1], F[2], F[3]); fleckN++;
    const m = new THREE.Mesh(flatGeo, mat); m.position.set(o.x, 0.02, o.z); m.scale.set(o.r, 1, o.r); m.rotation.y = Math.random() * TAU; m.renderOrder = 3; world.add(m);
    live.push({ t: 0, d: o.dur || 6, update(k) { u.uK.value = (o.strength ?? 0.8) * Math.min(1, k * 30) * (1 - k * k); }, end() { world.remove(m); mat.dispose(); fleckN--; } });
  }
  // Strahl zwischen zwei Punkten (leuchtender Streifen, verblasst). deckend: matter Strang (Ranken) – wächst schnell heraus, steht und schrumpft am Ende
  const beamGeo = new THREE.CylinderGeometry(1, 1, 1, 6).rotateX(Math.PI / 2);
  function beam(o) {
    const c = rgb(o.color || '#ffffff', o.hdr || 3), mat = new THREE.MeshBasicMaterial({ color: new THREE.Color(c[0], c[1], c[2]), transparent: true, depthTest: false, depthWrite: false, blending: o.deckend ? THREE.NormalBlending : THREE.AdditiveBlending });
    const m = new THREE.Mesh(beamGeo, mat), a = new THREE.Vector3(...o.from), b = new THREE.Vector3(...o.to);
    m.position.copy(a).add(b).multiplyScalar(0.5); m.lookAt(b); const w = o.width || 0.08; m.scale.set(w, w, a.distanceTo(b)); m.renderOrder = 5500; world.add(m);
    live.push({ t: 0, d: o.dur || 0.25, update(k) { mat.opacity = o.deckend ? 1 : 1 - k; const s = o.deckend ? w * Math.max(0.001, Math.min(1, k * 14, (1 - k) * 5)) : w * (1 - k * 0.6); m.scale.x = m.scale.y = s; }, end() { world.remove(m); mat.dispose(); } });
  }
  // Überspringende Entladung zwischen zwei Punkten im Raum (Bildfolge 'bogen', auf die Strecke gezogen)
  function bogen(o) {
    const [ax, ay, az] = o.from, [bx, by, bz] = o.to, dx = bx - ax, dy = (by - ay) * PITCH_COS - (bz - az) * PITCH_SIN, l = Math.max(0.3, Math.hypot(dx, dy));
    return sheet('bogen', { x: ax, y: ay, z: az, r: l / 4, hoch: Math.max(0.5, Math.min(2.4, 3.2 / l)) * (o.width || 1), rot: Math.atan2(dy, dx), dur: o.dur || 0.26, color: o.color, hdr: o.hdr || 1.3, add: 0.9, delay: o.delay });
  }
  // Blitz vom Himmel: Bildfolge, Lichtschein am Boden, Brandstelle
  function blitz(o) {
    const c = o.color || '#ffffff';
    sheet('blitz', { x: o.x, y: 0.05, z: o.z, r: o.r || 1, dur: o.dur || 0.34, color: c, hdr: 0.8, add: 0.9, flip: Math.random() < 0.5, delay: o.delay });
    after(o.delay || 0, () => { burst({ x: o.x, y: 0.25, z: o.z, n: 1, cell: CELL.glow, color: c, color2: '#5a78c8', hdr: 1.5, alpha: 0.8, size: 2.6 * (o.r || 1), size2: 1.2, life: 0.2 }); if (o.fleck !== false) decal({ x: o.x, z: o.z, r: 0.6 * (o.r || 1), dur: 6, strength: 0.7 }); });
  }
  // Trümmer: Brocken und Splitter, die im Bogen davonfliegen, aufschlagen und liegen bleiben, bis sie verblassen
  function debris(o) {
    const n = o.n || 8, k = o.power || 1, g = o.size || 1;
    burst({ x: o.x, y: 0.5, jitterY: 1.4, z: o.z, n, cell: CELL.shard, add: 0, color: o.color || '#8b8376', color2: o.color2 || '#5a5449', size: [0.16 * g, 0.42 * g], size2: 0.14 * g, life: [1.3, 2.6], speed: [1.0 * k, 4.2 * k], up: [3, 8 * k], gravity: -19, spin: [3, 9], floor: true, spread: 0.5, fade: 0.35 });
    burst({ x: o.x, y: 0.4, jitterY: 1.2, z: o.z, n: n * 2, cell: CELL.shard, add: 0, color: o.color || '#8b8376', color2: '#4a453c', size: [0.05 * g, 0.12 * g], size2: 0.05 * g, life: [0.8, 1.6], speed: [1.5 * k, 5.5 * k], up: [2, 7 * k], gravity: -17, spin: [5, 14], floor: true, spread: 0.5, fade: 0.4 });
  }
  // ---- Einzelbilder aus dem Geschossbild (geschosse.js meldet es nach dem Laden mit bilder(T) an) ----
  let BILD = null;
  const tafelGeo = new THREE.PlaneGeometry(1, 1);
  const tafelMat = new THREE.ShaderMaterial({ uniforms: { map: { value: blank }, uRect: { value: new THREE.Vector4(0, 0, 1, 1) }, uGr: { value: new THREE.Vector4(1, 1, 0, 1) }, uTint: { value: new THREE.Color(1, 1, 1) } },
    vertexShader: `uniform vec4 uRect, uGr; varying vec2 vUv; void main(){ vUv = uRect.xy + uv * uRect.zw; vec2 p = position.xy * uGr.xy; float c = cos(uGr.z), s = sin(uGr.z);
      gl_Position = projectionMatrix * (modelViewMatrix * vec4(0.0, 0.0, 0.0, 1.0) + vec4(p.x * c - p.y * s, p.x * s + p.y * c, 0.0, 0.0)); }`,
    fragmentShader: 'uniform sampler2D map; uniform vec3 uTint; uniform vec4 uGr; varying vec2 vUv; void main(){ vec4 c = texture2D(map, vUv) * uGr.w; if (c.a < 0.01) discard; gl_FragColor = vec4(c.rgb * uTint, c.a); }',
    transparent: true, premultipliedAlpha: true, depthTest: false, depthWrite: false });
  anchor(world, tafelGeo, tafelMat);
  const bilder = T => { BILD = T; };
  function tafel(name, k = 1, order = 5600) {
    const c = BILD && BILD.info.teile[name]; if (!c) return null;
    const mat = tafelMat.clone(), u = mat.uniforms, m = new THREE.Mesh(tafelGeo, mat), [W, H] = BILD.info.size; u.map.value = BILD.tex; if (look.lightTint) u.uTint.value.copy(look.lightTint); u.uGr.value.set(c.w * k / BILD.info.ppu, c.h * k / BILD.info.ppu, 0, 1); m.frustumCulled = false; m.renderOrder = order; world.add(m);
    const t = { m, c, u, b: c.w * k / BILD.info.ppu, zeig(i) { u.uRect.value.set((c.x + (((i % c.n) + c.n) % c.n) * c.w) / W, 1 - (c.y + c.h) / H, c.w / W, c.h / H); }, weg() { world.remove(m); mat.dispose(); } };
    t.zeig(0); return t;
  }
  // Etwas fällt vom Himmel oder fliegt im Bogen und schlägt nach dur Sekunden ein.
  // o: { bild (Name im Geschossbild) oder feuer: true (Feuerball) oder make() (eigenes Objekt), k (Maßstab), from, to, dur, arc (Bogenhöhe; ohne: beschleunigter Fall), spin, schatten (Größe, 0 = keiner), trail(ort, dt), done }
  function fall(o) {
    const T = o.bild ? tafel(o.bild, o.k || 1) : null, eigen = o.make ? o.make() : null, kopf = o.feuer ? sheet('flamme', { x: o.from[0], y: o.from[1], z: o.from[2], r: 1.55 * (o.k || 1), dur: o.dur, fps: 22, hdr: 1.25, add: 0.35, hoch: 1.25, fadeOut: 0.01 }) : null, p = new THREE.Vector3(), alt = new THREE.Vector3(...o.from);
    if (eigen) { eigen.renderOrder = 5600; world.add(eigen); }
    const gr = o.schatten ?? (T ? T.b * 0.42 : 0.5) , sch = gr ? flat({ x: o.to[0], z: o.to[2], y: 0.03, riss: 0.3 }) : null; let acc = 0, weg = Math.random() * 6;
    if (sch) { const u = sch.material.uniforms; u.uCol.value.set(0, 0, 0); u.uBody.value = 1; u.uFill.value = 1; u.uW.value = 0.001; u.uA.value = 0; sch.renderOrder = 7; }
    const { from, to } = o;
    live.push({ t: 0, d: o.dur, update(k, dt) {
      const e = o.arc != null ? k : k * k; p.set(from[0] + (to[0] - from[0]) * e, from[1] + (to[1] - from[1]) * e + (o.arc || 0) * 4 * k * (1 - k), from[2] + (to[2] - from[2]) * e);
      const step = p.distanceTo(alt); weg += dt * (o.spin ?? 9);
      if (T) { T.m.position.copy(p); if (T.c.art === 'roll' || T.c.art === 'walze') T.zeig(Math.floor(weg * 1.6)); else if (T.c.art === 'dreh') T.u.uGr.value.z = -weg; else if (step > 1e-3) T.u.uGr.value.z = Math.atan2((p.y - alt.y) * PITCH_COS - (p.z - alt.z) * PITCH_SIN, p.x - alt.x); }
      if (eigen) { eigen.position.copy(p); eigen.rotation.z += dt * 7; eigen.rotation.x += dt * 4; }
      if (kopf) { const sx = p.x - alt.x, sy = (p.y - alt.y) * PITCH_COS - (p.z - alt.z) * PITCH_SIN; kopf.x = p.x; kopf.y = p.y; kopf.z = p.z; if (step > 1e-3) kopf.rot = Math.atan2(sx, -sy); }   // die Flamme weht entgegen der Flugrichtung
      if (o.feuer) { acc += step; const s = o.k || 1; for (let i = 0; acc > 0.34 && i < 6; i++) { acc -= 0.34; const f = Math.min(1, acc / Math.max(step, 1e-3)), x = p.x + (alt.x - p.x) * f, y = p.y + (alt.y - p.y) * f, z = p.z + (alt.z - p.z) * f;
        burst({ x, y, z, n: 1, cell: CELL.glow, color: '#ffb04a', color2: '#9a2204', hdr: 1.9, size: [0.85 * s, 1.15 * s], size2: 0.2, life: [0.16, 0.26], spread: 0.08 }); burst({ x, y, z, n: 1, cell: CELL.smoke, add: 0, color: '#4a3a30', color2: '#2c2825', alpha: 0.5, size: [0.4 * s, 0.6 * s], size2: [1.1 * s, 1.6 * s], life: [0.5, 0.9], up: [0.1, 0.5], spin: [0.2, 1] });
        if (i % 2 === 0) burst({ x, y, z, n: 1, cell: CELL.spark, color: '#ffd890', color2: '#c03a06', hdr: 2.4, size: [0.14, 0.3], life: [0.25, 0.5], speed: [0.6, 1.8], gravity: -4 }); } }
      if (sch) { const h = Math.max(0, p.y), q = gr * (1 + h * 0.10); sch.position.x = p.x + h * 0.12; sch.position.z = p.z - h * 0.08; sch.scale.set(q, 1, q); sch.material.uniforms.uA.value = 0.55 / (1 + h * 0.22); }
      if (o.trail) o.trail(p, dt); alt.copy(p); },
      end() { if (T) T.weg(); if (eigen) world.remove(eigen); if (sch) drop(sch); if (kopf) kopf.dead = true; if (o.done) o.done(); } });
  }
  // Schwere Stücke (Balken, Quader, Bretter), die im Bogen davonfliegen, aufschlagen, liegen bleiben und verblassen. Jedes ist ein eigener Zeichenaufruf: nur für Bauten.
  function wurf(o) {
    for (let i = 0; i < (o.n || 3); i++) {
      const T = tafel(Array.isArray(o.bild) ? o.bild[i % o.bild.length] : o.bild, (o.k || 1) * rand(0.75, 1.15), 1000 + Math.round(o.z * 24) + 3); if (!T) return;
      const a = o.winkel != null ? o.winkel + rand(-0.5, 0.5) : (i / (o.n || 3) + Math.random() * 0.25) * TAU, v = rand(1.2, 3.2) * (o.power || 1), vr = rand(-9, 9); let x = o.x + Math.cos(a) * 0.4, z = o.z + Math.sin(a) * 0.3, y = o.y ?? rand(0.6, 1.8), vy = rand(4, 7.5) * Math.sqrt(o.power || 1), rot = rand(0, TAU), liegt = false, f = rand(0, 8); const d = o.dur || 7;
      live.push({ t: -(o.delay || 0), d, update(k, dt) { if (k < 0) { T.u.uGr.value.w = 0; return; }
        if (!liegt) { vy -= 17 * dt; y += vy * dt; x += Math.cos(a) * v * dt; z += Math.sin(a) * v * dt; rot += vr * dt; f += dt * 14; if (y < 0.12 && vy < 0) { y = 0.12; if (vy < -3.5) { vy *= -0.28; burst({ x, y: 0.1, z, n: 2, cell: CELL.dust, add: 0, color: '#a0917a', alpha: 0.5, size: [0.3, 0.45], size2: [0.8, 1.1], life: [0.35, 0.6], up: [0.2, 0.6] }); } else { liegt = true; rot = Math.round(rot / Math.PI) * Math.PI + rand(-0.5, 0.5); } } }
        T.m.position.set(x, y, z); T.u.uGr.value.z = T.c.art === 'dreh' || T.c.art === 'ziel' ? rot : 0; if (T.c.n > 1) T.zeig(Math.floor(f)); T.u.uGr.value.w = Math.min(1, (1 - k) * 5); }, end() { T.weg(); } });
    }
  }
  // Pfeil, der im Boden steckt: die Spitze (vorn, vk = Anteil) bleibt verborgen, der Schaft steht schräg und verblasst am Ende
  function steckt(o) {
    const T = tafel(o.bild || 'pfeil', o.k || 1, 1000 + Math.round(o.z * 24)); if (!T) return; const vk = o.vk ?? 0.3, l = T.b * (1 - vk), w = o.rot ?? -1.2 + rand(-0.22, 0.22), a = -Math.sin(w) * l * 0.5;
    T.u.uRect.value.z *= 1 - vk; T.u.uGr.value.x = l; T.u.uGr.value.z = w; T.m.position.set(o.x - Math.cos(w) * l * 0.5, a / PITCH_COS, o.z);
    live.push({ t: 0, d: o.dur || 2.4, update(k) { T.u.uGr.value.w = Math.min(1, (1 - k) * 4); T.u.uGr.value.z = w + (k < 0.12 ? Math.sin(k * 260) * 0.09 * (1 - k / 0.12) : 0); }, end() { T.weg(); } });
  }
  // Kette zwischen zwei Punkten (Haken des Kerkermeisters)
  function kette(o) {
    const [ax, ay, az] = o.from, [bx, by, bz] = o.to, dx = bx - ax, dy = (by - ay) * PITCH_COS - (bz - az) * PITCH_SIN, l = Math.hypot(dx, dy), n = Math.max(1, Math.min(9, Math.round(l / 0.9))), rot = Math.atan2(dy, dx), l0 = [];
    for (let i = 0; i < n; i++) { const T = tafel('kette', 1, 5200); if (!T) break; const k = (i + 0.5) / n; T.m.position.set(ax + (bx - ax) * k, ay + (by - ay) * k, az + (bz - az) * k); T.u.uGr.value.x = l / n * 1.02; T.u.uGr.value.z = rot; l0.push(T); }
    const H = tafel('haken', 1.2, 5201); if (H) { H.m.position.set(bx, by, bz); H.u.uGr.value.z = rot; l0.push(H); }
    live.push({ t: 0, d: o.dur || 0.4, update(k) { for (const T of l0) T.u.uGr.value.w = Math.min(1, (1 - k) * 3); }, end() { for (const T of l0) T.weg(); } });
  }
  // Dauerhafte Bodenmarke (Auswahl beim Setzen einer Karte): bleibt, bis sie versteckt wird
  function marker(o = {}) {
    const m = flat({ x: 0, z: 0, y: o.y ?? 0.05, riss: o.riss ?? 0.35 }), u = m.material.uniforms; m.visible = false;
    u.uW.value = o.width ?? 0.1; u.uFill.value = o.fill ?? 0; u.uDash.value = o.dash ?? 0;
    return { mesh: m, set(x, z, r, color, hdr = 1.2, a = 1) { m.visible = true; m.position.x = x; m.position.z = z; m.scale.set(r, 1, r); const c = rgb(color, hdr); u.uCol.value.set(c[0], c[1], c[2]); u.uA.value = a; }, spin(t) { u.uSpin.value = t; }, hide() { m.visible = false; }, drop() { drop(m); } };
  }
  const after = (delay, fn) => live.push({ t: -delay, d: 0.0001, update() {}, end: fn });

  function update(dt, time) {
    for (let i = live.length - 1; i >= 0; i--) {
      const f = live[i]; f.t += dt;
      if (f.t >= f.d) { f.update(1, dt, time); f.end(); live.splice(i, 1); } else f.update(f.t < 0 ? -1 : f.t / f.d, dt, time);
    }
    stepParticles(dt); stepSheets(dt);
  }
  function clear() { for (const f of live) f.end(); live.length = 0; P.n = 0; geo.instanceCount = 0; sUp.list.length = sFlat.list.length = 0; }

  return { burst, ring, zone, warn, puddle, decal, beam, bogen, blitz, debris, fall, wurf, steckt, kette, after, marker, sheet, bilder, loadSheets, sheets: SHEETS, update, clear, count: () => P.n, sheetCount: () => sUp.list.length + sFlat.list.length, CELL };
}
