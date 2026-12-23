// Der Feldzug: 21 Einsätze in fünf Kapiteln mit fester Handlung, eigenen Siegbedingungen, drei Zielen je Einsatz und
// Feldherren, die sich unterwegs anschließen. Reine Logik und Texte ohne Bildschirm; die Anzeige steht in feldzug-ui.js.
//   art 'sieg'    gewöhnliche Schlacht: wer am Ende mehr Türme hat
//   art 'halten'  der Bergfried muss stehen, bis Entsatz kommt; der Gegner schickt feste Wellen und spielt keine Karten
//   art 'sturm'   der feindliche Bergfried muss vor Ablauf der Zeit fallen
//   art 'steine'  gehaltene Furtsteine bringen Punkte; wer zuerst das Ziel erreicht, siegt
//   art 'boss'    ein übermächtiger Gegner mit angekündigten Schlägen muss fallen
// Der Spielkern (sim.js) kennt davon nur rules.regie: ein Objekt mit schritt(api, g, dt) und ende(g).
import { CARD_IDS, UNITS, RUNES, DEFAULT_TOWER } from './cards.js';
import { HERO_FORM_IDS } from './helden.js';
import * as TK from './taktik.js';

export const KAPITEL = [
  { name: 'Die Grenze brennt', text: 'Die Runenfurt ist der einzige Übergang im Umkreis von sechs Tagesmärschen. Wer sie hält, hält das Tal. Seit gestern Nacht brennen die Wachfeuer auf der falschen Seite.' },
  { name: 'Der Winterzug', text: 'Die Goblins liefen nicht vor dir davon, sondern vor dem, was hinter ihnen kam. Der Norden zieht nach Süden, hungrig und in geschlossener Reihe.' },
  { name: 'Die Toten stehen auf', text: 'Seit die Runensteine wieder leuchten, bleiben die Gefallenen nicht liegen. Erst waren es die Alten aus den Hügelgräbern. Jetzt sind es deine eigenen Leute.' },
  { name: 'Asche', text: 'Der Inquisitor hat ein Mittel gegen die Toten gefunden. Er brennt alles nieder, was sterben könnte.' },
  { name: 'Die Furt', text: 'Alle Wege haben hierher zurückgeführt.' },
];

