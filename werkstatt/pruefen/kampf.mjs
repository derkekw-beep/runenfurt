// Kämpfe Computer gegen Computer ohne Bild: läuft alles durch, wie lange dauert es, wer gewinnt?
//   node werkstatt/pruefen/kampf.mjs [Anzahl=6] [Spielstärke=mittel] [Keim=1] [ohneTaktik]
// Zufällige Decks und Feldherren. Bricht nach 50 Sekunden ab und meldet, wie weit es kam.
import { createGame, step, DT } from '../../sim.js';
import { createAi, aiUpdate } from '../../ai.js';
import { CARD_IDS, CARDS } from '../../cards.js';
import { FELDHERR_IDS } from '../../taktik.js';

const [anzahl = '6', stufe = 'mittel', keim = '1', ohne] = process.argv.slice(2);
let s = +keim * 7919;
const zufall = () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296);
function deck() {
  const d = [], zahl = { spell: 0, building: 0, hero: 0 };
  for (const id of CARD_IDS.filter(k => !CARDS[k].mirror).sort(() => zufall() - 0.5)) {
    const c = CARDS[id]; if (d.length === 8) break; if (c.type === 'tower') continue;
    if (c.type === 'spell' && ++zahl.spell > 2) continue; if (c.type === 'building' && ++zahl.building > 1) continue; if (c.hero && ++zahl.hero > 1) continue;
    d.push(id);
  }
  return d;
}
const m = { kaempfe: 0, sekunden: 0, verlaengert: 0, unentschieden: 0, steine: 0, raenge: 0, befehle: 0 }, feldherren = {}, start = Date.now();
for (let i = 0; i < +anzahl && Date.now() - start < 50000; i++) {
  const F = [0, 1].map(() => FELDHERR_IDS[Math.floor(zufall() * FELDHERR_IDS.length)]);
  const g = createGame({ decks: [deck(), deck()], levels: F.map(feldherr => ({ feldherr })), seed: i * 31 + +keim * 1000, rules: ohne ? { takt: false } : {} }), ki = [createAi(stufe), createAi(stufe)];
  for (let k = 0; !g.over && k < 30 * 330; k++) {
    for (const seite of [0, 1]) aiUpdate(g, seite, ki[seite], DT); step(g);
    for (const e of g.events) { if (e.t === 'stein' && e.side >= 0) m.steine++; if (e.t === 'rang') m.raenge++; if (e.t === 'befehl') m.befehle++; } g.events.length = 0;
  }
  m.kaempfe++; m.sekunden += g.time; if (g.time > g.duration) m.verlaengert++;
  if (g.winner === 'draw') m.unentschieden++; else for (const seite of [0, 1]) { const f = feldherren[F[seite]] = feldherren[F[seite]] || { siege: 0, kaempfe: 0 }; f.kaempfe++; if (g.winner === seite) f.siege++; }
}
console.log({ ...m, sekunden: Math.round(m.sekunden / m.kaempfe) }, feldherren, `${((Date.now() - start) / 1000).toFixed(1)} s`);
