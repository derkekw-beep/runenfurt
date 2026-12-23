// Belagerung: alles, was eine Nacht anders macht als eine gewöhnliche Schlacht – Kartenkräfte, Relikte, Turmzweige, Bauten, Merkmale der
// Getreuen, Eigenschaften der Kriegsherren – und die Haken, mit denen es in den Spielkern greift (sim.js: rules.haken, rules.lager).
// Reine Logik ohne Bildschirm. Die Haken selbst haben keinen Zustand: Alles Veränderliche liegt in g.lager (reine Daten) oder an den Figuren,
// damit der Computer beim Vorausdenken (denken.js) in seiner Kopie dieselben Regeln durchspielt.
//   g.lager = { p: { kartenId: [kraft] }, r: { relikt: 1 }, z: { berg, links, rechts: zweig }, drill: { einheit: 1 }, … Zähler (siehe lagerDaten) }
import { CARDS, UNITS } from './cards.js';
import { W, H, RIVER_BOT, BRIDGES, MAX_KRAFT, STD_LEVEL, kraftRate, spawnUnit, hurt } from './sim.js';
import { ruestungVon, waffeVon, RANG, STEIN_KRAFT } from './taktik.js';

const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const emit = (g, e) => { if (g.events.length < 400) g.events.push(e); };
const nah = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const kraftDazu = (g, n) => { const S = g.sides[0]; S.kraft = clamp(S.kraft + n, 0, S.kraftMax || MAX_KRAFT); };
const mehrLeben = (e, f) => { const d = Math.round(e.maxHp * (f - 1)); e.maxHp += d; e.hp = Math.max(1, e.hp + d); };
export const cardUnit = id => { const c = CARDS[id]; return c && c.type !== 'spell' && c.type !== 'tower' ? UNITS[c.mix ? c.mix[0][0] : c.unit] : null; };
const zauberKarte = id => !!CARDS[id] && CARDS[id].type === 'spell';

