// Spielt Einsätze des Feldzugs mit dem Computer auf beiden Seiten durch: gewinnbar? welche Ziele?
//   node werkstatt/pruefen/feldzug.mjs 1-1,1-5,2-3 [Spielstärke=mittel] [Stufen Vorsprung=0]
import { createGame, step, DT } from '../../sim.js';
import { createAi, aiUpdate } from '../../ai.js';
import { startLevel } from '../../progress.js';
import { einsatz, aufstellung, auswertung } from '../../feldzug.js';

const [ids = '1-1', stufe = 'mittel', plus = '0'] = process.argv.slice(2);
const DECK = ['eisenwaechter', 'waldlaeufer', 'steinhueter', 'bolzenschuetzin', 'funkenweberin', 'sternschlag', 'hagelschauer', 'schildknappen'];
for (const id of ids.split(',')) {
  const m = einsatz(id), A = aufstellung(m, 1, startLevel), start = Date.now();
  const eigene = { cards: Object.fromEntries(DECK.map(k => [k, Math.max(startLevel(k), m.stufe + +plus)])), tower: m.stufe + +plus, feldherr: 'konrad' };
  const g = createGame({ seed: 7, decks: [DECK, A.deck], levels: [eigene, A.levels], rules: A.rules }), ich = createAi(stufe), feind = A.ki ? createAi(A.ki) : null;
  for (let k = 0; !g.over && k < 30 * 330; k++) { aiUpdate(g, 0, ich, DT); if (feind) aiUpdate(g, 1, feind, DT); step(g); g.events.length = 0; }
  console.log(id, m.art, g.winner === 0 ? 'gewonnen' : 'verloren', `${g.time.toFixed(0)} s`, 'Kronen', g.sides.map(q => q.crowns).join(':'), 'Ziele', auswertung(g), `(${Date.now() - start} ms)`);
}
