// 2D-Figuren: lädt die in Blender gerenderten Bildfolgen und zeigt sie als Tafeln, die zur Kamera stehen.
// Teamfarbe kommt aus einer Maske (ein Sammelbild für beide Seiten), der Schatten ist dasselbe Bild flach auf den
// Boden gelegt. Die Bewegung folgt allein dem Zustand der Spielregeln (laufen, ausholen, zuschlagen, stehen).
import { THREE, TEAM, ASSETS, RIVER_TOP, RIVER_BOT, UNITS, flyPart } from './deps.js';
import { anchor } from './halten.js';
import { SUN } from './look.js';

const TAU = Math.PI * 2;
const BAKE_EL = 38 * Math.PI / 180;      // Blickwinkel, unter dem die Bilder gerendert wurden (werkstatt/kit)
export const SCALE = 0.8;                 // Größe der Figuren im Feld: ein Schläger ist damit rund anderthalb Felder hoch
// Größe je Klasse: schwere Bodentruppen (Kollisionsradius ab 0,75) stehen etwas größer im Feld, als sie gerechnet sind, kleine (bis 0,5) etwas kleiner.
// Flieger und die Klasse dazwischen bleiben, wie sie sind.
export const FIG_BIG = 1.12, FIG_SMALL = 0.9;
const figMap = new Map();
for (const [id, u] of Object.entries(UNITS)) {
  const n = u.model || id;
  if (figMap.has(n) && n !== id) continue;   // die Figur gehört zuerst der Einheit, die so heißt wie sie
  figMap.set(n, u.tower || u.building || u.air ? 1 : u.r >= 0.75 ? FIG_BIG : u.r <= 0.5 ? FIG_SMALL : 1);
}
export const figScale = name => figMap.get(name) || 1;
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));