// ---- Kartenkräfte: gelten für eine Karte des Decks, höchstens zwei je Karte, bis zum Ende des Laufs ------------------------------------------
//   rar 0 gewöhnlich, 1 selten, 2 episch · fits(c, d): passt sie zu dieser Karte? · on(g, e, erste): wirkt auf jede Figur, die die Karte bringt
export const POWERS = {
  raserei:   { name: 'Raserei',      rar: 0, text: 'dauerhaft 30 % schneller im Lauf und im Kampf', fits: (c, d) => !d.building && d.dmg > 0, on: (g, e) => { e.hasteT = 1e9; } },
  schild:    { name: 'Schildträger', rar: 0, text: 'ein Schild in Höhe von 35 % des Lebens', fits: (c, d) => !d.shield, on: (g, e) => { e.shield = e.maxShield = Math.round(e.maxHp * 0.35); } },
  hagel:     { name: 'Schnellfeuer', rar: 0, text: 'Hiebe und Schüsse um die Hälfte schneller', fits: (c, d) => d.dmg > 0 && !d.kamikaze, on: (g, e) => { e.atk /= 1.5; } },
  weitblick: { name: 'Weitblick',    rar: 0, text: 'um 40 % mehr Reichweite', fits: (c, d) => d.range >= 3, on: (g, e) => { e.range *= 1.4; e.sight = Math.max(e.sight || 0, e.range + 1); } },
  spender:   { name: 'Kraftspender', rar: 0, text: 'beim Aufstellen kommt eine Kraft zurück', fits: c => c.cost >= 3, on: (g, e, erste) => { if (erste) kraftDazu(g, 1); } },
  frosthieb: { name: 'Frosthieb',    rar: 0, text: 'jeder Treffer bremst das Ziel drei Sekunden lang', fits: (c, d) => d.dmg > 0 && !d.slow && !d.kamikaze, on: (g, e) => { e.frostHit = 3; } },
  dornen:    { name: 'Dornenpanzer', rar: 0, text: 'wer aus der Nähe zuschlägt, bekommt 40 % des Schadens zurück', fits: (c, d) => d.hp >= 400, on: (g, e) => { e.thorns = 0.4; } },
  mauerschritt: { name: 'Fester Stand', rar: 0, text: 'nimmt in der eigenen Hälfte 25 % weniger Schaden', fits: (c, d) => !d.building && d.hp >= 300, on: (g, e) => { e.stand = true; } },
  dauerbau:  { name: 'Dauerbau',     rar: 0, text: 'steht doppelt so lange', fits: (c, d) => !!d.building && d.life > 0, on: (g, e) => { e.lifeF = (e.lifeF || 1) * 2; } },
  koloss:    { name: 'Koloss',       rar: 1, text: '60 % mehr Leben, aber ein Viertel langsamer im Lauf', fits: (c, d) => !d.building && d.hp >= 300, on: (g, e) => { mehrLeben(e, 1.6); e.speed *= 0.75; } },
  heil:      { name: 'Heilpuls',     rar: 1, text: 'jede Sekunde heilen 3 % des Lebens', fits: (c, d) => d.hp >= 600, on: (g, e) => { e.regen = (e.regen || 0) + 0.03; } },
  laehm:     { name: 'Lähmschlag',   rar: 1, text: 'jeder Schuss lähmt das Ziel 0,4 Sekunden', fits: (c, d) => d.proj > 0 && !d.stunHit && !d.building, on: (g, e) => { e.d = { ...e.d, stunHit: 0.4 }; } },
  gefolge:   { name: 'Gefolge',      rar: 1, text: 'drei Skelette ziehen mit', fits: (c, d) => !d.building && !d.air && c.unit !== 'kiesel', on: (g, e, erste) => { if (erste) for (let i = 0; i < 3; i++) spawnUnit(g, 'kiesel', 0, clamp(e.x + (i - 1) * 0.7, 0.4, W - 0.4), e.y + 0.8, e.lvl, { deployT: e.deployT }); } },
  brut:      { name: 'Totenbrut',    rar: 1, text: 'aus jedem Gefallenen steigen zwei Skelette', fits: (c, d) => !d.deathSpawn && !d.building && c.unit !== 'kiesel' && d.hp >= 300, on: (g, e) => { e.d = { ...e.d, deathSpawn: { unit: 'kiesel', count: 2 } }; } },
  wucht:     { name: 'Wuchtschlag',  rar: 1, text: 'jeder Treffer gilt allem im Umkreis von 1,6 Feldern', fits: (c, d) => !d.splash && d.dmg > 0 && !d.building && !d.line && !d.kamikaze, on: (g, e) => { e.splash = 1.6; } },
  vampir:    { name: 'Blutsauger',   rar: 1, text: 'ein Viertel des angerichteten Schadens heilt die eigenen Wunden', fits: (c, d) => !d.building && d.dmg > 0 && !d.kamikaze, on: (g, e) => { e.vamp = 0.25; } },
  gift:      { name: 'Giftklinge',   rar: 1, text: 'jeder Treffer vergiftet: drei Sekunden lang Schaden', fits: (c, d) => d.dmg > 0 && !d.kamikaze, on: (g, e) => { e.giftHieb = true; } },
  spreng:    { name: 'Sprengschlag', rar: 1, text: 'jeder dritte Treffer explodiert im Umkreis von zwei Feldern', fits: (c, d) => d.dmg > 0 && !d.building && !d.kamikaze, on: (g, e) => { e.boomC = 0; e.boomN = 3; } },
  ernte:     { name: 'Seelenernte',  rar: 1, text: 'jeder gefällte Gegner heilt ein Zehntel des Lebens und bringt 12 % mehr Schaden (bis 72 %)', fits: (c, d) => d.dmg > 0 && !d.kamikaze, on: (g, e) => { e.reap = 0; } },
  bombe:     { name: 'Totenladung',  rar: 2, text: 'beim Tod geht eine Bombe hoch: 360 Schaden im Umkreis von drei Feldern', fits: (c, d) => !d.deathDmg && !d.kamikaze, on: (g, e) => { e.d = { ...e.d, deathDmg: { dmg: 360, r: 3, knock: 1.5 } }; } },
  berserker: { name: 'Todesmut',     rar: 2, text: 'unter halbem Leben Raserei: 30 % schneller, 40 % mehr Schaden', fits: (c, d) => !d.building && d.dmg > 0 && d.hp >= 500, on: (g, e) => { e.bers = 1; } },
  riese:     { name: 'Riesenwuchs',  rar: 2, text: '60 % mehr Leben und 40 % mehr Schaden', fits: (c, d) => !d.building && d.dmg > 0 && c.cost >= 4, on: (g, e) => { mehrLeben(e, 1.6); e.dmg = Math.round(e.dmg * 1.4); } },
  zwilling:  { name: 'Zwilling',     rar: 2, text: 'jede Figur erscheint doppelt, aber mit zwei Dritteln ihres Lebens', fits: (c, d) => !d.building && c.cost <= 5 && !c.hero, on: (g, e) => { mehrLeben(e, 0.67); mehrLeben(spawnUnit(g, e.type, 0, clamp(e.x + 0.7, 0.4, W - 0.4), e.y, e.lvl, { deployT: e.deployT }), 0.67); } },
  kette:     { name: 'Kettenblitz',  rar: 2, text: 'jeder Treffer springt mit 60 % der Wucht auf zwei weitere Gegner über', fits: (c, d) => d.dmg > 0 && !d.chain && !d.kamikaze, on: (g, e) => { e.kette = 2; } },
  wieder:    { name: 'Wiedergeburt', rar: 2, text: 'nach dem ersten Tod Rückkehr mit 40 % Leben', fits: (c, d) => !d.building && d.hp >= 300 && !d.kamikaze, on: (g, e) => { e.revive = true; } },
  wachstum:  { name: 'Wachstum',     rar: 2, text: 'mit jedem gefällten Gegner 7 % mehr Leben und Schaden, bis zu acht Mal', fits: (c, d) => !d.building && d.dmg > 0 && !d.kamikaze, on: (g, e) => { e.grow = 0; } },
  // Zauber: wirken auf den Kreis, den der Zauber beim Ausspielen bekommt (zauber unten)
  weite:     { name: 'Weitwurf',     rar: 0, spell: true, text: 'wirkt in einem um 35 % größeren Kreis', fits: c => !c.roll && !c.summon },
  rueckfluss:{ name: 'Rückfluss',    rar: 0, spell: true, text: 'bei drei oder mehr getroffenen Gegnern kommen zwei Kraft zurück', fits: c => !c.summon && !c.heal },
  eiszauber: { name: 'Eiszauber',    rar: 1, spell: true, text: 'friert alle getroffenen Gegner anderthalb Sekunden ein', fits: c => !c.summon && !c.heal },
  heilregen: { name: 'Heilregen',    rar: 1, spell: true, text: 'heilt deine Truppen im Kreis um ein Drittel ihres Lebens', fits: c => !c.roll },
  nachhall:  { name: 'Nachhall',     rar: 2, spell: true, text: 'wirkt eine Sekunde später ein zweites Mal', fits: (c, d, id) => !c.dur && id !== 'trugbild' && id !== 'widerhall' },
};
export const MAX_POWERS = 2;   // so viele Kartenkräfte trägt eine Karte höchstens
export const RAR_NAME = ['Gewöhnlich', 'Selten', 'Episch'];
export const powerFits = (pid, id) => { const P = POWERS[pid], c = CARDS[id]; return !P || !c || c.mirror ? false : P.spell ? zauberKarte(id) && !!P.fits(c, null, id) : !!cardUnit(id) && !!P.fits(c, cardUnit(id), id); };

