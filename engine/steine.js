// Furtsteine: zwei uralte Runensteine an den Brücken (Regeln: taktik.js). Das Bild kommt aus engine/assets/units/furtstein (Bauformat);
// hier entsteht, was sich bewegt: der Ring des Einflusses, der Bogen der Eroberung, Glut der Runen in der Farbe des Halters, Funken.
import { TEAM, RUNE } from './farben.js';
import { CELL } from './fx.js';
import { STEIN_R } from '../taktik.js';
import { getUnit } from './sprites.js';

export function createSteine({ look, fx, sprites }) {
  const teile = []; let glut = 0;
  // Der Stein selbst: ein Bild, dessen Teammaske auf den Runen liegt
  const grau = ['#6f6c64', '#2b2a27'];
  function stein(t, q, time) {
    const d = getUnit('furtstein'); if (!d) return;
    if (!t.bild) { t.bild = sprites.tafel(d, 0); sprites.setFrame(t.bild, 0); }
    const b = t.bild, u = b.u, F = q.seite < 0 ? null : TEAM[q.seite]; b.mesh.visible = true; b.mesh.position.set(q.x, 0, q.y); b.mesh.renderOrder = 1000 + Math.round(q.y * 24);
    u.uMain.value.set(F ? F.bar : grau[0]); u.uDark.value.set(F ? F.main : grau[1]); u.uTint.value.copy(look.lightTint); u.uGlow.value = F ? 1.5 + 0.35 * Math.sin(time * 2.3 + q.x) + t.blitz * 3 : 0.12;
  }
  function teil(i) { return teile[i] || (teile[i] = { ring: fx.marker({ width: 0.05, dash: 22, y: 0.03 }), bogen: fx.marker({ width: 0.11, y: 0.036 }), kern: fx.marker({ fill: 1, width: 0.3, y: 0.028 }), blitz: 0, alt: -1 }); }
  function update(g, dt, time) {
    const L = g.takt ? g.takt.steine : []; glut -= dt; const los = glut <= 0; if (los) glut = 0.13;
    for (let i = L.length; i < teile.length; i++) { teile[i].ring.hide(); teile[i].bogen.hide(); teile[i].kern.hide(); if (teile[i].bild) teile[i].bild.mesh.visible = false; }
    L.forEach((q, i) => {
      const t = teil(i), f = q.seite < 0 ? '#8d8a80' : TEAM[q.seite].light, stark = q.seite < 0 ? 0.35 : 0.75; if (t.alt !== q.seite) { t.alt = q.seite; t.blitz = 1; } t.blitz = Math.max(0, t.blitz - dt * 1.4);
      const puls = 1 + 0.02 * Math.sin(time * 1.7 + i * 2);
      t.ring.set(q.x, q.y, STEIN_R * 0.86 * puls, q.streit && Math.sin(time * 14) > 0 ? '#ffd9a0' : f, 1 + t.blitz * 2, 0.22 + 0.25 * stark + 0.4 * t.blitz); t.ring.spin(time * 0.12 * (i ? -1 : 1));
      const s = q.stand >= 0 ? 0 : 1, a = Math.abs(q.stand), wechsel = a > 0.02 && !(q.seite === s && a >= 0.999);   // Bogen: wie weit der Stein schon auf einer Seite ist
      if (wechsel) t.bogen.set(q.x, q.y, 0.95 + 0.25 * a, TEAM[s].bar, 1.5, 0.35 + 0.6 * a); else t.bogen.hide();
      if (q.seite >= 0) t.kern.set(q.x, q.y, 0.9 + t.blitz * 1.6, TEAM[q.seite].bar, 1.2 + t.blitz * 2, 0.20 + 0.05 * Math.sin(time * 2.3 + i) + 0.3 * t.blitz); else t.kern.hide();
      if (los && q.seite >= 0 && fx.burst) fx.burst({ x: q.x, y: 0.3, z: q.y, n: 1, cell: CELL.ember ?? CELL.spark, color: TEAM[q.seite].light, color2: RUNE, hdr: 1.8, size: [0.05, 0.10], life: [0.9, 1.7], up: [0.6, 1.3], spread: 0.35, speed: [0, 0.2] });
      stein(t, q, time);
    });
  }
  return { update, reset() { for (const t of teile) { t.ring.hide(); t.bogen.hide(); t.kern.hide(); t.alt = -1; t.blitz = 0; if (t.bild) { sprites.remove(t.bild); t.bild = null; } } } };
}