const defs = new Map(), ready = new Map();
let index = null, stand = {};
// Verzeichnis der neuen Figuren; dazu ihr Stand (stand.json: je Figur ein Kürzel ihres Inhalts). Das Kürzel hängt an der
// Adresse der großen Bildfolgen – so bleiben sie im Offline-Speicher über Versionen hinweg gültig, bis sich eine Figur ändert.
export async function unitIndex() {
  if (!index) [index, stand] = await Promise.all([fetch(ASSETS + 'units/index.json').then(r => r.json()), fetch(ASSETS + 'units/stand.json').then(r => (r.ok ? r.json() : {})).catch(() => ({}))]);
  return index;
}
const ver = name => (stand[name] ? '?v=' + stand[name] : '');
// Wie groß die Bildtafeln auf die Grafikkarte kommen. Sie sind für 80 Bildpunkte je Feld gezeichnet; ein Handy zeigt 40 bis 60.
// Voll aufgelöst und mit Mipmaps braucht eine Figur rund 29 MB Grafikspeicher – zwei Decks sprengen damit jedes Handy.
//   scale: Maßstab der Farbtafel · mask: Maßstab der Teamfarben-Tafel · mips: Verkleinerungsstufen (nur für sehr kleine Fenster)
let texMode = { scale: 1, mask: 1, mips: false };
export function setTexMode(m) { texMode = { ...texMode, ...m }; }
const shrink = (img, k) => { const cv = document.createElement('canvas'); cv.width = Math.max(1, Math.round(img.width * k)); cv.height = Math.max(1, Math.round(img.height * k)); const c = cv.getContext('2d'); c.imageSmoothingQuality = 'high'; c.drawImage(img, 0, 0, cv.width, cv.height); return cv; };
// Farb- und Teamtafel einer Figur, schon entpackt: bevor die Figur gebraucht wird, nicht erst beim ersten Zeichnen
async function tafeln(name) {
  const L = new THREE.TextureLoader(), raw = await Promise.all(['', '_m'].map(m => L.loadAsync(`${ASSETS}units/${name}${m}.webp${ver(name)}`)));
  await Promise.all(raw.map(t => (t.image && t.image.decode ? t.image.decode().catch(() => {}) : null)));
  return raw;
}
// Verzeichnis einer Figur (Lage und Größe ihrer Bilder). flaeche: Bildpunkte ihrer Tafel, vorab: schon geholt, loadUnit nimmt es sich
const vorab = new Map(), flaeche = new Map();
async function holeInfo(name) {
  const info = await (await fetch(`${ASSETS}units/${name}.json${ver(name)}`)).json();
  if (!info) throw new Error('Bildfolge nicht gespeichert: ' + name);   // Antwort des Service Workers ohne Netz
  flaeche.set(name, info.size[0] * info.size[1]); return info;
}
// Wie viele Bildpunkte diese Figuren zusammen haben, voll aufgelöst. Danach richtet sich, wie weit sie verkleinert werden müssen (zeichner.js)
export async function bildpunkte(names) {
  await Promise.all(names.map(n => { if (flaeche.has(n)) return null; const p = holeInfo(n); vorab.set(n, p); return p.catch(() => vorab.delete(n)); }));
  return names.reduce((s, n) => s + (flaeche.get(n) || 0), 0);
}
// Liefert null, wenn die Figur während des Ladens schon wieder freigegeben wurde (releaseUnits)
export function loadUnit(name) {
  if (defs.has(name)) return defs.get(name);
  const auftrag = (async () => {
    const da = vorab.get(name); vorab.delete(name); const info = await (da || holeInfo(name)), raw = await tafeln(name);
    if (defs.get(name) !== auftrag) { for (const t of raw) t.dispose(); return null; }
    const mode = texMode, fit = (t, k) => { if (k >= 1) return t; const c = new THREE.CanvasTexture(shrink(t.image, k)); t.dispose(); return c; };
    const tex = fit(raw[0], mode.scale), mask = fit(raw[1], mode.mask);
    tex.colorSpace = THREE.SRGBColorSpace; tex.premultiplyAlpha = true;   // vormultipliziert: keine dunklen Säume an den Rändern, auch verkleinert
    for (const t of [tex, mask]) { t.generateMipmaps = mode.mips; t.minFilter = mode.mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = mode.mips ? 2 : 1; }
    const S = info.bau ? 1 : SCALE * figScale(name), [AW, AH] = info.size, k = S / info.ppu;
    info.h *= S; info.stride = (info.stride || 0.85) * S;
    info.rect = info.frames.map(f => [f[0] / AW, 1 - (f[1] + f[3]) / AH, (f[0] + f[2]) / AW, 1 - f[1] / AH]);
    info.quad = info.frames.map(f => [f[4] * k, f[5] * k, (f[4] + f[2]) * k, (f[5] + f[3]) * k]);
    const def = { name, info, tex, mask, mode, h: info.h, kind: 'sprite' };
    ready.set(name, def);
    return def;
  })().catch(err => { if (defs.get(name) === auftrag) defs.delete(name); throw err; });   // nicht ladbar (etwa offline und noch nie gesehen): der Aufrufer zeigt dann einen Ersatz
  defs.set(name, auftrag);
  return auftrag;
}
// Legt eine Figur auf die Grafikkarte und gibt den Speicher der verkleinerten Zwischenflächen frei
export function uploadUnit(renderer, d) {
  if (!d || d.up) return;
  d.up = true; for (const t of [d.tex, d.mask]) { renderer.initTexture(t); if (t.image && t.image.getContext) t.image.width = t.image.height = 0; }
}
// Das Gerät hat der App die Grafik entzogen und wiedergegeben (iOS im Hintergrund). three.js lädt dann alles aus seinen Bildern neu, die
// verkleinerten Tafeln sind aber geleert (uploadUnit). Sie werden neu geholt, in dieselben Texturen: Was auf dem Feld steht, behält sein Bild.
let klar = null;   // ein durchsichtiger Bildpunkt, bis die Tafel da ist (eine leere wäre schwarz)
export async function renewUnits(renderer) {
  const setze = (t, bild) => { t.dispose(); t.image = bild; t.needsUpdate = true; }, leer = t => t.image === klar || !(t.image && t.image.width);
  if (!klar) { klar = document.createElement('canvas'); klar.width = klar.height = 1; }
  const alle = [...ready.values()].filter(d => d.up && (leer(d.tex) || leer(d.mask)));
  for (const d of alle) for (const t of [d.tex, d.mask]) if (leer(t)) setze(t, klar);
  for (const d of alle) {
    try {
      const raw = await tafeln(d.name); if (ready.get(d.name) !== d) continue;   // inzwischen freigegeben
      for (const [t, r, k] of [[d.tex, raw[0], d.mode.scale], [d.mask, raw[1], d.mode.mask]]) if (leer(t)) setze(t, shrink(r.image, k));
      d.up = false; uploadUnit(renderer, d);
    } catch { if (ready.get(d.name) === d) verwirf(d); }   // kein Netz und nicht gespeichert: der Zeichner zeigt den Ersatz
  }
}
export const getUnit = name => ready.get(name) || null;
export const loadedUnits = () => [...ready.keys()];   // Namen aller Bildfolgen, die gerade auf der Grafikkarte liegen
// Füllt den Offline-Speicher nach und nach mit allen Bildfolgen (eine nach der anderen; nur mit Service Worker).
// Von selbst läuft das nur, wenn das Gerät WLAN oder Kabel meldet und kein Datensparmodus an ist – zusammen sind es rund
// 72 MB, die niemand ungefragt über Mobilfunk laden soll (iPhones melden die Verbindungsart nicht: dort nur mit force).
// onStep(n, von): Fortschritt, nach jeder gespeicherten Figur
export async function warmUnits(names, { force = false, pause = 250, onStep = null } = {}) {
  if (!('serviceWorker' in navigator) || !navigator.serviceWorker.controller) return 0;
  const c = navigator.connection;
  if (!force && (!c || c.saveData || !(c.type === 'wifi' || c.type === 'ethernet'))) return 0;
  let n = 0;
  for (const name of names) {
    try { for (const f of ['.json', '.webp', '_m.webp']) { const r = await fetch(`${ASSETS}units/${name}${f}${ver(name)}`); if (!r.ok || r.headers.get('x-fehlt')) return n; await r.arrayBuffer(); } } catch { return n; }
    n++; if (onStep) onStep(n, names.length);
    await new Promise(res => setTimeout(res, pause));
  }
  return n;
}