// ---- Relikte: verändern den Lauf und haben alle eine Kehrseite ----------------------------------------------------------------------------------
//   lager: wirkt (auch) zwischen den Nächten – siehe ueberleben.js · wert: Schätzung für den Computer-Spieler (lagerKi)
export const RELIKTE = {
  krone:       { name: 'Zerbrochene Krone', gut: 'Jeder zwölfte Gefallene, gleich von welcher Seite, steht für dich auf.', schlecht: 'Deine Heilung wirkt nur halb.', wert: 7 },
  kerbholz:    { name: 'Kerbholz', gut: 'Hat seit acht Sekunden kein Feind dein Ufer betreten, kosten Karten 1 weniger.', schlecht: 'Dein Kraftvorrat fasst nur acht.', wert: 5 },
  brandpfeile: { name: 'Brandpfeile', gut: 'Deine Türme setzen ihre Ziele vier Sekunden in Brand.', schlecht: 'Sie schießen ein Zehntel langsamer.', wert: 5 },
  blutschwur:  { name: 'Blutschwur', gut: 'Deine Truppen schlagen ein Viertel härter.', schlecht: 'Sie kommen mit einem Fünftel weniger Leben.', wert: 5 },
  schuldschein:{ name: 'Schuldschein', gut: 'Sofort 40 Vorräte.', schlecht: 'Vor jeder Nacht fordert der Gläubiger 5 zurück. Kannst du nicht zahlen, bricht er Steine aus dem Bergfried (300 Leben).', wert: 5, lager: true },
  glocke:      { name: 'Geborstene Glocke', gut: 'Sinkt einer deiner Türme unter die Hälfte oder fällt er, stehen alle Feinde fünf Sekunden still. Je Turm einmal in der Nacht.', schlecht: 'Jede Nacht beginnt mit halber Kraft.', wert: 4 },
  kette:       { name: 'Brückenkette', gut: 'Die linke Brücke ist versperrt: Feindliche Fußtruppen kommen alle über die rechte, und wer den Umweg nimmt, verliert unterwegs jeden vierten Mann.', schlecht: 'Dein rechter Wehrturm nimmt ein Fünftel mehr Schaden.', wert: 6 },
  sanduhr:     { name: 'Gesprungene Sanduhr', gut: 'Deine Kraft fließt ein Viertel schneller.', schlecht: 'Zwischen den Wellen gibt es keine Atempause.', wert: 6 },
  hungerstein: { name: 'Hungerstein', gut: 'Gehaltene Furtsteine geben dir die dreifache Kraft.', schlecht: 'Steine in Feindeshand nehmen dir so viel Kraft, wie sonst einer gibt.', wert: 6 },
  leichenkarren:{ name: 'Leichenkarren', gut: 'Je vier eigene Gefallene bringen am Morgen 1 Vorrat, höchstens 10.', schlecht: 'Getreue heilen über Nacht nicht mehr von selbst.', wert: 4, lager: true },
  soeldner:    { name: 'Söldnerbrief', gut: 'Jede Nacht stehen vier Flussräuber an deinen Brücken bereit.', schlecht: 'Das kostet 4 Vorräte je Nacht. Bist du blank, kommen sie mit der ersten Welle – auf der anderen Seite.', wert: 5, lager: true },
  henkersmaske:{ name: 'Henkersmaske', gut: 'Feinde unter einem Sechstel ihres Lebens fallen sofort.', schlecht: 'Deine Truppen unter einem Zehntel auch.', wert: 5 },
  runenstab:   { name: 'Rissiger Runenstab', gut: 'Zauber kosten 1 weniger.', schlecht: 'Gebäude kosten 2 mehr.', wert: 5 },
  atemstein:   { name: 'Atmender Stein', gut: 'Jeder gefallene Feind heilt deinen am schwersten getroffenen Turm um 25.', schlecht: 'Im Lager lässt sich an den Mauern nichts mehr flicken.', wert: 5, lager: true },
  wolfsbanner: { name: 'Wolfsbanner', gut: 'Truppen bis 2 Kraft erscheinen doppelt.', schlecht: 'Karten ab 5 Kraft kosten 1 mehr.', wert: 5 },
  ahnenwaffen: { name: 'Ahnenwaffen', gut: 'Deine Getreuen schlagen die Hälfte härter.', schlecht: 'Sie ziehen sich nie mehr zurück, auch nicht schwer verwundet.', wert: 6 },
  kopfgeld:    { name: 'Kopfgeldliste', gut: 'Gefallene Kriegsherren und Belagerer bringen 20 Vorräte mehr.', schlecht: 'Sie haben ein Viertel mehr Leben.', wert: 4, lager: true },
  wintersplitter:{ name: 'Splitter des Winters', gut: 'Alle Feinde laufen ein Fünftel langsamer.', schlecht: 'Jede Nacht ist Frost: Der Fluss hält niemanden mehr auf.', wert: 6, lager: true },
  pestfahne:   { name: 'Pestfahne', gut: 'Jeder Treffer deiner Truppen vergiftet.', schlecht: 'Deine Truppen verlieren alle zwei Sekunden selbst 1 % ihres Lebens.', wert: 4 },
  spiegelscherbe:{ name: 'Spiegelscherbe', gut: 'Die erste Truppenkarte jeder Welle erscheint doppelt.', schlecht: 'Mit jeder Welle verlierst du 2 Kraft.', wert: 5 },
  eidring:     { name: 'Eidring', gut: 'Je lebendem Getreuen schlagen alle deine Truppen 8 % härter.', schlecht: 'Fällt einer von ihnen, bricht der Bergfried um 400 Leben.', wert: 5 },
  bleistiefel: { name: 'Bleistiefel', gut: 'Deine Truppen lassen sich weder betäuben noch stoßen.', schlecht: 'Sie laufen ein Viertel langsamer.', wert: 3 },
  ration:      { name: 'Letzte Ration', gut: 'Getreue heilen über Nacht vollständig.', schlecht: 'Jeder von ihnen verlangt dafür 2 Vorräte je Nacht.', wert: 4, lager: true },
  rabenfeder:  { name: 'Rabenfeder', gut: 'Nach jeder Nacht liegen vier Beutestücke zur Wahl statt drei.', schlecht: 'Die Omen sind doppelt so häufig.', wert: 4, lager: true },
};
export const RELIKT_IDS = Object.keys(RELIKTE);

// ---- Turmzweige: an jedem Turm ein Entweder-oder, dazu je Zweig eine zweite Stufe --------------------------------------------------------------------
export const ZWEIGE = {
  bolzen: { name: 'Schwerer Bolzen', wo: 'wehr', text: 'Schießt langsamer und viel härter; gegen Schwere und Stein noch einmal um die Hälfte mehr.', stufe2: 'Durchschlag: Jeder Bolzen betäubt kurz.', on: (e, st) => { e.dmg = Math.round(e.dmg * 2.35); e.atk *= 1.7; e.bolzen = 1.5; if (st > 1) e.d = { ...e.d, stunHit: 0.5 }; } },
  oel:    { name: 'Siedendes Öl', wo: 'wehr', text: 'Trifft alles im Umkreis von 1,6 Feldern, reicht aber kürzer und trifft keine Flieger.', stufe2: 'Brandöl: Wer getroffen wird, brennt drei Sekunden weiter.', on: (e, st) => { e.splash = 1.6; e.range -= 1.5; e.hitsAir = false; if (st > 1) e.brand = 3; } },
  zeughaus: { name: 'Zeughaus', wo: 'berg', text: 'Jede Nacht beginnt mit 2 Kraft mehr, und die Kraft fließt 6 % schneller.', stufe2: 'Die Kraft fließt 12 % schneller.', on: () => {} },
  pech:   { name: 'Pechnasen', wo: 'berg', text: 'Der Bergfried schießt vom ersten Augenblick an, ein Drittel schneller, und trifft im Umkreis von 1,4 Feldern.', stufe2: 'Seine Treffer bremsen.', on: (e, st) => { e.active = true; e.splash = 1.4; e.atk *= 0.75; if (st > 1) e.d = { ...e.d, slow: 1.2 }; } },
};

