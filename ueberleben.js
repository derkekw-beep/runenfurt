// Belagerung („Überleben“, Modus ansturm): zwölf Nächte an der Furt. Hier steht der Lauf – Lager, Wege, Preise, Beute, Getreue, Grade,
// Speichern und Verbuchen. Reine Funktionen auf dem Laufstand: kein Bildschirm, keine Uhr, kein Zufall außer dem Keim des Laufs.
// Eine Nacht selbst steht in ueberleben-nacht.js, was in ihr anders wirkt in ueberleben-kraefte.js.
//
// Schnittstelle für die Oberfläche (L = Laufstand, reines JSON; p = Profil):
//   laufVon(p, tag)                der gespeicherte Lauf oder null (tag: der Lauf der Tagesbelagerung)
//   unterbrochen(L, knopf)         nach dem Laden oder Abbrechen, wenn L.phase === 'nacht': zurück ins Lager, oder der Lauf ist aus (siehe ABBRUCH)
//   neuerLauf(p, { grad, feldherr, keim, tag })   Aufbruch; liegt danach in p.surv.lauf (tag: Datum, in p.surv.tagLauf; null, wenn der Versuch des Tages vertan ist)
//   gradOffen(p) · tagStand(p, tag) · tagJetzt(p, heute)   höchster wählbarer Grad · Stand der Tagesbelagerung · welche gerade gilt
//   lagerStand(L)                  alles, was das Lager zeigt: { nacht, vorraete, mauern, wege, karte, waren, plaetze, deck, getreue, relikte, beute,
//                                  kandidaten, hindernis } – hindernis ist der Grund, warum die Nacht noch nicht beginnen kann ('' = sie kann)
//   nimmBeute(L, i, weg)           Beutestück i (weg: Karte, die dafür das Deck verlässt, wenn es voll ist); i = -1 lässt alles liegen (Vorräte)
//   nimmGetreuen(L, i, statt)      Kandidat i (statt: nr des Getreuen, der geht); i = -1 nimmt keinen auf
//   waehleWeg(L, k)                Weg k der kommenden Nacht; eine Ruhige Nacht vergeht sofort und liefert ihren Bericht
//   waren(L) · kaufe(L, id)        alles Käufliche mit Preis und Grund, warum es nicht geht · kauft es
//   baue(L, art, platz) · verkaufe(L, platz)      Bauten
//   getreueSetzen(L, nr, platz)    'links' | 'rechts' | 'berg' | 'ruht' · entlasseGetreuen(L, nr)
//   beginne(L)                     zählt den Versuch und gibt aufstellung(L) zurück: Angaben für createGame { seed, decks, levels, rules }
//   nachNacht(L, g)                nach dem Kampf: schreibt alles fest, gibt den Bericht (berichtVon) zurück; L.phase ist danach 'lager' oder 'ende'
//   ausharren(L) · aufgeben(L)     nach dem Sieg weiterspielen · Lauf beenden
//   buche(p, L, { wann })          nach jeder Nacht und am Ende: Bestmarken, Grade, Bestenliste, Tagesbelagerung. { zaehlt } = als Sieg des Tages werten
//   lagerKi(L, klug)               trifft alle Entscheidungen im Lager bis zum Beginn der Nacht (klug: überlegt, sonst zufällig)
// Speichern muss der Aufrufer: nach jeder dieser Funktionen einmal p sichern.
// Im Kampf: g.regie.stand(g) → { welle, von, name, naechste, rest, ziel, art, steine, karren, lager, eis, text, a|b }. Neue Ereignisse: wave { n, name, boss },
// getreufall { nr }, abzug (Wehrturm gefallen, die Welle geht), glocke, falle, brand, poison, kraft; phase trägt herr, belagerer oder eis, wenn es sie betrifft.
import { CARDS, UNITS, TOWER_IDS, DEFAULT_TOWER, DEFAULT_DECK, RUNES, MAX_HEROES, heroCount } from './cards.js';
import { cardMult, STD_LEVEL } from './sim.js';
import { FELDHERREN, RANG, waffeVon, ruestungVon } from './taktik.js';
import { HERO_FORM_IDS } from './helden.js';
import { POWERS, MAX_POWERS, RAR_NAME, powerFits, RELIKTE, RELIKT_IDS, ZWEIGE, BAUTEN, BAU_IDS, PLAETZE, MERKMALE, EIGENSCHAFTEN, EIGEN_IDS, lagerDaten } from './ueberleben-kraefte.js';
import { VOELKER, VOLK_IDS, WETTER, WETTER_IDS, ARTEN, BELAGERER, belagererFuer, ZIELE, zielText, verband, wellenVon, wegWert, einheitenVon, einheitName, regie, NACHT_HAKEN, ENDE, STEINWACHT_ZIEL, hash, wuerfel, wahl } from './ueberleben-nacht.js';
export { POWERS, RAR_NAME, RELIKTE, ZWEIGE, BAUTEN, PLAETZE, MERKMALE, EIGENSCHAFTEN, VOELKER, WETTER, ARTEN, BELAGERER, ZIELE, STEINWACHT_ZIEL, zielText, einheitName };

const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
export const NAECHTE = 12, ABSCHNITT = 4, STUFE = STD_LEVEL, DECK_MIN = 7, DECK_MAX = 10, SCHULUNG_MAX = 3, TOP_LAEUFE = 10;
export const ABSCHNITT_NAME = ['Die Furt', 'Der Ring schließt sich', 'Der letzte Wall'];

// ---- Belagerungsgrade: jeder bringt eine Regel und behält alle darunter ------------------------------------------------------------------------------
export const GRADE = [
  { name: 'Belagert', text: 'Zwölf Nächte. Keine Zusatzregel.' },
  { name: 'Alte Hasen', text: 'Kriegsherren und Belagerer haben eine Eigenschaft mehr.' },
  { name: 'Rissige Mauern', text: 'Bergfried und Wehrtürme beginnen mit drei Vierteln ihres Lebens.' },
  { name: 'Blinde Späher', text: 'Du siehst in jeder Nacht einen Weg weniger.' },
  { name: 'Nachzug', text: 'In den Nächten der Belagerer kommt eine vierte Welle.' },
  { name: 'Dünne Reihen', text: 'Nur zwei Getreue statt drei.' },
  { name: 'Teuerung', text: 'Alles im Lager kostet ein Viertel mehr.' },
  { name: 'Böse Zeichen', text: 'Omen sind fast doppelt so häufig.' },
  { name: 'Zorn', text: 'Belagerer beginnen in ihrer zweiten Phase.' },
  { name: 'Keine Ruhe', text: 'Es gibt keine Ruhigen Nächte mehr.' },
  { name: 'Der Letzte', text: 'Eine dreizehnte Nacht. Dort wartet der Letzte Belagerer.' },
];
export const GRAD_MAX = GRADE.length - 1;
export const naechteVon = L => (L.grad >= 10 ? NAECHTE + 1 : NAECHTE);
const getreueMax = L => (L.grad >= 5 ? 2 : 3);

// ---- Zahlen eines Laufs -----------------------------------------------------------------------------------------------------------------------------------
const K = cardMult(STUFE);
export const BERG_MAX = Math.round(UNITS.hauptturm.hp * K);
export const wehrMax = L => Math.round(UNITS[CARDS[L.turm].unit].hp * K);
export const mauerMax = (L, wo) => (wo === 'berg' ? BERG_MAX : wehrMax(L));
export const MAUERN = { berg: 'Bergfried', links: 'Linker Wehrturm', rechts: 'Rechter Wehrturm' }, MAUER_IDS = Object.keys(MAUERN);
// Stärke des Feindes in Nacht n (Summe der Kartenkosten aller Wellen) · Vorräte, die eine gewöhnliche Nacht bringt
export const MASS = { heer: 1, boss: 1 };   // Stellgrößen der Abstimmung (Messskripte ändern sie zur Probe)
export const heer = n => MASS.heer * (20 + 25 * n - 0.18 * n * n) * (n > NAECHTE ? Math.pow(1.07, n - NAECHTE) : 1);
// Dienstgrad der Feinde je Abschnitt: Wer ihn trägt, zählt gut ein Sechstel mehr, dafür kommen weniger
export const feindRang = n => (n < 5 ? 0 : n < 9 ? 1 : n < 13 ? 2 : 3);
// So viel vom Heer einer Nacht kommt mit dem Belagerer. In der achten am wenigsten: Dort treffen Dienstgrad, dritter Verband und Belagerer zum ersten Mal zusammen,
// und niemand kann ihr auf einem anderen Weg ausweichen. Mit vollem Heer war sie auf Grad 5 eine Wand
const bossHeer = n => (n < 5 ? 0.66 : n < 9 ? 0.51 : 0.72), NACHZUG = 0.25;   // NACHZUG: die vierte Welle ab Grad 4, dazu
const sold = n => Math.round(15 + 2.2 * n);
const w = (L, thema, n = L.nacht) => wuerfel(hash(`${L.keim}|${n}|${thema}`));

