// Taktik: was Runenfurt über das reine Kartenspiel hinaus zur Schlacht macht. Reine Logik ohne Bildschirm.
//   Waffen und Rüstung   jede Truppe führt eine Waffenart und trägt eine Rüstungsart; passt beides, zählt der Treffer mehr, sonst weniger
//   Veteranen            wer fällt, macht den Sieger stärker: bis zu drei Dienstgrade mit mehr Leben und Schaden
//   Furtsteine           zwei Runensteine an den Brücken; wer sie hält, bekommt schneller Kraft
//   Feldherren           jede Seite führt ein Feldherr mit einer Eigenheit und einem Befehl, der sich durch ausgegebene Kraft auflädt
// sim.js ruft die Haken (start, schritt, faktor, gefallen, ausgespielt) an wenigen Stellen auf und reicht seine Bausteine als api herein.
// Alles Veränderliche liegt in g.takt (reine Daten): so rechnet der Computergegner beim Vorausdenken (denken.js) alles mit.
import { UNITS } from './cards.js';

// ---- Waffen und Rüstung ---------------------------------------------------------------------------------------------
export const WAFFEN = {
  klinge: { name: 'Klinge', text: 'Schwerter, Äxte, Krallen und Zähne', gut: ['leicht'], schlecht: ['schwer'] },
  stich:  { name: 'Stich',  text: 'Pfeile, Bolzen, Speere und Lanzen', gut: ['schwer'], schlecht: ['knochen'] },
  wucht:  { name: 'Wucht',  text: 'Hämmer, Keulen, Fäuste, Steine und Kugeln', gut: ['knochen', 'stein'], schlecht: ['geist'] },
  magie:  { name: 'Magie',  text: 'Feuer, Frost, Blitz und Flüche', gut: ['geist'], schlecht: ['stein'] },
};
export const RUESTUNGEN = {
  leicht:  { name: 'Leicht',  text: 'Haut, Leder und Stoff' },
  schwer:  { name: 'Schwer',  text: 'Stahl und dicker Panzer' },
  knochen: { name: 'Knochen', text: 'Untote ohne Fleisch' },
  stein:   { name: 'Stein',   text: 'Fels, Holz und Gerät' },
  geist:   { name: 'Geist',   text: 'Wesen ohne festen Körper' },
};
export const WAFFE_GUT = 1.15, WAFFE_SCHLECHT = 0.85;
const W = {
  klinge: 'eisenwaechter erzritter klingentaenzerin raeuber wueterich windlaeufer sturmbruder nebelschleicher kiesel schildknappe wegelagerin wicht buschwicht wanderbusch zwingerwolf rankenreiterin keiler irrwisch nachtfalter panzerhornisse falterhueterin wurzelkoenig leibwaechterin hammerschmied glutfalke sichelwerfer seilwerfer',
  stich: 'waldlaeufer bolzenschuetzin weitschuetzin sternschuetzin schattenjaegerin dornwerfer blasrohrwicht speerwache distelritter armbrustwagen armbrustwagen_w jungfuerst hornbulle dornenkoloss segelwicht steinwerferin kurbelbogen ballista',
  wucht: 'steinhueter brockenwerfer kegler basaltriese steinling muellerbursche torknacker panzerbaer stammlaeufer feldheilerin flussmoench trommelschlaeger wuehler stollenmeister fasstraeger zuendler sprengkaefer donnerkaefer pulverwicht pulverwicht_k knallfrosch astriese stelzenkessel runenhuene eisbrocken kraftkloss kraftkloss_mittel kraftkloss_k steinschleuder fernschleuder kesselturm flugsamen splitterjaeger',
  magie: 'kraehe funkenweberin frostschamane blitzfaenger wurzelmutter fluchweberin glutling frostling funkling tauling zitterling glutofen rochen jungrochen laternenfisch gewitterrochen aschenschwinge aschenfunke gewitterkarren sonnenspiegel funkenpfahl',
};
const R = {
  schwer: 'eisenwaechter erzritter distelritter leibwaechterin torknacker stelzenkessel stollenmeister jungfuerst glutofen speerwache hornbulle feldheilerin stammlaeufer dornenkoloss panzerbaer sturmbruder',
  knochen: 'kiesel schildknappe zuendler sprengkaefer fasstraeger wurzelkoenig jungrochen glutling frostling funkling flugsamen irrwisch',
  stein: 'basaltriese steinling eisbrocken kegler kraehe panzerhornisse aschenschwinge aschenfunke glutei gewitterkarren armbrustwagen armbrustwagen_w donnerkaefer segelwicht wanderbusch',
  geist: 'nebelschleicher tauling glutfalke kraftkloss kraftkloss_mittel kraftkloss_k',
};
const lese = o => { const m = new Map(); for (const k in o) for (const id of o[k].split(' ')) m.set(id, k); return m; };
const WM = lese(W), RM = lese(R);
export const waffeVon = unit => WM.get((UNITS[unit] && UNITS[unit].model) || unit) || (UNITS[unit] && UNITS[unit].dmg ? 'klinge' : '');
export const ruestungVon = unit => { const u = UNITS[unit]; return u && (u.building || u.tower) ? '' : RM.get((u && u.model) || unit) || 'leicht'; };
const passt = (w, r) => { const q = WAFFEN[w]; return !q || !r ? 1 : q.gut.includes(r) ? WAFFE_GUT : q.schlecht.includes(r) ? WAFFE_SCHLECHT : 1; };
export const waffenFaktor = (von, auf) => passt(waffeVon(von), ruestungVon(auf));