// ---- Bauten: vier Plätze in der eigenen Hälfte, zwei an den Brücken, zwei dahinter --------------------------------------------------------------------
export const PLAETZE = [{ x: BRIDGES[0], y: 19.4, name: 'Linke Brücke' }, { x: BRIDGES[1], y: 19.4, name: 'Rechte Brücke' }, { x: 6.6, y: 22.4, name: 'Links dahinter' }, { x: 11.4, y: 22.4, name: 'Rechts dahinter' }];
export const BAUTEN = {
  palisade:  { name: 'Palisade', unit: 'palisade', preis: 14, text: 'Hält auf. 2.400 Leben, sonst nichts.' },
  fallgrube: { name: 'Fallgrube', unit: 'fallgrube', preis: 11, text: 'Unsichtbar. Einmal je Nacht stürzen Fußtruppen im Umkreis von zwei Feldern hinein: 560 Schaden, drei Sekunden gefangen.' },
  ballista:  { name: 'Ballista', unit: 'feldballista', preis: 26, text: 'Schießt 8,5 Felder weit auf einzelne Ziele, auch auf Flieger.' },
  feuerbecken: { name: 'Feuerbecken', unit: 'feuerbecken', preis: 15, text: 'Leuchtet neun Felder weit in den Nebel. Schützen im Umkreis von fünf Feldern schießen Brandpfeile: 25 % mehr Schaden. Im Regen erlischt es.' },
  lazarett:  { name: 'Feldlazarett', unit: 'lazarett', preis: 22, text: 'Heilt Truppen im Umkreis von fünfeinhalb Feldern, 3 % je Sekunde. Schwer verwundete Getreue ziehen sich dorthin zurück und heilen über Nacht um ein Viertel mehr.' },
  glocke:    { name: 'Wachtglocke', unit: 'wachtglocke', preis: 20, text: 'Kommt ein Feind über den Fluss, ruft sie zwei Flussräuber, bis zu dreimal je Nacht.' },
};
export const BAU_IDS = Object.keys(BAUTEN);

// ---- Merkmale der Getreuen: kleine echte Wirkung, gute wie schlechte -----------------------------------------------------------------------------------
//   an(e): wirkt beim Aufstellen; Feld m… wertet treffer aus
export const MERKMALE = {
  drachentoeter: { name: 'Drachentöter', gut: true, text: '35 % mehr Schaden gegen Flieger', an: e => { e.mLuft = 1.35; } },
  riesentoeter:  { name: 'Riesentöter', gut: true, text: '25 % mehr Schaden gegen alles ab 1.500 Leben', an: e => { e.mRiese = 1.25; } },
  unerschuetterlich: { name: 'Unerschütterlich', gut: true, text: 'weder zu betäuben noch zu stoßen', an: e => { e.standhaft = true; e.fest = true; } },
  zaeh:          { name: 'Zäh', gut: true, text: '20 % mehr Leben', an: e => mehrLeben(e, 1.2) },
  schnitter:     { name: 'Blutdurstig', gut: true, text: 'jeder gefällte Gegner heilt 6 % seines Lebens', an: e => { e.mErnte = 0.06; } },
  vorkaempfer:   { name: 'Vorkämpfer', gut: true, text: 'Truppen im Umkreis von drei Feldern schlagen 10 % härter', an: e => { e.vorkampf = true; } },
  leichtfuss:    { name: 'Leichtfuß', gut: true, text: 'läuft ein Viertel schneller und schlägt 8 % schneller', an: e => { e.speed *= 1.25; e.atk *= 0.92; } },
  drillmeister:  { name: 'Drillmeister', gut: true, text: 'Truppen seiner Art kommen einen Dienstgrad höher', an: () => {} },
  adlerauge:     { name: 'Adlerauge', gut: true, text: 'ein Feld mehr Reichweite', an: e => { e.range += 1; e.sight = Math.max(e.sight || 0, e.range + 1); } },
  narben:        { name: 'Narbengesicht', gut: true, text: '15 % mehr Schaden, 8 % weniger Leben', an: e => { e.dmg = Math.round(e.dmg * 1.15); mehrLeben(e, 0.92); } },
  todessehnsucht:{ name: 'Todessehnsucht', gut: false, text: '20 % mehr Schaden, zieht sich aber nie zurück', an: e => { e.dmg = Math.round(e.dmg * 1.2); e.trotz = true; } },
  humpelt:       { name: 'Humpelt', gut: false, text: 'läuft ein Viertel langsamer', an: e => { e.speed *= 0.75; } },
  zittert:       { name: 'Zittrige Hand', gut: false, text: 'schlägt ein Achtel langsamer', an: e => { e.atk *= 1.13; } },
  alptraeume:    { name: 'Alpträume', gut: false, text: 'ein Fünftel weniger Schaden gegen Untote und Geister', an: e => { e.mToten = 0.8; } },
  einaeugig:     { name: 'Einäugig', gut: false, text: '15 % weniger Reichweite', an: e => { e.range *= 0.85; } },
  saeufer:       { name: 'Säufer', gut: false, text: '10 % mehr Schaden, trinkt aber 1 Vorrat je Nacht', an: e => { e.dmg = Math.round(e.dmg * 1.1); } },
  langfinger:    { name: 'Langfinger', gut: false, text: 'bringt 2 Vorräte je Nacht mit, schlägt aber 8 % schwächer', an: e => { e.dmg = Math.round(e.dmg * 0.92); } },
};