// ---- Wege: folgen allein aus Keim, Grad und Nacht. Gespeichert wird nur, welche gewählt wurden ------------------------------------------------------------------
export const abschnittVon = n => Math.floor((n - 1) / ABSCHNITT);
const ORT = n => (n - 1) % ABSCHNITT;   // 0 … 3 innerhalb des Abschnitts, 3 = Belagerer
export const istBelagerer = (L, n = L.nacht) => (n <= NAECHTE || L.endlos ? ORT(n) === 3 : true);
// Leitvolk und Belagerer eines Abschnitts: Kein Volk führt zweimal hintereinander
export function abschnitt(L, a) {
  const r = wuerfel(hash(`${L.keim}|abschnitt`)), l = []; let volk = '', boss = [];
  for (let i = 0; i <= a; i++) { const frei = VOLK_IDS.filter(v => v !== volk && (i > 3 || !l.some(q => q.volk === v))); volk = wahl(r, frei.length ? frei : VOLK_IDS); const b = belagererFuer(volk).filter(x => !boss.includes(x)), B = wahl(r, b.length ? b : belagererFuer(volk)); boss.push(B); const neben = wahl(r, VOLK_IDS.filter(v => v !== volk)); l.push({ volk, neben, belagerer: B }); }
  return l[a];
}
const LETZTER = { volk: 'orden', neben: 'nord', belagerer: 'letzter' };
const omenAnteil = L => (L.grad >= 7 ? 0.5 : 0.28);
const passtAb = (b, n) => (b.ab || 1) <= n;
function verbaende(r, volk, welle, n, anzahl, ohne = []) {
  const da = VOELKER[volk].verbaende.filter(b => passtAb(b, n)), eigen = da.filter(b => b.welle.includes(welle)), alle = eigen.length ? eigen : da, l = [];
  while (l.length < anzahl) { const frei = alle.filter(b => !l.includes(b.id) && !ohne.includes(b.id)); l.push(wahl(r, frei.length ? frei : alle).id); }
  return l;
}
function erzeugeWeg(L, n, k, art, A) {
  const r = w(L, `weg${k}`, n), boss = art === 'belagerer', S = heer(n) / Math.pow(1.17, feindRang(n)) * (boss ? bossHeer(n) : art === 'kriegsherr' ? 0.84 : art === 'gegenstoss' ? 0.7 : art === 'fluechtlinge' ? 1.15 : 1), ab = abschnittVon(n);
  const weg = { n, art, volk: A.volk, omen: r(), wetter: wahl(r, WETTER_IDS), w: [], ziel: null };
  if (art === 'ruhe') return weg;
  const mischt = welle => (r() < [0, 0.25, 0.4, 0.5][Math.min(3, ab)] && welle !== 'v' ? A.neben : A.volk), seite = r() < 0.5 ? 0 : 1;
  const v = (welle, anzahl, ohne) => { const e = verbaende(r, A.volk, welle, n, anzahl, ohne), m = mischt(welle); if (m !== A.volk) e[e.length - 1] = verbaende(r, m, welle, n, 1)[0]; return e; };
  const teile = (l, st, br) => l.map((id, i) => [id, br(i), Math.max(25, Math.round(st * 10 / l.length * (0.9 + r() * 0.2)))]);
  const v1 = v('v', n >= 5 ? 2 : 1), v2 = v('h', n >= 6 ? 3 : 2), v3 = v('s', n >= 8 ? 3 : 2, v2), br = i => (i > 1 ? 2 : (i + seite) % 2);
  weg.w.push(teile(v1, S * 0.23, br), teile(v2, S * 0.36, br), teile(v3, S * 0.41, br));
  for (let i = 0, k = n < 3 ? 0 : n < 6 ? (r() < 0.6 ? 1 : 0) : n < 10 ? 1 : 2; i < k; i++) weg.w[i ? 1 : 2].push(['x1', i ? 1 - seite : seite, 40]);
  if (boss && L.grad >= 4) weg.w.push(teile(v('h', 2, v3), S * NACHZUG, i => 1 - i));
  // ohne Leichenfresser: Vier Prozent von einem Belagererleben je Gefallenem sind mehr, als eine Linie anrichtet
  if (boss) { weg.boss = A.belagerer; weg.eig = L.grad >= 1 ? [wahl(r, EIGEN_IDS.filter(e => !['tarnung', 'hetzer', 'rufer', 'schildherr', 'erdstoss', 'leichen'].includes(e) && !(A.belagerer === 'geschuetz' && ['rasend', 'dornen', 'gift', 'eishauch'].includes(e)) && !(A.belagerer === 'jarl' && e === 'eishauch')))] : []; }
  if (art === 'kriegsherr') { /* derselbe Name kommt frühestens nach acht Nächten wieder */ const eig = [], V = VOELKER[A.volk]; while (eig.length < (L.grad >= 1 ? 3 : 2)) { const e = wahl(r, EIGEN_IDS); if (!eig.includes(e)) eig.push(e); } r(); r(); const [name, unit] = V.herren[(hash(`${L.keim}|${A.volk}|herr`) + n) % V.herren.length]; weg.herr = { name, unit, eig, br: seite }; }
  const z = Object.keys(ZIELE).filter(id => id !== 'bau' && id !== 'getreue' && id !== 'zauber' && ZIELE[id].geht({ bauten: [], getreue: [], deck: [] }, weg)), offen = [...z, 'bau', 'getreue', 'zauber'];
  weg.ziele = [wahl(r, offen), wahl(r, offen), wahl(r, z)];   // das erste, das zum Lager passt, gilt (zielVon)
  return weg;
}
// Alle Wege eines Abschnitts: je Nacht zwei bis drei, am Ende der Belagerer. zu: welche Wege der nächsten Nacht von hier erreichbar sind
export function karteVon(L, a = abschnittVon(L.nacht)) {
  if (L.nacht > NAECHTE && !L.endlos) return { volk: 'orden', neben: 'nord', belagerer: 'letzter', erste: NAECHTE + 1, naechte: [[{ ...erzeugeWeg(L, NAECHTE + 1, 0, 'belagerer', LETZTER), k: 0, zu: [] }]] };
  const A = abschnitt(L, a), erste = a * ABSCHNITT + 1, r = wuerfel(hash(`${L.keim}|karte${a}`)), breite = L.grad >= 3 ? 2 : 3, naechte = [], ruheIn = L.grad >= 9 ? -1 : 1 + Math.floor(r() * 2);
  for (let o = 0; o < 3; o++) {
    const n = erste + o, topf = [['ueberfall', 4], ['fluechtlinge', 3], ['steinwacht', n >= 2 ? 2.4 : 0], ['kriegsherr', n >= 2 ? 3 : 0], ['gegenstoss', n >= 3 ? 2.4 : 0]], arten = [];
    while (arten.length < breite) { const frei = topf.filter(t => t[1] > 0 && arten.filter(x => x === t[0]).length < (t[0] === 'ueberfall' ? 2 : 1)); let x = r() * frei.reduce((s, t) => s + t[1], 0); arten.push((frei.find(t => (x -= t[1]) <= 0) || frei[0])[0]); }
    if (o === ruheIn) arten[Math.floor(r() * breite)] = 'ruhe';
    naechte.push(arten.map((art, k) => ({ ...erzeugeWeg(L, n, k, art, A), k, zu: o === 2 ? [0] : Array.from({ length: breite }, (_, j) => j).filter(j => Math.abs(j - k) <= 1) })));
  }
  if (breite === 2) for (const q of naechte.slice(0, 2)) { const h = q[r() < 0.5 ? 0 : 1]; h.zu = [h.k]; }   // Blinde Späher: Eine Gabelung ist verschüttet
  naechte.push([{ ...erzeugeWeg(L, erste + 3, 0, 'belagerer', A), k: 0, zu: [] }]);
  if (L.grad >= 10 && a === 3) naechte[0] = [{ ...erzeugeWeg(L, erste, 0, 'belagerer', LETZTER), k: 0, zu: naechte[1].map(q => q.k) }];   // dort stand der Letzte
  return { ...A, erste, naechte };
}
export const wegeHeute = L => { const m = karteVon(L); return m.naechte[L.nacht - m.erste] || []; };
export const offeneWege = L => { const m = karteVon(L), o = L.nacht - m.erste, vor = o > 0 ? m.naechte[o - 1][L.pfad[o - 1]] : null; return (m.naechte[o] || []).filter(q => !vor || vor.zu.includes(q.k)); };
export const geruht = L => { const m = karteVon(L); return L.pfad.some((k, i) => m.naechte[i] && m.naechte[i][k] && m.naechte[i][k].art === 'ruhe'); };
export const wetterVon = (L, weg) => (L.relikte.includes('wintersplitter') && weg.art !== 'ruhe' ? 'frost' : weg.n > 1 && weg.art !== 'ruhe' && weg.omen < omenAnteil(L) * (L.relikte.includes('rabenfeder') ? 2 : 1) * (weg.boss ? 0.6 : 1) ? weg.wetter : '');
// Das Zusatzziel hängt am Lager: Ohne Bauten gibt es keinen Bau zu schützen
export function zielVon(L, weg) { if (!weg.ziele) return null; const id = weg.ziele.find(z => ZIELE[z].geht(L, weg)) || 'turm', Z = ZIELE[id]; return { id, n: Z.n ? Z.n(weg, weg.w.length) : 0 }; }
const zielLohn = n => 7 + Math.round(n * 0.5);
// Der Weg, wie er in dieser Nacht wirklich kommt: gestärkt nach verlorener Steinwacht, mit Wetter und Ziel
export const wegHeute = (L, weg) => ({ ...weg, w: weg.w.map(l => l.map(([id, br, st]) => [id, br, Math.round(st * (1 + (L.druck || 0)))])), wetter: wetterVon(L, weg), ziel: zielVon(L, weg) });
// Was ein Weg einbringt
export function lohnVon(L, weg) {
  const n = L.nacht, g = sold(n) + (wetterVon(L, weg) === 'blutmond' ? 8 : 0), a = weg.art;
  if (a === 'ruhe') return { vorraete: 0, text: 'Mauern +25 %, alle Getreuen heilen. Keine Beute. Der Belagerer wird stärker.' };
  if (a === 'kriegsherr') return { vorraete: g + 2, text: 'Fällt der Kriegsherr: ein Relikt aus dreien.' };
  if (a === 'fluechtlinge') return { vorraete: Math.round(g * 0.55), je: 7, text: 'Je geretteten Karren 7 Vorräte. Ist einer übrig: ein Rekrut als Getreuer.' };
  if (a === 'steinwacht') return { vorraete: g, mehr: 12, text: `${STEINWACHT_ZIEL} Sekunden gehalten: 12 Vorräte mehr. Sonst wird die nächste Nacht um ein Fünftel stärker.` };
  if (a === 'gegenstoss') return { vorraete: g - 4, mehr: 22, text: 'Fällt das Lager: 22 Vorräte mehr und ein Beutestück mit Kartenkraft.' };
  if (a === 'belagerer') return { vorraete: g + 14, text: 'Ein Relikt aus dreien.' };
  return { vorraete: g + 2, text: 'Ein Beutestück aus dreien.' };
}

// ---- Getreue: Namen und Merkmale -----------------------------------------------------------------------------------------------------------------------------
const NAMEN = {
  mensch: ['Wenzel', 'Hagen', 'Dietmar', 'Rurik', 'Konstantin', 'Albrecht', 'Lorenz', 'Matthis', 'Veit', 'Gernot', 'Ruprecht', 'Jost', 'Tilman', 'Bertram', 'Kuno', 'Eckart', 'Falk', 'Leonhard'],
  frau: ['Adelheid', 'Mechthild', 'Runa', 'Irmgard', 'Tilda', 'Hedwig', 'Gerlinde', 'Sunna', 'Walburga', 'Elsbeth', 'Kunigunde', 'Britta', 'Frieda', 'Marta', 'Oda', 'Wiebke'],
  nord: ['Asgeir', 'Bjarne', 'Halvar', 'Ketil', 'Orm', 'Sigurd', 'Thorleif', 'Vidar', 'Yngvar', 'Snorre', 'Leif', 'Grettir', 'Hakon', 'Skjold', 'Arvid'],
  goblin: ['Snik', 'Grottel', 'Splint', 'Morg', 'Schorf', 'Zahnlos', 'Pocke', 'Galgen', 'Knarz', 'Schieler', 'Dreck', 'Nagel', 'Krätze', 'Kniff', 'Spucker'],
  tot: ['Der Alte Kaspar', 'Rippe', 'Schwester Asche', 'Namenlos', 'Klapper', 'Der Ungezählte', 'Berta Kalkhand', 'Hohlwang', 'Kreide', 'Der Küster', 'Moder', 'Vogt Niemand'],
  stein: ['Brocken', 'Alter Grimm', 'Der Stumme', 'Mühlstein', 'Granit', 'Findling', 'Klotz', 'Schwelle'],
  tier: ['Aschzahn', 'Rauch', 'Krähenfuß', 'Schwinge', 'Der Beißer', 'Glut', 'Nebel', 'Räudig'],
};
const FRAUEN = new Set(['bolzenschuetzin', 'bundschuetzin', 'klingentaenzerin', 'feldheilerin', 'sternschuetzin', 'falterhueterin', 'runenhuene', 'weitschuetzin', 'wurzelmutter', 'fluchweberin', 'steinwerferin']);
const GOBLINS = new Set(['wicht', 'dornwerfer', 'blasrohrwicht', 'astriese', 'stelzenkessel', 'knallfrosch', 'pulverwicht', 'segelwicht', 'rankenreiterin', 'zitterling']), TIERE = new Set(['keiler', 'nachtfalter', 'glutfalke']);
const NORD = new Set(['raeuber', 'sturmbruder', 'wueterich', 'sichelwerfer', 'hornbulle', 'torknacker', 'trommelschlaeger', 'panzerbaer', 'steinhueter']);
export function namensArt(unit) {
  const m = (UNITS[unit] || {}).model || unit, a = ruestungVon(unit);
  return FRAUEN.has(unit) || FRAUEN.has(m) ? 'frau' : TIERE.has(m) ? 'tier' : GOBLINS.has(m) ? 'goblin' : NORD.has(m) ? 'nord' : a === 'knochen' || a === 'geist' ? 'tot' : a === 'stein' ? 'stein' : UNITS[unit].air ? 'tier' : 'mensch';
}
function neuerName(L, r, unit, auch = []) { const weg = new Set([...L.getreue, ...L.gefallene, ...(L.beute || []), ...auch].map(t => t.name)),   // auch: wer in derselben Auswahl steht
    l = NAMEN[namensArt(unit)], frei = l.filter(n => !weg.has(n)); return frei.length ? wahl(r, frei) : `${wahl(r, l)} der Jüngere`; }