// ---- Veteranen --------------------------------------------------------------------------------------------------------
export const RANG = { name: ['Rekrut', 'Kämpfer', 'Veteran', 'Hauptmann'], ab: [0, 1.6, 3.8, 7], leben: 0.08, schaden: 0.08, heilt: 0.12 };
export const rangSchaden = rang => 1 + RANG.schaden * (rang || 0);

// ---- Furtsteine -------------------------------------------------------------------------------------------------------
export const STEINE = [[1.5, 16], [16.5, 16]], STEIN_R = 2.7, STEIN_ZEIT = 2.4, STEIN_KRAFT = 0.12;   // Ort · Umkreis · Sekunden bis zum Wechsel (eine Truppe) · Anteil mehr Kraft je Stein

// ---- Feldherren --------------------------------------------------------------------------------------------------------
// ladung: so viel Kraft muss ausgegeben sein, bis der Befehl bereit ist (dazu tröpfelt sie langsam nach) · frei: Bedingung der Freischaltung (Feldzug)
export const FELDHERREN = {
  konrad: { name: 'Marschall Konrad', titel: 'Der Eiserne', ladung: 26, wesen: 'Harter Drill: Deine Truppen haben 5 % mehr Leben.', befehl: 'Sturmangriff', text: 'Alle deine Truppen laufen und schlagen fünf Sekunden lang deutlich schneller.',
    lore: 'Vierzig Jahre Krieg, zwei Könige überlebt, keine Fahne verloren. Er redet wenig. Wenn er die Hand hebt, laufen alle.' },
  borin: { name: 'Wallmeister Borin', titel: 'Herr der Mauern', ladung: 24, wesen: 'Altes Handwerk: Deine Gebäude stehen 15 % länger.', befehl: 'Bollwerk', text: 'Türme und Gebäude nehmen acht Sekunden lang nur halben Schaden und werden um 10 % ihres Lebens ausgebessert.',
    lore: 'Sagt, eine Mauer sei ein Versprechen aus Stein. Seine haben bisher alle gehalten.' },
  ysolde: { name: 'Mutter Ysolde', titel: 'Die Totenrufende', ladung: 28, wesen: 'Knochenernte: Je neun Gefallene, gleich von welcher Seite, kommt ein Skelett aus deinem Bergfried.', befehl: 'Erhebt euch', text: 'Wo in den letzten zwölf Sekunden Truppen fielen, stehen bis zu sechs Skelette für dich auf.',
    lore: 'Sie wäscht die Toten, bevor sie sie ruft. Das sei sie ihnen schuldig, sagt sie.' },
  grimma: { name: 'Grimma Blutaxt', titel: 'Wolf des Nordens', ladung: 24, wesen: 'Blutpreis: Deine Truppen sammeln Dienstgrade um die Hälfte schneller.', befehl: 'Wolfsgeheul', text: 'Sechs Sekunden lang schlagen deine Truppen 30 % härter; Verwundete heilen dabei ein Viertel ihres Lebens.',
    lore: 'Die Letzte aus Hallgrims Clan. Das Tier brach ihr den Arm, die Axt behielt sie. Der Arm ist schief verheilt, der Rest nicht.' },
  malachar: { name: 'Inquisitor Malachar', titel: 'Das Brandmal', ladung: 24, wesen: 'Reine Lehre: Deine Türme treffen Untote und Geister 20 % härter.', befehl: 'Bannfeuer', text: 'Alle Feinde in deiner Feldhälfte stehen zwei Sekunden still und verbrennen; Schilde und Antrieb erlöschen.',
    lore: 'Er zweifelt nie. Das ist das Erschreckende an ihm.' },
  fuchs: { name: 'Fuchs', titel: 'Auge des Waldes', ladung: 34, wesen: 'Vorhut: Du beginnst mit einer Kraft mehr.', befehl: 'Hinterhalt', text: 'Die nächste Karte kostet zwei Kraft weniger, und ihre Truppen sind sofort kampfbereit.',
    lore: 'Niemand kennt den richtigen Namen. Wer danach fragt, bekommt jedes Mal einen anderen.' },
};
export const FELDHERR_IDS = Object.keys(FELDHERREN);
export const BEFEHL_TROPF = 0.22;   // Ladung je Sekunde ohne Zutun

