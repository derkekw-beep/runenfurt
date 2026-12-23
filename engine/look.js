// Bildschicht der Engine: Zeichner, Kamera, Arena (ein in Blender gerendertes Bodenbild samt Wald, Mauern und Brücken, darüber
// bewegtes Wasser und Schwebeteilchen) und die Nachbearbeitung (Leuchten heller Stellen, Farbabstimmung, Randabdunklung).
// Alle Figuren, Türme und Böden sind fertig beleuchtet gerendert: in der Szene gibt es kein Licht und keine Schattenkarten.
import { THREE, W, H, MAIN_Y, OUTER_Y, ASSETS } from './deps.js';
import { ARENEN, WETTER, NACHT } from './arenen.js';
import { pinPrograms } from './halten.js';

export const PITCH = 58 * Math.PI / 180;     // steil von oben, mit langer Brennweite: das Feld füllt die Breite fast ohne Verzerrung
export const SUN = new THREE.Vector3(-9, 16, 7).normalize();          // Richtung zum Licht – dieselbe wie in werkstatt/kit/bild.py und arena.py
// Bodenbild: 28 Felder breit, 2608 Bildpunkte hoch bei 64 je Feld, unter 58° gesehen (werkstatt/kit/arena.py)
const BODEN_B = 28, BODEN_H = 2608 / 64 / Math.sin(PITCH);
const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';

