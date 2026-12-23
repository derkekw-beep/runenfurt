// Belagerung: eine Nacht. Völker mit ihren Verbänden, Kriegsherren und Belagerer, Zusatzziele und die Regie, die daraus Wellen macht.
// Der Spielkern (sim.js) kennt davon nur rules.regie = { schritt(api, g, dt), ende(g), stand(g) } und rules.haken (ueberleben-kraefte.js).
// Was eine Nacht bringt, steht vorher fest (weg im Laufstand, ueberleben.js) – der Spähbericht liest dieselben Funktionen wie die Regie:
//   wellenVon(weg, kette)  → [{ name, zeit, verbaende: [{ id, name, text, bruecke, trupp: [[einheit, anzahl]] }] }]
import { CARDS, UNITS, UNIT_NAMES, RUNES } from './cards.js';
import { W, BRIDGES, STD_LEVEL, cardMult } from './sim.js';
import { waffeVon, ruestungVon, RANG, steineVon } from './taktik.js';
import { BAUTEN, PLAETZE, MERKMALE, EIGENSCHAFTEN, HAKEN } from './ueberleben-kraefte.js';

const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
export const hash = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return h >>> 0; };
// Würfel aus einem Keim (mulberry32): gleiche Frage, gleiche Antwort
export function wuerfel(keim) { let t = keim >>> 0; return () => { t = (t + 0x6d2b79f5) >>> 0; let x = Math.imul(t ^ (t >>> 15), t | 1); x ^= x + Math.imul(x ^ (x >>> 7), x | 61); return ((x ^ (x >>> 14)) >>> 0) / 4294967296; }; }
export const wahl = (r, l) => l[Math.floor(r() * l.length)];

// Name einer Einheit: eigener Eintrag oder die Karte, die sie allein bringt
const KARTENNAME = new Map(); for (const id in CARDS) { const c = CARDS[id]; if (c.unit && (c.count || 1) === 1 && !c.mix && !KARTENNAME.has(c.unit)) KARTENNAME.set(c.unit, c.name); }
// Mehrzahl, wo sie vom Kartennamen abweicht: [Einheit]: Endung oder ganzes Wort
const MEHRZAHL = { knallfrosch: '+s', pulverwicht: '+s', segelwicht: '+', stelzenkessel: '+n', stammlaeufer: 'Sturmböcke', glutofen: '+s', panzerbaer: 'Minotauren', zuendler: '+e', fasstraeger: '+n', wurzelmutter: '+n', wurzelkoenig: 'Totenkönige', bolzenschuetzin: '+nen', feldheilerin: '+nen', rochen: '+n', erzritter: 'Schwarze Ritter' };
export const einheitName = (u, n = 1) => { if (UNIT_NAMES[u]) return UNIT_NAMES[u][n === 1 ? 0 : 1]; const e = KARTENNAME.get(u) || KARTENNAME.get((UNITS[u] || {}).model) || KARTENNAME.get(u.replace(/_.*/, '')) || u, m = n === 1 ? '' : MEHRZAHL[u] || ''; return m[0] === '+' ? e + m.slice(1) : m || e; };
// Wert einer Einheit in Kraft: ihr Anteil an der billigsten Karte, die sie bringt
const WERT = new Map(); for (const id in CARDS) { const c = CARDS[id]; if (!c.unit && !c.mix) continue; const l = c.mix || [[c.unit, c.count || 1]], n = l.reduce((s, m) => s + m[1], 0); for (const [u] of l) if (c.type === 'troop' && (!WERT.has(u) || WERT.get(u) > c.cost / n)) WERT.set(u, c.cost / n); const R = RUNES[id]; if (R && R.unit && !WERT.has(R.unit)) WERT.set(R.unit, c.cost / (R.count || c.count || 1)); }
WERT.set('steinwerfer', 4);
export const wertVon = u => Math.max(0.3, WERT.get(u) ?? WERT.get((UNITS[u] || {}).model) ?? 2);