const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);

// ---- Haken des Spielkerns -----------------------------------------------------------------------------------------------
// rules.takt: false schaltet alles ab · { steine: false, … } einzelnes; levels[s].feldherr = id
export function start(api, g, rules, levels) {
  const T = rules && rules.takt;
  if (T === false) { g.takt = null; return; }
  g.takt = { waffen: !(T && T.waffen === false), rang: !(T && T.rang === false), steine: T && T.steine === false ? [] : STEINE.map(([x, y]) => ({ x, y, seite: -1, stand: 0, streit: false })), gefallen: [], ernte: [0, 0], beste: [null, null],
    feld: [0, 1].map(s => { const id = levels && levels[s] && levels[s].feldherr; return FELDHERREN[id] ? { id, ladung: 0, rausch: 0, hinterhalt: false, n: 0 } : null; }) };
  g.takt.feld.forEach((F, s) => { if (F && F.id === 'fuchs') g.sides[s].kraft = Math.min(10, g.sides[s].kraft + 1); });
}
// Jede neu aufgestellte Figur
export function geboren(g, e) {
  const F = g.takt && g.takt.feld[e.side]; if (!F) return;
  if (F.id === 'konrad' && e.kind === 'unit' && e.maxHp > 1) { const d = Math.round(e.maxHp * 0.05); e.maxHp += d; e.hp += d; }
  if (F.id === 'borin' && e.kind === 'building' && e.life) e.lifeF = 1.15;
}
// Schadensfaktor eines Treffers von src auf e (src fehlt bei Zaubern: sie treffen alles gleich). Ob die Waffe zur Rüstung passt, meldet er dem Bild und dem Klang
export function faktor(api, g, src, e) {
  const T = g.takt; if (!T) return 1;
  let f = e.wehrT > 0 ? 0.5 : 1;
  if (!src) return f;
  if (src.fuehrer && e.kind === 'tower') f *= 0.3;   // Anführer im Feldzug: Truppen fürchten sie, Mauern halten ihnen eine Weile stand
  if (src.kind === 'unit' || src.kind === 'building') {
    if (T.waffen && e.kind === 'unit') { const w = passt(src.waffe ??= waffeVon(src.type), e.ruestung ??= ruestungVon(e.type)); if (w !== 1) { f *= w; zeigWaffe(api, g, src, e, w > 1); } }
    const F = T.feld[src.side]; if (F && F.rausch > 0 && src.kind === 'unit') f *= 1.3;
  } else if (e.kind === 'unit') { const F = T.feld[src.side]; if (F && F.id === 'malachar') { const r = (e.ruestung ??= ruestungVon(e.type)); if (r === 'knochen' || r === 'geist') f *= 1.2; } }
  return f;
}
// Selten genug, dass es im Getümmel lesbar bleibt: je Ziel höchstens einmal in der Sekunde, auf dem ganzen Feld alle Zehntelsekunde
function zeigWaffe(api, g, src, e, gut) {
  const T = g.takt; if (g.time < (e.waffeT || 0) || g.time < (T.waffeT || 0)) return;
  e.waffeT = g.time + 1; T.waffeT = g.time + 0.1; api.emit(g, { t: 'waffe', gut, side: src.side, x: e.x, y: e.y, r: e.r, air: e.air, waffe: src.waffe, ruestung: e.ruestung });
}
// e ist gefallen, src hat den letzten Treffer gesetzt (oder null)
export function gefallen(api, g, e, src) {
  const T = g.takt; if (!T) return;
  if (e.kind === 'unit' && !e.clone && !e.ghost) {
    T.gefallen.push({ x: e.x, y: e.y, t: g.time }); if (T.gefallen.length > 14) T.gefallen.shift();
    T.feld.forEach((F, s) => { if (F && F.id === 'ysolde' && !(e.type === 'kiesel' && e.ausTod)) { if (++T.ernte[s] >= 9) { T.ernte[s] = 0; const m = g.ents.find(o => o.main && o.side === s && o.hp > 0); if (m) { const y = m.y + (s === 0 ? -2.2 : 2.2); api.spawn(g, 'kiesel', s, m.x, y, { deployT: 0.5, ausTod: true }, g.sides[s].tower); api.emit(g, { t: 'rise', x: m.x, y }); } } } });
  }
  if (!T.rang || !src || src.hp <= 0 || src.kind !== 'unit' || src.side === e.side || src.clone || e.clone || src.d.kamikaze) return;
  src.siege = (src.siege || 0) + 1; const be = T.beste[src.side]; if (!be || src.siege > be.n || be.id === src.id) T.beste[src.side] = { id: src.id, typ: src.type, n: src.siege, rang: src.rank || 0 };   // für die Abrechnung: wer hat am meisten geleistet
  if (src.fuehrer) return;   // Anführer und Belagerer steigen nicht auf: Ein gefällter Turm heilte sie sonst auf einen Schlag um ein Fünftel
  const F = T.feld[src.side], wert = e.kind === 'tower' ? 1.6 : Math.min(1, e.maxHp / (src.maxHp0 || src.maxHp) * 1.4);
  src.xp = (src.xp || 0) + wert * (F && F.id === 'grimma' ? 1.5 : 1);
  while ((src.rank || 0) < 3 && src.xp >= RANG.ab[(src.rank || 0) + 1]) befoerdere(api, g, src);
}
export function befoerdere(api, g, u) {
  const f = rangSchaden(u.rank); u.maxHp0 = u.maxHp0 || u.maxHp; u.rank = (u.rank || 0) + 1;
  const d = Math.round(u.maxHp0 * RANG.leben), k = rangSchaden(u.rank) / f; u.maxHp += d; u.hp = Math.min(u.maxHp, u.hp + d + Math.round(u.maxHp0 * RANG.heilt));
  u.dmg = Math.round(u.dmg * k); if (u.keep && u.keep.dmg) u.keep.dmg = Math.round(u.keep.dmg * k);   // nur um den neuen Grad mehr: Segen und Henkersmahl bleiben, und nach dem Bärenzorn (keep) gilt der Grad weiter
  const be = g.takt.beste[u.side]; if (be && be.id === u.id) be.rang = u.rank;
  api.emit(g, { t: 'rang', x: u.x, y: u.y, side: u.side, n: u.rank, air: u.air });
}
// Seite s hat kosten Kraft ausgegeben
export function ausgespielt(g, s, kosten) { const F = g.takt && g.takt.feld[s]; if (F) F.ladung = Math.min(FELDHERREN[F.id].ladung, F.ladung + kosten); }
// Nachlass auf die nächste Karte (Hinterhalt)
export const NACHLASS = 2, nachlass = (g, s) => { const F = g.takt && g.takt.feld[s]; return F && F.hinterhalt ? NACHLASS : 0; };
export const hinterhaltAus = (g, s) => { const F = g.takt && g.takt.feld[s]; if (F && F.hinterhalt) { F.hinterhalt = false; return true; } return false; };
export const steineVon = (g, s) => (g.takt ? g.takt.steine.filter(q => q.seite === s).length : 0);
export const kraftBonus = (g, s) => 1 + STEIN_KRAFT * steineVon(g, s);