// Bildfolgen freigeben, die im nächsten Kampf nicht vorkommen (keep: Menge der Namen, die bleiben; scale: und die nicht in diesem Maßstab geladen sind)
export function releaseUnits(keep = new Set(), scale = 0) {
  for (const name of [...defs.keys()]) if (!keep.has(name) && !ready.has(name)) defs.delete(name);   // noch unterwegs: loadUnit verwirft sie bei der Ankunft
  for (const [name, def] of ready) if (!keep.has(name) || (scale && def.mode.scale !== scale)) verwirf(def);
}
function verwirf(def) { def.tex.dispose(); def.mask.dispose(); ready.delete(def.name); defs.delete(def.name); }

// Tafel zur Kamera. Gezeichnet wird streng von hinten nach vorn (renderOrder nach der Standlinie), ohne Tiefenprüfung.
const VERT = `
  uniform vec4 uQuad; uniform vec4 uRect; uniform vec2 uScale;
  varying vec2 vUv;
  void main() {
    vUv = vec2(mix(uRect.x, uRect.z, position.x), mix(uRect.y, uRect.w, position.y));
    vec2 off = vec2(mix(uQuad.x, uQuad.z, position.x) * uScale.x, mix(uQuad.y, uQuad.w, position.y) * uScale.y);
    gl_Position = projectionMatrix * (modelViewMatrix * vec4(0.0, 0.0, 0.0, 1.0) + vec4(off, 0.0, 0.0));
  }`;