// ---- Völker und ihre Verbände ---------------------------------------------------------------------------------------------------------------------------
// herren: Kriegsherren mit der Gestalt, in der sie kommen · l: [Einheit, Anzahl, Reihe (0 vorn … 2 hinten), Aufgabe] · welle: wo der Verband hingehört (v Vorhut, h Hauptmacht, s Sturm) · ab: früheste Nacht
// Aufgaben: pluendern (geht auf Bauten und Karren), schuetze (hält Abstand, nimmt sich Bauten zuerst vor), spaeher (nimmt Furtsteine),
//           schamane (treibt und heilt die Eigenen); Rammen brauchen keine: Sie gehen von Natur aus auf Gebäude.
export const VOELKER = {
  goblins: { name: 'Goblins', adj: 'der Goblins', text: 'Schnell, viele, überall. Plündern lieber, als dass sie kämpfen.', grundton: 'wicht', wache: 'rankenreiterin',
    herren: [['Zikk Zweimesser', 'rankenreiterin'], ['Nurz der Schlächter', 'astriese'], ['Muhme Grindel', 'stelzenkessel'], ['Yipp der Taube', 'blasrohrwicht'], ['Kratz Halbohr', 'rankenreiterin'], ['Grutz Pfahlbrecher', 'astriese'], ['Bolg Rostnagel', 'stelzenkessel'], ['Nessel Fingerlang', 'blasrohrwicht']],
    verbaende: [
      { id: 'g1', name: 'Späherrudel', welle: 'v', text: 'Läuft zu den Furtsteinen, bevor du dort stehst.', l: [['wicht', 3, 0, 'spaeher'], ['dornwerfer', 2, 1]] },
      { id: 'g2', name: 'Plünderer', welle: 'vh', text: 'Lassen deine Truppen links liegen und gehen auf Bauten und Karren.', l: [['wicht', 5, 0, 'pluendern'], ['knallfrosch', 1, 2, 'schuetze']] },
      { id: 'g3', name: 'Speerregen', welle: 'h', text: 'Ein dünner Schirm vorn, dahinter Speere und Blasrohre.', l: [['wicht', 3, 0], ['dornwerfer', 5, 1], ['blasrohrwicht', 1, 2, 'schuetze']] },
      { id: 'g4', name: 'Keilerjagd', welle: 'vhs', ab: 2, text: 'Schweine und Wolfsreiter, die nur deine Mauern sehen.', l: [['keiler', 4, 0], ['rankenreiterin', 1, 1]] },
      { id: 'g5', name: 'Ogersturm', welle: 'hs', ab: 3, text: 'Ein Oger bricht das Tor auf, die Kleinen laufen hinterher.', l: [['astriese', 1, 0], ['wicht', 4, 1], ['dornwerfer', 3, 2]] },
      { id: 'g6', name: 'Sturmbock mit Begleitung', welle: 's', ab: 2, text: 'Eine Ramme für den Wehrturm, gedeckt von Sprengmeistern.', l: [['stammlaeufer', 1, 0], ['wicht', 4, 1], ['pulverwicht', 1, 2]] },
      { id: 'g7', name: 'Gleiterstaffel', welle: 'hs', ab: 4, text: 'Kommt über die Köpfe. Nur Schützen und Türme erreichen sie.', l: [['segelwicht', 2, 1, 'schuetze'], ['nachtfalter', 4, 0]] },
    ] },
  nord: { name: 'Nordleute', adj: 'der Nordleute', text: 'Wenige, schwer, in geschlossener Reihe.', grundton: 'raeuber', wache: 'sturmbruder',
    herren: [['Ulf Dreifinger', 'trommelschlaeger'], ['Jarl Torvald', 'hornbulle'], ['Der Rote Stier', 'panzerbaer'], ['Egil der Stille', 'sturmbruder'], ['Gunnar Zahn', 'trommelschlaeger'], ['Ragnar Schwarzzopf', 'hornbulle'], ['Vater Horn', 'panzerbaer'], ['Sven Krähenfutter', 'sturmbruder']],
    verbaende: [
      { id: 'n1', name: 'Vorläufer', welle: 'v', text: 'Berserker ohne Plan. Der Plan kommt hinter ihnen.', l: [['wueterich', 2, 0], ['frostling', 1, 1]] },
      { id: 'n2', name: 'Schildwall', welle: 'h', text: 'Flussräuber in Reihe, Axtwerfer dahinter. Die Reihe zählt, nicht der Einzelne.', l: [['raeuber', 5, 0], ['sichelwerfer', 1, 2, 'schuetze']] },
      { id: 'n3', name: 'Reiterkeil', welle: 'vhs', ab: 2, text: 'Eberreiter auf die Türme, der Trommler treibt sie an.', l: [['torknacker', 2, 0], ['trommelschlaeger', 1, 1]] },
      { id: 'n4', name: 'Eiszug', welle: 'h', ab: 2, text: 'Firnwächter tragen die Schläge, der Frostmagier lähmt deine Linie.', l: [['eisbrocken', 2, 0], ['frostschamane', 1, 1], ['wueterich', 1, 1]] },
      { id: 'n5', name: 'Nordgarde', welle: 'hs', ab: 3, text: 'Die besten Kämpfer des Zuges. Schwer gerüstet, kurzer Prozess.', l: [['sturmbruder', 2, 0], ['splitterjaeger', 1, 1, 'schuetze']] },
      { id: 'n6', name: 'Lanzenstoß', welle: 's', ab: 4, text: 'Lanzenreiter springen über den Fluss, wo sie wollen.', l: [['hornbulle', 2, 0], ['wueterich', 2, 1]] },
      { id: 'n7', name: 'Rammzug', welle: 's', ab: 3, text: 'Der Sturmbock voran, Flussräuber am Holz und dahinter.', l: [['stammlaeufer', 1, 0], ['raeuber', 4, 1]] },
    ] },
  untote: { name: 'Untote', adj: 'der Toten', text: 'Sie hören nicht auf. Einzeln sind sie nichts.', grundton: 'kiesel', wache: 'schildknappe',
    herren: [['Der Hohle Vogt', 'wurzelkoenig'], ['Schwester Morwen', 'wurzelmutter'], ['Junker Bleich', 'distelritter'], ['Der Lange Tote', 'fasstraeger'], ['Graf Ohneland', 'wurzelkoenig'], ['Edda Ohnehaut', 'wurzelmutter'], ['Ritter Mordwin', 'distelritter'], ['Klaas Bruchbein', 'fasstraeger']],
    verbaende: [
      { id: 'u1', name: 'Knochenspähe', welle: 'v', text: 'Klappert zu den Steinen und bleibt dort stehen.', l: [['kiesel', 5, 0, 'spaeher'], ['zuendler', 1, 1]] },
      { id: 'u2', name: 'Totenflut', welle: 'vh', text: 'So viele, dass das Zählen nicht lohnt. Fläche räumt sie ab.', l: [['kiesel', 12, 0], ['fasstraeger', 1, 1]] },
      { id: 'u3', name: 'Grabwall', welle: 'h', text: 'Schilde vorn, Bombenwerfer dahinter.', l: [['schildknappe', 4, 0], ['zuendler', 2, 1, 'schuetze']] },
      { id: 'u4', name: 'Nachtschwarm', welle: 'vh', ab: 2, text: 'Fledermäuse, dahinter Knochendrachen. Wer nicht nach oben schießt, sieht zu.', l: [['nachtfalter', 6, 0], ['jungrochen', 1, 1]] },
      { id: 'u5', name: 'Sprengtrupp', welle: 'hs', ab: 2, text: 'Sprengskelette suchen die Mauer. Ein Riese trägt den Rest.', l: [['sprengkaefer', 2, 0], ['fasstraeger', 1, 1]] },
      { id: 'u6', name: 'Hexenzirkel', welle: 'hs', ab: 3, text: 'Die Hexe holt nach, was du fällst. Sie zuerst.', l: [['schildknappe', 3, 0], ['wurzelmutter', 1, 2, 'schamane']] },
      { id: 'u7', name: 'Aus dem Boden', welle: 'hs', ab: 3, text: 'Sie kommen nicht über die Brücke. Sie stehen hinter dir auf.', graeber: true, l: [['kiesel', 8, 0], ['schildknappe', 1, 0]] },
    ] },
  orden: { name: 'Orden der Flamme', adj: 'des Ordens', text: 'Ritter, Priester und Feuer. Gut gerüstet, gut geführt.', grundton: 'eisenwaechter', wache: 'eisenwaechter',
    herren: [['Vogt Lucan', 'erzritter'], ['Schwester Kordula', 'feldheilerin'], ['Komtur Reinhold', 'hornbulle'], ['Der Büßer', 'windlaeufer'], ['Meister Ansgar', 'erzritter'], ['Priorin Isolde', 'feldheilerin'], ['Ritter Baldrich', 'hornbulle'], ['Bruder Aschhand', 'windlaeufer']],
    verbaende: [
      { id: 'o1', name: 'Feuerboten', welle: 'v', text: 'Die Schädel der Verbrannten, neu entfacht. Kurz, heiß, vorbei.', l: [['glutling', 3, 0], ['waldlaeufer', 1, 1]] },
      { id: 'o2', name: 'Schildwall des Ordens', welle: 'h', text: 'Grenzwachen mit Schild, Armbrüste dahinter.', l: [['speerwache', 4, 0], ['bolzenschuetzin', 1, 2, 'schuetze']] },
      { id: 'o3', name: 'Ritterkeil', welle: 'hs', ab: 2, text: 'Ein Lanzenreiter voran, Ritter schließen auf.', l: [['hornbulle', 1, 0], ['eisenwaechter', 2, 1]] },
      { id: 'o4', name: 'Prozession', welle: 'h', ab: 2, text: 'Die Priesterin heilt mit jedem Hieb. Wer sie stehen lässt, kämpft zweimal.', l: [['eisenwaechter', 2, 0], ['feldheilerin', 1, 1, 'schamane']] },
      { id: 'o5', name: 'Brandwagen', welle: 'hs', ab: 3, text: 'Ein Ballistenwagen und ein Feuermagier. Sie nehmen sich erst deine Bauten vor.', l: [['armbrustwagen', 1, 0, 'schuetze'], ['funkenweberin', 1, 2, 'schuetze']] },
      { id: 'o6', name: 'Drachen', welle: 'hs', ab: 4, text: 'Jungdrachen und Gargoyles. Sie brauchen keine Brücke.', l: [['rochen', 1, 1], ['kraehe', 3, 0]] },
      { id: 'o7', name: 'Schwarze Ritter', welle: 's', ab: 4, text: 'Ein Schwarzer Ritter mit Ofengolem. Langsam. Es eilt ihm nicht.', l: [['erzritter', 1, 0], ['glutofen', 1, 1]] },
    ] },
};
export const VOLK_IDS = Object.keys(VOELKER);
// Belagerungsgerät fährt bei jedem Volk mit, ab der dritten Nacht: Es ist der Grund, warum Mauern auch in guten Nächten Steine verlieren
export const GERAET = { id: 'x1', name: 'Belagerungsgerät', welle: '', text: 'Ein Steinwerfer geht am anderen Ufer in Stellung und beschießt Bauten, dann Mauern. Ballisten und Zauber reichen hinüber; steht er allein, holen ihn deine Leute.', l: [['steinwerfer', 1, 0, 'geraet']] };
const VERBAND = new Map([[GERAET.id, { ...GERAET, volk: '' }]]); for (const v in VOELKER) for (const b of VOELKER[v].verbaende) VERBAND.set(b.id, { ...b, volk: v });
export const verband = id => VERBAND.get(id) || null;
export const verbandWert = b => b.l.reduce((s, [u, n]) => s + wertVon(u) * n, 0);
// Verband in einer Stärke (in Kraft): Große kommen erst einzeln dazu, Kleine füllen auf – so trifft die Summe das Ziel. Von den ganz Kleinen
// kommen höchstens vierzehn je Verband, darüber wachsen die anderen.
export function besetzung(id, kraft) {
  const b = verband(id), g0 = verbandWert(b), f = kraft / g0, l = b.l.map(([u, n, reihe, aufgabe]) => ({ unit: u, n: Math.max(reihe === 0 || b.l.length === 1 ? 1 : wertVon(u) > 2.5 && f < 0.75 ? 0 : 1, Math.floor(n * f + (n > 2 ? 0.5 : 0.25))), reihe, aufgabe: aufgabe || '' })).filter(q => q.n > 0);
  const summe = () => l.reduce((s, q) => s + wertVon(q.unit) * q.n, 0);
  const deckel = q => (wertVon(q.unit) < 0.7 ? 14 : 99), nachWert = [...l].sort((a, c) => wertVon(a.unit) - wertVon(c.unit));
  for (const q of l) q.n = Math.min(q.n, deckel(q));
  for (let i = 0; i < 40 && summe() < kraft - 0.4; i++) { const rest = kraft - summe(), frei = nachWert.filter(q => q.n < deckel(q)); if (!frei.length) break; const gross = frei.filter(q => wertVon(q.unit) <= rest + 0.3).pop(); (rest > 3.5 && gross ? gross : frei[0]).n++; }
  for (let i = 0; i < 40 && summe() > kraft + 0.8 && nachWert[0].n > 1; i++) nachWert[0].n--;
  return l;
}