// Wellen: [Sekunde, Einheit, Anzahl, Brücke (0 links, 1 rechts, 2 beide)] · feldherr: dessen Eigenheit und Befehl gelten für den Gegner ·
// banner: So heißt sein Banner, wenn dieser Feldherr längst auf deiner Seite steht oder nie auf der anderen stand (sonst dessen Name und Bild)
export const EINSAETZE = [
  // ---- I ----
  { id: '1-1', kap: 0, ort: 0, stufe: 1, art: 'sieg', name: 'Rauch über Moosgrund', gegner: 'Schrak Rattenzahn', ki: 'leicht',
    text: 'Ein Goblinrudel hat das Gehöft am Westufer geplündert. Sie sind betrunken, sie sind laut und sie rechnen nicht mit dir. Räum das Ufer.',
    deck: 'wurzelwichte dornwerfer wichtwurf wurzelrotte knallfrosch blasrohrwicht erdloch wueterich', rules: {},
    ziele: [['kronen', 3], ['mauer', 90]], lohn: { t: 'gold', n: 150, grow: true } },
  { id: '1-2', kap: 0, ort: 1, stufe: 1, art: 'steine', punkte: 60, name: 'Die Steine erwachen', gegner: 'Schrak Rattenzahn', ki: 'leicht',
    text: 'An beiden Brücken stehen Runensteine, älter als jede Karte. Heute Morgen haben sie angefangen zu glühen. Wer daneben steht, dem geht der Atem leichter. Die Goblins haben es auch gemerkt.',
    deck: 'wurzelwichte dornwerfer keilerrotte wurzelrotte torknacker blasrohrwicht hagelschauer wueterich', rules: { kraft: [null, 1] },
    ziele: [['beide', 20], ['zeit', 70]], lohn: { t: 'lucky', s: 1 } },
  { id: '1-3', kap: 0, ort: 2, stufe: 2, art: 'halten', dauer: 110, name: 'Bis der Nebel steigt', gegner: 'Das Rudel', frei: 'borin',
    text: 'Der alte Wehrturm im Nebelhain hat vier Männer Besatzung und einen Wallmeister, der sich weigert zu gehen. Wenn die Sonne den Nebel frisst, ist der Entsatz da. Bis dahin steht ihr allein.',
    deck: 'wurzelwichte', wellen: [[4, 'wicht', 7, 0], [14, 'wicht', 9, 1], [26, 'rankenreiterin', 4, 0], [34, 'nachtfalter', 9, 2], [44, 'keiler', 7, 1], [56, 'wicht', 11, 2], [66, 'rankenreiterin', 5, 1], [76, 'dornwerfer', 9, 0], [84, 'astriese', 2, 0], [92, 'wicht', 14, 2], [98, 'keiler', 9, 2]],
    ziele: [['turm'], ['mauer', 45]], lohn: { t: 'gold', n: 200, grow: true } },
  { id: '1-4', kap: 0, ort: 1, stufe: 2, art: 'sieg', name: 'Lange Finger', gegner: 'Kettenhund Ravik', ki: 'mittel',
    text: 'Den Goblins verkauft jemand gute Klingen. Die Spur führt zu einem Lager entlaufener Söldner auf der anderen Seite der Graufurt. Ravik war einmal Hauptmann. Er weiß, was er tut.',
    deck: 'flussraeuber raeuberlager wegelagerin muehlenbande bolzenschuetzin stammlaeufer hohlstamm wueterich', rules: { towerHp: [null, 1.1], kraft: [null, 0.8] },
    ziele: [['rang', 3], ['mauer', 85]], lohn: { t: 'jk', r: 'selten', n: 6 } },
  { id: '1-5', kap: 0, ort: 0, stufe: 3, art: 'boss', name: 'Der Pfahlträger', gegner: 'Mogg Pfahlträger', ki: 'leicht', frei: 'fuchs',
    text: 'Der Späher zählt drei Dutzend Goblins und einen Oger. Dann korrigiert er sich: Der Oger zähle mehr als die drei Dutzend. Schützen halten ihn beschäftigt. Holt er aus, räum das Ufer. Danach hast du ein paar Atemzüge, bis er wieder ausholt.',
    boss: { unit: 'astriese', leben: 14200, schaden: 1.35, x: 9, y: 9, kunst: 'stampfer', alle: 9, ruf: ['wicht', 4] },
    deck: 'wurzelwichte dornwerfer wurzelrotte blasrohrwicht wueterich keilerrotte hagelschauer wichtwurf', rules: { kraft: [null, 0.55] },
    ziele: [['turm'], ['zeit', 60]], lohn: { t: 'lucky', s: 2 } },
  // ---- II ----
  { id: '2-1', kap: 1, ort: 4, stufe: 4, art: 'sieg', name: 'Erster Schnee', gegner: 'Hallgrim Eisbart', ki: 'mittel', feldherr: 'grimma',
    text: 'Auf der Sturmhöhe liegt der Schnee vier Wochen zu früh. Darin stehen Männer in Fell und Eisen und warten, dass du den ersten Schritt machst.',
    deck: 'sturmbrueder frostschamane eisbrocken sichelwerfer frostling eiswurf wueterich trommelschlaeger', rules: { kraft: [null, 0.9] },
    ziele: [['kronen', 2], ['zauber', 3]], lohn: { t: 'gold', n: 250, grow: true } },
  { id: '2-2', kap: 1, ort: 3, stufe: 4, art: 'halten', dauer: 130, name: 'Der Pass', gegner: 'Vorhut des Nordens',
    text: 'Die Eisenklamm ist an der engsten Stelle elf Schritte breit. Hinter dir ziehen vierhundert Menschen mit Karren und Vieh. Sie brauchen zwei Stunden. Du hast sie versprochen.',
    deck: 'sturmbrueder', wellen: [[4, 'sturmbruder', 2, 0], [14, 'raeuber', 5, 1], [26, 'torknacker', 3, 2], [36, 'sichelwerfer', 2, 0], [46, 'raeuber', 6, 2], [58, 'eisbrocken', 3, 1], [62, 'frostschamane', 2, 1], [74, 'sturmbruder', 5, 2], [88, 'stammlaeufer', 2, 0], [96, 'hornbulle', 3, 1], [106, 'raeuber', 10, 2], [116, 'sturmbruder', 5, 2]],
    ziele: [['turm'], ['mauer', 60]], lohn: { t: 'lucky', s: 2 } },
  { id: '2-3', kap: 1, ort: 3, stufe: 5, art: 'sturm', dauer: 170, name: 'Die gefrorene Feste', gegner: 'Signy Steinbrecher', ki: 'mittel', feldherr: 'borin', banner: 'des Nordens',
    text: 'Signys Feste versorgt den ganzen Zug mit Korn. Heute Nacht soll Verstärkung kommen. Bis dahin muss der Bergfried fallen, sonst sitzt du zwischen zwei Heeren.',
    deck: 'schildknappen steinschleuder frostschamane eisenwaechter kesselturm weitschuetzin schuetzenbund frostnacht', bergF: 0.45, rules: { kraft: [null, 0.58] },
    ziele: [['zeit', 130], ['beide', 60]], lohn: { t: 'jk', r: 'selten', n: 10 } },
  { id: '2-4', kap: 1, ort: 8, stufe: 5, art: 'steine', punkte: 80, name: 'Zwei Steine, ein Winter', gegner: 'Hallgrim Eisbart', ki: 'mittel', feldherr: 'grimma',
    text: 'Um die Furtsteine schmilzt der Schnee. Hallgrims Leute lagern ihre Verwundeten darum, und die Verwundeten stehen wieder auf. Nimm ihm die Steine, oder du kämpfst jeden Mann zweimal.',
    deck: 'sturmbrueder frostschamane eisbrocken sichelwerfer hornbulle eiswurf wueterich trommelschlaeger', rules: { kraft: [null, 1.05] },
    ziele: [['beide', 25], ['zeit', 90]], lohn: { t: 'gold', n: 350, grow: true } },
  { id: '2-5', kap: 1, ort: 4, stufe: 6, art: 'boss', name: 'Das Tier aus dem Norden', gegner: 'Der Gehörnte', ki: 'mittel', frei: 'grimma',
    text: 'Es zog den Zug nicht an, es trieb ihn. Hallgrims Clan ist tot, nur seine Tochter steht noch, mit einem gebrochenen Arm und einer Axt. Sie will nicht gerettet werden. Sie will mit.',
    boss: { unit: 'panzerbaer', leben: 15500, schaden: 0.9, x: 9, y: 8, kunst: 'stampfer', alle: 10, ruf: ['sturmbruder', 1] },
    deck: 'wueterich sichelwerfer frostling eisbrocken frostschamane sturmbrueder eiswurf keilerrotte', rules: { kraft: [null, 0.6] },
    ziele: [['turm'], ['zeit', 60]], lohn: { t: 'lucky', s: 3 } },
  // ---- III ----
  { id: '3-1', kap: 2, ort: 2, stufe: 7, art: 'sieg', name: 'Was im Nebel geht', gegner: 'Die Schweigenden', ki: 'mittel', feldherr: 'ysolde',
    text: 'Die Wachen im Nebelhain melden Schritte, aber keine Stimmen. Ein Trupp in alter Rüstung, sagen sie. Sehr alter Rüstung.',
    deck: 'kieselbande schildknappen zuendler kieseltrio nachtfalter kieselhaufen fasstraeger geroellfeld', rules: { kraft: [null, 0.86] },
    ziele: [['kronen', 2], ['mauer', 85]], lohn: { t: 'gold', n: 400, grow: true } },
  { id: '3-2', kap: 2, ort: 9, stufe: 7, art: 'halten', dauer: 140, name: 'Totenwache', gegner: 'Die Gräber', graeber: true,
    text: 'Das Lager steht auf einem alten Schlachtfeld. Du hast es nicht gewusst. Sie kommen nicht über die Brücken. Sie kommen aus dem Boden, auf dem ihr schlaft.',
    deck: 'kieselbande', wellen: [[4, 'kiesel', 16, 3], [16, 'schildknappe', 8, 0], [24, 'kiesel', 22, 3], [36, 'zuendler', 7, 2], [46, 'nachtfalter', 17, 2], [56, 'kiesel', 22, 3], [66, 'fasstraeger', 4, 1], [76, 'schildknappe', 17, 2], [88, 'sprengkaefer', 11, 2], [98, 'kiesel', 26, 3], [110, 'wurzelmutter', 4, 0], [118, 'fasstraeger', 4, 0], [126, 'kiesel', 31, 3]],
    ziele: [['turm'], ['mauer', 50]], lohn: { t: 'lucky', s: 3 } },
  { id: '3-3', kap: 2, ort: 9, stufe: 8, art: 'sieg', name: 'Die Frau im Moor', gegner: 'Moorhexe Ulva', ki: 'schwer', feldherr: 'ysolde',
    text: 'Im Schattenmoor lebt eine, die mit den Toten redet. Die Leute wollen sie brennen sehen. Vielleicht hat sie Antworten. Zuerst hat sie Fledermäuse.',
    deck: 'fluchweberin wurzelmutter nebelschleicher nachtfalter wurzelfluch sumpfdunst wanderbusch falterhueterin', rules: { kraft: [null, 0.77], passive: [null, { unit: 'nachtfalter', count: 2, every: 20 }] },
    ziele: [['zauber', 3], ['mauer', 80]], lohn: { t: 'jk', r: 'episch', n: 5 } },
  { id: '3-4', kap: 2, ort: 11, stufe: 8, art: 'sturm', dauer: 170, name: 'Hinab', gegner: 'Gruftwächter Oswald', ki: 'schwer', feldherr: 'ysolde',
    text: 'Unter den Gebeinhallen liegt die Krone, die alles in Bewegung hält. Oswald bewacht sie seit dreihundert Jahren und hat in der Zeit nur einmal geblinzelt.',
    deck: 'schildknappen erzritter distelritter kieselhaufen zuendler rochenbrut geroellfeld flugsamen', bergF: 0.45, rules: { kraft: [null, 0.49] },
    ziele: [['zeit', 110], ['rang', 2]], lohn: { t: 'gold', n: 500, grow: true } },
  { id: '3-5', kap: 2, ort: 11, stufe: 9, art: 'boss', name: 'Der erste König', gegner: 'Aldric der Erste', ki: 'mittel', frei: 'ysolde',
    text: 'Der erste Runenkönig. Die Riesen schleppten ihm die Steine ans Ufer, und er schwor, sie nie zu verlassen. Niemand hat ihn je entbunden. Ysolde kennt die Worte. Du musst ihn nur lange genug auf die Knie zwingen.',
    boss: { unit: 'wurzelkoenig', leben: 17500, schaden: 1.2, x: 9, y: 8, kunst: 'erheben', alle: 10, ruf: ['schildknappe', 3] },
    deck: 'kieselbande schildknappen zuendler kieseltrio nachtfalter rochenbrut geroellfeld sprengkaefer', rules: { kraft: [null, 0.6] },
    ziele: [['turm'], ['zeit', 60]], lohn: { t: 'lucky', s: 3 } },
  // ---- IV ----
  { id: '4-1', kap: 3, ort: 5, stufe: 10, art: 'sieg', name: 'Reinigung', gegner: 'Bruder Anselm', ki: 'schwer', feldherr: 'malachar',
    text: 'Malachars Orden zieht durch die Dörfer. Wer Fieber hat, brennt. Wer widerspricht, hat Fieber. Bruder Anselm führt die Vorhut und singt dabei.',
    deck: 'funkenweberin glutling flussmoench feldheilerin sternschlag eisenwaechter schuetzenbund heilquell', rules: { kraft: [null, 0.85] },
    ziele: [['kronen', 2], ['mauer', 85]], lohn: { t: 'gold', n: 500, grow: true } },
  { id: '4-2', kap: 3, ort: 12, stufe: 10, art: 'halten', dauer: 150, name: 'Glut im Wind', gegner: 'Das Feuer',
    text: 'Der Orden hat den Wald angezündet, und etwas im Wald hat das gefallen. Haltet die Brunnen. Wenn der Regen kommt, ist es vorbei.',
    deck: 'glutling', wellen: [[4, 'glutling', 7, 2], [16, 'rochen', 2, 0], [26, 'glutling', 9, 1], [36, 'glutofen', 2, 0], [48, 'rochen', 3, 2], [60, 'glutling', 16, 2], [72, 'glutofen', 3, 2], [84, 'kraehe', 10, 1], [94, 'glutfalke', 2, 0], [104, 'rochen', 6, 2], [118, 'glutofen', 4, 2], [128, 'glutling', 17, 2], [134, 'aschenschwinge', 2, 1]],
    ziele: [['turm'], ['mauer', 60]], lohn: { t: 'lucky', s: 3 } },
  { id: '4-3', kap: 3, ort: 10, stufe: 11, art: 'steine', punkte: 90, name: 'Die Meißel des Ordens', gegner: 'Baumeister Hadrian', ki: 'schwer', feldherr: 'borin', banner: 'des Ordens der Flamme',
    text: 'Hadrian soll die Furtsteine sprengen. Er zögert, denn er versteht genug von Steinen, um sich zu fürchten. Nutz sein Zögern.',
    deck: 'steinhueter kegler wuehler stollenmeister blitzfaenger funkenpfahl eisenwaechter bodengrollen', rules: { kraft: [null, 1.1] },
    ziele: [['beide', 22], ['zeit', 100]], lohn: { t: 'jk', r: 'episch', n: 10 } },
  { id: '4-4', kap: 3, ort: 13, stufe: 11, art: 'sturm', dauer: 175, name: 'Sturm auf die Hohe Feste', gegner: 'Burgvogt Reinmar', ki: 'schwer', feldherr: 'konrad', banner: 'des Ordens der Flamme',
    text: 'Reinmar war dein Waffenbruder. Er glaubt Malachar, weil er etwas glauben muss. Er wird das Tor nicht öffnen. Er wird auch nicht schlecht über dich reden, wenn du fällst.',
    deck: 'erzritter hornbulle feldheilerin jungfuerst grenzwache brockenwerfer kurbelbogen sternschlag', bergF: 0.6, rules: { kraft: [null, 0.7] },
    ziele: [['zeit', 140], ['rang', 2]], lohn: { t: 'gold', n: 700, grow: true } },
  { id: '4-5', kap: 3, ort: 12, stufe: 12, art: 'boss', name: 'Was er gerufen hat', gegner: 'Vharax', ki: 'schwer', frei: 'malachar',
    text: 'Der Inquisitor wollte ein Feuer, das alles reinigt. Es hat Flügel bekommen. Nimm mit, was in den Himmel trifft: Bögen, Armbrüste, Magier. Und lass Malachar am Leben. Er soll es sehen.',
    boss: { unit: 'aschenschwinge', leben: 14000, schaden: 1.5, x: 9, y: 7, kunst: 'feuer', alle: 8, ruf: ['glutling', 4] },
    deck: 'glutling glutofen funkenweberin sternschlag nebelrochen sturmkraehen knallfrosch feldheilerin', rules: { kraft: [null, 1] },
    ziele: [['mauer', 30], ['zeit', 90]], lohn: { t: 'lucky', s: 4 } },
  // ---- V ----
  { id: '5-1', kap: 4, ort: 7, stufe: 13, art: 'boss', name: 'Der Wächter der Runenfurt', gegner: 'Der Wächter', ki: 'schwer',
    text: 'Die Steine rufen keine Toten. Sie rufen Hilfe. Zwei Heere, ein Winter und ein Drache haben an der Furt gezerrt, und jetzt steht auf, was unter ihr geschlafen hat. Es unterscheidet nicht zwischen den Seiten. Holt es aus, reißt die Erde auf und wirft Felsen: Was im Kreis steht oder darüber fliegt, trifft es. Zeig ihm, dass jemand die Furt halten kann.',
    boss: { unit: 'basaltriese', leben: 26100, schaden: 1.05, x: 9, y: 8, kunst: 'beben', alle: 9, ruf: ['steinling', 3], steine: true },
    deck: 'runenhuene steinhueter kegler blitzfaenger funkling donnerkeil felssturz eisenwaechter', rules: { kraft: [null, 0.58] },
    ziele: [['zeit', 100], ['mauer', 45]], lohn: { t: 'lucky', s: 5 } },
];
for (const m of EINSAETZE) if (typeof m.deck === 'string') m.deck = m.deck.split(' ');
export const einsatz = id => EINSAETZE.find(m => m.id === id) || null;
export const ART = {
  sieg: ['Schlacht', 'Reiß mehr Türme nieder als der Gegner.'], halten: ['Ausharren', 'Dein Bergfried muss stehen, bis die Zeit um ist.'],
  sturm: ['Erstürmen', 'Der feindliche Bergfried muss fallen, bevor die Zeit abläuft.'], steine: ['Furtsteine', 'Jeder gehaltene Stein bringt einen Punkt je Sekunde.'], boss: ['Jagd', 'Fälle den Anführer. Nichts stößt oder zieht ihn von der Stelle, er erreicht auch Flieger, und solange er steht, hält sein Bergfried dreimal so viel aus.'],
};
export const zielText = ([k, n]) => ({ kronen: `Reiß mindestens ${n} Türme nieder`, turm: 'Verlier keinen Turm', berg: `Dein Bergfried behält ${n} % Leben`, mauer: `Deine drei Türme behalten zusammen ${n} % Leben`, zeit: `Siege in unter ${Math.floor(n / 60)}:${String(n % 60).padStart(2, '0')}`,
  beide: `Halte beide Steine zugleich, insgesamt ${n} Sekunden`, rang: `Mach eine Truppe zum ${TK.RANG.name[n]}`, zauber: `Wirke höchstens ${n} Zauber` }[k] || '');