const FRAG = `
  uniform sampler2D map; uniform sampler2D mask; uniform vec3 uMain; uniform vec3 uDark; uniform vec3 uTint;
  uniform float uFlash; uniform float uAlpha; uniform float uGlow; uniform float uFrost;
  uniform float uRune; uniform vec4 uRim;
  varying vec2 vUv;
  void main() {
    vec4 c = texture2D(map, vUv);
    if (c.a < 0.004) discard;
    c.rgb /= c.a;                                             // die Farbtafel ist vormultipliziert
    vec3 m = texture2D(mask, vUv).rgb;
    vec3 col = c.rgb, k = c.rgb / 0.693;                      // Teamflächen sind neutral grau gerendert: Helligkeit mal Teamfarbe
    col = mix(col, k * uMain, m.r); col = mix(col, k * uDark, m.g);
    col *= uTint;
    col += col * m.b * uGlow;
    if (uRune > 0.0) {
      // Runenform: Alles Graue an der Figur – Rüstung, Stein, Fell, Stoff ohne Farbe – wird violett; Haut, Holz und die
      // Teamfarbe bleiben, damit man weiter sieht, wem sie gehört. Leuchtende Teile strahlen violett.
      float mx = max(col.r, max(col.g, col.b)), mn = min(col.r, min(col.g, col.b));
      float sat = (mx - mn) / max(mx, 0.001), lum = dot(col, vec3(0.3, 0.59, 0.11));
      float plate = (1.0 - smoothstep(0.16, 0.44, sat)) * (1.0 - max(m.r, m.g)) * smoothstep(0.04, 0.2, lum);
      vec3 viol = mix(vec3(0.16, 0.08, 0.30), vec3(0.62, 0.46, 0.88), smoothstep(0.05, 0.9, lum)) * (0.45 + lum * 0.9);
      col = mix(col, viol, plate * 0.72 * uRune);
      col += vec3(0.5, 0.2, 1.0) * m.b * uGlow * 0.6 * uRune;
    }
    if (uRim.a > 0.0) {
      // Kantenglühen (Runenform violett, Antrieb und Raserei rosa): wo wenige Bildpunkte weiter nichts mehr von der Figur ist
      vec2 d = min(fwidth(vUv) * 2.4, vec2(0.0024));
      float n = texture2D(map, vUv + vec2(d.x, 0.0)).a + texture2D(map, vUv - vec2(d.x, 0.0)).a + texture2D(map, vUv + vec2(0.0, d.y)).a + texture2D(map, vUv - vec2(0.0, d.y)).a;
      col += uRim.rgb * clamp(1.0 - n * 0.25, 0.0, 1.0) * uRim.a * 1.5;
    }
    col = mix(col, vec3(0.62, 0.80, 1.0) * (0.35 + dot(col, vec3(0.5))), uFrost * 0.6);
    col = mix(col, vec3(1.25, 1.08, 0.92) * (0.35 + dot(col, vec3(0.6))), uFlash);   // Treffer: kurz ausgeleuchtet, die Zeichnung bleibt sichtbar
    float a = c.a * uAlpha;
    gl_FragColor = vec4(col * a, a);
  }`;
const SH_VERT = `
  uniform vec4 uQuad; uniform vec4 uRect; uniform vec2 uScale; uniform vec3 uSh;
  varying vec2 vUv;
  void main() {
    float tx = mix(uQuad.x, uQuad.z, position.x) * uScale.x, ty = mix(uQuad.y, uQuad.w, position.y) * uScale.y;
    vUv = vec2(mix(uRect.x, uRect.z, position.x), mix(uRect.y, uRect.w, position.y));
    gl_Position = projectionMatrix * modelViewMatrix * vec4(vec3(tx, 0.0, 0.0) + uSh * ty, 1.0);
  }`;
const SH_FRAG = `
  uniform sampler2D map; uniform vec3 uCol; uniform float uStrength; varying vec2 vUv;
  void main() { float a = texture2D(map, vUv, 1.7).a * uStrength; gl_FragColor = vec4(mix(vec3(1.0), uCol, a), 1.0); }`;