// ---- Eigenschaften der Kriegsherren (und ab Grad 1 der Belagerer): jede verlangt eine andere Antwort -----------------------------------------------------
export const EIGENSCHAFTEN = {
  panzer:   { name: 'Gepanzert', text: 'Klingen und Stiche richten 40 % weniger an.', rat: 'Wucht und Magie', an: e => { e.ePanzer = 0.6; } },
  runenhaut:{ name: 'Runenhaut', text: 'Zauber und Magie richten nur die Hälfte an.', rat: 'Klingen und Schützen', an: e => { e.eRunen = 0.5; } },
  zaehblut: { name: 'Zähes Blut', text: 'Heilt jede Sekunde 1,5 % seines Lebens, wenn er drei Sekunden keinen Treffer nimmt.', rat: 'Nicht nachlassen', an: e => { e.eBlut = 0.015; } },
  rasend:   { name: 'Rasend', text: 'Unter halbem Leben läuft und schlägt er schneller.', rat: 'Schaden für das Ende aufheben', an: e => { e.bers = 1; } },
  gift:     { name: 'Vergiftete Klinge', text: 'Seine Treffer vergiften.', rat: 'Viele statt eines', an: e => { e.giftHieb = true; } },
  schildherr:{ name: 'Schildherr', text: 'Truppen im Umkreis von vier Feldern nehmen 30 % weniger Schaden.', rat: 'Ihn zuerst', an: e => { e.eHerr = true; } },
  dornen:   { name: 'Stachelpanzer', text: 'Wer aus der Nähe zuschlägt, bekommt ein Viertel zurück.', rat: 'Abstand halten', an: e => { e.thorns = 0.25; } },
  leichen:  { name: 'Leichenfresser', text: 'Fällt jemand im Umkreis von fünf Feldern, heilt er 4 % seines Lebens.', rat: 'Nichts verheizen', an: e => { e.eFrisst = 0.04; } },
  eisern:   { name: 'Unaufhaltsam', text: 'Weder zu betäuben, einzufrieren, zu stoßen noch zu bremsen.', rat: 'Nicht auf Kontrolle setzen', an: e => { e.standhaft = true; e.fest = true; e.eEisern = true; } },
  rufer:    { name: 'Rufer', text: 'Ruft alle elf Sekunden ein paar Leute aus seinem Volk.', rat: 'Schnell sein', an: e => { e.eRuf = 9; } },
  erdstoss: { name: 'Erdstoß', text: 'Schlägt alle neun Sekunden angekündigt auf den Boden: Schaden und Betäubung ringsum.', rat: 'Räumen, wenn er ausholt', an: e => { e.eStoss = 7; } },
  eishauch: { name: 'Eishauch', text: 'Alles im Umkreis von drei Feldern ist gebremst.', rat: 'Schützen', an: e => { e.eEis = true; } },
  rache:    { name: 'Blutrache', text: 'Fällt er, geraten seine Leute acht Sekunden in Raserei.', rat: 'Ihn zuletzt', an: e => { e.eRache = true; } },
  hetzer:   { name: 'Hetzer', text: 'Sein Verband läuft ein Drittel schneller.', rat: 'Früh stehen', an: e => { e.eHetzt = true; } },
  tarnung:  { name: 'Nebelgänger', text: 'Er ist erst zu sehen, wenn er über den Fluss ist oder zuschlägt.', rat: 'Reserve halten', an: e => { e.eTarn = true; e.cloakT = 1e9; } },
};
export const EIGEN_IDS = Object.keys(EIGENSCHAFTEN);

// ---- Haken --------------------------------------------------------------------------------------------------------------------------------------------
export const lagerDaten = o => ({ p: {}, r: {}, z: {}, drill: {}, treu: 0, tote: [], eigene: 0, feinde: 0, seelen: 0, ruhe: 0, puls: 0, welle: 0, scherbe: -1, geklingelt: 0, glockeT: 0, glockeN: 0, klang: null, klangDa: null, spaeter: [], ketteAn: false, fx: 0, ...o });
const istTot = r => r === 'knochen' || r === 'geist';
const gift = (g, e, dmg, seite, sek = 3) => { e.psnT = Math.max(e.psnT || 0, sek); e.psnDmg = Math.max(e.psnDmg || 0, dmg); e.psnBy = seite; };

function geboren(g, e) {
  const L = g.lager, r = L.r;
  if (e.side !== 0) { if (r.wintersplitter && e.kind === 'unit') e.speed *= 0.8; return; }
  if (e.kind === 'tower') {
    const z = L.z[e.main ? 'berg' : e.lane === 0 ? 'links' : 'rechts'];
    if (z && ZWEIGE[z[0]]) ZWEIGE[z[0]].on(e, z[1] || 1);
    if (r.brandpfeile) { e.brand = 4; e.atk *= 1.1; }
    if (r.kette && e.lane === 1) e.nimmt = 1.2;
    return;
  }
  if (e.kind === 'unit') {
    if (r.blutschwur) { e.dmg = Math.round(e.dmg * 1.25); mehrLeben(e, 0.8); }
    if (r.bleistiefel) { e.standhaft = true; e.fest = true; e.speed *= 0.75; }
    if (r.pestfahne) e.giftHieb = true;
    if (L.drill[e.type] && !e.getreu && !e.clone) { mehrLeben(e, 1 + RANG.leben); e.maxHp0 = Math.round(e.maxHp / (1 + RANG.leben)); e.dmg0 = e.dmg; e.dmg = Math.round(e.dmg * (1 + RANG.schaden)); e.rank = 1; e.xp = RANG.ab[1]; }
  }
  if (!e.karte) return;
  const erste = L.pack !== e.pack; L.pack = e.pack;
  const c = CARDS[e.karte];
  if (r.wolfsbanner && c.type === 'troop' && c.cost <= 2) { const k = spawnUnit(g, e.type, 0, clamp(e.x - 0.7, 0.4, W - 0.4), clamp(e.y + 0.5, 0.4, H - 0.4), e.lvl, { deployT: e.deployT }); k.wieder = e.wieder; }
  const pw = L.p[e.karte]; if (pw) for (const p of pw) if (!POWERS[p].spell) POWERS[p].on(g, e, erste);
}