// Wer als Getreuer taugt: Fußvolk und Flieger mit eigenem Schlag; keine Geschosse auf Beinen, keine Winzlinge
export const taugt = unit => { const u = UNITS[unit]; return !!u && !u.building && !u.tower && !u.kamikaze && !u.hero && u.dmg > 0 && u.hp >= 60; };
function neuesMerkmal(r, hat, { gut = true, spur = {} } = {}) {
  if (gut && spur.luft >= 3 && !hat.includes('drachentoeter')) return 'drachentoeter';
  if (gut && spur.riese >= 2 && !hat.includes('riesentoeter')) return 'riesentoeter';
  const l = Object.keys(MERKMALE).filter(m => MERKMALE[m].gut === gut && !hat.includes(m) && (m !== 'adlerauge' || spur.fern) && (m !== 'einaeugig' || spur.fern));
  return l.length ? wahl(r, l) : '';
}
const istFern = u => UNITS[u].range >= 3;

// ---- Aufbruch ---------------------------------------------------------------------------------------------------------------------------------------------------
// Decks der Tagesbelagerung: für alle gleich, unabhängig von der eigenen Sammlung
const TAG_DECKS = [
  ['eisenwaechter', 'bolzenschuetzin', 'funkenweberin', 'schildknappen', 'waldlaeufer', 'hagelschauer', 'sternschlag', 'panzerbaer'],
  ['sturmbrueder', 'muehlenbande', 'frostschamane', 'nebelrochen', 'kegler', 'rollstein', 'erdloch', 'waldlaeufer'],
  ['erzritter', 'wurzelmutter', 'kieselbande', 'bolzenschuetzin', 'grenzwache', 'sumpfdunst', 'steinschleuder', 'nachtfalter'],
  ['klingentaenzerin', 'dornwerfer', 'kraehenschwarm', 'blitzfaenger', 'eisenwaechter', 'kesselturm', 'funkenschlag', 'flussraeuber'],
  ['feldheilerin', 'schuetzenbund', 'eisbrocken', 'funkenweberin', 'hornbulle', 'kieseltrio', 'eiswurf', 'fernschleuder'],
  ['glutofen', 'sichelwerfer', 'wueterich', 'rochenbrut', 'schildknappen', 'wirbelwind', 'kurbelbogen', 'weitschuetzin'],
];
const tagDeck = tag => [...TAG_DECKS[Math.floor(Date.parse(tag) / 864e5) % TAG_DECKS.length || 0]];   // reihum, damit nie zwei Tage hintereinander dasselbe Deck kommt
const brauchbar = id => !!CARDS[id] && CARDS[id].type !== 'tower' && !CARDS[id].anywhere;   // wer überall landen darf, hat hier kein Ziel
const ohneFeind = new Set(['wichtwurf', 'maulwurfshuegel', 'trugbild']);
export const besitz = p => Object.keys(p.cards || {}).filter(id => brauchbar(id) && !ohneFeind.has(id));
export const gradOffen = p => clamp(p.surv.grad || 0, 0, GRAD_MAX);
export function neuerLauf(p, { grad = 0, feldherr = '', keim = 1, tag = '' } = {}) {
  if (tag && p.surv && !tagStand(p, tag).offen) return null;
  const h = hash('belagerung' + tag);
  const L = {
    v: 1, id: tag || `${(keim >>> 0).toString(36)}`, keim: tag ? h || 1 : keim >>> 0 || 1, tag, grad: tag ? 2 : clamp(Math.floor(grad) || 0, 0, gradOffen(p)), feldherr: FELDHERREN[feldherr] ? feldherr : 'konrad',
    turm: !tag && TOWER_IDS.includes(p.towerSel) ? p.towerSel : DEFAULT_TOWER, nacht: 1, phase: 'lager', wahl: -1, pfad: [], versuche: 0, laeuft: false, abend: false, druck: 0, endlos: false, gewonnen: false, ende: '', soeldner: false,
    vorraete: 30, gekauft: {}, mauer: {}, zweige: {}, deck: [], pool: [], runen: [], formen: [], stufen: {}, kraefte: {}, relikte: [], bauten: [null, null, null, null], getreue: [], gefallene: [], nr: 1,
    beute: null, kandidaten: null, bericht: null, punkte: 0, stat: { besiegt: 0, eigene: 0, herren: 0, belagerer: 0, ziele: 0, karten: 0, zeit: 0, tuerme: 0 }, gezaehlt: false,
  };
  if (tag) { L.deck = tagDeck(tag); L.pool = Object.keys(CARDS).filter(id => brauchbar(id) && !ohneFeind.has(id) && !CARDS[id].hero); }
  else {
    const eigen = besitz(p); L.deck = [...new Set((p.deck || []).filter(id => CARDS[id] && CARDS[id].type !== 'tower'))].slice(0, 8);
    for (const id of [...DEFAULT_DECK, ...eigen]) if (L.deck.length < 8 && !L.deck.includes(id)) L.deck.push(id);
    L.pool = [...new Set([...eigen, ...DEFAULT_DECK])]; L.formen = HERO_FORM_IDS.filter(id => p.forms && p.forms[id]).slice(0, 40); L.runen = Object.keys(RUNES).filter(id => p.runes && p.runes[id] >= 6 && !L.formen.includes(id));
  }
  const teil = L.grad >= 2 ? 0.75 : 1; for (const m of MAUER_IDS) L.mauer[m] = Math.round(mauerMax(L, m) * teil);
  L.beute = aufbruch(L);
  if (p.surv) p.surv[tag ? 'tagLauf' : 'lauf'] = L;
  if (tag && p.surv) p.surv.tag = { tag, punkte: 0, nacht: 0, los: true, geholt: false };
  return L;
}
// Die erste Wahl: was mitkommt
function aufbruch(L) { const r = w(L, 'aufbruch', 0), typ = wahl(r, L.deck.map(id => CARDS[id]).filter(c => c.unit && c.cost >= 2 && c.cost <= 5 && taugt(c.unit)).map(c => c.unit).concat('eisenwaechter')); return [kraftBeute(L, r) || { t: 'vorrat', n: 25 }, { t: 'getreu', typ, name: neuerName(L, r, typ), mk: [neuesMerkmal(r, [], { spur: { fern: istFern(typ) } })] }, { t: 'relikt', id: wahl(r, RELIKT_IDS.filter(id => id !== 'schuldschein' || L.grad < 6)) }]; }

// ---- Beute ----------------------------------------------------------------------------------------------------------------------------------------------------------
const kraefteVon = (L, id) => L.kraefte[id] || [];
function kraftBeute(L, r, epos = 0, ohne = []) {
  const x = r() + epos, rar = x > 0.86 ? 2 : x > 0.5 ? 1 : 0, l = [];
  for (const id of L.deck) if (kraefteVon(L, id).length < MAX_POWERS) for (const q of Object.keys(POWERS)) if (POWERS[q].rar === rar && !kraefteVon(L, id).includes(q) && powerFits(q, id) && !ohne.some(b => b.p === q)) l.push({ t: 'kraft', p: q, id });
  return l.length ? wahl(r, l) : null;
}
function karteBeute(L, r, mit = false, ohne = []) {
  const helden = heroCount(L.deck), l = L.pool.filter(id => !L.deck.includes(id) && !ohne.some(b => b.id === id) && (!CARDS[id].hero || helden < MAX_HEROES)); if (!l.length) return null;
  const id = wahl(r, l), k = mit ? Object.keys(POWERS).filter(q => POWERS[q].rar >= 1 && powerFits(q, id)) : [];
  return { t: 'karte', id, p: k.length ? wahl(r, k) : '' };
}
function reliktBeute(L, r, ohne = []) { const l = RELIKT_IDS.filter(id => !L.relikte.includes(id) && !ohne.some(b => b.id === id)); return l.length ? { t: 'relikt', id: wahl(r, l) } : null; }
function wuerfleBeute(L, sorte) {
  const r = w(L, 'beute'), l = [], n = 3 + (L.relikte.includes('rabenfeder') ? 1 : 0), dazu = b => { if (b) l.push(b); };
  if (sorte === 'relikt') while (l.length < n) { const b = reliktBeute(L, r, l); if (!b) break; l.push(b); }
  else { dazu(karteBeute(L, r, sorte === 'lager' || r() < 0.2)); dazu(kraftBeute(L, r, sorte === 'lager' ? 0.3 : 0.02 * L.nacht)); while (l.length < n) { const x = r(), b = x < 0.14 ? reliktBeute(L, r, l) : x < 0.55 ? karteBeute(L, r, sorte === 'lager', l) : kraftBeute(L, r, 0.02 * L.nacht, l); if (!b) break; l.push(b); } }
  while (l.length < 2) l.push({ t: 'vorrat', n: 14 + 4 * l.length });
  return l;
}
export const LIEGEN = 7;   // Vorräte, wenn man alles liegen lässt
export function beuteText(b) {
  if (b.t === 'karte') return { name: CARDS[b.id].name, art: 'Neue Karte', text: b.p ? `Bringt „${POWERS[b.p].name}“ mit: ${POWERS[b.p].text}.` : 'Kommt ins Deck.', rar: b.p ? POWERS[b.p].rar : 0 };
  if (b.t === 'kraft') return { name: POWERS[b.p].name, art: `Kartenkraft: ${CARDS[b.id].name}`, text: `${POWERS[b.p].text[0].toUpperCase()}${POWERS[b.p].text.slice(1)}.`, rar: POWERS[b.p].rar };
  if (b.t === 'relikt') return { name: RELIKTE[b.id].name, art: 'Relikt', text: RELIKTE[b.id].gut, kehrseite: RELIKTE[b.id].schlecht, rar: 2 };
  if (b.t === 'getreu') return { name: b.name, art: `Getreuer: ${einheitName(b.typ)}`, text: b.mk.map(m => `${MERKMALE[m].name}: ${MERKMALE[m].text}.`).join(' '), rar: 1 };
  return { name: `${b.n} Vorräte`, art: 'Vorräte', text: 'Holz, Pech, Korn.', rar: 0 };
}
const kraftDazu = (L, id, q) => { if (q && powerFits(q, id) && kraefteVon(L, id).length < MAX_POWERS && !kraefteVon(L, id).includes(q)) L.kraefte[id] = [...kraefteVon(L, id), q]; };
function karteWeg(L, id) { L.deck = L.deck.filter(k => k !== id); delete L.kraefte[id]; delete L.stufen[id]; if (L.beute) L.beute = L.beute.map(b => (b.t === 'kraft' && b.id === id ? { t: 'vorrat', n: 14 } : b)); }   // eine Kartenkraft ohne ihre Karte ist nur noch Brennholz
export function nimmBeute(L, i, weg = '') {
  if (L.phase !== 'lager' || !L.beute) return false;
  if (i < 0) { L.vorraete += LIEGEN; L.beute = null; return true; }
  const b = L.beute[i]; if (!b) return false;
  if (b.t === 'karte') { const voll = L.deck.length >= DECK_MAX, rest = voll ? L.deck.filter(k => k !== weg) : L.deck; if (rest.length >= DECK_MAX || heroCount([...rest, b.id]) > MAX_HEROES) return false; if (voll) karteWeg(L, weg); L.deck.push(b.id); kraftDazu(L, b.id, b.p); }
  else if (b.t === 'kraft') kraftDazu(L, b.id, b.p);
  else if (b.t === 'relikt') { if (!L.relikte.includes(b.id)) L.relikte.push(b.id); if (b.id === 'schuldschein') L.vorraete += 40; }
  else if (b.t === 'getreu') { if (L.getreue.length >= getreueMax(L)) return false; L.getreue.push(getreuer(L, b)); }
  else L.vorraete += b.n;
  L.beute = null; return true;
}
const getreuer = (L, k) => ({ nr: L.nr++, typ: k.typ, name: k.name, rang: k.rang || 0, xp: k.xp || 0, siege: k.siege || 0, hp: k.hp ?? 1, mk: [...(k.mk || [])].filter(Boolean), platz: L.getreue.filter(t => t.platz === 'links').length <= L.getreue.filter(t => t.platz === 'rechts').length ? 'links' : 'rechts', seit: L.nacht });
export function nimmGetreuen(L, i, statt = 0) {
  if (L.phase !== 'lager' || !L.kandidaten) return false;
  if (i < 0) { L.kandidaten = null; return true; }
  const k = L.kandidaten[i]; if (!k) return false;
  if (L.getreue.length >= getreueMax(L)) { if (!L.getreue.some(t => t.nr === statt)) return false; L.getreue = L.getreue.filter(t => t.nr !== statt); }
  L.getreue.push(getreuer(L, k)); L.kandidaten = null; return true;
}
export function entlasseGetreuen(L, nr) { const n = L.getreue.length; if (L.phase !== 'lager') return false; L.getreue = L.getreue.filter(t => t.nr !== nr); return L.getreue.length < n; }
export function getreueSetzen(L, nr, platz) { const t = L.getreue.find(q => q.nr === nr); if (L.phase !== 'lager' || !t || !['links', 'rechts', 'berg', 'ruht'].includes(platz)) return false; t.platz = platz; return true; }