export function schritt(api, g, dt) {
  const T = g.takt; if (!T) return;
  for (const q of T.steine) {
    const n = [0, 0];
    for (const e of g.ents) if (e.kind === 'unit' && !e.air && e.hp > 0 && !e.clone && e.deployT <= 0 && !(e.digT > 0) && Math.hypot(e.x - q.x, e.y - q.y) <= STEIN_R + e.r) n[e.side]++;
    q.streit = n[0] > 0 && n[1] > 0;
    if (q.streit || (!n[0] && !n[1])) { if (!q.streit && q.seite >= 0) q.stand += Math.sign((q.seite === 0 ? 1 : -1) - q.stand) * Math.min(dt / STEIN_ZEIT, Math.abs((q.seite === 0 ? 1 : -1) - q.stand)); continue; }
    const s = n[0] ? 0 : 1, z = s === 0 ? 1 : -1;
    q.stand = clamp(q.stand + z * dt / STEIN_ZEIT * (1 + Math.min(3, n[s] - 1) * 0.25), -1, 1);   // stand: 1 = Seite 0, −1 = Seite 1
    if (q.seite !== s && q.stand * z >= 1) { q.seite = s; api.emit(g, { t: 'stein', side: s, x: q.x, y: q.y }); }
    else if (q.seite === 1 - s && q.stand * z > 0) { q.seite = -1; api.emit(g, { t: 'stein', side: -1, x: q.x, y: q.y }); }   // erst neutral, dann erobert
  }
  T.feld.forEach((F, s) => { if (!F) return; if (F.rausch > 0) F.rausch -= dt; const v = FELDHERREN[F.id].ladung; if (F.ladung < v) F.ladung = Math.min(v, F.ladung + BEFEHL_TROPF * dt);
    const b = F.ladung >= v; if (b && !F.bereit) api.emit(g, { t: 'befehlbereit', side: s }); F.bereit = b; });   // meldet sich auch, wenn die letzte Ladung aus einer Karte kam
  for (const e of g.ents) if (e.wehrT > 0) e.wehrT -= dt;
}
export const befehlBereit = (g, s) => { const F = g.takt && g.takt.feld[s]; return !!F && !g.over && F.ladung >= FELDHERREN[F.id].ladung; };
export function befehl(api, g, s) {
  if (!befehlBereit(g, s)) return false;
  const T = g.takt, F = T.feld[s], hits = [], eig = g.ents.filter(e => e.side === s && e.hp > 0), m = g.ents.find(e => e.main && e.side === s), M = api.cardMult(g.sides[s].tower);
  if (F.id === 'konrad') { for (const e of eig) if (e.kind === 'unit') { if (g.rageAll) e.sturmT = 5; else e.hasteT = Math.max(e.hasteT, 5); hits.push({ x: e.x, y: e.y }); } if (!hits.length) return false; }
  else if (F.id === 'borin') for (const e of eig) { if (e.kind === 'unit' || e.stub) continue; e.wehrT = 8; e.hp = Math.min(e.maxHp, e.hp + Math.round(e.maxHp * 0.1)); hits.push({ x: e.x, y: e.y }); }
  else if (F.id === 'ysolde') {
    const l = T.gefallen.filter(q => g.time - q.t <= 12).slice(-6); if (!l.length) return false;
    for (const q of l) { api.spawn(g, 'kiesel', s, q.x, api.offRiver(q.y), { deployT: 0.6, ausTod: true }, g.sides[s].tower); hits.push({ x: q.x, y: q.y }); } T.gefallen.length = 0;
  } else if (F.id === 'grimma') { F.rausch = 6; for (const e of eig) if (e.kind === 'unit') { if (e.hp < e.maxHp * 0.7) e.hp = Math.min(e.maxHp, e.hp + Math.round(e.maxHp * 0.25)); e.rauschT = 6; hits.push({ x: e.x, y: e.y }); } if (!hits.length) { F.rausch = 0; return false; } }
  else if (F.id === 'malachar') {
    const l = g.ents.filter(e => e.side !== s && e.kind === 'unit' && e.hp > 0 && !(e.digT > 0) && (s === 0 ? e.y > 15.5 : e.y < 16.5)); if (!l.length) return false;
    for (const e of l) { e.shield = 0; if (!g.rageAll) e.hasteT = 0; api.stun(e, 2); hits.push({ x: e.x, y: e.y, air: e.air }); api.damage(g, e, Math.round(170 * M), s); }
  } else if (F.id === 'fuchs') { F.hinterhalt = true; }
  F.ladung = 0; F.n++;
  api.emit(g, { t: 'befehl', id: F.id, side: s, x: m ? m.x : 9, y: m ? m.y : s === 0 ? 29 : 3, hits });
  return true;
}