// ---- Spielstand: p.feld = { st: { '1-1': 3 }, held: 'konrad' } ------------------------------------------------------------
export const neu = () => ({ st: {}, held: 'konrad' });
export function laden(d) {
  const f = neu(); if (!d || typeof d !== 'object') return f;
  if (d.st && typeof d.st === 'object') for (const m of EINSAETZE) { const n = Math.floor(Number(d.st[m.id])); if (n >= 1) f.st[m.id] = Math.min(7, n); }   // Bitfeld: 1 = Sieg, 2 und 4 = Zusatzziele
  if (d.alle === true) f.alle = true;   // „Alles freischalten“: jeder Feldherr dient, auch ohne seinen Einsatz
  if (helden(f).includes(d.held)) f.held = d.held;
  return f;
}
export const geschafft = (f, id) => !!(f.st[id] & 1);
export const sterne = (f, id) => { const b = f.st[id] || 0; return (b & 1) + (b >> 1 & 1) + (b >> 2 & 1); };
export const alleSterne = f => EINSAETZE.reduce((s, m) => s + sterne(f, m.id), 0);
export const offen = (f, id) => { const i = EINSAETZE.findIndex(m => m.id === id); return i === 0 || (i > 0 && geschafft(f, EINSAETZE[i - 1].id)); };
export const naechster = f => EINSAETZE.find(m => !geschafft(f, m.id)) || null;
export const helden = f => ['konrad', ...EINSAETZE.filter(m => m.frei && (f.alle || geschafft(f, m.id))).map(m => m.frei)];
export const heldAb = id => EINSAETZE.find(m => m.frei === id) || null;