export function createLook(canvas, opt = {}) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, depth: false, powerPreference: 'high-performance' });   // ohne Tiefenpuffer: gezeichnet wird streng der Reihe nach, kein Material prüft oder schreibt Tiefe; auf dem Handy spart das rund 20 MB
  renderer.autoClear = false; renderer.info.autoReset = false;
  const hdr = renderer.extensions.has('EXT_color_buffer_float') || renderer.extensions.has('EXT_color_buffer_half_float');
  const scene = new THREE.Scene();
  const world = new THREE.Group(); scene.add(world);
  const bg = new THREE.Color('#0c0d0a');
  const camera = new THREE.PerspectiveCamera(13, 1, 4, 700);
  const q = { maxDpr: opt.maxDpr ?? 3, samples: opt.samples ?? 4 };
  let width = 300, height = 400, dpr = 1, ratioAsked = 1;

  // ---- Nachbearbeitung -------------------------------------------------------------------------
  const tri = new THREE.BufferGeometry();
  tri.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
  tri.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2));
  const quad = new THREE.Mesh(tri, null); quad.frustumCulled = false;
  const qScene = new THREE.Scene(); qScene.add(quad); const qCam = new THREE.Camera();
  const type = hdr ? THREE.HalfFloatType : THREE.UnsignedByteType;
  let rtScene = null; const chain = []; const LEVELS = 5;
  const mk = (fs, uniforms, extra = {}) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms, depthTest: false, depthWrite: false, ...extra });
  const matPre = mk(`uniform sampler2D tSrc; uniform float uThr; varying vec2 vUv;
    void main(){ vec3 c = texture2D(tSrc, vUv).rgb; float l = max(c.r, max(c.g, c.b)); if (!(l >= 0.0 && l < 1000.0)) { c = vec3(0.0); l = 0.0; }   // ungültige Werte würden sich sonst über das ganze Bild ausbreiten
      float k = max(0.0, l - uThr); k = k * k / (k + 0.25);
      gl_FragColor = vec4(c * (k / max(l, 1e-4)), 1.0); }`, { tSrc: { value: null }, uThr: { value: hdr ? 1.0 : 0.82 } });
  const matDown = mk(`uniform sampler2D tSrc; uniform vec2 uTexel; varying vec2 vUv;
    void main(){ vec3 c = texture2D(tSrc, vUv).rgb * 4.0;
      c += texture2D(tSrc, vUv + uTexel * vec2(1.0, 1.0)).rgb + texture2D(tSrc, vUv + uTexel * vec2(-1.0, 1.0)).rgb + texture2D(tSrc, vUv + uTexel * vec2(1.0, -1.0)).rgb + texture2D(tSrc, vUv + uTexel * vec2(-1.0, -1.0)).rgb;
      gl_FragColor = vec4(c / 8.0, 1.0); }`, { tSrc: { value: null }, uTexel: { value: new THREE.Vector2() } });
  const matUp = mk(`uniform sampler2D tSrc; uniform vec2 uTexel; varying vec2 vUv;
    void main(){ vec3 c = texture2D(tSrc, vUv + uTexel * vec2(2.0, 0.0)).rgb + texture2D(tSrc, vUv + uTexel * vec2(-2.0, 0.0)).rgb + texture2D(tSrc, vUv + uTexel * vec2(0.0, 2.0)).rgb + texture2D(tSrc, vUv + uTexel * vec2(0.0, -2.0)).rgb;
      c += 2.0 * (texture2D(tSrc, vUv + uTexel * vec2(1.0, 1.0)).rgb + texture2D(tSrc, vUv + uTexel * vec2(-1.0, 1.0)).rgb + texture2D(tSrc, vUv + uTexel * vec2(1.0, -1.0)).rgb + texture2D(tSrc, vUv + uTexel * vec2(-1.0, -1.0)).rgb);
      gl_FragColor = vec4(c / 12.0, 1.0); }`, { tSrc: { value: null }, uTexel: { value: new THREE.Vector2() } }, { blending: THREE.AdditiveBlending, transparent: true });
  const grade = { uBloom: { value: 0.7 }, uSat: { value: 1.0 }, uContrast: { value: 1.04 }, uVig: { value: 0.42 }, uFlash: { value: 0 }, uFade: { value: 0 }, uTime: { value: 0 } };
  const matOut = mk(`uniform sampler2D tScene; uniform sampler2D tBloom; uniform float uBloom, uSat, uContrast, uVig, uFlash, uFade, uTime; varying vec2 vUv;
    float h21(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){
      vec3 s0 = texture2D(tScene, vUv).rgb; if (!(s0.r + s0.g + s0.b < 3000.0)) s0 = vec3(0.0);
      vec3 c = s0 + texture2D(tBloom, vUv).rgb * uBloom;
      c = max(c, 0.0);
      c = mix(c, 0.8 + (1.0 - exp(-(c - 0.8) * 2.5)) * 0.2, step(0.8, c));           // helle Stellen weich nach Weiß auslaufen lassen
      c = mix(c, vec3(1.0), uFlash);
      c = mix(pow(c, vec3(1.0 / 2.4)) * 1.055 - 0.055, c * 12.92, step(c, vec3(0.0031308)));   // in Bildschirmfarben
      float l = dot(c, vec3(0.299, 0.587, 0.114));
      c = mix(vec3(l), c, uSat);
      c = (c - 0.5) * uContrast + 0.5;
      c += vec3(-0.012, 0.0, 0.02) * (1.0 - l) * (1.0 - l) + vec3(0.012, 0.006, -0.01) * l * l;   // Schatten kühl, Lichter warm
      float d = length((vUv - 0.5) * vec2(0.9, 1.0));
      c *= 1.0 - uVig * smoothstep(0.42, 0.82, d);
      c *= 1.0 - uFade;
      c += (h21(gl_FragCoord.xy + uTime) - 0.5) / 255.0;
      gl_FragColor = vec4(c, 1.0); }`, { tScene: { value: null }, tBloom: { value: null }, ...grade });

  function buildTargets() {
    const w = Math.max(2, Math.round(width * dpr)), h = Math.max(2, Math.round(height * dpr));
    if (rtScene) { rtScene.dispose(); for (const c of chain) c.dispose(); chain.length = 0; }
    rtScene = new THREE.WebGLRenderTarget(w, h, { type, samples: q.samples, depthBuffer: false });
    let cw = w, ch = h;
    for (let i = 0; i < LEVELS; i++) { cw = Math.max(2, cw >> 1); ch = Math.max(2, ch >> 1); chain.push(new THREE.WebGLRenderTarget(cw, ch, { type, depthBuffer: false })); }
  }
  const pass = (mat, target) => { quad.material = mat; renderer.setRenderTarget(target); renderer.render(qScene, qCam); };

  function render(time) {
    renderer.info.reset();
    renderer.setRenderTarget(rtScene); renderer.setClearColor(bg, 1); renderer.clear();
    renderer.render(scene, camera);
    matPre.uniforms.tSrc.value = rtScene.texture; pass(matPre, chain[0]);
    for (let i = 1; i < LEVELS; i++) { matDown.uniforms.tSrc.value = chain[i - 1].texture; matDown.uniforms.uTexel.value.set(0.5 / chain[i - 1].width, 0.5 / chain[i - 1].height); pass(matDown, chain[i]); }
    for (let i = LEVELS - 1; i > 0; i--) { matUp.uniforms.tSrc.value = chain[i].texture; matUp.uniforms.uTexel.value.set(0.5 / chain[i].width, 0.5 / chain[i].height); pass(matUp, chain[i - 1]); }
    matOut.uniforms.tScene.value = rtScene.texture; matOut.uniforms.tBloom.value = chain[0].texture; grade.uTime.value = time % 10;
    pass(matOut, null);
    pinPrograms(renderer);   // kein Programm wird je wieder verworfen und neu übersetzt (engine/halten.js)
  }

  // ---- Kamera: das ganze Feld passt ins Bild ----------------------------------------------------------
  const v3 = new THREE.Vector3(), base = new THREE.Vector3();
  let view = null;   // null = das ganze Feld; sonst ein Ausschnitt { x0, x1, y0, y1 } in Feldmaßen (setView)
  let insetTop = 0, insetBottom = 0;   // so viele Bildpunkte oben/unten deckt eine Anzeige ab: das Feld rückt darunter (setInset, Überleben)
  function fitCamera() {
    camera.aspect = width / height;
    const dir = new THREE.Vector3(0, -Math.sin(PITCH), -Math.cos(PITCH)), target = new THREE.Vector3(W / 2, 0, H / 2);
    let pts = [[-0.45, 0, -0.5], [W + 0.45, 0, -0.5], [-0.45, 0, H + 0.45], [W + 0.45, 0, H + 0.45], [W / 2 - 1.6, 4.9, MAIN_Y], [W / 2 + 1.6, 4.9, MAIN_Y], [2, 3.6, OUTER_Y], [W - 2, 3.6, OUTER_Y]];
    if (view) { target.set((view.x0 + view.x1) / 2, 0, (view.y0 + view.y1) / 2); pts = [[view.x0, 0, view.y0], [view.x1, 0, view.y0], [view.x0, 0, view.y1], [view.x1, 0, view.y1]]; }   // Ausschnitt (Kartenvorschau)
    let dist = 150;
    for (let it = 0; it < 14; it++) {
      camera.position.copy(target).addScaledVector(dir, -dist);
      camera.lookAt(target); camera.updateMatrixWorld(); camera.updateProjectionMatrix();
      let x1 = 0, y0 = Infinity, y1 = -Infinity;
      for (const p of pts) { v3.set(...p).project(camera); x1 = Math.max(x1, Math.abs(v3.x)); y0 = Math.min(y0, v3.y); y1 = Math.max(y1, v3.y); }
      const lo = -1 + 2 * insetBottom / height, hi = 1 - 2 * insetTop / height, half = Math.max(0.2, (hi - lo) / 2);
      const mid = (y0 + y1) / 2, ext = Math.max(x1, (y1 - y0) / 2 / half);
      camera.projectionMatrix.elements[9] = mid - (hi + lo) / 2;
      camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
      if (Math.abs(ext - 0.985) < 0.002) break;
      dist *= ext / 0.985;
    }
    base.copy(camera.position);
  }

  function resize(w, h, ratio) {
    width = Math.max(50, Math.floor(w)); height = Math.max(50, Math.floor(h)); ratioAsked = ratio; dpr = Math.min(q.maxDpr, ratio);
    renderer.setPixelRatio(dpr); renderer.setSize(width, height, false);
    canvas.style.width = `${width}px`; canvas.style.height = `${height}px`;
    buildTargets(); fitCamera();
  }
  // Güte: Auflösung, Kantenglättung, Schatten
  function setQuality(o) {
    const before = `${q.maxDpr}/${q.samples}`;
    if (o.maxDpr != null) q.maxDpr = o.maxDpr; if (o.samples != null) q.samples = o.samples;
    if (rtScene && before !== `${q.maxDpr}/${q.samples}`) resize(width, height, ratioAsked);
  }

  // ---- Arena ---------------------------------------------------------------------------------------
  const shadowTint = new THREE.Vector3(0.42, 0.45, 0.52), lightTint = new THREE.Color(1, 1, 1);   // Farbe der Schatten und Färbung der Figuren je Arena (engine/arenen.js)
  let arenaIdx = -1, A = ARENEN[0], motes = null, stormT = 5, flashT = 0, laden = 0;
  const blank = new THREE.DataTexture(new Uint8Array([22, 24, 17, 255]), 1, 1); blank.colorSpace = THREE.SRGBColorSpace; blank.needsUpdate = true;
  const keinWasser = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); keinWasser.needsUpdate = true;
  const dotTex = (() => { const cv = document.createElement('canvas'); cv.width = cv.height = 32; const c = cv.getContext('2d'), g = c.createRadialGradient(16, 16, 0, 16, 16, 16);
    g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.45, 'rgba(255,255,255,.75)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 32, 32); return new THREE.CanvasTexture(cv); })();
  // Boden: das Bild liegt unter der Kamera auf der Ebene y = 0. Wo die Maske Wasser meldet (R), wandern Wellen, Glanz und Schaum;
  // Glut (B) atmet. Zum Rand hin läuft das Bild ins Dunkle aus.
  const FB = 'float fb(vec2 p){ mat2 m = mat2(0.8, 0.6, -0.6, 0.8); float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++) { s += a * vn(p); p = m * p * 2.07 + 3.1; a *= 0.5; } return s; }';
  const boden = new THREE.ShaderMaterial({
    uniforms: { map: { value: blank }, mask: { value: keinWasser }, uTime: { value: 0 }, uSchaum: { value: new THREE.Color('#9fb0a8') }, uZug: { value: 0.5 }, uGlut: { value: 0 }, uBg: { value: bg }, uHell: { value: 1 }, uTon: { value: new THREE.Vector3(1, 1, 1) }, uEis: { value: 0 }, uNacht: { value: 0 }, uFeuer: { value: [0, 1, 2].map(() => new THREE.Vector3()) }, uHalb: { value: new THREE.Vector2(BODEN_B / 2, BODEN_H / 2) } },
    vertexShader: 'varying vec2 vUv; varying vec2 vP; void main(){ vUv = uv; vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform sampler2D map; uniform sampler2D mask; uniform float uTime, uZug, uGlut, uHell, uEis, uNacht; uniform vec3 uSchaum, uBg, uTon, uFeuer[3]; uniform vec2 uHalb; varying vec2 vUv; varying vec2 vP;
      float h21(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
        return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + vec2(1.0, 1.0)), f.x), f.y); }
      ${FB}
      void main(){
        vec3 m = texture2D(mask, vUv).rgb; vec2 uv = vUv; float glanz = 0.0;
        if (m.r > 0.02) {
          vec2 p = vec2(vP.x - uTime * uZug, vP.y);
          float n = vn(p * vec2(0.9, 2.6)) * 0.6 + vn(p * vec2(2.4, 5.5) + 7.0) * 0.4, n2 = vn(p * vec2(1.7, 3.4) + 19.0 - uTime * 0.13);
          vec2 q = vUv + (vec2(n, n2) - 0.5) * vec2(0.010, 0.0045) * m.r;
          if (texture2D(mask, q).r > 0.4) uv = q;                                  // nicht über das Ufer hinaus verzerren
          float faden = smoothstep(0.60, 0.74, n) * (0.5 + 0.5 * vn(p * vec2(0.35, 1.1) + 3.0));
          float rand = smoothstep(0.98, 0.55, m.r) * smoothstep(0.02, 0.3, m.r) * (0.55 + 0.45 * sin(vP.x * 2.3 + uTime * 1.4 + n * 5.0));
          glanz = (faden * 0.16 + rand * 0.35) * m.r + smoothstep(0.93, 0.985, vn(p * vec2(8.0, 13.0))) * 0.35 * m.r;
        }
        vec3 c = texture2D(map, uv).rgb * uHell;
        c += uSchaum * glanz * (1.0 - uGlut) * (1.0 - uEis);
        if (uEis > 0.0) {                                                         // Frost: Eis mit Rissen auf dem Fluss, Reif auf dem Land
          float r1 = abs(vn(vP * vec2(0.8, 1.5)) - 0.5), r2 = abs(vn(vP * vec2(2.1, 3.0) + 9.0) - 0.5), weiss = fb(vP * 0.55 + 4.0 + fb(vP * 1.4) * 0.9), hell = dot(c, vec3(0.3, 0.59, 0.11));
          vec3 eis = mix(vec3(0.16, 0.24, 0.29), vec3(0.50, 0.58, 0.62), smoothstep(0.3, 0.7, weiss)); eis += vec3(0.35) * (smoothstep(0.018, 0.0, r1) + smoothstep(0.02, 0.0, r2) * 0.5);
          c = mix(c, eis, smoothstep(0.25, 0.7, m.r) * uEis * (1.0 - uGlut)); c = mix(c, vec3(0.35, 0.40, 0.45) * (0.72 + 2.2 * hell), smoothstep(0.36, 0.62, weiss + hell * 0.5) * 0.74 * uEis * (1.0 - m.r)); }
        vec3 licht = uTon;
        if (uNacht > 0.0) for (int i = 0; i < 3; i++) {                           // Nacht der Belagerung: Fackelschein um die eigenen Türme (uFeuer: x, y, Stärke)
          vec2 d = (vP - uFeuer[i].xy) * vec2(1.0, 1.18); licht += vec3(0.86, 0.50, 0.22) * uFeuer[i].z * exp(-dot(d, d) * 0.085) * (0.93 + 0.07 * sin(uTime * 7.0 + float(i) * 2.1) * sin(uTime * 11.3 + float(i))); }
        c *= licht;
        c += c * m.b * uGlut * (0.55 + 0.45 * sin(uTime * 1.3 + vP.x * 1.7 + vn(vP * 0.7) * 6.0));
        vec2 r = smoothstep(uHalb * vec2(0.80, 0.90), uHalb, abs(vP)); c = mix(c, uBg, max(r.x, r.y));
        gl_FragColor = vec4(c, 1.0); }`,
    depthTest: false, depthWrite: false,
  });
  const grund = new THREE.Mesh(new THREE.PlaneGeometry(BODEN_B, BODEN_H), boden); grund.rotation.x = -Math.PI / 2; grund.position.set(W / 2, 0, H / 2); grund.renderOrder = 0; grund.frustumCulled = false; world.add(grund);

  // Nebelschwaden, die langsam ziehen: dicht am Boden, unter Figuren, Türmen und Warnkreisen – was man für eine Entscheidung braucht, bleibt lesbar.
  // Darüber nur ein dünner Schleier, in dem alles ein wenig versinkt.
  let wetter = '', nacht = false, geladen = -1;
  const dunst = new THREE.Mesh(grund.geometry, new THREE.ShaderMaterial({ uniforms: { uTime: boden.uniforms.uTime, uDicht: { value: 0 } }, transparent: true, depthTest: false, depthWrite: false,
    vertexShader: 'varying vec2 vP; void main(){ vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform float uTime, uDicht; varying vec2 vP;
      float h21(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + vec2(1.0, 1.0)), f.x), f.y); }
      ${FB}
      void main(){ vec2 p = vP * vec2(0.16, 0.24) + vec2(uTime * 0.03, 0.0); float w = fb(p * 0.8 + 7.0), n = fb(p + vec2(w * 1.3, w * 0.8 - uTime * 0.012));
        gl_FragColor = vec4(mix(vec3(0.13, 0.155, 0.165), vec3(0.27, 0.30, 0.31), n), smoothstep(0.24, 0.72, n) * uDicht); }` }));
  const schleier = new THREE.Mesh(grund.geometry, new THREE.ShaderMaterial({ uniforms: { uTime: boden.uniforms.uTime, uDicht: { value: 0 } }, transparent: true, depthTest: false, depthWrite: false, vertexShader: dunst.material.vertexShader,
    fragmentShader: dunst.material.fragmentShader.replace('i < 5', 'i < 2').replace('smoothstep(0.24, 0.72, n)', 'smoothstep(0.12, 0.62, n)') }));   // deckt den ganzen Schirm: zwei Lagen Rauschen genügen
  for (const [m, rang] of [[dunst, 8], [schleier, 6100]]) { m.rotation.copy(grund.rotation); m.position.set(W / 2, 0.02, H / 2); m.renderOrder = rang; m.frustumCulled = false; m.visible = false; world.add(m); }

  const L = new THREE.TextureLoader(), nr = i => String(i + 1).padStart(2, '0');
  function ladeBoden(i) {
    const n = ++laden, alt = [boden.uniforms.map.value, boden.uniforms.mask.value];
    return Promise.all([L.loadAsync(`${ASSETS}arena/${nr(i)}.webp`), L.loadAsync(`${ASSETS}arena/${nr(i)}_m.webp`)]).then(([t, m]) => {
      if (n !== laden) { t.dispose(); m.dispose(); return; }
      t.colorSpace = THREE.SRGBColorSpace; for (const q of [t, m]) { q.generateMipmaps = true; q.minFilter = THREE.LinearMipmapLinearFilter; q.anisotropy = Math.min(4, renderer.capabilities.getMaxAnisotropy()); }
      boden.uniforms.map.value = t; boden.uniforms.mask.value = m;
      try { renderer.initTexture(t); renderer.initTexture(m); } catch { /* dann lädt die Grafikkarte beim ersten Zeichnen */ }
      for (const q of alt) if (q !== blank && q !== keinWasser) q.dispose();
    }).catch(() => { if (n !== laden) return; geladen = -1; if (i) return ladeBoden(0); });   // ohne Netz und noch nie gesehen: solange der Boden der ersten Arena, der liegt immer im Speicher (sw.js)
  }
  function buildArena() {
    if (motes) { scene.remove(motes.pts); motes.pts.geometry.dispose(); motes.pts.material.dispose(); motes = null; }
    stormT = 4; flashT = 0; const w = WETTER[wetter] || null, ton = (w && w.ton) || [1, 1, 1], N = nacht ? NACHT : null, dim = N ? (w && w.finster ? N.halb : N.boden) : [1, 1, 1], dimF = N ? (w && w.finster ? N.halbF : N.figuren) : [1, 1, 1]; A = { ...(ARENEN[arenaIdx] || ARENEN[0]), ...w };
    boden.uniforms.uTon.value.set(ton[0] * dim[0], ton[1] * dim[1], ton[2] * dim[2]); boden.uniforms.uNacht.value = N ? 1 : 0; boden.uniforms.uEis.value = (w && w.eis) || 0; const D = (w && w.dunst) || 0; dunst.material.uniforms.uDicht.value = D; schleier.material.uniforms.uDicht.value = D * 0.3; dunst.visible = schleier.visible = D > 0;
    lightTint.set(A.figuren || '#ffffff'); lightTint.r *= ton[0] * dimF[0]; lightTint.g *= ton[1] * dimF[1]; lightTint.b *= ton[2] * dimF[2]; shadowTint.set(...(A.schatten || [0.42, 0.45, 0.52])); bg.set(A.rand || '#0c0d0a');
    const u = boden.uniforms; u.uSchaum.value.set(A.schaum || '#9fb0a8'); u.uZug.value = A.zug ?? 0.5; u.uGlut.value = A.glut || 0; u.uHell.value = A.hell || 1;
    let seed = 7 + arenaIdx * 13; const r = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);
    const M = A.staub;
    if (M) {
      const pos = new Float32Array(M.n * 3), sd = new Float32Array(M.n * 3);
      for (let i = 0; i < M.n; i++) { pos[i * 3] = -5 + r() * (W + 10); pos[i * 3 + 1] = 0.3 + r() * 5; pos[i * 3 + 2] = -7 + r() * (H + 10); sd[i * 3] = r(); sd[i * 3 + 1] = r(); sd[i * 3 + 2] = pos[i * 3 + 1]; }
      const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      const pts = new THREE.Points(geo, new THREE.PointsMaterial({ color: new THREE.Color(M.farbe).multiplyScalar(M.hdr || 1), size: M.groesse * 2.2, map: dotTex, transparent: true, opacity: M.deckt, depthWrite: false, depthTest: false, sizeAttenuation: true }));
      pts.frustumCulled = false; pts.renderOrder = 6200; scene.add(pts);
      motes = { pts, pos, seed: sd, kind: M.art, n: M.n, base: M.deckt };
    }
    if (geladen === arenaIdx) return null; geladen = arenaIdx; return ladeBoden(Math.max(0, arenaIdx));
  }
  // Wetter des Überlebensmodus ('' = keins); wechselt höchstens zwischen zwei Kämpfen
  function setWetter(w, dunkel = false) { if ((w || '') === wetter && dunkel === nacht) return; wetter = w || ''; nacht = dunkel; if (arenaIdx >= 0) buildArena(); }
  // Fackelschein der eigenen Türme bei Nacht: ein gefallener Turm liegt im Dunkeln
  function setFeuer(tuerme) { for (let i = 0; i < 3; i++) { const e = tuerme[i], f = boden.uniforms.uFeuer.value[i]; if (e) f.set(e.x - W / 2, H / 2 - e.y, e.hp > 0 ? (e.main ? 1 : 0.8) : 0); else f.z = 0; } }
  function setArena(idx) { if (idx === arenaIdx && geladen === idx) return null; arenaIdx = idx; return buildArena(); }

  const api = { onStorm: null };
  function update(dt, time, shake) {
    boden.uniforms.uTime.value = time % 1000;
    if (motes) {   // Bewegung der Schwebeteilchen
      const { pos, seed, kind, n } = motes;
      for (let i = 0; i < n; i++) {
        const a = seed[i * 3], b = seed[i * 3 + 1], j = i * 3;
        if (kind === 'schnee' || kind === 'asche') { const q = kind === 'schnee'; pos[j + 1] -= dt * (q ? 0.7 + a * 0.7 : 0.25 + a * 0.3); pos[j] += (Math.sin(time * 0.9 + b * 6.3) * (q ? 0.35 : 0.5) + 0.25) * dt; if (pos[j + 1] < 0) pos[j + 1] = 5.4; }
        else if (kind === 'regen') { pos[j + 1] -= dt * (9 + a * 4); pos[j] += dt * 1.6; if (pos[j + 1] < 0) pos[j + 1] = 6.5; }
        else if (kind === 'glut') { pos[j + 1] += dt * (0.5 + a * 0.9); pos[j] += Math.sin(time * 2 + b * 6.3) * dt * 0.4; if (pos[j + 1] > 5.4) pos[j + 1] = 0.1; }
        else { pos[j + 1] = seed[j + 2] + Math.sin(time * (0.5 + a) + b * 6.3) * 0.35; pos[j] += Math.cos(time * 0.4 + b * 6.3) * dt * 0.18; }
        if (pos[j] > W + 6) pos[j] -= W + 12;
      }
      motes.pts.geometry.attributes.position.needsUpdate = true;
      if (kind === 'irrlicht') motes.pts.material.opacity = motes.base * (0.75 + 0.25 * Math.sin(time * 2.3));
    }
    if (A.sturm) {   // Wetterleuchten
      stormT -= dt;
      if (stormT <= 0) { stormT = 5 + Math.random() * 7; flashT = 0.16; if (api.onStorm) api.onStorm(Math.random() * W); }
      if (flashT > 0) flashT -= dt;
      boden.uniforms.uHell.value = (A.hell || 1) * (flashT > 0 ? 1.4 : 1);
    }
    camera.position.copy(base); if (shake) { camera.position.x += shake.x; camera.position.y += shake.y; camera.position.z += shake.z; }
    camera.updateMatrixWorld();
  }

  function project(x, y, z) { v3.set(x, y, z).project(camera); return [(v3.x + 1) / 2 * width, (1 - v3.y) / 2 * height]; }

  Object.assign(api, { renderer, scene, world, camera, grade, hdr, shadowTint, lightTint, resize, setArena, setWetter, setFeuer, setQuality, update, render, project, fitCamera, setView: v => { view = v || null; fitCamera(); }, setInset: (t = 0, b = 0) => { if (t === insetTop && b === insetBottom) return; insetTop = t; insetBottom = b; fitCamera(); },
    size: () => ({ width, height, dpr }), arena: () => A, targets: () => ({ rtScene, chain }) });
  return api;
}