// ---- Wetter ---------------------------------------------------------------------------------------------------------------------------------------------------
export const WETTER = {
  frost:    { name: 'Frost', text: 'Der Fluss ist zugefroren. Jeder kommt überall hinüber, die Brücken sind nichts wert.' },
  nebel:    { name: 'Nebel', text: 'Feinde sind erst wenige Felder vor deinen Truppen, Türmen und Feuerbecken zu sehen und zu treffen.' },
  regen:    { name: 'Regen', text: 'Schützen und Feuer treffen gut ein Viertel schwächer, Schlamm bremst Schwere. Das gilt für beide Seiten.' },
  blutmond: { name: 'Blutmond', text: 'Wer fällt, steht einmal wieder auf, mit zwei Fünfteln seines Lebens. Auf beiden Seiten, nur Getreue bleiben liegen. Mehr Beute.' },
  sturm:    { name: 'Sturm', text: 'Flieger kommen nicht hoch und gehen zu Fuß. Zauber streuen.' },
};
export const WETTER_IDS = Object.keys(WETTER);

// ---- Wegarten --------------------------------------------------------------------------------------------------------------------------------------------------
export const ARTEN = {
  ueberfall:   { name: 'Überfall', text: 'Eine gewöhnliche Nacht: drei Wellen, dann Ruhe.' },
  kriegsherr:  { name: 'Kriegsherr', text: 'Ein Anführer mit Namen kommt mit der Hauptmacht. Lies, was er kann. Fällt er, bringt er ein Relikt.' },
  fluechtlinge:{ name: 'Flüchtlingszug', text: 'Drei Karren stehen in deiner Hälfte. Jeder, der den Morgen erlebt, bringt Vorräte; ist einer dabei, schließt sich ein Rekrut an.' },
  steinwacht:  { name: 'Steinwacht', text: 'Halt die Furtsteine, zusammen 70 Sekunden. Jeder Stein zählt für sich. Sonst zieht die nächste Nacht mehr Volk an.' },
  gegenstoss:  { name: 'Gegenstoß', text: 'Drüben steht ihr Belagerungslager. Deine Truppen gehen über den Fluss. Fällt es vor dem Morgen, gehört dir, was darin liegt.' },
  ruhe:        { name: 'Ruhige Nacht', text: 'Kein Kampf. Die Mauern gewinnen ein Viertel zurück, die Getreuen heilen. Keine Beute, und der Belagerer dieses Abschnitts wird stärker.' },
  belagerer:   { name: 'Belagerer', text: 'Er ist da.' },
};
export const STEINWACHT_ZIEL = 70;

// ---- Belagerer: Nacht 4, 8 und 12 (13 auf Grad 10). Jeder hat eine Regel, die eine andere Antwort verlangt --------------------------------------------------
// kunst: angekündigter Schlag (Ereignisse droh, schlag) · alle: Sekunden dazwischen
export const BELAGERER = {
  rammer:   { name: 'Ogrim der Rammer', titel: 'Der Rammer', unit: 'b_rammer', voelker: ['goblins', 'orden'], regel: 'Von vorn kommt kaum ein Treffer durch: Er trägt ein halbes Stadttor vor sich her.', rat: 'Lass ihn vorbei und schlag von der Seite und von hinten. Zauber kommen von oben.' },
  brut:     { name: 'Die Brutmutter', titel: 'Die Brutmutter', unit: 'b_brut', voelker: ['goblins', 'untote'], regel: 'Legt Eier an dein Ufer. Solange eines liegt, nimmt sie nur ein Drittel des Schadens; was schlüpft, frisst deine Linie.', rat: 'Erst die Eier, dann die Mutter. Fläche hilft bei beidem.' },
  reiter:   { name: 'Der Fahle Reiter', titel: 'Der Fahle Reiter', unit: 'b_reiter', voelker: ['untote'], regel: 'Wer von deinen Leuten fällt, steht für ihn wieder auf.', rat: 'Verheiz nichts. Wenige Zähe sind besser als viele Kleine.' },
  jarl:     { name: 'Jarl Hrimnir', titel: 'Der Frostjarl', unit: 'b_jarl', voelker: ['nord'], regel: 'Sein Eispanzer schluckt fast alles und wächst nach. Nur Wucht und Magie brechen ihn schnell.', rat: 'Hämmer, Steine, Feuer und Blitz aufheben, bis der Panzer steht. Danach muss es schnell gehen.' },
  geschuetz:{ name: 'Der Mauerbrecher', titel: 'Der Mauerbrecher', unit: 'b_geschuetz', voelker: ['nord', 'orden'], regel: 'Ein Belagerungsgeschütz am anderen Ufer. Es schießt auf Türme und Bauten und kommt nicht näher.', rat: 'Du musst hinüber. In dieser Nacht gehen deine Truppen über den Fluss.' },
  drache:   { name: 'Die Aschenkönigin', titel: 'Die Aschenkönigin', unit: 'b_drache', voelker: ['orden', 'untote'], regel: 'Fliegt und wirft Feuer. Alle vierzehn Sekunden muss sie sechs Sekunden landen und nimmt dann mehr Schaden.', rat: 'Schützen halten sie beschäftigt. Heb Nahkampf und Zauber für die Landung auf.' },
  letzter:  { name: 'Der Letzte Belagerer', titel: 'Der Letzte Belagerer', unit: 'b_letzter', voelker: [], regel: 'Trägt das Tor des Rammers, dann den Panzer des Jarls, dann steht für ihn auf, wer fällt.', rat: 'Alles, was du gelernt hast. In dieser Reihenfolge.' },
};
export const belagererFuer = volk => Object.keys(BELAGERER).filter(b => BELAGERER[b].voelker.includes(volk));
export const BOSS_LEBEN = { 4: 2, 8: 3, 12: 4, 13: 4.6 };   // Faktor auf das Leben aus cards.js je Nacht
export const bossLeben = nacht => BOSS_LEBEN[nacht] || 4 * Math.pow(1.12, nacht - 12);