// Was ein Einsatz an createGame und den Computergegner gibt. stufeBerg = Bergfriedstufe des Spielers: Der Feldzug hält Schritt, bleibt aber hinter ihr
// Alle Karten stehen auf der Stufe des Einsatzes, auch die seltenen: Mit deren Startstufe (Sammlung) trüge ein Räuber auf Stufe 2 eine Klinge der Stufe 9
export function aufstellung(m, stufeBerg) {
  const lvl = Math.max(m.stufe, Math.min(16, stufeBerg - 1)), tower = lvl;
  return { deck: [...m.deck], ki: m.ki || null, levels: { cards: Object.fromEntries(CARD_IDS.map(id => [id, lvl])), tower, outer: tower, lvl, towerType: DEFAULT_TOWER, runes: lvl >= 6 ? Object.keys(RUNES) : [], forms: lvl >= 9 ? [...HERO_FORM_IDS] : [], feldherr: m.feldherr || '' },
    rules: { ...(m.rules || {}), ...(m.art === 'halten' ? { ohneTuerme: true } : {}), ...(m.dauer ? { duration: m.dauer, overtime: 0 } : m.art === 'boss' ? { duration: 240, overtime: 0 } : m.art === 'steine' ? { duration: 210, overtime: 0 } : {}), regie: regie(m, lvl), vorrat: [...new Set([...(m.boss ? [m.boss.unit, m.boss.ruf[0], 'kiesel'] : []), ...(m.wellen || []).map(w => w[1])])] } };
}