// ---- Handwerk und Bauten ------------------------------------------------------------------------------------------------------------------------------------------
export const FLICKEN = 700;   // Leben je Ausbesserung
const teurer = L => (L.grad >= 6 ? 1.25 : 1), mal = (L, was) => L.gekauft[was] || 0;
const preis = (L, grund, was, stieg) => Math.max(1, Math.round((grund + stieg * mal(L, was)) * teurer(L)));
export const bauPreis = (L, art) => preis(L, BAUTEN[art].preis, 'bau', 1.5);
export function waren(L) {
  const l = [], stein = L.relikte.includes('atemstein'), dazu = (id, gruppe, name, text, p, grund = '') => l.push({ id, gruppe, name, text, preis: p, moeglich: !grund && L.vorraete >= p && L.phase === 'lager', grund: grund || (L.vorraete < p ? 'Zu wenig Vorräte' : '') });
  for (const m of MAUER_IDS) {
    const hp = L.mauer[m], max = mauerMax(L, m);
    if (hp <= 0) dazu(`turm:${m}`, 'mauer', `${MAUERN[m]} neu errichten`, 'Steht danach mit halbem Leben. Sein Ausbau ist verloren.', preis(L, 30, 'turm', 6), stein ? 'Der Atmende Stein duldet keine Kelle' : '');
    else dazu(`flicken:${m}`, 'mauer', `${MAUERN[m]} flicken`, `+${Math.min(FLICKEN, max - hp)} Leben`, preis(L, 9, 'flicken', 0.8), stein ? 'Der Atmende Stein duldet keine Kelle' : hp >= max ? 'Unversehrt' : '');
  }
  for (const m of MAUER_IDS) for (const z of Object.keys(ZWEIGE)) {
    const Z = ZWEIGE[z], hat = L.zweige[m]; if ((Z.wo === 'berg') !== (m === 'berg') || (hat && hat[0] !== z)) continue;
    const st = hat ? hat[1] : 0; if (st < 2) dazu(`zweig:${m}:${z}`, 'turm', st ? `${Z.name}: zweite Stufe` : Z.name, `${MAUERN[m]}. ${st ? Z.stufe2 : Z.text}`, preis(L, st ? 34 : 26, 'zweig', 4), L.mauer[m] <= 0 ? 'Liegt in Trümmern' : '');
  }
  for (const id of L.deck) { const st = L.stufen[id] || 0; dazu(`schule:${id}`, 'karte', `${CARDS[id].name} schulen`, st >= SCHULUNG_MAX ? 'Ausgelernt.' : `Eine Stufe höher: etwa 10 % mehr Leben und Schaden (${st + 1} von ${SCHULUNG_MAX}).`, Math.round((13 + 7 * st) * teurer(L)), st >= SCHULUNG_MAX ? 'Ausgelernt' : CARDS[id].mirror ? 'Lernt nichts' : ''); }
  for (const id of L.deck) dazu(`entlasse:${id}`, 'karte', `${CARDS[id].name} entlassen`, 'Verlässt das Deck für immer. Ein kleineres Deck kreist schneller.', preis(L, 7, 'entlasse', 4), L.deck.length <= DECK_MIN ? `Mindestens ${DECK_MIN} Karten` : '');
  for (const t of L.getreue) dazu(`heile:${t.nr}`, 'getreue', `${t.name} versorgen`, 'Heilt die Hälfte seines Lebens.', preis(L, 6, 'heile', 0.7), t.hp >= 1 ? 'Unverletzt' : '');
  for (const art of BAU_IDS) dazu(`bau:${art}`, 'bau', BAUTEN[art].name, BAUTEN[art].text, bauPreis(L, art), L.bauten.every(Boolean) ? 'Kein Platz frei' : '');
  L.bauten.forEach((b, i) => { if (b && b.hp < 1) dazu(`bessern:${i}`, 'bau', `${BAUTEN[b.art].name} ausbessern`, `${PLAETZE[i].name}. Wieder heil.`, Math.max(2, Math.round(BAUTEN[b.art].preis * 0.55 * (1 - b.hp) * teurer(L)))); });
  return l;
}
export function kaufe(L, id, platz = -1) {
  const q = waren(L).find(x => x.id === id); if (!q || !q.moeglich) return false;
  const [was, a, b] = id.split(':'), zaehle = k => { L.gekauft[k] = mal(L, k) + 1; };
  if (was === 'flicken') { L.mauer[a] = Math.min(mauerMax(L, a), L.mauer[a] + FLICKEN); zaehle('flicken'); }
  else if (was === 'turm') { L.mauer[a] = Math.round(mauerMax(L, a) / 2); delete L.zweige[a]; zaehle('turm'); }
  else if (was === 'zweig') { L.zweige[a] = [b, (L.zweige[a] ? L.zweige[a][1] : 0) + 1]; zaehle('zweig'); }
  else if (was === 'schule') L.stufen[a] = (L.stufen[a] || 0) + 1;
  else if (was === 'entlasse') { karteWeg(L, a); zaehle('entlasse'); }
  else if (was === 'heile') { const t = L.getreue.find(x => x.nr === Number(a)); t.hp = Math.min(1, t.hp + 0.5); zaehle('heile'); }
  else if (was === 'bau') { if (!(platz >= 0 && platz < 4) || L.bauten[platz]) return false; L.bauten[platz] = { art: a, hp: 1, seit: L.nacht, preis: q.preis }; zaehle('bau'); }
  else if (was === 'bessern') L.bauten[a].hp = 1;
  L.vorraete -= q.preis; return true;
}
export const baue = (L, art, platz) => kaufe(L, `bau:${art}`, platz);
export const verkaufWert = b => Math.floor(b.preis / 2 * b.hp);
export function verkaufe(L, platz) { const b = L.bauten[platz]; if (L.phase !== 'lager' || !b) return false; L.vorraete += verkaufWert(b); L.bauten[platz] = null; return true; }

// ---- Was das Lager zeigt ----------------------------------------------------------------------------------------------------------------------------------------------
// Ein Weg in Worten und Zahlen, wie ihn der Späher bringt
export function wegBericht(L, weg, heute = true) {
  const q = heute ? wegHeute(L, weg) : { ...weg, wetter: wetterVon(L, weg), ziel: null }, lohn = lohnVon(L, weg), B = weg.boss ? BELAGERER[weg.boss] : null;
  return { k: weg.k, zu: weg.zu, art: weg.art, name: B ? B.name : weg.herr ? weg.herr.name : ARTEN[weg.art].name, artName: ARTEN[weg.art].name, text: ARTEN[weg.art].text, volk: weg.volk, volkName: VOELKER[weg.volk].name, stark: Math.round(wegWert(q)), rang: feindRang(L.nacht), rangName: RANG.name[feindRang(L.nacht)], druck: L.druck || 0,
    wetter: q.wetter ? { id: q.wetter, ...WETTER[q.wetter] } : null, wellen: wellenVon(q, L.relikte.includes('kette')), lohn, ziel: q.ziel ? { id: q.ziel.id, name: ZIELE[q.ziel.id].name, text: zielText(q.ziel), lohn: zielLohn(L.nacht) } : null,
    herr: weg.herr ? { name: weg.herr.name, unit: weg.herr.unit, bruecke: weg.herr.br, eigenschaften: weg.herr.eig.map(e => ({ id: e, ...EIGENSCHAFTEN[e] })) } : null,
    boss: B ? { id: weg.boss, name: B.name, unit: B.unit, regel: B.regel, rat: B.rat, gestaerkt: geruht(L), eigenschaften: bossEigen(L, weg).map(e => ({ id: e, ...EIGENSCHAFTEN[e] })) } : null };
}
const bossEigen = (L, weg) => [...(weg.eig || []), ...(geruht(L) && !(weg.eig || []).includes('zaehblut') ? ['zaehblut'] : [])];
export function hindernis(L) { return L.phase === 'ende' ? 'Der Lauf ist zu Ende' : L.phase !== 'lager' ? 'Die Nacht läuft' : L.beute ? 'Beute wählen' : L.kandidaten ? 'Über die Getreuen entscheiden' : L.wahl < 0 ? 'Einen Weg wählen' : ''; }
export function lagerStand(L) {
  const karte = karteVon(L), o = L.nacht - karte.erste, offen = L.phase === 'lager' ? offeneWege(L).map(q => q.k) : [];
  return {
    phase: L.phase, nacht: L.nacht, naechte: L.endlos ? 0 : naechteVon(L), abschnitt: abschnittVon(L.nacht), abschnittName: ABSCHNITT_NAME[abschnittVon(L.nacht)] || 'Jenseits der zwölften Nacht', grad: L.grad, tag: L.tag, feldherr: L.feldherr, vorraete: L.vorraete, punkte: punkteVon(L),
    mauern: MAUER_IDS.map(m => ({ id: m, name: MAUERN[m], hp: L.mauer[m], max: mauerMax(L, m), zweig: L.zweige[m] ? { id: L.zweige[m][0], name: ZWEIGE[L.zweige[m][0]].name, stufe: L.zweige[m][1] } : null })),
    karte: { volk: karte.volk, volkName: VOELKER[karte.volk].name, volkText: VOELKER[karte.volk].text, belagerer: { id: karte.belagerer, ...BELAGERER[karte.belagerer] }, erste: karte.erste, naechte: karte.naechte.map((q, i) => q.map(x => ({ k: x.k, art: x.art, artName: ARTEN[x.art].name, boss: x.boss || '', zu: x.zu, wetter: wetterVon(L, x), gegangen: L.pfad[i] === x.k, heute: i === o, waehlbar: i === o && offen.includes(x.k) }))) },
    wege: wegeHeute(L).filter(q => offen.includes(q.k)).map(q => wegBericht(L, q)), wahl: L.wahl,
    waren: waren(L), plaetze: PLAETZE.map((P, i) => ({ ...P, i, bau: L.bauten[i] ? { ...L.bauten[i], name: BAUTEN[L.bauten[i].art].name, text: BAUTEN[L.bauten[i].art].text, verkauf: verkaufWert(L.bauten[i]) } : null })),
    deck: L.deck.map(id => ({ id, stufe: STUFE + (L.stufen[id] || 0), schulung: L.stufen[id] || 0, kraefte: kraefteVon(L, id).map(q => ({ id: q, name: POWERS[q].name, text: POWERS[q].text, rar: POWERS[q].rar })) })),
    getreue: L.getreue.map(t => ({ ...t, einheit: einheitName(t.typ), rangName: RANG.name[t.rang], merkmale: t.mk.map(m => ({ id: m, ...MERKMALE[m], an: undefined })) })), getreueMax: getreueMax(L), gefallene: L.gefallene,
    relikte: L.relikte.map(id => ({ id, name: RELIKTE[id].name, gut: RELIKTE[id].gut, schlecht: RELIKTE[id].schlecht })),
    beute: L.beute ? L.beute.map(b => ({ ...b, ...beuteText(b) })) : null, kandidaten: L.kandidaten ? L.kandidaten.map(k => ({ ...k, einheit: einheitName(k.typ), rangName: RANG.name[k.rang || 0], merkmale: k.mk.map(m => ({ id: m, name: MERKMALE[m].name, text: MERKMALE[m].text, gut: MERKMALE[m].gut })) })) : null,
    abbruchFrei: abbruchFrei(L), hindernis: hindernis(L),
  };
}
export function waehleWeg(L, k) {
  if (L.phase !== 'lager' || L.beute || L.kandidaten || !offeneWege(L).some(q => q.k === k)) return false;
  L.wahl = k; const weg = wegeHeute(L)[k]; if (weg.art !== 'ruhe') return true;
  return ruhigeNacht(L, weg);
}