export function createSprites(look, hooks = {}) {
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 1, 0], 3));
  geo.setIndex([0, 1, 2, 2, 1, 3]);
  const shGeo = geo;
  const baseMat = new THREE.ShaderMaterial({
    uniforms: { map: { value: null }, mask: { value: null }, uQuad: { value: new THREE.Vector4() }, uRect: { value: new THREE.Vector4() }, uScale: { value: new THREE.Vector2(1, 1) },
      uMain: { value: new THREE.Color() }, uDark: { value: new THREE.Color() },
      uTint: { value: new THREE.Color(1, 1, 1) }, uFlash: { value: 0 }, uAlpha: { value: 1 }, uGlow: { value: 1.2 }, uFrost: { value: 0 },
      uRune: { value: 0 }, uRim: { value: new THREE.Vector4(0, 0, 0, 0) } },
    vertexShader: VERT, fragmentShader: FRAG, transparent: true, premultipliedAlpha: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide,
  });
  // Schatten: so lang, wie die Sonne ihn wirft; die Bildhöhe wird dafür in echte Höhe umgerechnet
  const sh = new THREE.Vector3(-SUN.x / SUN.y, 0, -SUN.z / SUN.y).multiplyScalar(0.9 / Math.cos(BAKE_EL));
  const shMat = new THREE.ShaderMaterial({
    uniforms: { map: { value: null }, uQuad: { value: new THREE.Vector4() }, uRect: { value: new THREE.Vector4() }, uScale: { value: new THREE.Vector2(1, 1) }, uSh: { value: sh },
      uCol: { value: new THREE.Vector3(0.5, 0.53, 0.62) }, uStrength: { value: 0.95 } },
    vertexShader: SH_VERT, fragmentShader: SH_FRAG, transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide,
    blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.ZeroFactor, blendDst: THREE.SrcColorFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
  });

  anchor(look.world, geo, baseMat); anchor(look.world, shGeo, shMat);   // Shader bleiben übersetzt, auch wenn gerade keine Figur auf dem Feld steht (engine/halten.js)

  // Nackte Tafel ohne Schatten (Gebäude, Vorschau-Figuren)
  function tafel(def, side) {
    const mat = baseMat.clone(), u = mat.uniforms;
    u.map.value = def.tex; u.mask.value = def.mask; u.uMain.value.set(TEAM[side].main); u.uDark.value.set(TEAM[side].dark);
    const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; look.world.add(mesh);
    return { def, mesh, u, frame: -1 };
  }
  function make(def, side, id = 0) {
    const t = tafel(def, side), sm = shMat.clone(), shadow = new THREE.Mesh(shGeo, sm);
    sm.uniforms.map.value = def.tex; shadow.frustumCulled = false; shadow.renderOrder = 5; look.world.add(shadow);
    const inst = { ...t, sprite: true, model: def.name, shadow, su: sm.uniforms, side, yaw: side === 0 ? Math.PI : 0, dir: side === 0 ? def.info.dirs / 2 : 0,
      phase: (id * 0.37) % 1, idle: (id * 0.61) % 1, age: 0, hp: null, flash: 0, sq: 0, sqv: 0, kx: 0, kz: 0, lunge: 0, px: null, pz: 0, landed: false, wasStrike: false, h: def.info.h };
    setFrame(inst, 0);
    return inst;
  }

  function setFrame(inst, i) {
    const info = inst.def.info, r = info.rect[i], q = info.quad[i];
    if (i === inst.frame || !r) return;   // ein Bild, das es nicht gibt: das letzte bleibt stehen
    inst.frame = i;
    inst.u.uRect.value.set(r[0], r[1], r[2], r[3]); inst.u.uQuad.value.set(q[0], q[1], q[2], q[3]);
    if (inst.su) { inst.su.uRect.value.copy(inst.u.uRect.value); inst.su.uQuad.value.copy(inst.u.uQuad.value); }
  }
  const frameOf = (info, dir, anim, f) => dir * info.per + info.anims[anim].start + f;

  // e: Einheit aus den Spielregeln (mit e._x, e._y = geglättete Lage). Setzt Bild, Lage, Wucht, Aufleuchten.
  function update(e, inst, g, dt, time) {
    const info = inst.def.info, A = info.anims, u = inst.u, schwer = e.r >= 0.75;
    inst.age += dt;
    const t = e.targetId ? g.byId.get(e.targetId) : null;
    const moving = e.kind === 'unit' && !e.inRange && e.deployT <= 0 && e.rootT <= 0 && !(e.stunT > 0);
    let want = inst.yaw;
    if (t && (e.inRange || !moving)) want = Math.atan2(t.x - e.x, t.y - e.y);
    else if (moving && (e.vx || e.vy)) want = Math.atan2(e.vx, e.vy);
    inst.yaw += wrap(want - inst.yaw) * Math.min(1, dt * (schwer ? 8 : 12));
    const step = TAU / info.dirs;
    if (Math.abs(wrap(inst.yaw - inst.dir * step)) > step * 0.62) inst.dir = ((Math.round(inst.yaw / step) % info.dirs) + info.dirs) % info.dirs;

    const holt = e.anim > 0.3, s = holt ? 0 : Math.max(0, e.anim || 0) / 0.3;   // länger als ein Schlag: holt weit aus (Haken des Kerkermeisters)
    const wind = holt ? 1 : e.inRange && e.cd > 0 && e.cd < 0.3 && e.deployT <= 0 && !(e.stunT > 0) ? 1 - e.cd / 0.3 : 0;
    const moved = inst.px === null ? 0 : Math.hypot(e._x - inst.px, e._y - inst.pz);
    inst.px = e._x; inst.pz = e._y;
    let anim = 'idle', f = 0;
    const striking = s > 0 && !(e.stunT > 0);
    if (e.stunT > 0 || e.iceT > 0) { anim = 'idle'; f = 0; }
    else if (striking) { anim = 'strike'; f = Math.min(A.strike.n - 1, Math.floor((1 - s) * A.strike.n)); }
    else if (wind > 0) { anim = 'windup'; f = Math.min(A.windup.n - 1, Math.floor(wind * A.windup.n)); }
    else if (info.flap) { inst.phase += dt * info.flap; anim = moving ? 'walk' : 'idle'; f = Math.floor(inst.phase * A[anim].n) % A[anim].n; }   // Flieger schlagen immer mit den Flügeln
    else if (moving) { inst.phase += moved / info.stride; anim = e.charging && A.run ? 'run' : 'walk'; f = Math.floor(inst.phase * A[anim].n) % A[anim].n; }   // 'run' (wenn vorhanden): Lauf im Ansturm
    else if (e.inRange && info.hold && info.hold !== 'idle' && A[info.hold]) { anim = info.hold; f = 0; }
    else { inst.idle += dt * 1.15; f = Math.floor(inst.idle * A.idle.n) % A.idle.n; }
    // Schwere Schritte: bei jedem Auftreten ein leiser Stoß im Boden
    if (schwer && moving && hooks.onStep && !e.air) { const k = Math.floor(inst.phase * 2); if (k !== inst.stepK) { inst.stepK = k; hooks.onStep(e, inst); } }
    // Flussspringer (ford): über dem Wasser ein Sprungbogen – er beginnt kurz vor dem Ufer und endet kurz dahinter
    let hop = 0;
    if (e.ford && !inst.fly) { const k = (e._y - RIVER_TOP + 0.45) / (RIVER_BOT - RIVER_TOP + 0.9); if (k > 0 && k < 1) hop = Math.sin(Math.PI * k) * 1.05; }
    if (hop > 0.03 && moving) { anim = 'walk'; f = Math.floor(A.walk.n / 4); }
    const fp = e.fly ? flyPart(e, e._x, e._y) : 0;   // hochgeschleudert: fliegt im Bogen und schlägt auf
    if (fp > 0) { anim = 'idle'; f = 0; }
    setFrame(inst, frameOf(info, inst.dir, anim, f));
    if (hop > 0.03) inst.hopping = true;
    else if (inst.hopping) { inst.hopping = false; inst.sqv -= 1.6; if (hooks.onLand) hooks.onLand(e, inst); }

    // Schlag: der Körper geht mit (nur Nahkämpfer), Schützen rucken zurück
    if (striking && !inst.wasStrike) { inst.lunge = e.range < 2 ? 0.20 : -0.07; if (hooks.onStrike) hooks.onStrike(e, inst); }
    inst.wasStrike = striking;
    inst.lunge *= Math.exp(-dt * 9);
    // Treffer: kurz ausgeleuchtet und vom Gegner weggestoßen – je leichter, desto weiter
    if (inst.hp !== null && e.hp < inst.hp - 0.5) {
      const part = Math.min(1, (inst.hp - e.hp) / Math.max(1, e.maxHp) * 4);
      inst.flash = 0.09; const a = inst.yaw + Math.PI, k = (schwer ? 0.04 : 0.09) * (0.5 + part); inst.kx += Math.sin(a) * k; inst.kz += Math.cos(a) * k;
      if (hooks.onHurt) hooks.onHurt(e, inst, part);
    }
    inst.hp = e.hp;
    if (inst.flash > 0) inst.flash -= dt;
    inst.kx *= Math.exp(-dt * 10); inst.kz *= Math.exp(-dt * 10);
    // Aufmarsch: tritt aus dem Dunst, der letzte halbe Schritt fällt schwer
    let y = inst.fly ? inst.fly + Math.sin(time * 2.1 + e.id) * 0.07 : 0;
    const drop0 = y, q = Math.min(1, inst.age / 0.22);
    y += hop;
    if (fp > 0) { y += Math.sin(fp * Math.PI) * e.fly.h; inst.flying = true; }
    else if (inst.flying) { inst.flying = false; inst.sqv -= 2.2; if (hooks.onLand) hooks.onLand(e, inst); }
    if (q < 1) y += (1 - q) * (1 - q) * 0.9;
    else if (!inst.landed) { inst.landed = true; if (!inst.fly) { inst.sqv -= 1.7; if (hooks.onLand) hooks.onLand(e, inst); } }
    for (let i = 0; i < 2; i++) { const h = dt / 2; inst.sqv += (-inst.sq * 420 - inst.sqv * 30) * h; inst.sq += inst.sqv * h; }   // Federn in den Knien, kaum mehr als ein Nachgeben
    inst.sq = Math.max(-0.12, Math.min(0.08, inst.sq));
    const sy = 1 + inst.sq, sx = (1 - inst.sq * 0.35) * (e.stunT > 0 ? 1 + Math.sin(time * 34) * 0.015 : 1);
    u.uScale.value.set(sx, sy);
    const lx = Math.sin(inst.yaw) * inst.lunge, lz = Math.cos(inst.yaw) * inst.lunge, X = e._x + inst.kx + lx, Z = e._y + inst.kz + lz;
    inst.mesh.position.set(X, y, Z);
    inst.mesh.renderOrder = (inst.fly ? 3000 : 1000) + Math.round(Z * 24);
    u.uTint.value.copy(look.lightTint); inst.su.uCol.value.copy(look.shadowTint);
    u.uFlash.value = inst.flash > 0 ? 0.5 * Math.min(1, inst.flash / 0.05) : 0;
    u.uAlpha.value = (e.hidden ? 0.42 : 1) * q;
    u.uFrost.value = e.clone ? 0.8 : e.iceT > 0 ? 1 : e.slowT > 0 ? 0.5 : 0;
    // Runenform: dunkelvioletter Stahl mit ruhig glimmendem Rand · Antrieb (Kriegstrommel, Raserei): glutroter Rand, der schnell pulst
    u.uRune.value = e.rune ? 1 : 0;
    if (e.hasteT > 0) u.uRim.value.set(1.0, 0.36, 0.12, 0.5 + 0.25 * Math.sin(time * 9 + e.id));
    else if (e.rune) u.uRim.value.set(0.60, 0.36, 0.95, 0.42 + 0.16 * Math.sin(time * 2.6 + e.id));
    else if (e.rank > 0) u.uRim.value.set(0.92, 0.70, 0.34, 0.10 + 0.10 * e.rank);
    else u.uRim.value.w = 0;
    // Schatten bleibt am Boden; in der Luft kleiner und blasser
    const air = Math.min(1, Math.max(0, (y - drop0 * 0.6) / 5.5 + hop * 0.25));
    inst.shadow.position.set(X + y * 0.3, 0.025, Z - y * 0.22);
    inst.su.uScale.value.set(sx * (1 - air * 0.5), sy * (1 - air * 0.5));
    inst.su.uStrength.value = (e.hidden ? 0.3 : 0.92) * (1 - air * 0.75) * q;
  }

  // Flieger: schwebt in der Höhe h über dem Feld, liegt immer über allem am Boden, Schatten flach darunter
  function setFlier(inst, h) {
    inst.fly = h;
    inst.su.uSh.value = h ? new THREE.Vector3(0, 0, -1.15) : sh; inst.shadow.renderOrder = h ? 6 : 5;
  }
  function remove(inst) { look.world.remove(inst.mesh); inst.mesh.material.dispose(); if (inst.shadow) { look.world.remove(inst.shadow); inst.shadow.material.dispose(); } }

  // ---- Gefallene: brechen zusammen, bleiben liegen und verblassen spät ----------------------------
  const tote = [], TOTE_MAX = 36, LIEGT = 6.5;
  function kill(inst) {
    const A = inst.def.info.anims.die;
    inst.tot = 0; inst.vy = 0; inst.y0 = inst.mesh.position.y; inst.dauer = A ? LIEGT + Math.random() * 2 : 0.3;
    if (A) inst.dieBase = A.base + ((Math.round((inst.yaw * 180 / Math.PI - 45) / 90) % 4 + 4) % 4) * A.n;
    inst.u.uFlash.value = 0; inst.u.uRim.value.w = 0; inst.u.uFrost.value *= 0.5;
    tote.push(inst); while (tote.length > TOTE_MAX) remove(tote.shift());
  }
  function stepDead(dt) {
    for (let i = tote.length - 1; i >= 0; i--) {
      const n = tote[i], A = n.def.info.anims.die, m = n.mesh; n.tot += dt;
      if (n.tot >= n.dauer) { remove(n); tote.splice(i, 1); continue; }
      if (m.position.y > 0) { n.vy += 15 * dt; m.position.y = Math.max(0, m.position.y - n.vy * dt); if (m.position.y === 0 && n.y0 > 0.5 && hooks.onCrash) hooks.onCrash(m.position.x, m.position.z, n); }
      if (A) {
        const k = Math.min(1, n.tot / 0.7); setFrame(n, n.dieBase + Math.min(A.n - 1, Math.floor(k * A.n)));
        if (k >= 1 && m.renderOrder >= 1000) m.renderOrder = 800 + Math.round(m.position.z * 4);   // liegt: alle Stehenden stehen davor
        const dunkel = 1 - 0.28 * k; n.u.uTint.value.copy(look.lightTint).multiplyScalar(dunkel);
        n.u.uAlpha.value = Math.min(1, (n.dauer - n.tot) / 1.6); n.su.uStrength.value = 0.92 * (1 - 0.55 * k) * n.u.uAlpha.value;
      } else { const k = 1 - n.tot / n.dauer; n.u.uAlpha.value = k; n.su.uStrength.value = 0.9 * k; }
      n.shadow.position.set(m.position.x + m.position.y * 0.3, 0.025, m.position.z - m.position.y * 0.22);
    }
  }
  function clearDead() { for (const n of tote) remove(n); tote.length = 0; }

  return { make, tafel, update, remove, setFrame, frameOf, setFlier, kill, stepDead, clearDead };
}