// ---- Ablauf eines Einsatzes -------------------------------------------------------------------------------------------------
const BR = [3.5, 14.5], SCHLAG_ZEIT = 1.6;   // so lange kündigt sich ein Schlag des Anführers an
export function regie(m, lvl) {
  const Z = { m, i: 0, punkte: [0, 0], beide: 0, rang: 0, boss: 0, phase: 0, kunstT: 7, schlag: null, los: false };
  Z.schritt = (api, g, dt) => {
    if (!Z.los) { Z.los = true; if (m.art === 'steine' && g.takt) g.takt.steinziel = m.punkte;   // steht in g.takt, damit der Computer es beim Vorausdenken kennt
      if (m.bergF) { const t = g.ents.find(o => o.main && o.side === 1); if (t) t.hp = t.maxHp = Math.round(t.maxHp * m.bergF); } if (m.boss) {
      const b = m.boss, e = api.spawn(g, b.unit, 1, b.x, b.y, { deployT: 3 }, lvl), k = api.cardMult(lvl);
      e.targets = 'all'; e.hitsAir = true; e.speed *= 0.62;   // er ragt so hoch auf, dass auch Flieger ihm nicht entkommen: Kein Deck jagt ihn gefahrlos
      e.maxHp = e.hp = Math.round(b.leben * k); e.dmg = Math.round(e.dmg * b.schaden); e.fuehrer = true; e.fest = true; e.r *= 1.25; Z.boss = e.id;
      if (e.ability) e.ability = null;
      const t = g.ents.find(o => o.main && o.side === 1); if (t) t.hp = t.maxHp = Math.round(t.maxHp * 3);   // wer den Bergfried stürmt, umgeht die Jagd nicht
      api.emit(g, { t: 'wave', n: 0, boss: true }); } }
    for (const e of g.ents) if (e.side === 0 && e.rank > Z.rang) Z.rang = e.rank;
    const T = g.takt; if (T && T.steine.length === 2) {
      const n = [0, 1].map(s => T.steine.filter(q => q.seite === s).length);
      if (n[0] === 2) Z.beide += dt;
      if (m.art === 'steine') { for (const s of [0, 1]) Z.punkte[s] = Math.min(m.punkte, Z.punkte[s] + n[s] * dt); if (Z.punkte[0] >= m.punkte || Z.punkte[1] >= m.punkte) return api.finish(g, Z.punkte[0] >= m.punkte ? 0 : 1); }
    }
    while (m.wellen && Z.i < m.wellen.length && g.time >= m.wellen[Z.i][0]) welle(api, g, m.wellen[Z.i++]);
    if (Z.boss && !g.over) anfuehrer(api, g, dt);
  };
  const welle = (api, g, [, unit, n, wo]) => {
    const air = !!UNITS[unit].air, orte = wo === 2 ? BR : wo === 3 ? null : [BR[wo]];
    api.emit(g, { t: 'wave', n: Z.i, of: m.wellen.length });
    for (let k = 0; k < n; k++) {
      let x, y;
      if (!orte) { const a = k / n * 6.283 + Z.i; x = 9 + Math.cos(a) * (5 + (k % 3)); y = 22.5 + Math.sin(a) * 3.4; api.emit(g, { t: 'rise', x, y }); }   // aus dem Boden, mitten in der eigenen Hälfte
      else { const b = orte[k % orte.length], j = Math.floor(k / orte.length); x = b + ((j % 3) - 1) * 0.9; y = 5.5 - Math.floor(j / 3) * 1; }
      api.spawn(g, unit, 1, Math.max(0.5, Math.min(17.5, x)), y, { deployT: orte ? 0.6 : 1.2 }, lvl);
    }
    if (orte) for (const b of orte) api.emit(g, { t: 'deploy', side: 1, x: b, y: 5.5, card: '', air });
  };
  const anfuehrer = (api, g, dt) => {
    const b = m.boss, e = g.byId.get(Z.boss);
    if (!e || e.hp <= 0) return api.finish(g, 0);
    const teil = e.hp / e.maxHp, ph = teil < 0.34 ? 2 : teil < 0.67 ? 1 : 0;
    if (ph > Z.phase) { // neue Phase: er ruft Verstärkung und wird schneller
      Z.phase = ph; e.hasteT = Math.max(e.hasteT, 4); Z.kunstT = Math.min(Z.kunstT, 3);
      for (let k = 0; k < b.ruf[1]; k++) { const a = k / b.ruf[1] * 6.283; api.spawn(g, b.ruf[0], 1, Math.max(0.6, Math.min(17.4, e.x + Math.cos(a) * 2.2)), api.offRiver(e.y + Math.sin(a) * 1.8), { deployT: 0.7 }, lvl); }
      api.emit(g, { t: 'phase', x: e.x, y: e.y, n: ph, side: 1 });
    }
    if (Z.schlag) {
      const s = Z.schlag; s.t -= dt; if (s.t > 0) return; Z.schlag = null;
      if (s.art === 'erheben') { for (const [x, y] of s.orte) { api.spawn(g, 'kiesel', 1, x, api.offRiver(y), { deployT: 0.4, ausTod: true }, lvl); api.emit(g, { t: 'rise', x, y }); } return; }
      for (const [x, y] of s.orte) { api.emit(g, { t: 'schlag', art: s.art, x, y, r: s.r, side: 1 }); api.areaDamage(g, 1, x, y, s.r, s.dmg, s.art === 'feuer' || s.art === 'beben', 0.4);   // das Beben wirft Felsen, die auch Flieger treffen
        if (s.art !== 'feuer') for (const o of g.ents) if (o.side === 0 && o.kind === 'unit' && !o.air && o.hp > 0 && Math.hypot(o.x - x, o.y - y) <= s.r + o.r) api.stun(o, s.art === 'beben' ? 1 : 0.7); }
      return;
    }
    if (e.deployT > 0 || e.stunT > 0 || e.freezeT > 0) return;
    Z.kunstT -= dt * (1 + ph * 0.25); if (Z.kunstT > 0) return;
    const f = g.ents.filter(o => o.side === 0 && o.hp > 0 && !o.hidden && o.kind !== 'tower' && Math.hypot(o.x - e.x, o.y - e.y) < 8).sort((p, q) => q.maxHp - p.maxHp);
    if (!f.length) { Z.kunstT = 1; return; }
    Z.kunstT = b.alle;
    const k = api.cardMult(lvl), z = b.kunst === 'erheben' ? { orte: [0, 1, 2, 3].map(i => [e.x + Math.cos(i * 1.57 + 0.8) * 1.9, e.y + Math.sin(i * 1.57 + 0.8) * 1.7]), r: 0.7 }
      : b.kunst === 'stampfer' ? { orte: [[e.x, e.y]], r: 2.6, dmg: 190 * k } : b.kunst === 'feuer' ? { orte: f.slice(0, 1 + ph).map(o => [o.x, o.y]), r: 1.9, dmg: 170 * k } : { orte: f.slice(0, 2 + ph).map(o => [o.x, o.y]), r: 1.8, dmg: 180 * k };
    Z.schlag = { art: b.kunst, t: SCHLAG_ZEIT, dmg: 0, ...z };
    for (const [x, y] of z.orte) api.emit(g, { t: 'droh', x, y, r: z.r, dauer: SCHLAG_ZEIT, art: b.kunst, side: 1 });
  };
  Z.ende = g => (m.art === 'halten' ? 0 : m.art === 'sturm' || m.art === 'boss' ? 1 : m.art === 'steine' ? (Z.punkte[0] === Z.punkte[1] ? 'draw' : Z.punkte[0] > Z.punkte[1] ? 0 : 1) : null);
  // Anzeige oben im Kampf: { text, a, b } – Anteile 0…1 für eigene und feindliche Seite
  Z.stand = g => {
    if (m.art === 'steine') return { text: `${Math.floor(Z.punkte[0])} : ${Math.floor(Z.punkte[1])}`, a: Z.punkte[0] / m.punkte, b: Z.punkte[1] / m.punkte };
    if (Z.boss) { const e = g.byId.get(Z.boss); return { text: m.gegner, b: e ? Math.max(0, e.hp / e.maxHp) : 0, boss: true }; }
    if (m.wellen) return { text: Z.i < m.wellen.length ? `Welle ${Math.max(1, Z.i)} von ${m.wellen.length}` : 'Letzte Welle', a: g.time / m.dauer };
    return null;
  };
  return Z;
}
// Erreichte Ziele nach dem Kampf: Bitfeld wie im Spielstand
// Wie viel von den drei Türmen noch steht, in Prozent ihres Lebens (gefallene zählen null)
export const mauerTeil = g => 100 * g.ents.filter(e => e.side === 0 && e.kind === 'tower' && e.hp > 0).reduce((s, e) => s + e.hp / e.maxHp, 0) / 3;
export function auswertung(g) {
  const Z = g.regie, m = Z.m; if (g.winner !== 0) return 0;
  const S = g.sides[0], turm = g.ents.filter(e => e.side === 0 && e.kind === 'tower' && e.hp > 0), berg = turm.find(e => e.main);
  const ok = ([k, n]) => (k === 'kronen' ? S.crowns >= n : k === 'turm' ? turm.length >= 3 : k === 'berg' ? !!berg && berg.hp >= berg.maxHp * n / 100 : k === 'mauer' ? mauerTeil(g) >= n : k === 'zeit' ? g.time <= n : k === 'beide' ? Z.beide >= n : k === 'rang' ? Z.rang >= n : k === 'zauber' ? (S.zauber || 0) <= n : false);
  return 1 + (ok(m.ziele[0]) ? 2 : 0) + (ok(m.ziele[1]) ? 4 : 0);
}
// Bucht das Ergebnis. Liefert { neu: Bitfeld der neuen Ziele, lohn: ob der Siegeslohn fällig ist, stern: Splitter für neue Sterne, frei: neuer Feldherr }
export function buche(f, id, bits) {
  const m = einsatz(id), vor = f.st[id] || 0, jetzt = vor | bits, frisch = jetzt & ~vor;
  if (jetzt) f.st[id] = jetzt;
  return { neu: frisch, lohn: !!(frisch & 1), stern: ((frisch >> 1 & 1) + (frisch >> 2 & 1)) * 5, frei: frisch & 1 && m.frei && !f.alle ? m.frei : '' };
}