// ---- Die Nacht vorbereiten -----------------------------------------------------------------------------------------------------------------------------------------------
export function aufstellung(L) {
  const weg = wegHeute(L, wegeHeute(L)[L.wahl]), hat = id => L.relikte.includes(id), Z = L.zweige.berg, zeug = Z && Z[0] === 'zeughaus' ? Z[1] : 0, linie = weg.art !== 'gegenstoss' && weg.boss !== 'geschuetz', da = L.getreue.filter(t => t.platz !== 'ruht');
  const arten = da.filter(t => t.mk.includes('drillmeister')).map(t => t.typ), kopf = hat('kopfgeld') ? 1.25 : 1;
  const N = { nacht: L.nacht, keim: L.keim, weg, atem: hat('sanduhr') ? 0 : 6, kette: hat('kette'), eigen: weg.boss ? bossEigen(L, weg) : [], wut: L.grad >= 8, ueberlaeufer: hat('soeldner') && !L.soeldner, herrLeben: kopf, bossLeben: MASS.boss * kopf * (weg.boss && geruht(L) ? 1.2 : 1), rang: feindRang(L.nacht) };
  const levels = [{ cards: Object.fromEntries(L.deck.map(id => [id, STUFE + (L.stufen[id] || 0)])), tower: STUFE, outer: STUFE, towerType: L.turm, runes: L.runen, forms: L.formen, feldherr: L.feldherr }, { cards: {}, tower: STUFE, outer: STUFE, towerType: DEFAULT_TOWER }];
  const lager = lagerDaten({ p: Object.fromEntries(Object.entries(L.kraefte).map(([id, l]) => [id, [...l]])), r: Object.fromEntries(L.relikte.map(id => [id, 1])), z: Object.fromEntries(Object.entries(L.zweige).map(([m, z]) => [m, [...z]])), drill: Object.fromEntries(arten.map(t => [t, 1])),
    auf: { bauten: L.bauten.map(b => (b ? { ...b } : null)), getreue: da.map(t => ({ ...t, mk: [...t.mk] })), karren: weg.art === 'fluechtlinge', soeldner: hat('soeldner') && L.soeldner ? 4 : 0 } });
  return {
    name: weg.boss ? BELAGERER[weg.boss].name : weg.herr ? weg.herr.name : ARTEN[weg.art].name, gegner: weg.boss ? BELAGERER[weg.boss].name : weg.herr ? weg.herr.name : VOELKER[weg.volk].name, satz: weg.boss ? BELAGERER[weg.boss].regel : weg.art === 'ueberfall' ? VOELKER[weg.volk].text : ARTEN[weg.art].text,
    seed: hash(`${L.keim}|${L.nacht}|kampf`), decks: [[...L.deck], null], levels,
    rules: { ohneTuerme: true, linie, deckFrei: true, wetter: weg.wetter, mauer: { ...L.mauer }, haken: NACHT_HAKEN, lager, heilF: hat('krone') ? 0.5 : 1, kraftFixed: KRAFT, kraft: [(hat('sanduhr') ? 1.25 : 1) * (1 + 0.06 * zeug), 1], startKraft: (hat('glocke') ? 3 : 6) + (zeug ? 2 : 0),
      duration: ENDE[Math.max(3, weg.w.length)], overtime: 0, regie: regie(N), vorrat: [...new Set([...einheitenVon(weg), ...da.map(t => t.typ), ...L.bauten.filter(Boolean).map(b => BAUTEN[b.art].unit), ...(L.bauten.some(b => b && b.art === 'glocke') || hat('soeldner') ? ['raeuber'] : []), 'kiesel'])] },
  };
}
export const KRAFT = 1.35;   // Kraftfluss einer Nacht (Vielfaches des gewöhnlichen)
export function beginne(L) {
  if (!L || hindernis(L)) return null;
  L.phase = 'nacht'; L.laeuft = false;
  if (!L.abend) { // Rechnungen des Abends, nur beim ersten Versuch
    L.abend = true;
    L.soeldner = L.relikte.includes('soeldner') && L.vorraete >= 4; if (L.soeldner) L.vorraete -= 4;
    if (L.relikte.includes('schuldschein')) { if (L.vorraete >= 5) L.vorraete -= 5; else L.mauer.berg = Math.max(1, L.mauer.berg - 300); }
  }
  return aufstellung(L);
}
// Wer eine Nacht mittendrin verlässt, beginnt sie von vorn. Der Knopf im Pausenblatt wiegt schwer: Beim zweiten Mal ist sie verloren. Schließt das Telefon die App,
// zählt das halb und nur, wenn der Kampf schon läuft (nachtLaeuft): Dafür kann niemand etwas, aber umsonst wäre es ein Ausweg aus jeder verlorenen Nacht.
const ABBRUCH = 4;
export const nachtLaeuft = (L, zeit) => L.phase === 'nacht' && !L.laeuft && zeit > 10 && (L.laeuft = true);   // true genau einmal: dann speichern
export const abbruchFrei = L => ABBRUCH - L.versuche;   // bis 2: Der nächste Druck auf den Knopf beendet den Lauf, bei 1 auch die nächste Unterbrechung
export const vorbei = L => L.phase === 'ende' || (L.phase === 'nacht' && L.laeuft && abbruchFrei(L) <= 1);   // zu Ende, auch wenn noch niemand im Lager nachgesehen hat
export function unterbrochen(L, knopf = false) {
  if (L.phase !== 'nacht') return 'nichts';
  L.versuche += knopf ? 2 : L.laeuft ? 1 : 0; L.laeuft = false;
  if (L.versuche >= ABBRUCH) { ende(L, 'verlassen'); return 'verloren'; }
  L.phase = 'lager'; return 'lager';
}
function ende(L, wie) { L.phase = 'ende'; L.ende = wie; L.wahl = -1; L.beute = L.kandidaten = null; }
export function aufgeben(L) { if (L.phase === 'ende') return false; ende(L, L.gewonnen ? 'sieg' : 'aufgegeben'); return true; }