// ---- Zusatzziele: eines je Nacht, bringt Vorräte -----------------------------------------------------------------------------------------------------------------
//   geht(L, weg): passt es zu dieser Nacht? · ok(g, Z): erfüllt? · stand(g, Z): was die Anzeige im Kampf dazu sagt, [Text, -1 verfehlt, 0 offen, 1 sicher]
const eigenTuerme = g => g.ents.filter(e => e.side === 0 && e.kind === 'tower' && e.hp > 0), mauerWeg = (g, Z) => Math.max(0, Z.mauer0 - eigenTuerme(g).reduce((s, e) => s + e.hp, 0));
export const ZIELE = {
  turm:    { name: 'Heile Mauern', text: () => 'Die Türme verlieren zusammen höchstens 400 Leben', geht: () => true, ok: (g, Z) => mauerWeg(g, Z) <= 400, stand: (g, Z) => (mauerWeg(g, Z) > 400 ? ['', -1] : [`${Math.round(mauerWeg(g, Z))} von 400 verloren`, 0]) },
  bau:     { name: 'Kein Bau verloren', text: () => 'Kein Bau wird zerstört', geht: (L, w) => L.bauten.filter(b => b && b.art !== 'fallgrube').length > 0, ok: (g, Z) => Z.bau0 > 0 && g.ents.filter(e => e.platzNr >= 0 && e.type !== 'fallgrube' && e.hp > 0).length >= Z.bau0, stand: (g, Z) => ['', ZIELE.bau.ok(g, Z) ? 0 : -1] },
  eilig:   { name: 'Vor dem ersten Licht', text: n => `Alles vorbei vor ${n} Sekunden`, n: (w, wellen) => (wellen > 3 ? 116 : 85), geht: (L, w) => w.art !== 'gegenstoss', ok: (g, Z, n) => g.time <= n && Z.leer, stand: (g, Z, n) => (g.time > n ? ['', -1] : [`noch ${Math.ceil(n - g.time)} s`, 0]) },
  sparsam: { name: 'Sparsam', text: n => `Spiel höchstens ${n} Karten`, n: (w, wellen) => (wellen > 3 ? 16 : 13), geht: () => true, ok: (g, Z, n) => Z.karten <= n, stand: (g, Z, n) => [`${Z.karten} von ${n} Karten`, Z.karten > n ? -1 : 0] },
  zauber:  { name: 'Mit blanker Waffe', text: () => 'Wirk keinen Zauber', geht: L => L.deck.some(id => CARDS[id].type === 'spell'), ok: g => !(g.sides[0].zauber > 0), stand: g => ['', g.sides[0].zauber > 0 ? -1 : 0] },
  steine:  { name: 'Hand auf dem Stein', text: n => `Halt beide Furtsteine zugleich, zusammen ${n} Sekunden`, n: () => 30, geht: (L, w) => w.art !== 'steinwacht' && w.art !== 'gegenstoss', ok: (g, Z, n) => Z.beide >= n, stand: (g, Z, n) => [`${Math.min(n, Math.floor(Z.beide))} von ${n} s`, Z.beide >= n ? 1 : 0] },
  getreue: { name: 'Keinen verloren', text: () => 'Kein Getreuer fällt', geht: L => L.getreue.some(t => t.platz !== 'ruht'), ok: g => !g.lager.tote.length, stand: g => ['', g.lager.tote.length ? -1 : 0] },
  zuerst:  { name: 'Den Kopf zuerst', text: n => `Der Kriegsherr fällt binnen ${n} Sekunden`, n: () => 14, geht: (L, w) => w.art === 'kriegsherr', ok: (g, Z, n) => Z.herrTot > 0 && Z.herrTot - Z.herrAb <= n, stand: (g, Z, n) => (Z.herrTot > 0 ? ['', ZIELE.zuerst.ok(g, Z, n) ? 1 : -1] : !Z.herr ? ['', 0] : g.time - Z.herrAb > n ? ['', -1] : [`noch ${Math.ceil(n - g.time + Z.herrAb)} s`, 0]) },
  rang:    { name: 'Bewährt', text: () => 'Eine Truppe dieser Nacht wird Veteran', geht: () => true, ok: (g, Z) => Z.rang >= 2, stand: (g, Z) => ['', Z.rang >= 2 ? 1 : 0] },
};
export const zielText = z => (ZIELE[z.id] ? ZIELE[z.id].text(z.n) : '');

// ---- Wellen eines Wegs -------------------------------------------------------------------------------------------------------------------------------------------------
export const WELLE_NAME = ['Vorhut', 'Hauptmacht', 'Sturm', 'Nachzug'];
export const ZEIT = [4, 34, 67, 97], FRUEH = 10, ENDE = { 3: 132, 4: 162 }, STAFFEL = 7;   // spätester Beginn jeder Welle · so viel früher höchstens, wenn das Feld geräumt ist · Morgengrauen · Sekunden zwischen den Verbänden einer Welle
// Liest den Weg aus: weg.w = je Welle [[Verband, Brücke (0, 1, 2 beide), Stärke in Zehntelkraft]]. kette: Relikt Brückenkette
export function wellenVon(weg, kette = false) {
  return (weg.w || []).map((l, i) => ({ name: WELLE_NAME[Math.min(i, 3)], zeit: ZEIT[i] || 0, verbaende: l.map(([id, br, st]) => {
    const b = verband(id), umweg = kette && br !== 1 && !b.graeber && !b.l.every(q => UNITS[q[0]].air), trupp = besetzung(id, st / 10 * (umweg ? 0.75 : 1)), gelaende = b.graeber ? 3 : umweg ? 1 : br;
    return { id, name: b.name, volk: b.volk || weg.volk, text: b.text, bruecke: gelaende, graeber: !!b.graeber, trupp, waffen: [...new Set(trupp.map(q => waffeVon(q.unit)))], ruestung: [...new Set(trupp.map(q => ruestungVon(q.unit)))], luft: trupp.some(q => UNITS[q.unit].air) }; }) }));
}
export const wegWert = weg => (weg.w || []).reduce((s, l) => s + l.reduce((t, q) => t + q[2] / 10, 0), 0);
// Alle Einheiten einer Nacht (der Zeichner lädt sie vor)
export function einheitenVon(weg) {
  const s = new Set(); for (const l of wellenVon(weg)) for (const v of l.verbaende) for (const q of v.trupp) s.add(q.unit);
  if (weg.herr) { s.add(weg.herr.unit); s.add(VOELKER[weg.volk].grundton); }
  if (weg.boss) { s.add(BELAGERER[weg.boss].unit); s.add(VOELKER[weg.volk].grundton); if (weg.boss === 'brut') { s.add('brutei'); s.add('nachtfalter'); } if (weg.boss === 'reiter' || weg.boss === 'letzter') s.add('schildknappe'); }
  if (weg.art === 'fluechtlinge') s.add('karren'); if (weg.art === 'gegenstoss') { s.add('heerlager'); s.add(VOELKER[weg.volk].wache); s.add(VOELKER[weg.volk].grundton); }
  return [...s];
}