// s: Angreifer oder null (Zauber, Gift). Gibt den Schaden zurück, der ankommt.
function treffer(g, s, e, amt, seite) {
  const L = g.lager, r = L.r;
  if (e.eRunen && (!s || waffeVon(s.type) === 'magie')) amt *= e.eRunen;
  if (e.nimmt) amt *= e.nimmt;
  if (e.stand && e.y > RIVER_BOT) amt *= 0.75;
  if (e.eierN > 0) amt *= 0.35;   // Brutmutter: solange Eier liegen
  if (!s) return e.eisN > 0 ? eispanzer(g, e, amt, true) : amt;
  const w = s.kind === 'tower' ? 'stich' : s.waffe ??= waffeVon(s.type);
  if (e.ePanzer && (w === 'klinge' || w === 'stich')) amt *= e.ePanzer;
  if (e.vorn && vonVorn(e, s)) amt *= 0.22;   // Rammer: von vorn kommt kaum etwas durch
  if (e.eisN > 0) amt = eispanzer(g, e, amt, w === 'wucht' || w === 'magie');
  if (s.side === 0) {
    if (s.kind === 'tower') { if (s.bolzen && e.kind === 'unit') { const a = e.ruestung ??= ruestungVon(e.type); if (a === 'schwer' || a === 'stein') amt *= s.bolzen; } if (s.brand && e.kind === 'unit') { e.brennT = Math.max(e.brennT || 0, s.brand); e.brennD = Math.round(s.dmg * 0.22); } }
    if (s.kind === 'unit') {
      if (r.eidring && L.treu) amt *= 1 + 0.08 * L.treu;
      if (s.getreu && r.ahnenwaffen) amt *= 1.5;
      if (s.glut) amt *= 1.25;
      if (s.angefuehrt) amt *= 1.1;
      if (s.mLuft && e.air) amt *= s.mLuft;
      if (s.mRiese && e.maxHp >= 1500) amt *= s.mRiese;
      if (s.mToten && istTot(e.ruestung ??= ruestungVon(e.type))) amt *= s.mToten;
      if (s.vamp && s.hp > 0 && s.hp < s.maxHp) { s.hp = Math.min(s.maxHp, s.hp + Math.round(amt * s.vamp * g.heilF)); if (++L.fx % 3 === 0) emit(g, { t: 'heal', x: s.x, y: s.y }); }
    }
    if (s.reap) amt *= 1 + Math.min(0.72, s.reap * 0.12);
    if (e.kind === 'unit') {
      if (s.frostHit && !e.eEisern) e.slowT = Math.max(e.slowT, s.frostHit);
      if (s.giftHieb) gift(g, e, Math.round(s.dmg * (s.karte && (L.p[s.karte] || []).includes('gift') ? 0.36 : 0.16)), 0);
    }
    if (s.boomN && ++s.boomC >= s.boomN) { s.boomC = 0; g.zones.push({ blast: { dmg: Math.round(amt * 0.8), slow: 0, tf: 0.5 }, side: 0, x: e.x, y: e.y, r: 2, delay: 0.01, dur: 0, done: false }); }
    if (s.kette && !L.ketteAn) {
      L.ketteAn = true;
      const mehr = g.ents.filter(o => o !== e && o.side === 1 && o.kind !== 'tower' && o.hp > 0 && !o.hidden && nah(o, e) <= 3.5).sort((a, b) => nah(a, e) - nah(b, e)).slice(0, s.kette);
      if (mehr.length) { emit(g, { t: 'chain', side: 0, x: e.x, y: e.y, air: e.air, hits: mehr.map(o => ({ x: o.x, y: o.y, air: o.air })) }); for (const o of mehr) hurt(g, o, Math.round(amt * 0.6), 0); }
      L.ketteAn = false;
    }
    if (e.beschirmt) amt *= 0.7;
  } else {
    if (s.giftHieb && e.kind === 'unit') gift(g, e, Math.round(s.dmg * 0.18), 1);
    if (s.eTarn) { s.eTarn = false; s.cloakT = 0; }
  }
  // Rückschlag aus der Nähe; hurt hat keinen Angreifer, also keine Kette
  if (e.thorns && s.kind === 'unit' && s.hp > 0 && nah(s, e) <= s.r + e.r + 1.6) hurt(g, s, Math.round(amt * e.thorns), e.side);
  return amt;
}
const vonVorn = (e, s) => { const dx = s.x - e.x, dy = s.y - e.y, L = Math.hypot(dx, dy) || 1, vx = e.vx || 0, vy = e.vx || e.vy ? e.vy : 1, V = Math.hypot(vx, vy) || 1; return (dx * vx + dy * vy) / (L * V) > 0.25; };
// Eispanzer: ein Rest, der fast alles schluckt; Wucht und Magie brechen ihn schnell
function eispanzer(g, e, amt, bricht) { e.eisN -= bricht ? amt : amt * 0.25; if (e.eisN <= 0) { e.eisN = 0; emit(g, { t: 'shield', x: e.x, y: e.y }); emit(g, { t: 'burst', x: e.x, y: e.y, r: 1.8, frost: true, side: 1 }); } return amt * 0.12; }

function tod(g, e) {
  if (e.side !== 0 || e.kind !== 'unit' || !e.revive || e.revived || e.spent) return false;
  e.revived = true; e.hp = Math.round(e.maxHp * 0.4); e.stunT = Math.max(e.stunT, 0.5); e.psnT = 0; e.brennT = 0;   // Wiedergeburt
  emit(g, { t: 'healaura', x: e.x, y: e.y, r: 1.4, side: 0 });
  return true;
}
function gefallen(g, e) {
  const L = g.lager, r = L.r;
  if (e.kind === 'unit' && !e.clone) {
    if (e.side === 0) { if (!e.ausTod) L.eigene++; if (e.getreu) { const k = e.lastBy ? g.byId.get(e.lastBy) : null; L.tote.push({ nr: e.getreu, von: k ? k.type : '', name: k ? k.fuehrerName || '' : '', t: Math.round(g.time) }); L.treu = Math.max(0, L.treu - 1); emit(g, { t: 'getreufall', x: e.x, y: e.y, nr: e.getreu }); if (r.eidring) { const b = g.ents.find(o => o.main && o.side === 0); if (b && b.hp > 0) hurt(g, b, 400, 1); } } L.asche = L.asche || []; L.asche.push([e.x, e.y, g.time]); if (L.asche.length > 10) L.asche.shift(); }
    else L.feinde++;
    for (const o of g.ents) if (o.eFrisst && o.hp > 0 && o !== e && nah(o, e) <= 5) { o.hp = Math.min(o.maxHp, o.hp + Math.round(o.maxHp * o.eFrisst)); emit(g, { t: 'heal', x: o.x, y: o.y }); }
    if (r.krone && !e.fuehrer && !UNITS[e.type].building && ++L.seelen >= 12) { L.seelen = 0; const k = spawnUnit(g, e.type, 0, e.x, e.y > 15 && e.y < 17 ? 17.4 : e.y, e.lvl, { deployT: 0.9, wieder: true }); emit(g, { t: 'rise', side: 0, x: k.x, y: k.y }); }
  }
  if (e.side === 1) {
    const k = e.lastBy ? g.byId.get(e.lastBy) : null;
    if (k && k.side === 0 && k.hp > 0) {
      if (k.reap !== undefined) { k.reap++; k.hp = Math.min(k.maxHp, k.hp + Math.round(k.maxHp * 0.1 * g.heilF)); }
      if (k.grow !== undefined && k.grow < 8) { k.grow++; const d = Math.round(k.maxHp * 0.07); k.maxHp += d; k.hp += d; k.dmg = Math.round(k.dmg * 1.07); emit(g, { t: 'grow', x: k.x, y: k.y }); }
      if (k.mErnte) { k.hp = Math.min(k.maxHp, k.hp + Math.round(k.maxHp * k.mErnte * g.heilF)); }
      if (k.getreu && e.kind === 'unit') { if (e.air) k.nLuft = (k.nLuft || 0) + 1; if (e.maxHp >= 1500) k.nRiese = (k.nRiese || 0) + 1; }
    }
    if (r.atemstein && e.kind === 'unit') { const t = g.ents.filter(o => o.kind === 'tower' && o.side === 0 && o.hp > 0 && o.hp < o.maxHp).sort((a, b) => a.hp / a.maxHp - b.hp / b.maxHp)[0]; if (t) t.hp = Math.min(t.maxHp, t.hp + Math.round(25 * g.heilF)); }
    if (e.eRache) { for (const o of g.ents) if (o.side === 1 && o.kind === 'unit' && o.hp > 0) o.hasteT = Math.max(o.hasteT, 8); emit(g, { t: 'phase', x: e.x, y: e.y, n: 1, side: 1 }); }
  }
}