// ---- Nach der Nacht --------------------------------------------------------------------------------------------------------------------------------------------------------
export const punkteVon = L => Math.round(L.punkte * (1 + 0.15 * L.grad));
function heileGetreue(L, teil, bericht) {
  const ration = L.relikte.includes('ration'), leiche = L.relikte.includes('leichenkarren');
  for (const t of L.getreue) { const vor = t.hp; if (ration && L.vorraete >= 2) { L.vorraete -= 2; t.hp = 1; } else if (t.platz === 'ruht') t.hp = 1; else if (!leiche) t.hp = Math.min(1, t.hp + teil); if (t.platz === 'ruht') t.platz = 'berg'; if (t.hp > vor) bericht.geheilt.push({ nr: t.nr, name: t.name, vor, nach: t.hp }); if (t.mk.includes('langfinger')) L.vorraete += 2; if (t.mk.includes('saeufer')) L.vorraete = Math.max(0, L.vorraete - 1); }
}
const leererBericht = (L, weg) => ({ nacht: L.nacht, art: weg.art, name: weg.boss ? BELAGERER[weg.boss].name : weg.herr ? weg.herr.name : ARTEN[weg.art].name, sieg: true, dauer: 0, lohn: [], vorraete: 0, ziel: null, mauer: { vor: { ...L.mauer }, nach: null }, bauten: [], gefallen: [], befoerdert: [], merkmale: [], geheilt: [], besiegt: 0, notiz: [], ende: '', punkte: 0 });
function weiter(L, weg, b) { // in den nächsten Morgen
  b.mauer.nach = { ...L.mauer }; b.vorraete = L.vorraete; L.versuche = 0; L.laeuft = L.abend = false; L.wahl = -1; L.bericht = b;
  const letzte = !L.endlos && L.nacht >= naechteVon(L);
  if (ORT(L.nacht) === 3 || L.nacht > NAECHTE && !L.endlos) L.pfad = []; else L.pfad.push(weg.k);
  if (letzte) { L.gewonnen = true; L.punkte += 500; b.ende = 'sieg'; ende(L, 'sieg'); L.nacht++; return; }
  L.nacht++; L.phase = 'lager';
}
function ruhigeNacht(L, weg) {
  const b = leererBericht(L, weg);
  for (const m of MAUER_IDS) if (L.mauer[m] > 0) L.mauer[m] = Math.min(mauerMax(L, m), Math.round(L.mauer[m] + mauerMax(L, m) * 0.25 * (L.relikte.includes('krone') ? 0.5 : 1)));
  heileGetreue(L, 1, b); L.druck = 0; L.punkte += 40; b.punkte = 40; b.notiz.push('Es blieb still. Zu still.');
  weiter(L, weg, b); return b;
}
export function nachNacht(L, g) {
  if (L.phase !== 'nacht') return null;
  const weg = wegeHeute(L)[L.wahl], heute = wegHeute(L, weg), Z = g.regie, D = g.lager, b = leererBericht(L, weg), n = L.nacht, r = w(L, 'morgen');
  const da = nr => g.ents.find(e => e.getreu === nr && e.hp > 0);
  b.sieg = g.winner === 0; b.dauer = Math.round(g.time); b.besiegt = D.feinde; L.stat.besiegt += D.feinde; L.stat.eigene += D.eigene; L.stat.karten += Z.karten; L.stat.zeit += b.dauer;
  // Mauern, Bauten
  for (const m of MAUER_IDS) { const t = g.ents.find(e => e.side === 0 && e.kind === 'tower' && e.hp > 0 && (m === 'berg' ? e.main : !e.main && e.lane === (m === 'links' ? 0 : 1))), hp = t ? Math.min(mauerMax(L, m), Math.round(t.hp)) : 0; if (L.mauer[m] > 0 && hp <= 0) { L.stat.tuerme++; delete L.zweige[m]; } L.mauer[m] = hp; }
  L.bauten.forEach((q, i) => { if (!q) return; const e = g.ents.find(x => x.platzNr === i && x.hp > 0); if (q.art === 'fallgrube') return; if (!e) { b.bauten.push({ art: q.art, name: BAUTEN[q.art].name, platz: i, weg: true }); L.bauten[i] = null; } else { const hp = Math.max(0.05, e.hp / e.maxHp); if (hp < q.hp - 0.01) b.bauten.push({ art: q.art, name: BAUTEN[q.art].name, platz: i, weg: false, hp }); q.hp = Math.min(1, hp); } });
  // Getreue: wer gefallen ist, kommt auf die Tafel; wer lebt, wächst
  for (const t of [...L.getreue]) {
    if (t.platz === 'ruht') continue;
    const e = da(t.nr), tot = D.tote.find(q => q.nr === t.nr);
    if (!e) { const f = { name: t.name, typ: t.typ, rang: t.rang, xp: t.xp, siege: t.siege, nacht: n, von: tot ? tot.name || (tot.von ? einheitName(tot.von) : '') : '', mk: [...t.mk] }; L.gefallene.push(f); b.gefallen.push(f); L.getreue = L.getreue.filter(q => q !== t); continue; }
    t.siege += e.siege || 0; t.xp = Math.round((e.xp || 0) * 10) / 10; t.hp = clamp(e.hp / e.maxHp, 0.02, 1);
    const spur = { luft: e.nLuft || 0, riese: e.nRiese || 0, fern: istFern(t.typ) };
    if (e.rank > t.rang) { t.rang = Math.min(3, t.rang + 1); t.xp = Math.min(t.xp, RANG.ab[t.rang] + 1);   // höchstens ein Dienstgrad je Nacht
      b.befoerdert.push({ nr: t.nr, name: t.name, rang: t.rang, rangName: RANG.name[t.rang] }); if (t.mk.length < 3) { const m = neuesMerkmal(r, t.mk, { gut: r() < 0.8, spur }); if (m) { t.mk.push(m); b.merkmale.push({ nr: t.nr, name: t.name, mk: m }); } } }
    else if (t.hp < 0.2 && t.mk.length < 3 && r() < 0.5) { const m = neuesMerkmal(r, t.mk, { gut: false, spur }); if (m) { t.mk.push(m); b.merkmale.push({ nr: t.nr, name: t.name, mk: m }); } }
  }
  if (!b.sieg) { b.mauer.nach = { ...L.mauer }; b.ende = 'gefallen'; b.vorraete = L.vorraete; L.bericht = b; ende(L, 'gefallen'); return b; }
  // Lohn
  const lohn = lohnVon(L, weg), geld = (text, v) => { if (v) { b.lohn.push({ text, n: v }); L.vorraete = Math.max(0, L.vorraete + v); } }, kopf = L.relikte.includes('kopfgeld') ? 20 : 0;
  geld(weg.boss ? 'Belagerer' : ARTEN[weg.art].name, lohn.vorraete); let sorte = '', punkte = 100 + 10 * n; L.druck = 0;
  if (weg.art === 'fluechtlinge') { const k = g.ents.filter(e => e.karren && e.hp > 0).length; geld(`${k} von 3 Karren`, k * lohn.je); punkte += 15 * k; if (k) b.rekrut = true; else b.notiz.push('Kein Karren hat den Morgen erreicht.'); sorte = 'beute'; }
  if (weg.art === 'steinwacht') { if (Z.steinT >= STEINWACHT_ZIEL) { geld('Steine gehalten', lohn.mehr); punkte += 40; } else { L.druck = 0.2; b.notiz.push('Die Steine sind nicht gehalten. Die nächste Nacht wird schwerer.'); } sorte = 'beute'; }
  if (weg.art === 'gegenstoss') { if (Z.lagerTot) { geld('Ihr Lager', lohn.mehr); punkte += 60; sorte = 'lager'; } else { b.notiz.push('Ihr Lager steht noch.'); sorte = 'beute'; } }
  if (weg.art === 'kriegsherr') { if (Z.herrTot) { L.stat.herren++; punkte += 60; geld('Kopfgeld', kopf); sorte = 'relikt'; } else { b.notiz.push(`${weg.herr.name} ist entkommen.`); sorte = 'beute'; } }
  if (weg.boss) { if (Z.bossTot) { L.stat.belagerer++; punkte += 200; geld('Kopfgeld', kopf); sorte = 'relikt'; } else { b.notiz.push(`${BELAGERER[weg.boss].name} ist abgezogen, nicht besiegt.`); sorte = 'beute'; } }
  if (weg.art === 'ueberfall') sorte = 'beute';
  if (heute.ziel) { const ok = Z.zielOk(g); b.ziel = { id: heute.ziel.id, name: ZIELE[heute.ziel.id].name, text: zielText(heute.ziel), ok, lohn: ok ? zielLohn(n) : 0 }; if (ok) { geld('Zusatzziel', zielLohn(n)); L.stat.ziele++; punkte += 40; } }
  if (L.relikte.includes('leichenkarren')) geld('Leichenkarren', Math.min(10, Math.floor(D.eigene / 4)));
  punkte += Math.round(50 * MAUER_IDS.reduce((s, m) => s + L.mauer[m] / mauerMax(L, m), 0) / 3) + 10 * L.getreue.length; L.punkte += punkte; b.punkte = punkte;
  L.beute = sorte ? wuerfleBeute(L, sorte) : null;
  // Wer sich hervorgetan hat, bietet sich an: Dienstgrad vor Zahl der Bezwungenen
  const kand = g.ents.filter(e => e.side === 0 && e.kind === 'unit' && e.hp > 0 && !e.getreu && !e.gerufen && !e.clone && !e.wieder && taugt(e.type) && ((e.rank || 0) > 0 || (e.siege || 0) > 0)).sort((x, y) => (y.rank || 0) - (x.rank || 0) || (y.siege || 0) - (x.siege || 0)), arten = new Set(), l = [];
  for (const e of kand) { if (l.length >= 2 || arten.has(e.type)) continue; arten.add(e.type); const m = r() < 0.7 ? neuesMerkmal(r, [], { gut: r() < 0.7, spur: { luft: e.nLuft || 0, riese: e.nRiese || 0, fern: istFern(e.type) } }) : ''; l.push({ typ: e.type, name: neuerName(L, r, e.type, l), rang: Math.min(3, e.rank || 0), xp: Math.round((e.xp || 0) * 10) / 10, siege: e.siege || 0, hp: Math.round(clamp(e.hp / e.maxHp, 0.1, 1) * 100) / 100, mk: m ? [m] : [] }); }
  if (b.rekrut) { const typ = wahl(r, REKRUTEN); l.unshift({ typ, name: neuerName(L, r, typ, l), rang: 0, xp: 0, siege: 0, hp: 1, mk: [neuesMerkmal(r, [], { gut: r() < 0.75, spur: { fern: istFern(typ) } })], rekrut: true }); }
  L.kandidaten = l.length ? l : null;
  heileGetreue(L, 0.25 + (L.bauten.some(q => q && q.art === 'lazarett') ? 0.25 : 0), b);
  weiter(L, weg, b); return b;
}
const REKRUTEN = ['eisenwaechter', 'bolzenschuetzin', 'klingentaenzerin', 'speerwache', 'kegler', 'feldheilerin', 'splitterjaeger', 'raeuber', 'funkenweberin'];
export function ausharren(L) {
  if (L.phase !== 'ende' || L.ende !== 'sieg' || L.tag || L.endlos) return false;   // einmal je Lauf: Wer danach aufgibt, ist fertig
  L.endlos = true; L.phase = 'lager'; L.ende = ''; L.pfad = L.nacht > NAECHTE + 1 ? [0] : []; L.beute = wuerfleBeute(L, 'relikt'); return true;   // nach Nacht 13 (Grad 10) geht es mitten im vierten Abschnitt weiter
}

// ---- Meilensteine: einmalige Belohnungen nach Nächten und Graden. alt: Welle, altG: Gefahrenstufe der früheren Fassung – wer die Belohnung dort schon geholt hat,
// bekommt sie nicht noch einmal; wer sie dort verdient, aber nicht geholt hat, kann sie noch abholen. Die Werte schreibt progress.js gut.
export const MEILEN = [
  { id: 'n2', nacht: 2, alt: 5, t: 'gold', n: 100, grow: true }, { id: 'n4', nacht: 4, alt: 10, t: 'lucky', s: 2 }, { id: 'n6', nacht: 6, alt: 15, t: 'gems', n: 10 }, { id: 'n8', nacht: 8, alt: 20, t: 'jk', r: 'selten', n: 6, grow: true },
  { id: 'n10', nacht: 10, alt: 25, t: 'hero', n: 20 }, { id: 'n12', nacht: 12, alt: 30, t: 'runebox' }, { id: 'g0', grad: 0, alt: 35, t: 'lucky', s: 3 }, { id: 'g1', grad: 1, alt: 40, t: 'gems', n: 15, wild: 1 },
  { id: 'g2', grad: 2, altG: 1, t: 'gold', crate: 4 }, { id: 'g3', grad: 3, altG: 2, t: 'lucky', s: 2 }, { id: 'g4', grad: 4, altG: 3, t: 'gems', n: 15 }, { id: 'g5', grad: 5, alt: 50, t: 'hero', n: 40 },
  { id: 'g6', grad: 6, altG: 4, t: 'lucky', s: 4 }, { id: 'g7', grad: 7, altG: 5, t: 'hero', n: 30 }, { id: 'g8', grad: 8, alt: 60, t: 'lucky', s: 5 }, { id: 'g9', grad: 9, t: 'jk', r: 'episch', n: 4, grow: true }, { id: 'g10', grad: 10, t: 'runebox', wild: 2 },
];
export const meileName = m => (m.nacht ? `Nacht ${m.nacht} überstanden` : `Sieg auf Grad ${m.grad}`);
export const erreicht = (p, m) => { const s = p.surv; return (m.nacht ? s.nacht >= m.nacht : s.sieg >= m.grad) || (!!m.alt && s.best >= m.alt) || (!!m.altG && s.danger >= m.altG); };
export const geholt = (p, m) => p.surv.hol.includes(m.id);
export const meilen = p => MEILEN.map(m => ({ ...m, name: meileName(m), erreicht: erreicht(p, m), geholt: geholt(p, m) }));

// ---- Verbuchen: nach jeder Nacht und am Ende eines Laufs -------------------------------------------------------------------------------------------------------------------------
export const TAG_LOHN = { t: 'lucky', s: 3 }, TAG_ZIEL = 4;
export function buche(p, L, { wann = 0 } = {}) {
  const s = p.surv, fertig = L.nacht - 1, punkte = punkteVon(L), vorher = MEILEN.filter(m => erreicht(p, m)).map(m => m.id);
  const out = { nacht: fertig, punkte, rekordNacht: false, rekordPunkte: false, neuerGrad: 0, platz: 0, zaehlt: false, meilen: [], tag: null };
  if (fertig >= TAG_ZIEL && !L.gezaehlt) { L.gezaehlt = true; out.zaehlt = true; }
  if (!L.tag && fertig > s.nacht) { s.nacht = fertig; out.rekordNacht = true; }
  if (L.gewonnen && !L.tag && L.grad > s.sieg) { s.sieg = L.grad; const g = Math.min(GRAD_MAX, L.grad + 1); if (g > s.grad) { s.grad = g; out.neuerGrad = g; } }
  if (L.tag) { const t = s.tag && s.tag.tag === L.tag ? s.tag : null; if (t) { t.punkte = Math.max(t.punkte, punkte); t.nacht = Math.max(t.nacht, fertig); out.tag = { ...t, kann: t.nacht >= TAG_ZIEL && !t.geholt }; } }
  if (L.phase === 'ende') {
    const alt = s.liste.findIndex(q => q.id === L.id && q.keim === L.keim), e = { id: L.id, keim: L.keim, punkte, nacht: fertig, grad: L.grad, sieg: L.gewonnen, tag: L.tag, feldherr: L.feldherr, wann: Math.max(0, Math.floor(wann) || 0), tafel: L.gefallene.slice(-8).map(f => ({ name: f.name, typ: f.typ, rang: f.rang, siege: f.siege, nacht: f.nacht, von: f.von })) };
    if (alt >= 0) s.liste.splice(alt, 1); else s.runs++;   // weiter ausgeharrt: derselbe Lauf, nicht zweimal in der Liste
    if (punkte > s.punkte) { s.punkte = punkte; out.rekordPunkte = true; }
    if (fertig > 0 || punkte > 0) s.liste.push(e); s.liste.sort((x, y) => y.punkte - x.punkte || y.nacht - x.nacht); s.liste.length = Math.min(s.liste.length, TOP_LAEUFE); out.platz = s.liste.indexOf(e) + 1;
  }
  out.meilen = MEILEN.filter(m => erreicht(p, m) && !vorher.includes(m.id)).map(m => m.id);
  return out;
}
// Einen beendeten Lauf aus dem Spielstand nehmen (nach der Abrechnung)
export function schliesse(p, L) { for (const k of ['lauf', 'tagLauf']) if (p.surv[k] === L) p.surv[k] = null; }
export const laufVon = (p, tag = '') => { const L = tag ? p.surv.tagLauf : p.surv.lauf; return L && (!tag || L.tag === tag) ? L : null; };
export function tagStand(p, tag) {
  const h = hash('belagerung' + tag), t = p.surv.tag && p.surv.tag.tag === tag ? p.surv.tag : { tag, punkte: 0, nacht: 0, los: false, geholt: false }, L = laufVon(p, tag);
  const A = abschnitt({ keim: h || 1 }, 0);
  return { ...t, grad: 2, deck: tagDeck(tag), volk: VOELKER[A.volk].name, belagerer: BELAGERER[A.belagerer].name, laeuft: !!L && L.phase !== 'ende', offen: !t.los, kann: t.nacht >= TAG_ZIEL && !t.geholt };
}
// Welche Tagesbelagerung gilt: Ein angefangener Lauf und eine verdiente Belohnung von gestern gehen vor, sonst wären sie um Mitternacht verloren
export function tagJetzt(p, heute) { const L = p.surv.tagLauf, t = p.surv.tag; return L && L.phase !== 'ende' && L.tag !== heute ? L.tag : t && t.tag !== heute && t.nacht >= TAG_ZIEL && !t.geholt ? t.tag : heute; }
export function claimTag(p, tag, grant) { const t = p.surv.tag; if (!t || t.tag !== tag || t.geholt || t.nacht < TAG_ZIEL) return null; t.geholt = true; return grant(p, TAG_LOHN); }
// Zahl der Belohnungen, die unter „Modi“ warten
export const wartend = (p, heute) => MEILEN.filter(m => erreicht(p, m) && !geholt(p, m)).length + (tagStand(p, tagJetzt(p, heute)).kann ? 1 : 0);