// ---- Startaufstellung: Bauten, Karren, Getreue, Söldner (rules.haken.start) -----------------------------------------------------------------------------------------
export const KARREN_ORT = [[7.4, 20.4], [9, 21.2], [10.6, 20.4]], LAGER_ORT = [9, 5.2];
function start(api, g) {
  const L = g.lager, A = L.auf;
  A.bauten.forEach((b, i) => { if (!b) return; const P = PLAETZE[i], e = api.spawn(g, BAUTEN[b.art].unit, 0, P.x, P.y, { platzNr: i, wert: BAUTEN[b.art].preis / 5, ...(b.art === 'fallgrube' ? { flach: true, cloakT: 1e9, hidden: true } : {}) }, STD_LEVEL); e.hp = Math.max(1, Math.round(e.maxHp * b.hp)); });
  for (const t of A.getreue) {
    const wo = t.platz === 'links' ? 0 : t.platz === 'rechts' ? 1 : 2, lang = A.getreue.filter(o => o.platz === t.platz).indexOf(t), x = wo === 2 ? 9 + (lang - 1) * 1.6 : BRIDGES[wo] + (lang - 0.5) * 1.3;
    const e = api.spawn(g, t.typ, 0, x, wo === 2 ? 24.6 : 18.2, { getreu: t.nr, fuehrerName: t.name, platz: wo, wieder: true, wert: 5 + t.rang }, STD_LEVEL);
    const f = Math.max(1.3, Math.min(6, 900 / e.maxHp)); e.maxHp = Math.round(e.maxHp * f * (e.range < 2.5 && !e.air ? 1.4 : 1));   // wer vorn steht, muss mehr aushalten als ein Schütze
    e.dmg = Math.round(e.dmg * (1.12 + Math.max(0, Math.sqrt(f / 1.3) - 1) * 0.7) * (e.d.line ? 0.75 : 1));   // ein rollender Fels trifft die ganze Brücke
    e.maxHp0 = e.maxHp; e.dmg0 = e.dmg; e.rank = t.rang; e.xp = Math.max(RANG.ab[t.rang], t.xp || 0); e.maxHp = Math.round(e.maxHp * (1 + RANG.leben * t.rang)); e.dmg = Math.round(e.dmg * (1 + RANG.schaden * t.rang));
    e.hp = e.maxHp; for (const m of t.mk) if (MERKMALE[m]) MERKMALE[m].an(e);
    e.hp = Math.max(1, Math.round(e.maxHp * t.hp)); L.treu++;
  }
  if (A.karren) KARREN_ORT.forEach(([x, y], i) => api.spawn(g, 'karren', 0, x, y, { karren: i + 1, wert: 6 }, STD_LEVEL));
  if (A.soeldner > 0) for (const [x, y] of [[2.9, 18.6], [4.1, 18.6], [13.9, 18.6], [15.1, 18.6]]) api.spawn(g, 'raeuber', 0, x, y, { gerufen: true }, STD_LEVEL);
  if (A.steine) for (const q of g.takt ? g.takt.steine : []) { q.seite = 0; q.stand = 1; }
  const b = g.ents.find(e => e.main && e.side === 0); L.berg0 = b ? b.hp : 0;
  if (L.r.kerbholz) g.sides[0].kraftMax = 8;
}
const lagerLeben = n => 3600 + 480 * n;
export const NACHT_HAKEN = { ...HAKEN, start };