// Kartenkräfte der Zauber: greifen am Kreis, sobald der Zauber ausgespielt ist
function zauber(g, z) {
  const L = g.lager, pw = z && z.side === 0 && z.card ? L.p[z.card] : null; if (!pw) return;
  if (pw.includes('weite')) z.r *= 1.35;
  const t = g.time + Math.max(0, z.delay || 0);
  for (const p of pw) if (p === 'nachhall') L.spaeter.push({ at: t + 1, k: p, z: { spell: z.spell, card: z.card, def: z.def, side: 0, x: z.x, y: z.y, r: z.r, delay: 0, delay0: 0, dur: z.dur, tickT: 0, done: false, mult: z.mult, lvl: z.lvl, n: 0, t2: 0 } });
    else if (p === 'eiszauber' || p === 'heilregen') L.spaeter.push({ at: t + 0.05, k: p, x: z.x, y: z.y, r: z.r });
    else if (p === 'rueckfluss') L.spaeter.push({ at: t - 0.02, k: p, x: z.x, y: z.y, r: z.r });
}
function spaeter(g, L) {
  const drin = (e, q) => Math.hypot(e.x - q.x, e.y - q.y) <= q.r + e.r;
  for (let i = L.spaeter.length - 1; i >= 0; i--) {
    const q = L.spaeter[i]; if (q.at > g.time) continue;
    L.spaeter.splice(i, 1);
    if (q.k === 'nachhall') g.zones.push(q.z);
    else if (q.k === 'eiszauber') { emit(g, { t: 'burst', x: q.x, y: q.y, r: q.r, frost: true, side: 0 }); for (const e of g.ents) if (e.side === 1 && e.kind === 'unit' && e.hp > 0 && !e.standhaft && drin(e, q)) { e.stunT = Math.max(e.stunT, 1.5); e.iceT = Math.max(e.iceT || 0, 1.5); e.inRange = false; } }
    else if (q.k === 'heilregen') { emit(g, { t: 'healaura', x: q.x, y: q.y, r: q.r, side: 0 }); for (const e of g.ents) if (e.side === 0 && e.kind === 'unit' && e.hp > 0 && drin(e, q) && e.hp < e.maxHp) { e.hp = Math.min(e.maxHp, e.hp + Math.round(e.maxHp / 3 * g.heilF)); emit(g, { t: 'heal', x: e.x, y: e.y }); } }
    else if (q.k === 'rueckfluss' && g.ents.filter(e => e.side === 1 && e.kind !== 'tower' && e.hp > 0 && drin(e, q)).length >= 3) { kraftDazu(g, 2); emit(g, { t: 'kraft', side: 0, x: q.x, y: q.y }); }
  }
}
// Spiegelscherbe: die erste Truppenkarte jeder Welle erscheint doppelt
function gespielt(g, seite, id, x, y, lvl) {
  const L = g.lager, c = CARDS[id]; if (seite !== 0 || !L.r.spiegelscherbe || L.scherbe === L.welle || c.type !== 'troop' || c.hero) return;
  L.scherbe = L.welle;
  for (const e of g.ents.filter(e => e.side === 0 && e.karte === id && e.pack === L.pack)) spawnUnit(g, e.type, 0, clamp(e.x + (e.x < 9 ? 1.6 : -1.6), 0.4, W - 0.4), e.y, lvl, { deployT: e.deployT });
  emit(g, { t: 'clone', x, y });
}
export function kosten(g, seite, id, v) {
  if (seite !== 0) return v;
  const L = g.lager, r = L.r, c = CARDS[id]; if (!c || v === Infinity) return v;
  if (r.runenstab) v += c.type === 'spell' ? -1 : c.type === 'building' ? 2 : 0;
  if (r.wolfsbanner && c.cost >= 5) v++;
  if (r.kerbholz && L.ruhe >= 8) v--;
  return Math.max(1, v);
}
function takt(g, dt) {
  const L = g.lager, r = L.r;
  if (L.spaeter.length) spaeter(g, L);
  // Hungerstein: gehaltene Steine geben das Dreifache, verlorene nehmen, was sonst einer gibt
  if (r.hungerstein && g.takt) { const fluss = kraftRate(g) * g.sides[0].kraftMult * STEIN_KRAFT * dt; for (const q of g.takt.steine) if (q.seite === 0) kraftDazu(g, 2 * fluss); else if (q.seite === 1) kraftDazu(g, -fluss); }
  L.puls += dt; const schlag = L.puls >= 0.5; if (!schlag) return;
  L.puls -= 0.5; L.halb = !L.halb; const voll = L.halb;   // zweimal je Sekunde nachsehen, einmal je Sekunde zählen
  let drueben = false; const becken = [], fahnen = [], herren = [], laz = [];
  for (const e of g.ents) {
    if (e.hp <= 0) continue;
    if (e.side === 1) { if (e.y > RIVER_BOT - 0.2 && e.kind === 'unit') drueben = true; if (e.eHerr) herren.push(e); }
    else if (e.type === 'feuerbecken') { if (g.wetter !== 'regen') becken.push(e); } else if (e.type === 'lazarett') laz.push(e); else if (e.vorkampf) fahnen.push(e);
  }
  L.ruhe = drueben ? 0 : L.ruhe + 0.5;
  if (L.glockeT > 0) L.glockeT -= 0.5;
  for (const e of [...g.ents]) {
    if (e.hp <= 0 || e.stub) continue;
    const eigen = e.side === 0;
    if (e.eBlut) { if (e.lastHp === undefined || e.hp < e.lastHp - 1) e.ruhT = 0; else e.ruhT = (e.ruhT || 0) + 0.5; if (e.ruhT >= 3 && voll && e.hp < e.maxHp) { e.hp = Math.min(e.maxHp, e.hp + Math.round(e.maxHp * e.eBlut)); emit(g, { t: 'heal', x: e.x, y: e.y }); } e.lastHp = e.hp; }   // auch der Mauerbrecher, der ein Bau ist
    if (e.kind === 'unit') {
      if (eigen) {
        e.glut = becken.length > 0 && e.range >= 3 && becken.some(b => nah(b, e) <= 5);
        e.angefuehrt = fahnen.length > 0 && fahnen.some(b => b !== e && nah(b, e) <= 3);
        if (e.getreu) { const flieht = !e.trotz && !r.ahnenwaffen; e.rueckzug = flieht && (e.rueckzug ? e.hp < e.maxHp * 0.5 : e.hp < e.maxHp * 0.26); }
        if (r.henkersmaske && e.hp < e.maxHp * 0.1 && !e.clone) { hurt(g, e, e.hp + e.shield + 1, 1); continue; }
        if (voll) {
          if (laz.length && e.hp < e.maxHp && laz.some(b => nah(b, e) <= 5.5)) { e.hp = Math.min(e.maxHp, e.hp + Math.round(e.maxHp * 0.03 * g.heilF)); emit(g, { t: 'heal', x: e.x, y: e.y }); }
          if (r.pestfahne && Math.floor(g.time) % 2 === 0 && !e.clone && !(e.maxHp <= 1)) hurt(g, e, Math.max(1, Math.round(e.maxHp * 0.01)), 1);
        }
      } else {
        e.beschirmt = herren.length > 0 && herren.some(h => h !== e && nah(h, e) <= 4);
        if (r.henkersmaske && e.hp < e.maxHp / 6 && !e.fuehrer) { hurt(g, e, e.hp + e.shield + 1, 0); continue; }
        if (e.eTarn && e.y > RIVER_BOT) { e.eTarn = false; e.cloakT = 0; }
        if (e.eEis) for (const o of g.ents) if (o.side === 0 && o.hp > 0 && o.kind !== 'tower' && nah(o, e) <= 3 + o.r) o.slowT = Math.max(o.slowT, 0.9);
        if (e.eEisern) { e.slowT = 0; e.snareT = 0; e.rootT = 0; }
      }
      if (e.bers === 1 && e.hp < e.maxHp / 2) { e.bers = 2; e.hasteT = 1e9; if (eigen) e.dmg = Math.round(e.dmg * 1.4); emit(g, { t: 'phase', x: e.x, y: e.y, n: 1, side: e.side }); }
      if (voll && e.regen && e.hp < e.maxHp) e.hp = Math.min(e.maxHp, e.hp + Math.round(e.maxHp * e.regen * (eigen ? g.heilF : 1)));
      if (voll && e.psnT > 0) { e.psnT--; if (e.psnT <= 0) { const d = e.psnDmg; e.psnDmg = 0; hurt(g, e, d, e.psnBy); } else hurt(g, e, e.psnDmg, e.psnBy); emit(g, { t: 'poison', x: e.x, y: e.y, air: e.air }); }
      if (voll && e.hp > 0 && e.brennT > 0) { e.brennT--; hurt(g, e, e.brennD, 0); emit(g, { t: 'brand', x: e.x, y: e.y, air: e.air }); }
    } else if (eigen && e.type === 'fallgrube') {
      const drin = g.ents.filter(o => o.side === 1 && o.kind === 'unit' && o.hp > 0 && !o.air && !(o.deployT > 0) && nah(o, e) <= 2);
      if (drin.length >= 3 || drin.some(o => o.maxHp >= 1200 || o.fuehrer)) {
        e.hp = 0; g.byId.delete(e.id); emit(g, { t: 'falle', x: e.x, y: e.y, r: 2 }); emit(g, { t: 'burst', x: e.x, y: e.y, r: 2, side: 0 }); L.falleZu = true;
        for (const o of drin) { if (!o.standhaft) { o.stunT = Math.max(o.stunT, 3); o.inRange = false; o.runT = 0; o.charging = false; } hurt(g, o, 560, 0); }
      }
    } else if (eigen && e.type === 'wachtglocke' && drueben && L.glockeN < 3 && L.glockeT <= 0) {
      L.glockeN++; L.glockeT = 14; const f = g.ents.filter(o => o.side === 1 && o.kind === 'unit' && o.hp > 0 && o.y > RIVER_BOT - 0.2).sort((a, b) => b.y - a.y)[0], x = f && f.x > W / 2 ? BRIDGES[1] : BRIDGES[0];
      emit(g, { t: 'glocke', x: e.x, y: e.y });
      for (const dx of [-0.6, 0.6]) spawnUnit(g, 'raeuber', 0, x + dx, 23.2, STD_LEVEL, { deployT: 0.6, gerufen: true });
    }
  }
  if (g.ents.some(e => e.hp <= 0 && e.type === 'fallgrube')) g.ents = g.ents.filter(e => !(e.hp <= 0 && e.type === 'fallgrube'));
  // Geborstene Glocke: Jeder Turm läutet sie einmal, wenn er in dieser Nacht unter die Hälfte sinkt oder fällt
  if (r.glocke) {
    const da = g.ents.filter(e => e.kind === 'tower' && e.side === 0 && !e.stub && e.hp > 0), eng = da.filter(e => e.hp < e.maxHp / 2).map(e => e.id);
    if (!L.klang) { L.klang = eng; L.klangDa = da.map(e => e.id); }   // wer schon angeschlagen in die Nacht geht, läutet erst im Fallen
    const neu = [...eng.filter(id => !L.klang.includes(id)), ...L.klangDa.filter(id => !da.some(e => e.id === id))];
    if (neu.length) {
      L.klang.push(...neu); L.klangDa = L.klangDa.filter(id => !neu.includes(id)); const b = da.find(e => e.main);
      for (const e of g.ents) if (e.side === 1 && e.kind === 'unit' && e.hp > 0 && !e.standhaft) { e.stunT = Math.max(e.stunT, 5); e.inRange = false; }
      emit(g, { t: 'glocke', x: b ? b.x : 9, y: b ? b.y : 29, gross: true });
    }
  }
  // Erdstoß und Rufer brauchen Ankündigung und Verstärkung: das besorgt die Regie (ueberleben-nacht.js)
}
export const HAKEN = { geboren, treffer, tod, gefallen, zauber, gespielt, kosten, takt };
