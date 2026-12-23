// Heerlager: hinter dem Hauptmenü steht das Gemälde der Arena, in der man gerade spielt (ui/orte/NN.webp, gerechnet in werkstatt/).
// Es füllt den ganzen Bildschirm, driftet kaum merklich, und davor zieht das Wetter der Arena: Schnee, Asche, Glut, Regen, Irrlichter, Staub.
// Steht still, solange das Menü nicht zu sehen ist, bei „Bewegung reduzieren“ und bei Grafik „Niedrig“.
import { ARENEN } from './engine/arenen.js';

const WETTER = {   // Anzahl · Fallen (Bildhöhen je Sekunde) · Wind · Größe · Farbe · Flackern
  schnee: { n: 70, vy: 0.07, vx: 0.02, r: [0.8, 2.4], c: '236,242,250', a: 0.75 }, asche: { n: 46, vy: 0.035, vx: 0.035, r: [0.8, 2.2], c: '150,142,136', a: 0.6 },
  glut: { n: 40, vy: -0.06, vx: 0.02, r: [0.7, 1.9], c: '255,150,62', a: 0.95, f: 5 }, irrlicht: { n: 14, vy: -0.008, vx: 0.01, r: [1.2, 2.6], c: '156,232,190', a: 0.7, f: 1.4 },
  staub: { n: 26, vy: 0.006, vx: 0.016, r: [0.6, 1.5], c: '240,220,170', a: 0.4 }, regen: { n: 90, vy: 1.5, vx: -0.12, r: [0.5, 1], c: '180,200,220', a: 0.3, lang: 0.035 },
};
export function createStage(canvas) {
  const c = canvas.getContext('2d'), reduce = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  let W = 0, H = 0, dpr = 1, quality = 'hoch', arena = -1, img = null, alt = null, blend = 1, running = false, raf = 0, last = 0, teile = [], w = null;
  const calm = () => reduce.matches || quality === 'niedrig';
  function resize() {
    const r = canvas.getBoundingClientRect(), d = Math.min(window.devicePixelRatio || 1, quality === 'hoch' ? 2 : 1.5);
    if (!r.width || !r.height || (r.width === W && r.height === H && d === dpr)) return;
    W = r.width; H = r.height; dpr = d; canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr); draw(performance.now(), 0);
  }
  function load(i) {
    const im = new Image(), a = ARENEN[i] || ARENEN[0]; w = WETTER[a.staub && a.staub.art] || WETTER.staub;
    teile = Array.from({ length: w.n }, () => ({ x: Math.random(), y: Math.random(), z: 0.4 + Math.random() * 0.6, p: Math.random() * 6.28 }));
    im.onload = () => { if (arena !== i) return; alt = img; img = im; blend = alt && !calm() ? 0 : 1; draw(performance.now(), 0); };
    im.src = `./ui/orte/${String(i + 1).padStart(2, '0')}.webp`;
  }
  function bild(im, t, a) {   // deckt die Fläche; schmale Schirme zeigen die Bildmitte. Langsame Fahrt über zwei Prozent
    const s = Math.max(W / im.width, H / im.height) * (1.035 + 0.015 * Math.sin(t * 0.05)), bw = im.width * s, bh = im.height * s;
    c.globalAlpha = a; c.drawImage(im, (W - bw) / 2 + Math.sin(t * 0.037) * W * 0.012, (H - bh) * 0.32, bw, bh); c.globalAlpha = 1;
  }
  function draw(now, dt) {
    if (!W) return; const t = calm() ? 0 : now / 1000;
    c.setTransform(dpr, 0, 0, dpr, 0, 0); c.fillStyle = '#0f1314'; c.fillRect(0, 0, W, H);
    if (blend < 1) blend = Math.min(1, blend + dt * 1.6);
    if (alt && blend < 1) bild(alt, t, 1); else alt = null;
    if (img) bild(img, t, blend);
    if (w && !calm()) for (const p of teile) {
      p.y += w.vy * p.z * dt; p.x += (w.vx + 0.012 * Math.sin(t * 0.7 + p.p)) * p.z * dt; p.x -= Math.floor(p.x); p.y -= Math.floor(p.y);
      const a = w.a * p.z * (w.f ? 0.55 + 0.45 * Math.sin(t * w.f + p.p * 3) : 1), r = w.r[0] + (w.r[1] - w.r[0]) * p.z, x = p.x * W, y = p.y * H;
      if (w.lang) { c.strokeStyle = `rgba(${w.c},${a})`; c.lineWidth = r; c.beginPath(); c.moveTo(x, y); c.lineTo(x + w.vx * w.lang * H * 0.6, y + w.lang * H * p.z); c.stroke(); }
      else { c.fillStyle = `rgba(${w.c},${a})`; c.beginPath(); c.arc(x, y, r, 0, 6.283); c.fill(); if (w.f) { c.fillStyle = `rgba(${w.c},${a * 0.16})`; c.beginPath(); c.arc(x, y, r * 4, 0, 6.283); c.fill(); } }
    }
    // Lesbarkeit: oben ein Schatten für Zahlen und Ortsnamen, unten versinkt das Bild im Schiefer
    const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, 'rgba(9,12,13,.72)'); g.addColorStop(0.2, 'rgba(9,12,13,.22)'); g.addColorStop(0.38, 'rgba(9,12,13,0)'); g.addColorStop(0.52, 'rgba(12,15,16,.12)'); g.addColorStop(0.74, 'rgba(12,15,16,.86)'); g.addColorStop(1, 'rgba(12,15,16,.97)');
    c.fillStyle = g; c.fillRect(0, 0, W, H);
  }
  function loop(now) { if (!running) return; raf = requestAnimationFrame(loop); if (now - last < 30) return; const dt = Math.min(0.1, (now - last) / 1000); last = now; draw(now, dt); }   // dreißig Bilder je Sekunde reichen für Wetter
  return {
    setArena(i) { if (i !== arena) { arena = i; load(i); } }, setQuality(q) { quality = q; W = 0; resize(); },
    start() { resize(); if (calm()) { running = false; draw(performance.now(), 0); return; } if (running) return; running = true; last = performance.now(); raf = requestAnimationFrame(loop); },
    stop() { running = false; cancelAnimationFrame(raf); }, resize, get running() { return running; },
  };
}