// ---- Laden: strenge Prüfung. Was nicht stimmt, fällt weg; ein Lauf, dessen Kern nicht stimmt, ist keiner ---------------------------------------------------------------------------------
const zahl = (v, a, b, d = a) => (Number.isFinite(v) ? clamp(v, a, b) : d), ganz = (v, a, b, d = a) => Math.floor(zahl(v, a, b, d)), text = (v, n = 40) => (typeof v === 'string' ? v.slice(0, n) : ''), datum = v => (typeof v === 'string' && /^\d{4}-\d\d-\d\d$/.test(v) ? v : ''), liste = v => (Array.isArray(v) ? v : []), objekt = v => (v && typeof v === 'object' && !Array.isArray(v) ? v : {});
const karteDa = id => typeof id === 'string' && Object.hasOwn(CARDS, id) && CARDS[id].type !== 'tower', einheitDa = u => typeof u === 'string' && Object.hasOwn(UNITS, u), merkmale = v => [...new Set(liste(v).filter(m => typeof m === 'string' && Object.hasOwn(MERKMALE, m)))].slice(0, 3);
const kraftOk = (q, id) => typeof q === 'string' && Object.hasOwn(POWERS, q) && powerFits(q, id);
const kopf = t => ({ typ: t.typ, name: text(t.name, 32) || 'Namenlos', rang: ganz(t.rang, 0, 3), xp: zahl(t.xp, 0, 999), siege: ganz(t.siege, 0, 9999), mk: merkmale(t.mk) });
function beutePruefen(b) {
  b = objekt(b); if (b.t === 'karte' && karteDa(b.id)) return { t: 'karte', id: b.id, p: kraftOk(b.p, b.id) ? b.p : '' };
  if (b.t === 'kraft' && karteDa(b.id) && kraftOk(b.p, b.id)) return { t: 'kraft', p: b.p, id: b.id };
  if (b.t === 'relikt' && RELIKT_IDS.includes(b.id)) return { t: 'relikt', id: b.id };
  if (b.t === 'getreu' && einheitDa(b.typ) && taugt(b.typ)) return { t: 'getreu', typ: b.typ, name: text(b.name, 32) || 'Namenlos', mk: merkmale(b.mk) };
  return b.t === 'vorrat' ? { t: 'vorrat', n: ganz(b.n, 0, 60) } : null;
}
export function laden(d) {
  d = objekt(d); if (d.v !== 1 || !Number.isInteger(d.keim) || !(d.nacht >= 1 && d.nacht <= 999)) return null;
  const deck = [...new Set(liste(d.deck).filter(karteDa))].slice(0, DECK_MAX); if (deck.length < DECK_MIN) return null;
  const phase = ['lager', 'nacht', 'ende'].includes(d.phase) ? d.phase : null; if (!phase) return null;
  const L = {
    v: 1, id: text(d.id, 16) || '1', keim: d.keim >>> 0 || 1, tag: datum(d.tag), grad: ganz(d.grad, 0, GRAD_MAX), feldherr: Object.hasOwn(FELDHERREN, d.feldherr) ? d.feldherr : 'konrad', turm: TOWER_IDS.includes(d.turm) ? d.turm : DEFAULT_TOWER, nacht: ganz(d.nacht, 1, 999), phase, wahl: -1, pfad: [],
    versuche: ganz(d.versuche, 0, ABBRUCH), laeuft: !!d.laeuft, abend: !!d.abend, druck: zahl(d.druck, 0, 0.5), endlos: !!d.endlos, gewonnen: !!d.gewonnen, ende: phase === 'ende' ? text(d.ende, 12) || 'gefallen' : '', soeldner: !!d.soeldner, vorraete: ganz(d.vorraete, 0, 9999), gekauft: {}, mauer: {}, zweige: {}, deck,
    pool: [...new Set(liste(d.pool).filter(id => karteDa(id) && brauchbar(id)))], runen: liste(d.runen).filter(id => Object.hasOwn(RUNES, id)), formen: liste(d.formen).filter(id => HERO_FORM_IDS.includes(id)), stufen: {}, kraefte: {}, relikte: [...new Set(liste(d.relikte).filter(id => RELIKT_IDS.includes(id)))],
    bauten: [0, 1, 2, 3].map(i => { const b = objekt(liste(d.bauten)[i]); return BAU_IDS.includes(b.art) ? { art: b.art, hp: zahl(b.hp, 0.01, 1, 1), seit: ganz(b.seit, 1, 999), preis: ganz(b.preis, 0, 99) } : null; }), getreue: [], gefallene: [], nr: 1, beute: null, kandidaten: null, bericht: null, punkte: ganz(d.punkte, 0, 9999999),
    stat: Object.fromEntries(['besiegt', 'eigene', 'herren', 'belagerer', 'ziele', 'karten', 'zeit', 'tuerme'].map(k => [k, ganz(objekt(d.stat)[k], 0, 9999999)])), gezaehlt: !!d.gezaehlt,
  };
  if (!L.endlos && L.nacht > naechteVon(L) + (phase === 'ende' ? 1 : 0)) return null;
  for (const k of ['flicken', 'turm', 'zweig', 'entlasse', 'heile', 'bau']) { const v = ganz(objekt(d.gekauft)[k], 0, 999); if (v) L.gekauft[k] = v; }
  for (const m of MAUER_IDS) L.mauer[m] = ganz(objekt(d.mauer)[m], 0, mauerMax(L, m));
  if (L.mauer.berg <= 0 && phase !== 'ende') return null;
  for (const m of MAUER_IDS) { const z = liste(objekt(d.zweige)[m]); if (L.mauer[m] > 0 && Object.hasOwn(ZWEIGE, z[0] || '') && (ZWEIGE[z[0]].wo === 'berg') === (m === 'berg')) L.zweige[m] = [z[0], ganz(z[1], 1, 2)]; }
  for (const id of deck) { const st = ganz(objekt(d.stufen)[id], 0, SCHULUNG_MAX), kr = [...new Set(liste(objekt(d.kraefte)[id]).filter(q => kraftOk(q, id)))].slice(0, MAX_POWERS); if (st) L.stufen[id] = st; if (kr.length) L.kraefte[id] = kr; }
  for (const t of liste(d.getreue)) if (t && einheitDa(t.typ) && taugt(t.typ) && L.getreue.length < getreueMax(L)) { const nr = Number.isInteger(t.nr) && t.nr > 0 && t.nr < 1e6 && !L.getreue.some(q => q.nr === t.nr) ? t.nr : L.getreue.reduce((a, q) => Math.max(a, q.nr), ganz(d.nr, 1, 1e6)) + 1; L.getreue.push({ nr, ...kopf(t), hp: zahl(t.hp, 0.02, 1, 1), platz: ['links', 'rechts', 'berg', 'ruht'].includes(t.platz) ? t.platz : 'berg', seit: ganz(t.seit, 1, 999) }); }
  L.nr = L.getreue.reduce((a, q) => Math.max(a, q.nr + 1), ganz(d.nr, 1, 1e6));
  for (const f of liste(d.gefallene).slice(-40)) if (f && einheitDa(f.typ)) L.gefallene.push({ ...kopf(f), nacht: ganz(f.nacht, 1, 999), von: text(f.von, 40) });
  if (phase !== 'ende') { const m = karteVon(L); liste(d.pfad).slice(0, L.nacht - m.erste).forEach((k, i) => { if (Number.isInteger(k) && m.naechte[i] && m.naechte[i][k]) L.pfad.push(k); }); if (L.pfad.length < L.nacht - m.erste) return null; }
  if (phase === 'lager') {
    const b = liste(d.beute).map(beutePruefen).filter(Boolean).slice(0, 4), k = liste(d.kandidaten).filter(q => q && einheitDa(q.typ) && taugt(q.typ)).slice(0, 3);
    if (b.length) L.beute = b; if (k.length) L.kandidaten = k.map(q => ({ ...kopf(q), hp: zahl(q.hp, 0.02, 1, 1), ...(q.rekrut ? { rekrut: true } : {}) }));
  }
  if (phase !== 'ende' && offeneWege(L).some(q => q.k === d.wahl)) L.wahl = d.wahl;
  if (phase === 'nacht' && L.wahl < 0) L.phase = 'lager';
  return L;
}
// Alles unter profile.surv. best, got, runs, danger, dgot, high und top stammen aus der früheren Fassung (Wellen und Gefahrenstufen): best, danger und runs bleiben
// als Nachweis erreichter Meilensteine, got und dgot werden in hol übertragen, die alte Bestenliste (top, high) steht in alt weiter. Eine verdiente, nicht geholte
// Tagesbelohnung (daily) legt progress.js beim ersten Laden als Truhe ins Lager.
export const altTag = raw => { const d = objekt(objekt(raw).daily); return ganz(d.wave, 0, 9999) >= 10 && !d.got; };
function altLaden(d) {
  const a = objekt(d.alt), top = liste(a.top || d.top).map(q => { q = objekt(q); return { punkte: ganz(q.punkte ?? q.score, 0, 99999999), welle: ganz(q.welle ?? q.wave, 0, 9999), gefahr: ganz(q.gefahr ?? q.danger, 0, 5) }; }).filter(q => q.welle > 0).slice(0, 8);
  const punkte = Math.max(ganz(a.punkte ?? d.high, 0, 99999999), ...top.map(q => q.punkte)), welle = Math.max(ganz(d.best, 0, 9999), ...top.map(q => q.welle));
  return welle > 0 ? { welle, punkte, top } : null;
}
export function survLoad(raw) {
  const d = objekt(raw), hol = new Set(liste(d.hol).filter(id => MEILEN.some(m => m.id === id)));
  for (const m of MEILEN) if ((m.alt && liste(d.got).includes(m.alt)) || (m.altG && liste(d.dgot).includes(m.altG))) hol.add(m.id);
  const t = objekt(d.tag), sieg = ganz(d.sieg, -1, GRAD_MAX, -1);
  const zeile = q => { q = objekt(q); return { id: text(q.id, 16), keim: ganz(q.keim, 0, 4294967295), punkte: ganz(q.punkte, 0, 99999999), nacht: ganz(q.nacht, 0, 999), grad: ganz(q.grad, 0, GRAD_MAX), sieg: !!q.sieg, tag: datum(q.tag), feldherr: Object.hasOwn(FELDHERREN, q.feldherr) ? q.feldherr : 'konrad', wann: ganz(q.wann, 0, 9e15), tafel: liste(q.tafel).filter(f => f && einheitDa(f.typ)).slice(0, 8).map(f => ({ name: text(f.name, 32), typ: f.typ, rang: ganz(f.rang, 0, 3), siege: ganz(f.siege, 0, 9999), nacht: ganz(f.nacht, 0, 999), von: text(f.von, 40) })) }; };
  return {
    best: ganz(d.best, 0, 9999), danger: ganz(d.danger, 0, 5), runs: ganz(d.runs, 0, 999999), alt: altLaden(d), hol: [...hol], nacht: ganz(d.nacht, 0, 999), sieg, grad: ganz(Math.max(sieg + 1, Number.isFinite(d.grad) ? d.grad : 0), 0, GRAD_MAX), punkte: ganz(d.punkte, 0, 99999999),
    liste: liste(d.liste).map(zeile).filter(q => q.nacht > 0 || q.punkte > 0).sort((a, b) => b.punkte - a.punkte).slice(0, TOP_LAEUFE), feldherr: Object.hasOwn(FELDHERREN, d.feldherr) ? d.feldherr : '',
    tipps: [...new Set(liste(d.tipps).filter(q => typeof q === 'string' && q.length < 16))].slice(0, 40),   // einmalige Hinweise, die schon zu lesen waren
    tag: datum(t.tag) ? { tag: t.tag, punkte: ganz(t.punkte, 0, 99999999), nacht: ganz(t.nacht, 0, 999), los: !!t.los, geholt: !!t.geholt } : null, lauf: laden({ ...objekt(d.lauf), tag: '' }), tagLauf: datum(objekt(d.tagLauf).tag) ? laden(d.tagLauf) : null,
  };
}