// ---- Computergegner: Befehl jetzt geben? ----------------------------------------------------------------------------------
export function befehlLohnt(g, s, klug = 1) {
  if (!befehlBereit(g, s)) return false;
  const F = g.takt.feld[s], mein = g.ents.filter(e => e.side === s && e.kind === 'unit' && e.hp > 0), feind = g.ents.filter(e => e.side !== s && e.kind === 'unit' && e.hp > 0 && !e.hidden), wert = l => l.reduce((a, e) => a + Math.min(4, (e.hp + e.shield) / 420), 0);
  const kampf = mein.filter(e => e.inRange || feind.some(f => Math.hypot(f.x - e.x, f.y - e.y) < 5)), dr = s === 0 ? f => f.y > 16.5 : f => f.y < 15.5;
  switch (F.id) {
    case 'konrad': return wert(mein) >= (klug < 1 ? 2 : 4) && (kampf.length > 0 || mein.some(e => (s === 0 ? e.y < 16 : e.y > 16)));
    case 'borin': return g.ents.some(e => e.side === s && e.kind === 'tower' && !e.stub && feind.some(f => f.targetId === e.id && f.inRange)) && wert(feind.filter(dr)) >= (klug < 1 ? 1 : 2);
    case 'ysolde': return g.takt.gefallen.filter(q => g.time - q.t <= 12).length >= (klug < 1 ? 3 : 5);
    case 'grimma': return wert(kampf) >= 3;
    case 'malachar': return wert(feind.filter(dr)) >= (klug < 1 ? 2 : 3);
    case 'fuchs': return g.sides[s].kraft >= 3 && !F.hinterhalt;
  }
  return false;
}