// ---- Regie einer Nacht --------------------------------------------------------------------------------------------------------------------------------------------------
const SCHLAG = 1.6;   // so lange kündigt sich ein Schlag an
// N: { nacht, weg, volk, atem (Sekunden Pause nach einer geräumten Welle), eigen: zusätzliche Eigenschaften des Belagerers, wut: Belagerer beginnt in Phase 2,
//      ueberlaeufer: Söldner kommen mit der ersten Welle, herrLeben, bossLeben: Faktoren, rang: Dienstgrad der Feinde }
export function regie(N) {
  const { weg } = N, wellen = wellenVon(weg, N.kette), Zeiten = ZEIT.slice(0, wellen.length), schluss = ENDE[Math.max(3, wellen.length)];
  const Z = { N, i: 0, naechste: Zeiten[0] || 4, leer: false, leerT: 0, los: false, wehr: 0, mauer0: 0, bau0: 0, karren: 0, beide: 0, steinT: 0, karten: 0, rang: 0, herr: 0, herrAb: 0, herrTot: 0, boss: 0, bossTot: 0, lager: 0, lagerTot: 0, schub: [], phase: 0, kunstT: 8, schlaege: [], uhr: 0, eiT: 5, eisT: 3, landT: 9, unten: 0, wellen, schluss, wachen: [] };
  const zufall = wuerfel(hash(`regie${N.keim}|${N.nacht}`));
  const eigen = (g, f) => g.ents.filter(e => e.side === 0 && e.hp > 0 && !e.hidden && e.kind !== 'tower' && (!f || f(e)));

  // Ein Feind betritt das Feld, ab dem zweiten Abschnitt als Kämpfer, später als Veteran (N.rang)
  const stelle = (api, g, unit, x, y, warte, mit = {}) => { const e = api.spawn(g, unit, 1, clamp(x, 0.5, W - 0.5), y, { deployT: warte, ...mit }, STD_LEVEL); if (N.rang && e.kind === 'unit' && !(e.maxHp <= 1)) { e.maxHp0 = e.maxHp; e.dmg0 = e.dmg; e.maxHp = e.hp = Math.round(e.maxHp * (1 + RANG.leben * N.rang)); e.dmg = Math.round(e.dmg * (1 + RANG.schaden * N.rang)); e.rank = N.rang; e.xp = RANG.ab[N.rang]; } return e; };
  const sende = (api, g, v) => {
    const b = verband(v.id), stein = 1 + 0.12 * steineVon(g, 1), orte = v.bruecke === 2 ? BRIDGES : [BRIDGES[v.bruecke] ?? BRIDGES[0]], hetzt = v.hetzt ? 1.33 : 1;
    if (v.graeber) { let k = 0; const n = v.trupp.reduce((s, q) => s + q.n, 0); for (const q of v.trupp) for (let i = 0; i < q.n; i++) { const a = k++ / n * 6.283, x = 9 + Math.cos(a) * (4.6 + (k % 3)), y = 22.4 + Math.sin(a) * 2.6; api.emit(g, { t: 'rise', x, y }); stelle(api, g, q.unit, x, y, 1.3 + (k % 3) * 0.6); } return; }
    // geschlossen marschieren: der Verband läuft so schnell wie sein Langsamster, bis er Feindberührung hat. Er kommt Glied für Glied aus dem Wald,
    // nicht als Traube: Sonst räumte ein einziger Zauber am Waldrand die halbe Welle ab
    const boden = v.trupp.filter(q => !UNITS[q.unit].kamikaze), vmin = boden.length ? Math.min(...boden.map(q => UNITS[q.unit].speed)) : 9, treibt = stein * hetzt;
    for (const q of v.trupp) {
      const lauf = UNITS[q.unit].speed, marsch = !!b.volk && q.aufgabe !== 'spaeher', tempo = Math.max(0.5, marsch ? Math.min(lauf, vmin * 1.15) : lauf) * treibt, breit = q.n / orte.length > 6 ? 5 : 3;
      for (let i = 0; i < q.n; i++) {
        const o = orte[i % orte.length], j = Math.floor(i / orte.length), glied = Math.floor(j / breit), x = o + ((j % breit) - (Math.min(breit, Math.ceil(q.n / orte.length)) - 1) / 2) * 0.95;
        const k = { t: g.time + (q.reihe * 1.6 + glied * 1.3) / tempo, unit: q.unit, x, aufgabe: q.aufgabe, marsch: marsch ? Math.min(lauf, vmin * 1.15) / lauf : 0, treibt };
        if (k.t > g.time) Z.schub.push(k); else tritt(api, g, k);
      }
    }
    for (const o of orte) api.emit(g, { t: 'deploy', side: 1, x: o, y: 5.5, card: '', air: v.luft });
  };
  // Einer tritt aus dem Wald
  const tritt = (api, g, k) => {
    const e = stelle(api, g, k.unit, k.x, 5.8, 0.7, k.aufgabe ? { aufgabe: k.aufgabe } : {});
    if (k.marsch) { e.schritt0 = e.speed * k.treibt; e.speed *= k.marsch; e.marschiert = true; }
    e.speed *= k.treibt; if (k.aufgabe === 'schamane') e.segenT = 3;
  };
  // Ist der Belagerer tot, kommt jeder weitere Verband nur noch halb
  const schicke = (api, g, v) => sende(api, g, Z.bossTot ? { ...v, trupp: v.trupp.map(q => ({ ...q, n: Math.max(1, Math.round(q.n / 2)) })) } : v);
  const welle = (api, g) => {
    const i = Z.i++, w = wellen[i]; Z.leerT = 0; Z.naechste = Zeiten[Z.i] ?? Infinity;
    g.lager.welle = Z.i; if (g.lager.r.spiegelscherbe) g.sides[0].kraft = Math.max(0, g.sides[0].kraft - 2);
    api.emit(g, { t: 'wave', n: Z.i, of: wellen.length, name: w.name });
    const herrHier = weg.herr && i === Math.min(1, wellen.length - 1);
    w.verbaende.forEach((v, k) => { const q = { v: { ...v, hetzt: herrHier && weg.herr.eig.includes('hetzer') }, t: g.time + k * STAFFEL }; if (k) Z.schub.push(q); else schicke(api, g, q.v); });   // gestaffelt: Eine Welle rollt an, sie fällt nicht vom Himmel
    if (i === 0 && N.ueberlaeufer) for (const x of [2.9, 4.1, 13.9, 15.1]) stelle(api, g, 'raeuber', x, 6.5, 0.8);
    if (herrHier) herr(api, g);
    if (weg.boss && i === Math.min(1, wellen.length - 1)) boss(api, g);
  };
  const herr = (api, g) => {
    const H = weg.herr, e = stelle(api, g, H.unit, BRIDGES[H.br], 3.4, 1.4), f = N.herrLeben || 1;
    e.maxHp = e.hp = Math.round((1700 + 330 * N.nacht) * f); e.dmg = Math.round(Math.max(e.dmg, 190) * 1.15); e.fuehrer = true; e.fuehrerName = H.name; e.r *= 1.2; if (e.shield) e.shield = e.maxShield = 0; e.targets = 'all'; e.clone = false; if (e.d.deathSpawn) e.d = { ...e.d, deathSpawn: null }; e.cardId = '';
    if (!e.air) e.speed = Math.min(1.3, Math.max(0.95, e.speed));
    for (const q of H.eig) EIGENSCHAFTEN[q].an(e);
    e.wert = 9; Z.herr = e.id; Z.herrAb = g.time; api.emit(g, { t: 'wave', n: 0, boss: true, name: H.name });
  };
  const boss = (api, g) => {
    const B = BELAGERER[weg.boss], bau = !!UNITS[B.unit].building, e = stelle(api, g, B.unit, 9, bau ? 8.5 : 5, 2);
    e.maxHp = e.hp = Math.round(e.maxHp * bossLeben(N.nacht) * (N.bossLeben || 1)); e.dmg = Math.round(e.dmg * (0.85 + N.nacht * 0.035)); e.fuehrer = true; e.boss = true; e.fuehrerName = B.name; e.fest = true;
    if (weg.boss === 'rammer' || weg.boss === 'letzter') e.vorn = true;
    if (weg.boss === 'jarl') { e.ruestung = 'schwer'; e.eisN = Math.round(e.maxHp * 0.12); }
    if (weg.boss === 'reiter') e.ruestung = 'knochen';
    for (const q of N.eigen || []) EIGENSCHAFTEN[q].an(e);
    e.wert = 16; Z.boss = e.id; Z.phase = N.wut ? 1 : 0; Z.kunstT = 9; if (N.wut) e.hasteT = 5;
    api.emit(g, { t: 'wave', n: 0, boss: true, name: B.name });
  };

  // Angekündigte Schläge
  const drohe = (api, g, art, orte, r, dmg, mit = {}) => { Z.schlaege.push({ art, t: SCHLAG, orte, r, dmg, ...mit }); for (const [x, y] of orte) api.emit(g, { t: 'droh', x, y, r, dauer: SCHLAG, art, side: 1 }); };
  const schlaege = (api, g, dt) => {
    for (let i = Z.schlaege.length - 1; i >= 0; i--) {
      const s = Z.schlaege[i]; s.t -= dt; if (s.t > 0) continue; Z.schlaege.splice(i, 1);
      for (const [x, y] of s.orte) {
        if (s.art === 'erheben') { stelle(api, g, 'schildknappe', x, api.offRiver(y), 0.4, { ausTod: true }); api.emit(g, { t: 'rise', x, y }); continue; }
        api.emit(g, { t: 'schlag', art: s.art, x, y, r: s.r, side: 1 }); api.areaDamage(g, 1, x, y, s.r, s.dmg, s.art === 'feuer' || s.art === 'beben', s.turm ?? 0.35);
        for (const o of g.ents) if (o.side === 0 && o.kind === 'unit' && !o.air && o.hp > 0 && Math.hypot(o.x - x, o.y - y) <= s.r + o.r) { if (s.halt) { api.stun(o, s.halt); if (s.eis) o.iceT = o.standhaft ? 0 : s.halt; } }
      }
    }
  };
  const dichte = (g, n) => { const l = eigen(g); return l.map(e => [e, l.filter(o => Math.hypot(o.x - e.x, o.y - e.y) < 2.2).length + e.maxHp / 3000]).sort((a, b) => b[1] - a[1]).slice(0, n).map(([e]) => [e.x, e.y]); };
  // Erdstoß und Rufer: Eigenschaften, die Ankündigung oder Verstärkung brauchen
  const zug = (api, g, e, dt) => {
    if (e.deployT > 0 || e.stunT > 0) return;
    if (e.eStoss !== undefined && (e.eStoss -= dt) <= 0) { if (eigen(g, o => o.kind === 'unit' && Math.hypot(o.x - e.x, o.y - e.y) < 3).length) { e.eStoss = 9; drohe(api, g, 'stampfer', [[e.x, e.y]], 2.5, Math.round(150 * cardMult(STD_LEVEL)), { halt: 0.8 }); } else e.eStoss = 0.8; }
    if (e.eRuf !== undefined && (e.eRuf -= dt) <= 0) { e.eRuf = 11; const u = VOELKER[weg.volk].grundton, n = wertVon(u) > 0.9 ? 2 : 3; for (let k = 0; k < n; k++) stelle(api, g, u, e.x + (k - 1) * 0.9, api.offRiver(e.y - 1.2), 0.7); api.emit(g, { t: 'phase', x: e.x, y: e.y, n: 0, side: 1 }); }
  };
  const belagerer = (api, g, dt) => {
    const e = g.byId.get(Z.boss); if (!e || e.hp <= 0) return;
    const art = weg.boss, teil = e.hp / e.maxHp, ph = Math.max(N.wut ? 1 : 0, teil < 0.34 ? 2 : teil < 0.67 ? 1 : 0);
    if (ph > Z.phase) { Z.phase = ph; e.hasteT = Math.max(e.hasteT, 4); Z.kunstT = Math.min(Z.kunstT, 3); const u = VOELKER[weg.volk].grundton, n = clamp(Math.round((2 + N.nacht * 0.3) / wertVon(u)), 2, 8); for (let k = 0; k < n; k++) { const a = k / n * 6.283; stelle(api, g, u, e.x + Math.cos(a) * 2, api.offRiver(Math.max(1, e.y + Math.sin(a) * 1.6)), 0.8); } api.emit(g, { t: 'phase', x: e.x, y: e.y, n: ph, side: 1 }); }
    if (e.deployT > 0) return;
    const tempo = 1 + Z.phase * 0.25, dmg = (150 + N.nacht * 9) * cardMult(STD_LEVEL);
    const regelTor = art === 'rammer' || (art === 'letzter' && Z.phase === 0), regelEis = art === 'jarl' || (art === 'letzter' && Z.phase === 1), regelTod = art === 'reiter' || (art === 'letzter' && Z.phase === 2);
    if (art === 'letzter') e.vorn = regelTor;
    if (regelEis) { // Eispanzer wächst nach, sobald er zerbrochen ist
      if (!(e.eisN > 0)) { Z.eisT -= dt * tempo; if (Z.eisT <= 0) { Z.eisT = 13; e.eisN = Math.round(e.maxHp * 0.11); api.emit(g, { t: 'phase', x: e.x, y: e.y, n: 0, side: 1, eis: true }); } }
    } else e.eisN = 0;
    if (art === 'brut') { // Eier
      e.eierN = g.ents.filter(o => o.type === 'brutei' && o.hp > 0).length;
      for (const o of g.ents) if (o.type === 'brutei' && o.hp > 0) { o.reifT = (o.reifT ?? 9) - dt; if (o.reifT <= 0) { o.hp = 0; g.byId.delete(o.id); api.emit(g, { t: 'hatch', x: o.x, y: o.y }); for (let k = 0; k < 4; k++) stelle(api, g, 'nachtfalter', o.x + (k - 1.5) * 0.5, o.y, 0.4); } }
      if (g.ents.some(o => o.type === 'brutei' && o.hp <= 0)) g.ents = g.ents.filter(o => !(o.type === 'brutei' && o.hp <= 0));
      Z.eiT -= dt * tempo;
      if (Z.eiT <= 0 && e.y > 9 && e.eierN < 2 + Z.phase) { Z.eiT = 8; const s = zufall() < 0.5 ? -1 : 1, y = Math.max(17.8, e.y + 2.3); const o = stelle(api, g, 'brutei', e.x + s * (0.8 + zufall()), y, 0.3); o.maxHp = o.hp = Math.round(o.maxHp * (0.9 + N.nacht * 0.05)); api.emit(g, { t: 'rise', x: o.x, y: o.y }); }
    }
    if (art === 'drache') { // fliegen und landen
      if (Z.unten > 0) { Z.unten -= dt; if (Z.unten <= 0) { e.air = g.wetter !== 'sturm'; e.nimmt = 1; e.rootT = 0; Z.landT = 14 / tempo; api.emit(g, { t: 'launch', x: e.x, y: e.y, side: 1 }); } }
      else { Z.landT -= dt; if (Z.landT <= 0 && e.y > 12) { Z.unten = 6; e.air = false; e.y = api.offRiver(e.y); e.nimmt = 1.35; e.rootT = 6; api.emit(g, { t: 'impact', x: e.x, y: e.y, r: 2 }); } }
    }
    if (regelTod) { // erhebt, wer für dich gefallen ist
      Z.uhr -= dt * tempo;
      if (Z.uhr <= 0) { Z.uhr = 9; const l = (g.lager.asche || []).filter(q => g.time - q[2] <= 13).slice(-(3 + Z.phase)); g.lager.asche = []; if (l.length) drohe(api, g, 'erheben', l.map(q => [q[0], q[1]]), 0.7, 0); }
    }
    if (e.stunT > 0) return;
    Z.kunstT -= dt * tempo; if (Z.kunstT > 0) return;
    if (art === 'geschuetz') { // schießt auf Türme und Bauten
      const l = g.ents.filter(o => o.side === 0 && o.hp > 0 && !o.flach && (o.kind === 'building' || o.kind === 'tower')).sort((p, q) => (q.kind === 'building') - (p.kind === 'building') || p.hp - q.hp);
      Z.kunstT = 6; if (l.length) { const o = l[Math.floor(zufall() * Math.min(l.length, 3))], ziele = [[o.x, o.y]]; if (Z.phase > 0) ziele.push(...dichte(g, Z.phase)); drohe(api, g, 'feuer', ziele, 1.7, Math.round(dmg * 1.15), { turm: 0.8 }); }
      return;
    }
    const nah = eigen(g, o => Math.hypot(o.x - e.x, o.y - e.y) < 8.5); if (!nah.length) { Z.kunstT = 1; return; }
    if (art === 'drache') { Z.kunstT = 7; drohe(api, g, 'feuer', dichte(g, 1 + Z.phase), 1.7, Math.round(dmg * 0.95)); }
    else if (art === 'jarl') { Z.kunstT = 10; drohe(api, g, 'frost', dichte(g, 1 + (Z.phase > 0 ? 1 : 0)), 1.9, Math.round(dmg * 0.5), { halt: 1.8, eis: true }); }
    else if (art === 'rammer') { Z.kunstT = 11; e.hasteT = Math.max(e.hasteT, 3); drohe(api, g, 'stampfer', [[e.x, e.y + 0.8]], 2.2, Math.round(dmg * 0.9), { halt: 0.7 }); }
    else if (art === 'letzter') { Z.kunstT = 8; drohe(api, g, 'beben', dichte(g, 2 + Z.phase), 1.8, Math.round(dmg), { halt: 0.8 }); }
    else { Z.kunstT = 12; drohe(api, g, 'stampfer', [[e.x, e.y]], 2.2, Math.round(dmg * 0.7), { halt: 0.5 }); }
  };

  Z.schritt = (api, g, dt) => {
    if (!Z.los) {
      Z.los = true; Z.wehr = eigenTuerme(g).filter(e => !e.main).length; Z.mauer0 = eigenTuerme(g).reduce((s, e) => s + e.hp, 0); Z.bau0 = g.ents.filter(e => e.platzNr >= 0 && e.type !== 'fallgrube').length; Z.gespielt = g.sides[0].spent;
      if (weg.art === 'gegenstoss') { const e = api.spawn(g, 'heerlager', 1, ...LAGER_ORT, { deployT: 0, wert: 16 }, STD_LEVEL); e.maxHp = e.hp = lagerLeben(N.nacht); Z.lager = e.id; Z.lagerT = 12;
        const u = VOELKER[weg.volk].wache, k = clamp(Math.round((3 + N.nacht * 0.9) / wertVon(u)), 1, 6); for (let j = 0; j < k; j++) { const x = 9 + (j % 2 ? 1 : -1) * (1.3 + Math.floor(j / 2) * 1.4), o = stelle(api, g, u, x, 7.6, 0, { aufgabe: 'wache', posten: [x, 7.6] }); Z.wachen.push(o.id); } }
    }
    if (g.sides[0].spent > Z.gespielt) { Z.karten++; Z.gespielt = g.sides[0].spent; }
    for (const e of g.ents) if (e.side === 0 && e.rank > Z.rang && !e.getreu) Z.rang = e.rank;
    const n = steineVon(g, 0); Z.steinT += n * dt; if (n === 2) Z.beide += dt;
    // Fällt ein Wehrturm, hat die Welle, was sie wollte: Sie plündert ihn und zieht ab (Anführer und Belagerer bleiben)
    const wehr = eigenTuerme(g).filter(e => !e.main).length; if (wehr < Z.wehr) { for (const e of g.ents) if (e.side === 1 && e.kind === 'unit' && e.hp > 0 && !e.fuehrer && e.aufgabe !== 'wache') { e.aufgabe = 'abzug'; e.hasteT = Math.max(e.hasteT, 9); e.inRange = false; } api.emit(g, { t: 'abzug', x: 9, y: 24 }); } Z.wehr = wehr;
    let heim = false; for (const e of g.ents) if (e.aufgabe === 'abzug' && e.y < 1.8 && e.hp > 0) { e.hp = 0; g.byId.delete(e.id); heim = true; } if (heim) g.ents = g.ents.filter(e => e.aufgabe !== 'abzug' || e.hp > 0);
    // Wellen: spätestens zur festen Zeit, früher, wenn das Feld geräumt ist
    for (let i = 0; i < Z.schub.length; i++) if (Z.schub[i].t <= g.time) { const [q] = Z.schub.splice(i--, 1); if (q.v) schicke(api, g, q.v); else tritt(api, g, q); }
    const feinde = Z.schub.length > 0 || g.ents.some(e => e.side === 1 && e.hp > 0 && e.kind !== 'tower' && e.id !== Z.lager && e.aufgabe !== 'abzug');
    Z.leerT = feinde ? 0 : Z.leerT + dt;
    if (Z.i > 0 && Z.i < wellen.length && Z.leerT > 1 && Z.naechste > g.time + N.atem) Z.naechste = Math.max(g.time + N.atem, Math.min(Z.naechste, Zeiten[Z.i] - FRUEH));
    if (N.atem <= 0 && Z.i > 0 && Z.i < wellen.length) Z.naechste = Math.min(Z.naechste, Zeiten[0] + Z.i * 25);
    if (Z.i < wellen.length && g.time >= Z.naechste) welle(api, g);
    // Marschordnung lösen, Schamanen treiben an
    for (const e of g.ents) if (e.side === 1 && e.hp > 0) {
      if (e.marschiert && (e.inRange || e.y > 12.5)) { e.marschiert = false; e.speed = e.schritt0; }
      if (e.segenT !== undefined && (e.segenT -= dt) <= 0) { e.segenT = 7; let k = 0; for (const o of g.ents) if (o.side === 1 && o !== e && o.kind === 'unit' && o.hp > 0 && Math.hypot(o.x - e.x, o.y - e.y) < 3.5) { o.hasteT = Math.max(o.hasteT, 2.5); if (o.hp < o.maxHp) o.hp = Math.min(o.maxHp, o.hp + Math.round(o.maxHp * 0.12)); k++; } if (k) api.emit(g, { t: 'healaura', x: e.x, y: e.y, r: 3.5, side: 1 }); }
      if (e.fuehrer) zug(api, g, e, dt);
    }
    if (Z.lager) { const e = g.byId.get(Z.lager); if (!e || e.hp <= 0) { if (!Z.lagerTot) { Z.lagerTot = g.time; for (const id of Z.wachen) { const o = g.byId.get(id); if (o) o.aufgabe = ''; } api.emit(g, { t: 'phase', x: LAGER_ORT[0], y: LAGER_ORT[1], n: 2, side: 1 }); } } else if ((Z.lagerT -= dt) <= 0) { Z.lagerT = 15; const u = VOELKER[weg.volk].grundton, k = clamp(Math.round(2.2 / wertVon(u)), 2, 6); for (let j = 0; j < k; j++) stelle(api, g, u, e.x + (j - (k - 1) / 2) * 0.8, e.y + 1.8, 0.6); } }
    if (Z.herr && !Z.herrTot) { const e = g.byId.get(Z.herr); if (!e || e.hp <= 0) { Z.herrTot = g.time; api.emit(g, { t: 'phase', x: 9, y: 16, n: 2, side: 1, herr: true }); } }
    if (Z.boss && !Z.bossTot) { const e = g.byId.get(Z.boss); if (!e || e.hp <= 0) { Z.bossTot = g.time; bricht(api, g); } }
    if (Z.boss && !Z.bossTot && !g.over) belagerer(api, g, dt);
    schlaege(api, g, dt);
    // Vorbei? Alle Wellen gesendet, niemand mehr da (eine Sekunde warten: Wiederkehrer und Schlüpfende)
    if (!g.over && Z.i >= wellen.length && Z.leerT > 1.4 && !Z.schlaege.length && (!Z.lager || Z.lagerTot)) { Z.leer = true; api.finish(g, 0); }
  };
  // Fällt der Belagerer, bricht sein Heer: Was noch nachrückt, kommt mit halber Stärke, wer da ist, verliert den Mut
  const bricht = (api, g) => { Z.schlaege.length = 0; for (const o of g.ents) if (o.side === 1 && o.kind === 'unit' && o.hp > 0) { o.slowT = Math.max(o.slowT, 8); api.damage(g, o, Math.round(o.maxHp * 0.25), 0); } api.emit(g, { t: 'phase', x: 9, y: 14, n: 2, side: 1, belagerer: true }); };
  Z.ende = () => 0;   // Morgengrauen: Wer dann noch steht, hat die Nacht überstanden
  // Anzeige oben im Kampf: { text, a, b, boss } wie im Feldzug, dazu Angaben für die Belagerungsanzeige
  Z.stand = g => {
    const e = Z.boss && !Z.bossTot ? g.byId.get(Z.boss) : Z.herr && !Z.herrTot ? g.byId.get(Z.herr) : null, z = weg.ziel;
    const basis = { welle: Z.i, von: wellen.length, name: Z.i ? wellen[Z.i - 1].name : 'Stille', naechste: Z.i < wellen.length ? Math.max(0, Z.naechste - g.time) : 0, rest: Math.max(0, schluss - g.time), ziel: z ? { id: z.id, name: ZIELE[z.id].name, text: zielText(z), stand: ZIELE[z.id].stand(g, Z, z.n) } : null, art: weg.art,
      steine: weg.art === 'steinwacht' ? Math.min(1, Z.steinT / STEINWACHT_ZIEL) : null, karren: weg.art === 'fluechtlinge' ? g.ents.filter(o => o.karren && o.hp > 0).length : null, lager: Z.lager ? (Z.lagerTot ? 0 : Math.max(0, (g.byId.get(Z.lager) || { hp: 0 }).hp / lagerLeben(N.nacht))) : null, eis: e && e.eisN > 0 };
    if (e) return { ...basis, text: e.fuehrerName, b: Math.max(0, e.hp / e.maxHp), boss: true };
    if (basis.steine !== null) return { ...basis, text: `Steinwacht ${Math.min(STEINWACHT_ZIEL, Math.floor(Z.steinT))} von ${STEINWACHT_ZIEL}`, a: basis.steine };
    if (basis.lager !== null && !Z.lagerTot) return { ...basis, text: 'Belagerungslager', b: basis.lager };
    return { ...basis, text: Z.i < 1 ? 'Sie kommen' : Z.i < wellen.length ? `${basis.name} (${Z.i} von ${wellen.length})` : wellen[wellen.length - 1].name, a: g.time / schluss };
  };
  Z.zielOk = g => (weg.ziel ? !!ZIELE[weg.ziel.id].ok(g, Z, weg.ziel.n) : false);
  return Z;
}