// ---- Der Computer im Lager (Zeitraffer, Abstimmung) ------------------------------------------------------------------------------------------------------------------------------------
// Grobe Güte einer Karte beim Halten der Linie: Leben und Schaden je Kraft, dazu Fläche, Reichweite, Luftabwehr
export function kartenWert(id) {
  const c = CARDS[id]; if (c.type === 'spell') return c.mirror ? 0.4 : c.heal ? 0.7 : 1.0;
  let hp = 0, dps = 0, extra = 1; for (const [u, k] of c.mix || [[c.unit, c.count || 1]]) { const q = UNITS[u]; if (!q) continue; hp += (q.hp + (q.shield || 0)) * k * (q.building ? 0.6 : 1); dps += (q.dmg || 0) / (q.kamikaze ? 4 : q.atk || 1) * k * (q.splash ? 1.6 : 1); extra = Math.max(extra, (q.range >= 3 ? 1.15 : 1) * (q.hitsAir ? 1.12 : 1)); }
  return clamp(Math.sqrt(hp * dps) / (170 * Math.pow(c.cost, 0.95)) * extra, 0.2, 2);
}
const getreuWert = t => (UNITS[t.typ].hp > 500 ? 1 : 0.6) * (UNITS[t.typ].splash || UNITS[t.typ].line ? 1.25 : 1) * (1 + 0.35 * t.rang) * (0.7 + 0.3 * t.hp) * t.mk.reduce((f, m) => f * (MERKMALE[m].gut ? 1.15 : 0.88), 1);
function beuteWert(L, b) {
  if (b.t === 'relikt') return RELIKTE[b.id].wert * (b.id === 'schuldschein' && L.nacht > 9 ? 0.5 : 1) * (b.id === 'ahnenwaffen' || b.id === 'eidring' ? 0.4 + 0.35 * L.getreue.length : 1);
  if (b.t === 'getreu') return 7; if (b.t === 'vorrat') return b.n / 4;
  if (b.t === 'kraft') return [3.4, 5, 7][POWERS[b.p].rar] * (0.7 + 0.4 * kartenWert(b.id));
  const alt = Math.min(...L.deck.map(kartenWert)), neu = kartenWert(b.id); return (neu - (L.deck.length >= 8 ? alt : 0.6)) * 6 + (b.p ? 3 : 0);
}
export function wegGefahr(L, weg) {
  if (weg.art === 'ruhe') return 0;
  const q = wegHeute(L, weg), wetter = { '': 0, frost: 3, nebel: 3, regen: 1, blutmond: 5, sturm: 0 }[q.wetter] || 0;
  return wegWert(q) + wetter + (weg.herr ? 7 + L.nacht * 0.5 : 0) + ({ gegenstoss: 4 + 1.5 * L.nacht, steinwacht: 1 }[weg.art] || 0);
}
export function lagerKi(L, klug = true, r = w(L, klug ? 'ki' : 'zufall')) {
  for (let runde = 0; runde < 6 && L.phase === 'lager'; runde++) {
    if (L.beute) {
      let i = klug ? 0 : Math.floor(r() * L.beute.length); if (klug) L.beute.forEach((b, k) => { if (beuteWert(L, b) > beuteWert(L, L.beute[i])) i = k; });
      const schwach = klug ? [...L.deck].sort((a, b) => kartenWert(a) - kartenWert(b))[0] : wahl(r, L.deck);
      if ((klug && beuteWert(L, L.beute[i]) < 1.2) || !nimmBeute(L, i, schwach)) nimmBeute(L, -1);
    }
    if (L.kandidaten) {
      const i = klug ? L.kandidaten.reduce((a, k, j) => (getreuWert(k) > getreuWert(L.kandidaten[a]) ? j : a), 0) : Math.floor(r() * (L.kandidaten.length + 1)) - 1, voll = L.getreue.length >= getreueMax(L), schw = [...L.getreue].sort((a, b) => getreuWert(a) - getreuWert(b))[0];
      if (i < 0 || (voll && (!klug || getreuWert(L.kandidaten[i]) < getreuWert(schw) * 1.1))) nimmGetreuen(L, -1); else nimmGetreuen(L, i, voll ? schw.nr : 0);
    }
    if (!klug) { // kauft, was ihm in die Hände fällt
      for (let k = 0, n = Math.floor(r() * 5); k < n; k++) { const l = waren(L).filter(q => q.moeglich); if (l.length) kaufe(L, wahl(r, l).id, wahl(r, [0, 1, 2, 3].filter(i => !L.bauten[i]).concat(L.bauten.every(Boolean) ? [0] : []))); }
      for (const t of L.getreue) t.platz = wahl(r, ['links', 'rechts', 'berg', 'ruht']);
      const erg = waehleWeg(L, wahl(r, offeneWege(L)).k); if (erg === true) return L; continue;
    }
    const teil = MAUER_IDS.map(m => L.mauer[m] / mauerMax(L, m)), berg = teil[0], wund = L.getreue.length ? L.getreue.reduce((s, t) => s + t.hp, 0) / L.getreue.length : 1, not = (berg < 0.45 ? 1 : 0) + (teil[1] <= 0 ? 0.6 : teil[1] < 0.35 ? 0.4 : 0) + (teil[2] <= 0 ? 0.6 : teil[2] < 0.35 ? 0.4 : 0) + (wund < 0.45 ? 0.4 : 0);
    const nutzen = q => { const l = lohnVon(L, q); return q.art === 'ruhe' ? 16 * not - 5 : l.vorraete * 0.5 + (l.je ? 11 : 0) + (l.mehr || 0) * 0.35 + (q.herr || q.boss ? 7 : 3) - (wegGefahr(L, q) - heer(L.nacht) / Math.pow(1.17, feindRang(L.nacht))) * (0.35 + 0.35 * not); };   // Gefahr zählt gegenüber einer gewöhnlichen Nacht
    const wege = offeneWege(L).sort((a, b) => nutzen(b) - nutzen(a)), weg = wege[0];
    if (weg.art === 'ruhe') { einkauf(L, weg, true); waehleWeg(L, weg.k); continue; }
    einkauf(L, weg, false); waehleWeg(L, weg.k); return L;
  }
  return L;
}
function einkauf(L, weg, sparen) {
  const vor = id => { const q = waren(L).find(x => x.id === id); return !!q && q.moeglich; }, teil = m => L.mauer[m] / mauerMax(L, m), q = wegHeute(L, weg), wellen = wellenVon(q, L.relikte.includes('kette'));
  const last = [0, 0]; for (const wl of wellen) for (const v of wl.verbaende) { const s = v.trupp.reduce((a, t) => a + t.n * (UNITS[t.unit].hp || 100), 0); if (v.bruecke === 0 || v.bruecke === 1) last[v.bruecke] += s; else { last[0] += s / 2; last[1] += s / 2; } }
  if (weg.herr) last[weg.herr.br] += 4000;
  const schwer = last[0] >= last[1] ? 0 : 1, mass = wellen.reduce((s, x) => s + x.verbaende.reduce((a, v) => a + v.trupp.reduce((c, t) => c + t.n, 0), 0), 0) > 28 + 7 * L.nacht;
  // Getreue: Verwundete ruhen, sonst dorthin, wo es brennt
  const da = [...L.getreue].sort((a, b) => getreuWert(b) - getreuWert(a)); da.forEach((t, i) => { t.platz = t.hp < 0.45 && !weg.boss ? 'ruht' : i === 0 ? (schwer ? 'rechts' : 'links') : i === 1 ? (schwer ? 'links' : 'rechts') : 'berg'; });
  for (let i = 0; i < 16; i++) {
    const spar = sparen ? 24 : 0, darf = id => vor(id) && L.vorraete - waren(L).find(x => x.id === id).preis >= spar;
    if (teil('berg') < 0.5 && darf('flicken:berg')) { kaufe(L, 'flicken:berg'); continue; }
    const tot = ['links', 'rechts'].find(m => L.mauer[m] <= 0); if (tot && L.nacht < 12) { if (darf(`turm:${tot}`)) { kaufe(L, `turm:${tot}`); continue; } if (teil('berg') > 0.6 && !weg.boss) break; }
    const wehr = ['links', 'rechts'].filter(m => L.mauer[m] > 0 && teil(m) < 0.4).sort((a, b) => teil(a) - teil(b))[0]; if (wehr && darf(`flicken:${wehr}`)) { kaufe(L, `flicken:${wehr}`); continue; }
    const kaputt = L.bauten.findIndex(b => b && b.hp < 0.55); if (kaputt >= 0 && darf(`bessern:${kaputt}`)) { kaufe(L, `bessern:${kaputt}`); continue; }
    const wund = L.getreue.find(t => t.platz !== 'ruht' && t.hp < 0.65); if (wund && darf(`heile:${wund.nr}`)) { kaufe(L, `heile:${wund.nr}`); continue; }
    const hat = art => L.bauten.filter(b => b && b.art === art).length, frei = a => [...a].find(k => !L.bauten[k]);
    const eis = weg.wetter === 'frost' || L.relikte.includes('wintersplitter'), hinten = schwer ? [3, 2] : [2, 3], vorn = schwer ? [1, 0] : [0, 1], plan = [['feuerbecken', hinten, weg.wetter === 'nebel' ? 1 : 0], ['ballista', hinten, 1], ['palisade', vorn, eis ? 0 : 1], ['lazarett', hinten, L.nacht > 4 && L.getreue.length > 1 ? 1 : 0], ['fallgrube', vorn, mass ? 1 : 0], ['glocke', hinten, 1], ['ballista', hinten, 2], ['palisade', vorn, eis ? 0 : 2]].find(([art, pl, n]) => hat(art) < n && frei(pl) !== undefined && darf(`bau:${art}`));
    if (plan) { baue(L, plan[0], frei(plan[1])); continue; }
    const z = ['links', 'rechts'].flatMap(m => (L.mauer[m] > 0 && teil(m) > 0.45 ? (L.zweige[m] ? [`zweig:${m}:${L.zweige[m][0]}`] : [`zweig:${m}:${mass ? 'oel' : 'bolzen'}`]) : [])).concat(['zweig:berg:' + (L.zweige.berg ? L.zweige.berg[0] : teil('berg') < 0.7 ? 'pech' : 'zeughaus')]).find(darf);
    if (z) { kaufe(L, z); continue; }
    const flick = MAUER_IDS.filter(m => L.mauer[m] > 0 && teil(m) < 0.8).sort((a, b) => teil(a) - teil(b))[0]; if (flick && darf(`flicken:${flick}`)) { kaufe(L, `flicken:${flick}`); continue; }
    const beste = L.deck.filter(id => CARDS[id].type !== 'spell' && !CARDS[id].mirror && (L.stufen[id] || 0) < SCHULUNG_MAX).sort((a, b) => kartenWert(b) * (1 + 0.2 * kraefteVon(L, b).length) - kartenWert(a) * (1 + 0.2 * kraefteVon(L, a).length))[0]; if (beste && darf(`schule:${beste}`)) { kaufe(L, `schule:${beste}`); continue; }
    break;
  }
}
export { waffeVon, ruestungVon, verband };
