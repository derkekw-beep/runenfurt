// Zweite Ebene über dem Spielfeld (2D): Lebensbalken, Stufen, Namen, Aufstellzeit. Bewusst schmal und dunkel gefasst,
// damit die Figuren das Bild bestimmen.
import { TEAM, RUNE, GOLD, flyH } from './farben.js';

const PI = Math.PI, SCHRIFT = '"Runenfurt Text", Georgia, serif';
// So hoch steht eine Tafel auf dem Bild je Feld wirklicher Höhe: Figuren sind unter 38°, Bauten unter 50° gerendert (werkstatt)
const FIGUR = Math.cos(38 * PI / 180), BAU = Math.cos(50 * PI / 180);
export function createAnzeige(canvas, look) {
  const o = canvas.getContext('2d'); let W = 300, H = 400, dpr = 1;
  const wappen = {};   // vorgezeichnete Stufenschilder: 'seite|art|q'
  function resize(w, h, d) { W = w; H = h; dpr = d; canvas.width = Math.round(w * d); canvas.height = Math.round(h * d); canvas.style.width = `${w}px`; canvas.style.height = `${h}px`; for (const k in wappen) delete wappen[k]; }
  // kleines Schild für die Stufe: Farbe der Seite, bei Runenform violett, bei Helden mit goldenem Rand
  function schild(side, art, q) {
    const key = side + art + q; if (wappen[key]) return wappen[key];
    const cv = document.createElement('canvas'), s = Math.ceil(q * dpr) + 4; cv.width = Math.ceil(s * 0.96); cv.height = Math.ceil(s * 1.12); const c = cv.getContext('2d'), w = cv.width, h = cv.height, T = TEAM[side];
    const pfad = r => { c.beginPath(); c.moveTo(r, r); c.lineTo(w - r, r); c.lineTo(w - r, h * 0.56); c.quadraticCurveTo(w - r, h * 0.82, w / 2, h - r); c.quadraticCurveTo(r, h * 0.82, r, h * 0.56); c.closePath(); };
    pfad(0.5); c.fillStyle = '#0b0a09'; c.fill(); pfad(1.2 * dpr); c.fillStyle = art === 'h' ? GOLD : art === 'r' ? RUNE : '#5d564b'; c.fill();
    pfad(2.0 * dpr); const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, art === 'r' ? '#54318a' : T.main); g.addColorStop(1, art === 'r' ? '#2a1550' : T.dark); c.fillStyle = g; c.fill();
    return wappen[key] = cv;
  }
  function balken(x, y, w, h, part, nach, T, rand) {
    o.fillStyle = 'rgba(8,7,6,.88)'; o.fillRect(x - 1.5, y - 1.5, w + 3, h + 3);
    if (rand) { o.strokeStyle = rand; o.lineWidth = 1; o.strokeRect(x - 2, y - 2, w + 4, h + 4); }
    o.fillStyle = '#2a2521'; o.fillRect(x, y, w, h);
    if (nach > part + 0.004) { o.fillStyle = '#e8dcc0'; o.fillRect(x + w * part, y, w * (nach - part), h); }
    if (part > 0) { o.fillStyle = T.bar; o.fillRect(x, y, w * part, h); o.fillStyle = 'rgba(255,255,255,.20)'; o.fillRect(x, y, w * part, Math.max(1, h * 0.34)); o.fillStyle = 'rgba(0,0,0,.22)'; o.fillRect(x, y + h * 0.72, w * part, h * 0.28); }
  }
  // label: { text, x, z } Name über der Platzierung · opt.plain: Kartenvorschau (ohne Stufen und Uhren)
  function draw(g, insts, dt, time, opt, label) {
    o.setTransform(dpr, 0, 0, dpr, 0, 0); o.clearRect(0, 0, W, H);
    o.textAlign = 'center'; o.textBaseline = 'middle'; o.lineJoin = 'round';
    if (opt.bars !== false) {
      const uhren = [];
      for (const e of g.ents) {
        if (e.stub) continue;
        const turm = e.kind === 'tower', bau = turm || e.kind === 'building';
        if (!opt.plain && e.deployT > 0 && e.kind === 'unit') uhr(e, uhren);
        const inst = insts.get(e.id); if (!inst) { if (opt.ohne && !e.imNebel && time * 1000 - (opt.ohne.get(e.model || e.type) ?? Infinity) > 800) scheibe(e); continue; }
        if (turm) { const [tx, ty] = look.project(e._x, 0, e._y); if (tx < -20 || tx > W + 20 || ty < -40 || ty > H + 40) continue; }
        if (inst.bar == null) inst.bar = e.hp;
        inst.bar += (e.hp - inst.bar) * Math.min(1, dt * 5);
        const zeig = bau || e.hp < e.maxHp || e.maxShield, luft = e.air ? flyH(inst.model) : 0, hoch = inst.bau ? inst.h * BAU + (turm ? 0.55 : 0.2) : inst.h * FIGUR + (luft ? 0.4 : 0.25);   // Turm: Platz für die Zahl unter dem Balken
        const [sx, fuss] = look.project(e._x, luft, e._y), [sx2] = look.project(e._x + 1, luft, e._y), ppt = sx2 - sx, sy = fuss - hoch * ppt;
        const w = Math.round((turm ? (e.main ? 2.5 : 1.9) : e.hero ? 1.35 : Math.max(0.72, e.r * 1.9)) * ppt), h = Math.max(2.5, Math.round((turm ? 0.20 : 0.115) * ppt)), x0 = Math.round(sx - w / 2), y = Math.max(3, Math.round(sy - h));
        if (!zeig) { if (!opt.plain && (e.side === 1 || e.hero || e.rune)) stufe(e, sx, y + h - Math.max(9, ppt * 0.36) / 2, ppt); marken(e, sx, y - 3, ppt); continue; }
        balken(x0, y, w, h, Math.max(0, e.hp) / e.maxHp, Math.max(0, Math.min(e.maxHp, inst.bar)) / e.maxHp, TEAM[e.side], e.hero ? GOLD : e.rune ? RUNE : null);
        let oben = y - 3;
        if (e.shield > 0) { const k = Math.max(2, h * 0.7); o.fillStyle = 'rgba(8,7,6,.88)'; o.fillRect(x0 - 1.5, y - k - 3, w + 3, k + 2); o.fillStyle = '#c9d4dc'; o.fillRect(x0, y - k - 2, w * e.shield / e.maxShield, k); oben -= k + 2; }
        // Vorrat: gesammelte Seelen, gefüllte Pfannen … (inst.vorrat setzt der Zeichner aus der Karte)
        const v = inst.vorrat && inst.vorrat(e); if (v) { const [n, of, col] = v, pw = w / of, ph = Math.max(2, h * 0.7); for (let i = 0; i < of; i++) { o.fillStyle = 'rgba(8,7,6,.85)'; o.fillRect(x0 + i * pw, oben - ph - 1, pw - 1, ph + 1); if (i < n) { o.fillStyle = col; o.fillRect(x0 + i * pw + 0.5, oben - ph - 0.5, pw - 2, ph); } } oben -= ph + 3; }
        marken(e, sx, oben, ppt);
        if (!opt.plain) {
          if (turm) {
            const f = Math.max(9, Math.round(ppt * 0.42)); o.font = `700 ${f}px ${SCHRIFT}`; o.lineWidth = 3; o.strokeStyle = 'rgba(8,7,6,.92)'; const t = String(Math.ceil(e.hp)), ty = y + h + f * 0.62; o.strokeText(t, sx, ty); o.fillStyle = '#efe6d2'; o.fillText(t, sx, ty);
            stufe(e, x0 - Math.max(9, ppt * 0.44) * 0.62, y + h / 2, ppt * 1.1);
          } else stufe(e, x0 - Math.max(9, ppt * 0.36) * 0.62, y + h / 2, ppt);
        }
      }
    }
    if (label) {
      const [sx, sy] = look.project(label.x, 0.2, label.z);
      o.font = `600 15px ${SCHRIFT}`; o.lineWidth = 4; o.strokeStyle = 'rgba(8,7,6,.92)'; o.strokeText(label.text, sx, Math.max(12, sy - 8)); o.fillStyle = label.ok === false ? '#f2a48c' : '#f3ead6'; o.fillText(label.text, sx, Math.max(12, sy - 8));
    }
  }
  function stufe(e, x, y, ppt) {
    const q = Math.max(10, Math.round(ppt * 0.40)), im = schild(e.side, e.rune ? 'r' : e.hero ? 'h' : 'n', q), w = im.width / dpr, h = im.height / dpr;
    o.drawImage(im, x - w / 2, y - h / 2, w, h); o.font = `700 ${Math.max(7, Math.round(q * 0.62))}px ${SCHRIFT}`; o.fillStyle = '#f6efdf'; o.fillText(String(e.lvl), x, y - q * 0.03);
  }
  // Ersatz, solange es von einer Figur kein Bild gibt: Scheibe in der Farbe der Seite mit ihrer Stufe, darüber der Balken
  function scheibe(e) {
    const hoch = e.air ? flyH(e.model || e.type) : 0, [x, y] = look.project(e._x, hoch, e._y), [x1] = look.project(e._x + 1, hoch, e._y), ppt = x1 - x, r = Math.max(5, (e.kind === 'tower' ? 1.1 : e.r) * ppt), h = Math.max(2.5, Math.round(0.14 * ppt)), T = TEAM[e.side];
    o.globalAlpha = e.hidden ? 0.45 : 1;
    o.beginPath(); o.arc(x, y, r, 0, PI * 2); o.fillStyle = T.dark; o.fill(); o.lineWidth = Math.max(2, r * 0.2); o.strokeStyle = e.hero ? GOLD : e.rune ? RUNE : T.bar; o.stroke();
    balken(Math.round(x - r), Math.round(y - r - h - 4), Math.round(r * 2), h, Math.max(0, e.hp) / e.maxHp, 0, T, null); stufe(e, x, y, ppt);
    o.globalAlpha = 1;
  }
  // Kleine Zeichen über dem Balken: Dienstgrad (Winkel), Segen, Verzauberung
  function marken(e, x, y, ppt) {
    const q = Math.max(3, ppt * 0.12); let n = 0; const z = [];
    if (e.rank > 0) z.push('rang'); if (e.blessed) z.push('segen'); if (e.ench) z.push('bann'); if (!z.length) return;
    let cx = x - (z.length - 1) * q * 1.6;
    for (const a of z) {
      if (a === 'rang') { o.lineWidth = Math.max(1.4, q * 0.5); for (let i = 0; i < e.rank; i++) { const yy = y - 1 - i * q * 0.85; for (const [c, l] of [['rgba(8,7,6,.9)', o.lineWidth + 2], [GOLD, o.lineWidth]]) { o.strokeStyle = c; const m = o.lineWidth; o.lineWidth = l; o.beginPath(); o.moveTo(cx - q * 1.2, yy - q * 0.1); o.lineTo(cx, yy - q); o.lineTo(cx + q * 1.2, yy - q * 0.1); o.stroke(); o.lineWidth = m; } } }
      else { o.fillStyle = a === 'segen' ? GOLD : RUNE; o.strokeStyle = 'rgba(8,7,6,.9)'; o.lineWidth = 1.5; const my = y - q - 1; o.beginPath(); o.moveTo(cx, my - q); o.lineTo(cx + q * 0.7, my); o.lineTo(cx, my + q); o.lineTo(cx - q * 0.7, my); o.closePath(); o.fill(); o.stroke(); }
      cx += q * 3.2; n++;
    }
  }
  // Aufstellzeit: schmaler Bogen am Fuß, einer je Gruppe
  function uhr(e, uhren) {
    for (const c of uhren) if (c[0] === e.side && Math.abs(c[1] - e._x) + Math.abs(c[2] - e._y) < 2.6) return;
    uhren.push([e.side, e._x, e._y]);
    const [x, y] = look.project(e._x, 0, e._y), [x1] = look.project(e._x + 1, 0, e._y), pp = x1 - x, r = Math.max(8, pp * 0.5), q = Math.min(1, e.deployT), cy = y + r * 0.35;
    o.lineWidth = Math.max(3, pp * 0.13) + 2; o.strokeStyle = 'rgba(8,7,6,.7)'; o.beginPath(); o.ellipse(x, cy, r, r * 0.82, 0, 0, PI * 2); o.stroke();
    o.lineWidth -= 2; o.strokeStyle = TEAM[e.side].bar; o.beginPath(); o.ellipse(x, cy, r, r * 0.82, 0, -PI / 2, -PI / 2 + PI * 2 * (1 - q)); o.stroke();
  }
  return { resize, draw };
}
