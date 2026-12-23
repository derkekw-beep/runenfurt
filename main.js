// Runenfurt – Oberfläche, Bedienung und Spielschleife.
import { CARDS, CARD_IDS, TOWER_IDS, UNITS, RUNES, RUNE_LEVEL, avgCost, TOWER_SPELL_FACTOR, UNIT_NAMES, MAX_HEROES, heroCount } from './cards.js';
import * as sim from './sim.js';
import { createAi, aiUpdate, LEVELS } from './ai.js';
import * as P from './progress.js';
import { HERO_FORMS } from './helden.js';
import { createRenderer } from './engine/zeichner.js';
import { sfx, unlock, wecken, setSound, setVolume, SOUND_NAMES, samplesReady } from './audio.js';
import { setMusik, spiele } from './musik.js';
import * as offline from './offline.js';
import { ARENEN, WETTER } from './engine/arenen.js';
import { rollDeck, applyDeck, avgCost as deckAvg } from './deckwuerfel.js';
import { META_STAND } from './metadecks.js';
import { STORY, explain, FEIND_BEFEHL } from './lore.js';
import { createStage } from './arenabild.js';
import { createPreview } from './vorschau.js';
import { PROJECTILES, MELEE } from './engine/registry.js';
import * as U from './ueberleben.js';
import { createSurvUi } from './ueberleben-ui.js';
import * as Modi from './modi.js';
import { createModiUi } from './modi-ui.js';
import * as Feld from './feldzug.js';
import { createFeldzugUi } from './feldzug-ui.js';
import { createEinweisung } from './einweisung.js';
import { FELDHERREN, FELDHERR_IDS, RANG, WAFFEN, WAFFE_GUT, WAFFE_SCHLECHT, waffeVon, ruestungVon, befehlBereit } from './taktik.js';

const $ = s => document.querySelector(s);
const KEY = 'runenfurt-v1';
const params = new URLSearchParams(location.search);

let profile, kaputt = '';   // kaputt: Spielstand, der sich nicht lesen ließ. Er wird aufgehoben, bevor der neue ihn überschreibt
try { const roh = localStorage.getItem(KEY); if (roh) { kaputt = roh; JSON.parse(roh); } profile = P.loadProfile(roh); kaputt = ''; } catch { profile = P.newProfile(); }
if (kaputt) try { localStorage.setItem(`${KEY}-sicherung`, kaputt); } catch { /* kein Platz: er steht noch im Hinweis beim Start */ }
let speicherNot = 0;   // 1: Speichern schlägt fehl, das Blatt dazu kommt beim nächsten Blick ins Lager (speicherNote) · 2: ist gesagt
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(profile)); if (speicherNot === 1) speicherNot = 0; } catch { speicherNot ||= 1; } };
const today = () => { const d = new Date(); return P.tagVon(profile, `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`); };
const dayCheck = () => { if (P.ensureDay(profile, today())) save(); };
dayCheck();

// Testhilfe: ?safe=47,34 simuliert die Ränder eines iPhones, ?speed=8 beschleunigt, ?auto=schwer lässt den Computer für mich spielen
if (params.get('safe')) { const [t, b] = params.get('safe').split(',').map(Number); document.documentElement.style.setProperty('--sat', `${t || 0}px`); document.documentElement.style.setProperty('--sab', `${b || 0}px`); }
const SPEED = Math.min(40, Math.max(1, Number(params.get('speed')) || 1));
const AUTO = LEVELS[params.get('auto')] ? params.get('auto') : null;

const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = String(html).replace(/(\d) %/g, '$1&nbsp;%'); return e; };   // „6 %“ bricht nie um
const fmt = n => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
const dec = v => String(v).replace('.', ',');
const esc = s => String(s).replace(/[&<>"]/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch]));

// ---- Zeichner (engine/zeichner.js, three.js) -------------------------------------------------------
const canvas = $('#arena');
let renderer = null;
try { renderer = createRenderer(canvas, $('#labels')); } catch { /* unten gemeldet */ }
if (!renderer) { // ohne WebGL geht nichts: das sagen statt eines schwarzen Bildes
  document.body.classList.add('ohneGl');
  $('#menu').innerHTML = '<div class="keinGl"><h1>Runenfurt</h1><p>Dieses Gerät oder dieser Browser stellt keine 3D-Grafik (WebGL 2) bereit. Aktualisiere den Browser oder schalte die Hardwarebeschleunigung in seinen Einstellungen ein, dann startet das Spiel.</p></div>';
  throw new Error('WebGL fehlt');
}
if (renderer.ready) await renderer.ready;
const field = $('#arena');
const stage = createStage($('#stageCv')); // Bild der eigenen Arena im Hauptmenü

// Grafikgüte, die dieses Gerät flüssig schafft – höchstens die eingestellte. Sie wird im Kampf gemessen (frame) und für das Gerät gemerkt.
let fit = 0; const GUETE = 'runenfurt-guete2';
try {
  const kept = localStorage.getItem(GUETE); localStorage.removeItem('runenfurt-guete');   // der alte Schlüssel gehört zum Zeichner vor v23: Seine Messung gilt hier nicht
  // Handys mit dreifacher Bildschirmauflösung fangen eine Stufe tiefer an: dreifache Auflösung mit vierfacher Kantenglättung überfordert sie, zu sehen ist der Unterschied kaum
  fit = kept != null ? Math.min(2, Math.max(0, Number(kept) || 0)) : matchMedia('(pointer: coarse)').matches && devicePixelRatio > 2 ? 1 : 0;
} catch { /* ohne Speicher: jedes Mal neu messen */ }
const fitted = () => P.QUALITIES[Math.max(fit, P.QUALITIES.indexOf(profile.set.quality))];
// Höhe der sichtbaren Fläche. Als Startbildschirm-App melden iPhones mit Notch die Höhe um den oberen Rand zu kurz: Unten bleibt
// dann ein Streifen leer. Fehlt genau dieser Rand, gilt die Bildschirmhöhe.
let viewInfo = {};   // die gemessenen Zahlen, zu sehen unter „Über Runenfurt“
function appHeight(sat) {
  // Stand v10, auf dem iPhone 17 Pro Max bestätigt: Die Höhe ist die des Fensters; dass die Startbildschirm-App bis ganz unten reicht,
  // besorgt die Regel „html { min-height: calc(100% + oberer Rand) }“ im Stil. Nicht „screen“ benutzen: so heißt hier der Spielbildschirm.
  const de = document.documentElement, dev = window.screen, h = Math.max(window.innerHeight, de.clientHeight);
  de.style.setProperty('--app-h', `${Math.round(h)}px`);
  viewInfo = { schirm: `${dev.width}×${dev.height}`, innen: Math.round(window.innerHeight), sicht: window.visualViewport ? Math.round(window.visualViewport.height) : '–', rand: `${Math.round(sat)}`, app: matchMedia('(display-mode: standalone)').matches || navigator.standalone === true ? 'ja' : 'nein', hoehe: Math.round(h) };
  return h;
}
function applySettings() {
  setSound(profile.sound); setVolume(profile.set.volume); setMusik(profile.set.musik);
  renderer.setOptions({ ...profile.set, quality: fitted() });
  stage.setQuality(profile.set.quality);
  document.body.classList.toggle('calm', profile.set.quality === 'niedrig'); // Grafik „Niedrig“: keine Dauer-Animationen im Menü
  document.body.classList.toggle('lefty', profile.set.lefty);
  $('#fps').hidden = !profile.set.fps;
}

// ---- Kartenbilder ------------------------------------------------------------------------------
const artUrl = id => `./ui/karten/${id}.webp`;
const artCache = new Map();
// Lädt ein Kartenbild vor und behält es, damit Karten ohne Aufblitzen erscheinen
function art(id) {
  if (!artCache.has(id)) { const i = new Image(); i.decoding = 'async'; i.src = artUrl(id); artCache.set(id, i); }
  return artCache.get(id);
}
const kurzName = n => (n.length > 18 ? n.split('-').pop() : n);   // auf dem schmalen Schild: „Kriegsmaschine“ statt „Goblin-Kriegsmaschine“ in sechs Punkten
function cardEl(id, opt = {}) {
  const c = CARDS[id];
  const rar = P.rarity(id);
  const e = el(opt.tag || 'button', `card r-${rar}${c.hero ? ' hero' : ''}`);
  const cv = el('span', 'bild'), im = new Image(); art(id); im.src = artUrl(id); im.alt = ''; im.draggable = false; im.decoding = 'sync'; im.onerror = () => im.remove();   // fehlt es (ohne Netz), bleibt der dunkle Grund mit dem Namen
  cv.append(im); e.append(cv);
  if (c.type !== 'tower') e.append(el('span', 'cost', opt.cost != null ? opt.cost : c.mirror ? '+1' : c.cost)); // Türme kosten keine Kraft
  const kurz = kurzName(c.name); e.append(el('span', 'name', kurz));
  e.lastChild.style.setProperty('--n', Math.max(10, kurz.length));   // Schriftgröße nach Länge des Namens (stil/karten.css)
  if (opt.locked != null) { e.classList.add('locked'); e.append(el('span', 'lv', `Arena ${opt.locked + 1}`)); }
  else if (opt.lvl) e.append(el('span', 'lv', `<i>Stufe</i> ${opt.lvl}`));
  if (opt.meter) {
    const m = el('span', 'meter'); const i = el('i'); i.style.width = `${Math.min(100, opt.meter * 100)}%`; m.append(i); e.append(m);
    if (profile.cards[id]) { const u = P.upgradeInfo(profile, id); m.dataset.n = u.max ? '' : `${profile.cards[id].n}/${u.copies}`; }   // Stand im Balken (Karten-Reiter)
    if (opt.meter >= 1) e.classList.add('up');
  }
  // Seltenheit zeigt der Rahmen (grund.css); Helden tragen dazu eine Krone
  if (rar === 'held') e.append(el('span', 'heroMark', 'Held'));
  // Runenform: Zeichen unten links – blass mit Scherbenstand, solange sie noch nicht erweckt ist
  const rune = opt.rune === undefined ? (opt.locked == null && profile.cards[id] ? P.runeInfo(profile, id) : RUNES[id] ? { have: 0, need: P.RUNE_SHARDS, done: false } : null) : opt.rune;
  // Beschriftete Marken: „Rune“ violett, „Held“ gold; blass heißt: die Karte hat diese Form, sie ist aber noch nicht freigeschaltet
  if (rune) { const m = el('span', rune.done ? 'runeMark' : 'runeMark off', rune.done ? '' : `<i>${rune.have}/${rune.need}</i>`); m.style.setProperty('--f', rune.have / rune.need); m.title = rune.done ? 'Runenform erweckt' : `Runenform: ${rune.have} von ${rune.need} Scherben`; e.append(m); }
  if (HERO_FORMS[id] && opt.rune !== null) e.append(el('span', opt.locked == null && profile.cards[id] && P.hasForm(profile, id) ? 'formMark' : 'formMark off', ''));
  const w = opt.waffe && waffeVon(c.mix ? c.mix[0][0] : c.unit); if (w) { const z = el('span', 'waffe', `<i class="ico ${w}"></i>`); z.title = WAFFEN[w].name; e.append(z); }   // in der Hand: womit sie schlägt
  if (opt.ability) e.append(el('span', 'abil', `<b>${opt.ability.cost}</b>${opt.ability.name}`)); // Held in der Hand: Fähigkeit und ihre Kosten
  if (opt.wish) e.append(el('span', 'wishMark', 'Wunschkarte'));
  // Glanz (seit 2026-11-18): erweckte Runenform violett, Held und erweckte Heldenform golden – Holo-Schimmer, Funkeln, laufender Rahmen.
  // In der Hand zählt bei der Runenform nur, ob sie gerade bereit ist (alle Zyklen voll).
  const formFx = HERO_FORMS[id] && opt.rune !== null && opt.locked == null && profile.cards[id] && P.hasForm(profile, id);
  const runeFx = opt.pips ? opt.pips.n >= opt.pips.of : !!(rune && rune.done && opt.locked == null);
  // opt.fx: der Aufrufer weiß es genauer (im Deck glänzt nur, was auf seinem Platz wirklich so spielt)
  const fx = opt.fx !== undefined ? opt.fx : c.hero && opt.locked == null ? 'held' : runeFx ? 'rune' : formFx ? 'form' : '';
  if (fx) { e.classList.add('fx', `fx-${fx}`); cv.after(el('span', 'foil')); }
  if (opt.pips) { // Zyklen bis zur Runenform
    const row = el('span', 'pips');
    for (let i = 0; i < opt.pips.of; i++) row.append(el('i', i < opt.pips.n ? 'on' : ''));
    e.append(row);
    if (opt.pips.n >= opt.pips.of) { e.classList.add('rune'); e.append(el('span', 'runeNow', 'Runenform')); }
    else row.title = `noch ${opt.pips.of - opt.pips.n}`;
  }
  e.dataset.id = id;
  return e;
}

// Glanzkarten kippen unter Finger oder Maus: der Lichtschein wandert mit, das Bild verschiebt sich gegen den Rahmen (Parallaxe)
let tiltCard = null;
const untilt = () => { if (!tiltCard) return; tiltCard.classList.remove('tilt'); for (const k of ['--mx', '--my', '--tx', '--ty', '--rx', '--ry']) tiltCard.style.removeProperty(k); tiltCard = null; };
document.addEventListener('pointermove', e => {
  const c = e.target.closest ? e.target.closest('.card.fx') : null;
  if (tiltCard && tiltCard !== c) untilt();
  if (!c || c.closest('#hand, #next') || c.classList.contains('float')) return;
  const r = c.getBoundingClientRect(), x = Math.min(1, Math.max(0, (e.clientX - r.left) / r.width)), y = Math.min(1, Math.max(0, (e.clientY - r.top) / r.height));
  tiltCard = c; c.classList.add('tilt');
  c.style.setProperty('--mx', `${Math.round(x * 100)}%`); c.style.setProperty('--my', `${Math.round(y * 100)}%`);
  c.style.setProperty('--tx', `${((0.5 - x) * 6).toFixed(1)}px`); c.style.setProperty('--ty', `${((0.5 - y) * 6).toFixed(1)}px`);
  c.style.setProperty('--rx', `${((0.5 - y) * 14).toFixed(1)}deg`); c.style.setProperty('--ry', `${((x - 0.5) * 16).toFixed(1)}deg`);
}, { passive: true });
for (const t of ['pointerup', 'pointercancel', 'pointerleave', 'blur']) (t === 'blur' ? window : document).addEventListener(t, () => setTimeout(untilt, t === 'pointerup' ? 250 : 0), { passive: true });
// Tasten: ein Lichtkreis läuft vom Finger aus über die Taste
document.addEventListener('pointerdown', e => {
  const b = e.target.closest ? e.target.closest('.btn, .big, #nav button') : null;
  if (!b || b.disabled || document.body.classList.contains('calm')) return;
  const r = b.getBoundingClientRect(), w = el('span', 'rip'), s = el('i');
  s.style.left = `${e.clientX - r.left}px`; s.style.top = `${e.clientY - r.top}px`; s.style.setProperty('--d', `${Math.max(r.width, r.height) * 2.2}px`);
  w.append(s); b.append(w); setTimeout(() => w.remove(), 600);
}, { passive: true });

// ---- Bildschirme und Reiter --------------------------------------------------------------------
const TABS = { home: $('#tabHome'), cards: $('#tabCards'), shop: $('#tabShop'), road: $('#tabRoad'), more: $('#tabMore') };
const TAB_ORDER = ['shop', 'cards', 'home', 'road', 'more']; // Reihenfolge der unteren Leiste: bestimmt die Richtung des Übergangs
let screen = 'menu', tab = 'home';
function show(name) {
  const battle = name === 'battle';
  screen = battle ? 'battle' : 'menu';
  $('#battle').hidden = !battle; $('#menu').hidden = battle;
  if (battle) { stageSync(); return; }
  dayCheck();
  const from = tab;
  if (TABS[name]) tab = name;
  for (const [k, s] of Object.entries(TABS)) s.hidden = k !== tab;
  for (const b of $('#nav').children) if (b.dataset.tab) b.classList.toggle('on', b.dataset.tab === tab);
  if (from !== tab) { // der neue Reiter gleitet aus der Richtung herein, in der er in der Leiste liegt
    const t = TABS[tab]; t.classList.remove('inL', 'inR'); void t.offsetWidth;
    t.classList.add(TAB_ORDER.indexOf(tab) > TAB_ORDER.indexOf(from) ? 'inR' : 'inL');
  }
  render();
  stageSync();
  seasonNote();
}
// Die Bühne im Hauptmenü läuft nur, wenn man sie sieht: Reiter „Kampf“, kein Kampf, keine Einblendung, Seite im Vordergrund
function stageSync() {
  const on = screen === 'menu' && tab === 'home' && overlay.hidden && fxLayer.hidden && !document.hidden && $('#belager').hidden;
  if (on) { stage.setArena(profile.arena); stage.start(); } else stage.stop();
}
// Entfernte Karten (cards.js: GONE): einmal sagen, was zurückerstattet wurde
const GONE_NAMES = { raufbold: 'Raufbold', ballistenturm: 'Ballistenturm', eisenmarschall: 'Eisenmarschall', sturmrufer: 'Sturmrufer' };
function goneNote() {
  const n = profile.gone;
  if (!n || !overlay.hidden || !fxLayer.hidden) return false;
  profile.gone = null; save();
  const names = n.ids.map(id => `<b>${GONE_NAMES[id] || id}</b>`);
  simpleSheet(names.length === 1 ? 'Eine Karte ist weg' : `${names.length} Karten sind weg`, el('div', 'nachricht', `<p>${undListe(names)} ${names.length === 1 ? 'gehört' : 'gehören'} nicht mehr zum Spiel. Deine Decks sind aufgefüllt, sieh sie dir im Reiter „Karten“ einmal an.</p><p>Zurück bekommst du:</p><div class="lohnZeile"><span class="ico coin"></span><b>${fmt(n.gold)} Gold</b></div>${n.shards ? `<div class="lohnZeile"><span class="ico shard"></span><b>${n.shards} freie Runenscherben</b></div>` : ''}`));
  return true;
}
// Das Speichern schlägt fehl (Speicher voll oder gesperrt): einmal je Sitzung sagen, bevor jemand einen Abend verliert
function speicherNote() {
  if (speicherNot !== 1 || !overlay.hidden || !fxLayer.hidden) return false;
  speicherNot = 2;
  const d = el('div', 'nachricht', '<h3>Dein Spielstand lässt sich nicht speichern</h3><p>Der Speicher dieses Geräts ist voll oder für die Seite gesperrt. Du kannst weiterspielen, aber was du ab jetzt gewinnst, ist nach dem Schließen fort.</p><p>Schaff Platz und öffne das Spiel neu, oder sichere den Stand vorher als Text.</p>'), row = el('div', 'btns'), text = el('button', 'btn primary', 'Als Text sichern');
  text.addEventListener('click', () => { sfx('click'); showTransfer(); });
  row.append(closeBtn('Weiterspielen'), text); d.append(row); sheetDismiss = null; openSheet(d, true);
  return true;
}
// Wer aus der Zeit vor den Feldherren kommt, erfährt einmal, was jetzt anders ist (progress.js setzt profile.neues beim Laden eines alten Stands)
function neuesNote() {
  if (!profile.neues || !overlay.hidden || !fxLayer.hidden) return false;
  profile.neues = false; save();
  const d = el('div', 'neues', '<h3>An der Furt ist vieles anders</h3>'), row = el('div', 'btns'), los = el('button', 'btn primary', 'Zur Einweisung');
  d.append(el('ul', 'beute', [['klinge', 'Waffe und Rüstung', 'Speere durchbohren Stahl, Hämmer brechen Knochen. Beides steht im Blatt jeder Karte.'], ['furtstein', 'Furtsteine', 'Neben jeder Brücke steht einer. Wer ihn hält, bekommt schneller Kraft.'], ['befehl', 'Feldherren und Dienstgrade', 'Ein Feldherr führt dein Heer und gibt einen Befehl. Truppen, die Gegner fällen, steigen auf.'],
    ['feldzug', 'Ein Feldzug', `${Feld.EINSAETZE.length} Einsätze mit eigenen Regeln. Unterwegs schließen sich weitere Feldherren an.`], ['zelt', 'Belagerung', 'Aus dem Überleben sind zwölf zusammenhängende Nächte geworden. Was fällt, bleibt gefallen.']].map(([i, b, t]) => `<li><span class="ico ${i}"></span><span><b>${b}</b><small>${t}</small></span></li>`).join('')),
    el('p', 'small', 'Dein Spielstand ist vollständig übernommen. Viele Karten tragen neue Namen und neue Bilder, und deine Runensplitter heißen jetzt Bernstein.'));
  los.addEventListener('click', () => { sfx('click'); showHelp(); });
  row.append(closeBtn('Später'), los); d.append(row); sheetDismiss = () => { closeSheet(); sheetDismiss = null; }; openSheet(d, true);
  return true;
}
// Saisonwechsel: einmal sagen, was aus der alten Saison gutgeschrieben wurde
function seasonNote() {
  if (speicherNote() || neuesNote() || goneNote()) return;
  const n = profile.note;
  if (!overlay.hidden || !fxLayer.hidden) return;
  if (!n) { modiUi.altePreise(); return; }
  profile.note = null; save();
  simpleSheet(`${P.seasonName(n.id)} ist vorbei`, el('div', 'nachricht', `<p>Jetzt beginnt der ${P.seasonName(profile.season.id)}. Runenpfad und Saisonmarkt fangen von vorn an.</p>${n.n ? `<p>${n.n === 1 ? 'Eine Belohnung, die du nicht abgeholt hast, ist' : `${n.n} Belohnungen, die du nicht abgeholt hast, sind`} dir gutgeschrieben.</p>` : ''}${n.marks ? `<p>${fmt(n.marks)} übrige Furtmarken wurden zu Gold.</p>` : ''}${n.gold ? `<div class="lohnZeile"><span class="ico coin"></span><b>${fmt(n.gold)} Gold</b></div>` : ''}`));
}
function render() {
  renderTop();
  if (tab === 'home') renderHome();
  else if (tab === 'cards') renderDeck();
  else if (tab === 'shop') renderShop();
  else if (tab === 'road') renderRoad();
  else renderMore();
}
for (const pill of document.querySelectorAll('.bar .pill:not(#lvlPill)')) pill.addEventListener('click', () => { if (screen === 'menu') { sfx('tab'); show('shop'); } });   // das Plus an Gold und Bernstein führt in den Laden
$('#nav').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; sfx('click'); swap = null; roadSeen = false; show(b.dataset.tab); });

const overlay = $('#overlay'), sheet = $('#sheet'), fxLayer = $('#fx');
new MutationObserver(() => stageSync()).observe(overlay, { attributes: true, attributeFilter: ['hidden'] });
new MutationObserver(() => stageSync()).observe(fxLayer, { attributes: true, attributeFilter: ['hidden'] });
window.addEventListener('resize', () => stage.resize());
// Ein neues Blatt ist kurz taub: Seine Haupttaste liegt oft dort, wo eben noch die alte lag, und ein Doppeltipp träfe sie ungesehen. sofort: Blätter, die sich während des Tippens nur neu zeichnen
const taub = (n, ms = 350) => { n.style.pointerEvents = 'none'; setTimeout(() => { n.style.pointerEvents = ''; }, ms); return n; };
let blattAuge = null;   // Beobachter des offenen Blatts (showCard): ohne Trennung hielte er das geschlossene samt Vorschau im Speicher
function openSheet(node, center, sofort = false) { if (blattAuge) { blattAuge.disconnect(); blattAuge = null; } sheet.replaceChildren(sofort ? node : taub(node)); overlay.classList.toggle('center', !!center); overlay.hidden = false; sheet.scrollTop = 0; }
function closeSheet() { overlay.hidden = true; if (blattAuge) { blattAuge.disconnect(); blattAuge = null; } sheet.replaceChildren(); }
let sheetDismiss = null; // Tippen neben das Blatt schließt es, wenn erlaubt
overlay.addEventListener('click', e => { if (e.target === overlay && sheetDismiss) sheetDismiss(); });
const closeBtn = (label = 'Schließen', then) => { const b = el('button', 'btn', label); b.addEventListener('click', () => { sfx('click'); closeSheet(); sheetDismiss = null; if (then) then(); }); return b; };
// Kopf eines Blatts, das von unten kommt: Titel und Kreuz bleiben beim Scrollen stehen
function blattKopf(title, zu = () => { closeSheet(); sheetDismiss = null; }) {
  const k = el('div', 'bKopf', `<h3>${title}</h3><button class="kreuz press" aria-label="Schließen"><span class="ico zu"></span></button>`);
  k.lastChild.addEventListener('click', () => { sfx('click'); zu(); });
  return k;
}
// Ein Blatt von unten lässt sich mit dem Daumen wegziehen, solange es ganz oben steht und Schließen erlaubt ist
{
  let y0 = null, x0 = 0, weit = 0;
  const los = () => { y0 = null; sheet.style.transform = ''; };
  sheet.addEventListener('touchstart', e => {
    y0 = null; weit = 0;
    if (e.touches.length > 1 || !sheetDismiss || sheet.scrollTop > 0 || overlay.classList.contains('center') || e.target.closest('input, textarea, canvas')) return;
    y0 = e.touches[0].clientY; x0 = e.touches[0].clientX;
  }, { passive: true });
  sheet.addEventListener('touchmove', e => {
    if (y0 == null) return;
    const t = e.touches[0]; weit = t.clientY - y0;
    if (e.touches.length > 1 || weit < -4 || Math.abs(t.clientX - x0) > Math.max(24, weit)) { los(); return; }
    sheet.style.transform = weit > 10 ? `translateY(${weit - 10}px)` : '';
  }, { passive: true });
  sheet.addEventListener('touchend', () => { const zu = y0 != null && weit > 120 && sheetDismiss; los(); if (zu) { sfx('click'); zu(); } });
  sheet.addEventListener('touchcancel', los);
}
// Blatt mit Überschrift und Inhalt: in der Mitte mit Schließen-Knopf, von unten mit Kreuz im Kopf
function simpleSheet(title, body, center = true) {
  const d = el('div');
  if (title) d.append(center ? el('h3', '', title) : blattKopf(title));
  d.append(body);
  if (center || !title) { const row = el('div', 'btns one'); row.append(closeBtn()); d.append(row); }
  sheetDismiss = () => { closeSheet(); sheetDismiss = null; };
  openSheet(d, center);
  return d;
}

const canUpgradeAny = () => Object.keys(profile.cards).some(id => P.upgradeInfo(profile, id).can);
const untilMidnight = () => { const n = new Date(), m = new Date(n.getFullYear(), n.getMonth(), n.getDate() + 1); const min = Math.max(1, Math.ceil((m - n) / 60000)); return min < 60 ? `${min} Min.` : `${Math.floor(min / 60)} Std. ${min % 60} Min.`; };

// Was der Bergfried für die nächste Stufe braucht (so viele Karten auf mindestens dieser Stufe)
const towerNext = () => { const t = P.towerInfo(profile); return t.max ? 'höchste Stufe erreicht' : `Stufe ${t.lvl + 1}: ${t.have} von ${t.need} Karten auf Stufe ${t.at} oder höher`; };
function renderTop() {
  const ti = P.towerInfo(profile);   // Stufe des Bergfrieds; der Balken zeigt, wie viele Karten für die nächste schon hoch genug sind
  $('#lvlNum').textContent = ti.lvl;
  $('#xpFill').style.width = ti.max ? '100%' : `${100 * ti.have / ti.need}%`;
  $('#lvlPill').setAttribute('aria-label', `Profil – Bergfried Stufe ${ti.lvl}, ${towerNext()}`);
  $('#goldNum').textContent = fmt(profile.gold);
  $('#gemNum').textContent = fmt(profile.gems);
  const dots = { shop: !profile.shop.gift, cards: canUpgradeAny(), home: P.questsOpen(profile) > 0 || profile.stash.length > 0, road: wayOpen() > 0, more: false };
  for (const b of $('#nav').children) if (b.dataset.tab) b.lastElementChild.hidden = !dots[b.dataset.tab];
}
// Was auf den drei Wegen (Trophäenweg, Runenpfad, Sammlung) gerade abholbereit ist
const passReady = () => P.passOpen(profile).length + (P.bankInfo(profile).can ? 1 : 0);
const wayOpen = () => P.roadOpen(profile).length + passReady() + P.collOpen(profile).length;

// Funken einer Schicksalstruhe: gefüllte Rauten, dahinter die noch fehlenden (Form im Stil: .fz)
const fates = (s, of = 0) => `<span class="fz" role="img" aria-label="${s} ${s === 1 ? 'Funke' : 'Funken'}">${'<i class="an"></i>'.repeat(s)}${of > s ? '<i></i>'.repeat(of - s) : ''}</span>`;
const JOKER_SHORT = { gewoehnlich: 'gewöhnliche Joker', selten: 'seltene Joker', episch: 'epische Joker', legendaer: 'legendäre Joker', held: 'Heldenjoker' };
// Eine Belohnung beschreiben: Symbol, kurzer Name (für enge Felder) und ganzer Satz
function rewardParts(r, arena = profile.arena) {
  if (r.t === 'gold') return r.crate ? { ico: `<span class="chestIco goldkiste${r.crate > 1 ? ' voll' : ''}"></span>`, short: `${fmt(P.crateGold(arena, r.crate > 1))} Gold`, name: `${r.crate > 1 ? 'Volle Goldkiste' : 'Goldkiste'} mit ${fmt(P.crateGold(arena, r.crate > 1))} Gold` } : { ico: '<span class="ico coin"></span>', short: `${fmt(P.goldCount(r, arena))} Gold`, name: `${fmt(P.goldCount(r, arena))} Gold` };
  if (r.t === 'gems') return { ico: '<span class="ico gem"></span>', short: `${r.n} Bernstein${r.wild ? ' + 1' : ''}`, name: `${fmt(r.n)} Bernstein${r.wild ? ` und ${r.wild === 1 ? 'eine Wanderscherbe' : `${r.wild} Wanderscherben`}` : ''}` };
  if (r.t === 'lucky') return { ico: `<span class="chestIco los f${r.s}"></span>`, short: fates(r.s), name: `Schicksalstruhe ${fates(r.s)}` };
  if (r.t === 'runebox') return { ico: '<span class="chestIco runenkiste"></span>', short: 'Runenkiste', name: `Runenkiste${r.wild ? ` und ${r.wild === 1 ? 'eine Wanderscherbe' : `${r.wild} Wanderscherben`}` : ''}` };
  if (r.t === 'jk') return { ico: `<span class="ico joker r-${r.r}"></span>`, short: `${P.jokerCount(r, arena)} Joker`, name: P.jokerCount(r, arena) === 1 ? P.JOKER_NAME[r.r] : `${P.jokerCount(r, arena)} ${JOKER_SHORT[r.r]}` };
  if (r.t === 'hero') return { ico: '<span class="ico heldm"></span>', short: `${r.n} Heldenmünzen`, name: `${r.n} Heldenmünzen` };
  if (r.t === 'wild') return { ico: '<span class="ico wild"></span>', short: r.n > 1 ? `${r.n} Wanderscherben` : 'Wanderscherbe', name: r.n > 1 ? `${r.n} Wanderscherben` : 'Wanderscherbe' };
  if (r.t === 'potion') return { ico: '<span class="ico trank"></span>', short: r.n > 1 ? `${r.n} Tränke` : 'Trank', name: r.n > 1 ? `${r.n} Stärkungstränke` : 'Stärkungstrank' };
  if (r.t === 'rune') return { ico: '<span class="ico shard"></span>', short: `${r.n} Scherben`, name: `${r.n} Runenscherben für ${CARDS[r.id].name}` };
  if (r.t === 'choice') return { ico: '<span class="ico ncards"></span>', short: 'Kartenwahl', name: 'Eine von zwei Karten' };
  return { ico: '', short: '', name: '' };
}
// Aufzählung in einem Satz: „a, b und c“
const undListe = a => (a.length < 2 ? a.join('') : `${a.slice(0, -1).join(', ')} und ${a[a.length - 1]}`);
// Inhalt eines Pakets in einem Satz, gleiche Kisten zusammengezählt: „300 Bernstein und 2 Runenkisten“
const inhalt = give => { const n = new Map(); for (const r of give) for (const t of rewardParts(r).name.split(' und ')) n.set(t, (n.get(t) || 0) + 1); return undListe([...n].map(([t, k]) => (k < 2 ? t : t === 'Runenkiste' ? `${k} Runenkisten` : `${k}-mal ${t}`))); };

// Einsammeln: Münzen, Bernstein, Joker … fliegen vom angetippten Feld in die Leiste, dort hüpft das Ziel
const navBtn = t => $(`#nav [data-tab="${t}"]`);
const calm = () => document.body.classList.contains('calm') || (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
function bump(node) { node.classList.remove('bump'); void node.offsetWidth; node.classList.add('bump'); }
function collectFx(src, loot) {
  if (!loot) return;
  const kinds = [];
  if (loot.gold) kinds.push(['coin', $('#goldNum').parentElement, loot.gold]);
  if (loot.gems) kinds.push(['gem', $('#gemNum').parentElement, loot.gems]);
  for (const [rar, n] of Object.entries(loot.jk || {})) kinds.push([`joker r-${rar}`, navBtn('cards'), n]);
  if (loot.wild) kinds.push(['wild', navBtn('cards'), loot.wild]);
  if (loot.hero) kinds.push(['heldm', navBtn('cards'), loot.hero]);
  for (const s of loot.shards || []) kinds.push(['shard', navBtn('cards'), s.n]);
  for (const s of loot.cards || []) kinds.push(['ncards', navBtn('cards'), s.n]);
  if (loot.potions) kinds.push(['trank', navBtn('cards'), loot.potions]);
  if (loot.marks) kinds.push(['marke', navBtn('shop'), loot.marks]);
  if (!kinds.length) return;
  sfx('coin');
  const r = src && src.isConnected ? src.getBoundingClientRect() : { left: innerWidth / 2, top: innerHeight / 2, width: 0, height: 0 };
  const x0 = r.left + r.width / 2, y0 = r.top + r.height / 2;
  kinds.forEach(([cls, target, n], k) => {
    const pop = el('span', 'gainPop', `<span class="ico ${cls}"></span>+${fmt(n)}`);
    pop.style.left = `${Math.max(48, Math.min(innerWidth - 48, x0))}px`; pop.style.top = `${y0 - 14 - k * 24}px`;
    document.body.append(pop);
    pop.animate([{ transform: 'translate(-50%, 8px) scale(.6)', opacity: 0 }, { transform: 'translate(-50%, -10px)', opacity: 1, offset: 0.25 }, { transform: 'translate(-50%, -46px) scale(1)', opacity: 0 }], { duration: 1100, delay: k * 90, fill: 'backwards', easing: 'ease-out' }).onfinish = () => pop.remove();
    const t = target.getBoundingClientRect(), tx = t.left + t.width / 2 - x0, ty = t.top + t.height / 2 - y0;
    if (calm()) { bump(target); return; }
    for (let i = 0, m = Math.min(5, Math.max(2, n)); i < m; i++) {
      const c = el('span', `ico ${cls} flyItem`), sx = (Math.random() - 0.5) * 70, sy = (Math.random() - 0.5) * 50 - 12;
      c.style.left = `${x0 - 13}px`; c.style.top = `${y0 - 13}px`;
      document.body.append(c);
      c.animate([{ transform: 'scale(.6)', opacity: 0 }, { transform: `translate(${sx}px, ${sy}px)`, opacity: 1, offset: 0.3 }, { transform: `translate(${tx}px, ${ty}px) scale(.6)`, opacity: 1 }], { duration: 620 + i * 55, delay: k * 110 + i * 40, fill: 'backwards', easing: 'cubic-bezier(.5,0,.3,1)' }).onfinish = () => { c.remove(); if (i === 0) bump(target); };
    }
  });
}
// Nach dem Gutschreiben einer Belohnung: Truhen und Kisten öffnen sich, alles andere fliegt in die Leiste.
// dann: zeichnet das Blatt neu, aus dem heraus abgeholt wurde – sonst stünde die Taste dort weiter als abholbar
function collected(src, loot, title = 'Schicksalstruhe', dann) {
  if (!loot) return;
  save();
  if (loot.box) { lootSheet(loot.box === 'runenkiste' ? 'Runenkiste' : title, loot, '', loot.box, dann); return; }
  collectFx(src, loot);
  render(); if (dann) dann();
}

// Beute zeigen: Gold, Bernstein, Karten
const RAR_ORDER = { gewoehnlich: 0, selten: 1, episch: 2, legendaer: 3, held: 4 };
const byRarity = (a, b) => RAR_ORDER[P.rarity(a.id)] - RAR_ORDER[P.rarity(b.id)];
function lootBox(title, loot) {
  const box = el('div', 'chest'); if (title) box.append(el('h3', 't', title));
  const row = el('div', 'loot'), ding = (ico, n, name, eins = name) => row.append(el('div', 'item goldItem', `<span class="ico ${ico}"></span><span><b>+${fmt(n)}</b><small>${n === 1 ? eins : name}</small></span>`));
  if (loot.gold) ding('coin', loot.gold, 'Gold');
  if (loot.gems) ding('gem', loot.gems, 'Bernstein');
  for (const r of P.RARITIES) if (loot.jk && loot.jk[r]) ding(`joker r-${r}`, loot.jk[r], JOKER_SHORT[r], P.JOKER_NAME[r]);
  if (loot.potions) ding('trank', loot.potions, 'Stärkungstränke', 'Stärkungstrank');
  if (loot.marks) ding('marke', loot.marks, 'Furtmarken', 'Furtmarke');
  if (loot.wild) ding('wild', loot.wild, 'Wanderscherben', 'Wanderscherbe');
  if (loot.hero) ding('heldm', loot.hero, 'Heldenmünzen', 'Heldenmünze');
  if (row.children.length % 2) row.lastChild.classList.add('breit');
  for (const s of [...(loot.cards || [])].sort(byRarity)) { const it = el('div', 'item'); it.append(cardEl(s.id, { tag: 'div', fx: '' }), el('span', '', `+${fmt(s.n)}`)); row.append(it); }
  for (const s of loot.shards || []) { const it = el('div', 'item shardItem'); it.append(cardEl(s.id, { tag: 'div', fx: '' }), el('span', '', `<span class="ico shard"></span>+${s.n}`)); row.append(it); }
  box.append(row);
  return box;
}
function lootSheet(title, loot, note, kind, dann) {
  const summary = () => {
    const body = el('div', 'beuteBlatt');
    body.append(lootBox(title, loot));
    if (note) body.append(el('p', 'small', note));
    simpleSheet('', body);
    render();
  };
  if (kind && ((loot.cards || []).length || loot.path)) openChest(kind, title, loot, alles => { if (!alles) return summary(); render(); if (dann) dann(); });   // ein einzelnes Stück, das man schon gesehen hat, braucht keine zweite Übersicht
  else { sfx('chest'); summary(); }
}

// Truhe öffnen: Sie schlägt am Boden auf, ein Antippen öffnet sie, dann kommt der Inhalt Stück für Stück heraus.
// Schicksalstruhen und Runenkisten (loot.path) werfen zuerst ihre Schicksalswürfe: Jeder kann einen Funken dazugeben, dann wird die Truhe selbst besser.
const truheBild = (kind, s) => `./ui/truhen/${kind === 'los' ? `los${Math.min(5, Math.max(1, s))}` : kind === 'frei' ? 'holz' : kind}`;
const GLUT_FARBE = { selten: '226,150,92', episch: '188,152,255', legendaer: '255,214,130', held: '240,140,110', rune: '178,140,255' };
function openChest(kind, title, loot, done) {
  const items = [];
  if (loot.gold) items.push({ t: 'gold', n: loot.gold });
  for (const r of P.RARITIES) if (loot.jk && loot.jk[r]) items.push({ t: 'joker', r, n: loot.jk[r] });
  for (const s of [...(loot.cards || [])].sort(byRarity)) items.push({ t: 'card', id: s.id, n: s.n }); // das Seltenste kommt zum Schluss
  if (loot.gems) items.push({ t: 'gem', n: loot.gems });
  for (const s of loot.shards || []) items.push({ t: 'shard', id: s.id, n: s.n });
  if (loot.wild) items.push({ t: 'wild', n: loot.wild });
  if (loot.hero) items.push({ t: 'hero', n: loot.hero });
  const path = loot.path || null;
  let stars = loot.start || 0, rolled = !path;
  const box = el('div', `truhe ${kind}`, `<div class="tKopf"><h2>${title}</h2><button class="skip">Überspringen</button></div><div class="wuerfe">${path ? '<i></i>'.repeat(5) : ''}</div><div class="tBuehne"><div class="kiste"><span class="schein"></span><img class="zu" alt=""><img class="auf" alt=""></div><div class="zeige"></div></div><div class="tInfo"></div><div class="tBeute"></div><p class="weiter">${path ? 'Tippen für die Schicksalswürfe' : 'Tippen zum Öffnen'}</p>`);
  const q = s => box.querySelector(s), reveal = q('.zeige'), info = q('.tInfo'), hint = q('.weiter'), kiste = q('.kiste'), beute = q('.tBeute'), marken = [...q('.wuerfe').children];
  const bild = () => { for (const [cls, end] of [['.zu', ''], ['.auf', '_o']]) { const u = `${truheBild(kind, stars)}${end}.webp`, i = q(cls); if (i.getAttribute('src') !== u) i.src = u; } };
  const showStars = neu => { marken.forEach((m, k) => m.classList.toggle('on', k < stars)); if (neu && marken[stars - 1]) marken[stars - 1].classList.add('neu'); bild(); };
  const wieder = (node, cls) => { node.classList.remove(cls); void node.offsetWidth; node.classList.add(cls); };
  const boden = () => (kiste.offsetParent && fxLayer.clientHeight ? (kiste.offsetParent.offsetTop + kiste.offsetTop + kiste.offsetHeight * 0.92) / fxLayer.clientHeight : 0.6);   // Höhe des Bodens, unabhängig vom Fallen
  showStars(false);
  fxLayer.replaceChildren(box); fxLayer.hidden = false;
  let i = -1, closed = false, timer = 0, last = performance.now(), rolling = false;
  setTimeout(() => { if (closed) return; sfx('deploy'); glut(fxLayer, { art: 'staub', y: boden() - 0.01, n: 60, farbe: '186,170,140' }); }, calm() ? 0 : 300);
  const close = () => { if (closed) return; closed = true; clearTimeout(timer); fxLayer.hidden = true; fxLayer.replaceChildren(); fxLayer.onclick = null; done(items.length === 1 && i >= 1); };
  const roll = k => { // ein Schicksalswurf nach dem anderen; ein Antippen kürzt ab
    clearTimeout(timer);
    if (closed) return;
    if (k >= path.length) { rolled = true; rolling = false; hint.textContent = 'Tippen zum Öffnen'; timer = setTimeout(next, 900); return; }
    rolling = true;
    hint.textContent = `Schicksalswurf ${k + 1} von ${path.length}`;
    wieder(kiste, 'ruck'); sfx('tick');
    timer = setTimeout(() => {
      if (path[k] > stars) { stars = path[k]; showStars(true); sfx('rune'); glut(fxLayer, { y: boden() - 0.1, n: 34, farbe: GLUT_FARBE.legendaer }); }
      timer = setTimeout(() => roll(k + 1), path[k] === (k ? path[k - 1] : loot.start) ? 260 : 620);
    }, 430);
  };
  const next = () => {
    clearTimeout(timer);
    if (!rolled) {
      if (rolling) { stars = loot.stars; showStars(true); rolled = true; rolling = false; hint.textContent = 'Tippen zum Öffnen'; timer = setTimeout(next, 900); } // abkürzen
      else roll(0);
      last = performance.now();
      return;
    }
    if (i < 0) { box.classList.add('offen'); sfx('chest'); glut(fxLayer, { y: boden() - 0.1, n: 54 }); }
    else if (items[i]) { const it = items[i]; beute.append(el('span', it.id ? 'k' : '', `${it.id ? `<img src="${artUrl(it.id)}" alt="">` : `<span class="ico ${icoOf(it)}"></span>`}${fmt(it.n)}`)); beute.scrollLeft = 1e4; }   // was schon draußen ist, liegt unten bereit
    i++;
    if (i >= items.length) { close(); return; }
    const it = items[i], rar = it.id ? P.rarity(it.id) : '', fine = it.t === 'card' && RAR_ORDER[rar] >= 2, node = el('div', `stueck${it.id ? '' : ' ding'}${fine ? ' edel' : ''}`);
    if (it.t === 'card') {
      node.append(cardEl(it.id, { tag: 'div', lvl: profile.cards[it.id].lvl, fx: '' }));
      const wish = profile.wish === it.id;
      info.innerHTML = `<h3>${CARDS[it.id].name}</h3><p><b class="rar-${rar}">${P.RARITY_NAME[rar]}</b><span class="mal">${fmt(it.n)}-mal</span></p>${wish ? '<p class="hin">Deine Wunschkarte</p>' : ''}${P.upgradeInfo(profile, it.id).can ? '<p class="hin moos">Bereit zum Aufwerten</p>' : ''}`;
      sfx(wish || fine ? 'rune' : 'flip');
    } else if (it.t === 'shard') {
      node.append(cardEl(it.id, { tag: 'div', fx: '' }));
      const r = P.runeInfo(profile, it.id);
      info.innerHTML = `<h3>${it.n > 1 ? `${it.n} Runenscherben` : 'Runenscherbe'}</h3><p>${CARDS[it.id].name}, ${r.have} von ${r.need} gesammelt</p>${r.done ? '<p class="hin runeF">Die Runenform ist erwacht</p>' : ''}`;
      sfx('rune');
    } else {
      node.innerHTML = `<span class="ico ${icoOf(it)}"></span><b>${fmt(it.n)}</b>`;
      const [name, text] = it.t === 'hero' ? ['Heldenmünzen', `Du hast jetzt ${fmt(profile.heroCoins)}, eine Heldenform kostet ${P.HERO_FORM_PRICE}`] : it.t === 'wild' ? [it.n > 1 ? 'Wanderscherben' : 'Wanderscherbe', 'Passt auf jede Karte mit Runenform'] : it.t === 'joker' ? [it.n > 1 ? JOKER_SHORT[it.r].replace(/^./, z => z.toUpperCase()) : P.JOKER_NAME[it.r], 'Ersetzen beim Aufwerten fehlende Karten'] : it.t === 'gold' ? ['Gold', ''] : ['Bernstein', ''];
      info.innerHTML = `<h3>${name}</h3>${text ? `<p>${text}</p>` : ''}`;
      sfx(it.t === 'gold' || it.t === 'gem' || (it.t === 'joker' && RAR_ORDER[it.r] < 2) ? 'coin' : 'rune');
    }
    reveal.replaceChildren(node); wieder(info, 'da');
    if (fine || it.t === 'shard' || it.t === 'wild') glut(fxLayer, { y: 0.4, n: fine ? 60 : 26, farbe: GLUT_FARBE[fine ? rar : 'rune'], vorn: false });
    const rest = items.length - i - 1; hint.textContent = rest ? `Weiter, noch ${rest} ${rest === 1 ? 'Stück' : 'Stücke'}` : 'Das war alles. Tippen zum Einpacken';
    last = performance.now();
    if (items.length > 1) timer = setTimeout(next, 2300);   // ein einzelnes Stück bleibt stehen, bis man es einpackt
  };
  q('.skip').addEventListener('click', e => { e.stopPropagation(); sfx('click'); close(); });
  fxLayer.onclick = () => { if (performance.now() - last > 320) next(); };
  timer = setTimeout(next, path ? 1500 : 2800); // öffnet sich nach kurzem Warten von selbst
}
const icoOf = it => (it.t === 'gold' ? 'coin' : it.t === 'hero' ? 'heldm' : it.t === 'joker' ? `joker r-${it.r}` : it.t);

// ---- Reiter „Kampf“ ----------------------------------------------------------------------------
// Was in einer alten Truhe steckt, in einem Satz
function chestText(kind, arena = profile.arena) {
  const i = P.chestInfo(kind, arena);
  return `${i.cards} Karten, rund ${fmt(i.gold)} Gold, ${i.jokers} Joker${i.gems ? `, ${i.gems} Bernstein` : ''}`;
}
// Tagessiege: vier Plätze für die Schicksalstruhen der ersten vier Siege des Tages (geholt, als Nächstes, offen)
function renderDayRow() {
  const n = profile.dayWins;
  $('#chestRow').replaceChildren(...P.DAY_CHESTS.map((s, i) => {
    const b = el('button', `slot ${i < n ? 'got' : i === n ? 'next' : 'vacant'}`, `<span class="chestIco los f${s}"></span><b>${i < n ? 'Geholt' : `${i + 1}. Sieg`}</b>${i < n ? '<span class="ico haken"></span>' : fates(s)}`);
    b.dataset.i = i;
    return b;
  }));
}
// Das gewählte Deck auf dem Hauptbildschirm: acht kleine Karten, mit den Pfeilen wechselt man das Deck, ein Tipp auf die Karten öffnet den Reiter „Karten“
function renderHomeDeck() {
  const box = $('#homeDeck'); if (!box) return;
  const arrow = (dir, label) => { const b = el('button', `hdArrow${dir < 0 ? ' vor' : ''}`, '<span class="ico pfeilR"></span>'); b.setAttribute('aria-label', label); b.addEventListener('click', e => { e.stopPropagation(); sfx('tab'); P.setSlot(profile, (profile.slot + dir + P.DECK_SLOTS) % P.DECK_SLOTS); save(); render(); }); return b; };
  const row = el('div', 'hdCards thumbs');
  for (const id of profile.deck) row.append(cardEl(id, { tag: 'div', rune: null }));
  row.addEventListener('click', () => { sfx('click'); $('#nav [data-tab="cards"]').click(); });
  box.replaceChildren(arrow(-1, 'voriges Deck'), row, arrow(1, 'nächstes Deck'));
}
// Deck-Werkzeuge im Reiter „Karten“: umbenennen und auf einen anderen Platz kopieren
function deckTools() {
  const d = el('div', 'deckTools'), i = profile.slot, zeile = el('div', 'nameZeile');
  const inp = el('input', 'deckNameIn'); inp.value = profile.names[i]; inp.maxLength = 14; inp.setAttribute('aria-label', 'Name des Decks, höchstens 14 Zeichen'); inp.enterKeyHint = 'done';
  const done = () => { P.renameDeck(profile, i, inp.value); save(); closeSheet(); render(); };
  inp.addEventListener('keydown', e => { if (e.key === 'Enter') done(); });
  const ok = el('button', 'btn primary', 'Speichern'); ok.addEventListener('click', () => { sfx('click'); done(); });
  zeile.append(inp, ok); d.append(zeile, el('h4', '', 'Dieses Deck kopieren'), el('p', 'small', 'Der andere Platz wird dabei überschrieben.'));
  const row = el('div', 'btns');
  for (let k = 0; k < P.DECK_SLOTS; k++) { if (k === i) continue; const b = el('button', 'btn', `Nach „${esc(profile.names[k])}“`); b.addEventListener('click', () => { if (P.copyDeck(profile, k)) { save(); sfx('buy'); closeSheet(); toast(`Kopiert nach „${profile.names[k]}“`, 1600); render(); } }); row.append(b); }
  d.append(row);
  simpleSheet(`„${esc(profile.names[i])}“ benennen`, d);
}
function renderHome() {
  const a = P.ARENAS[profile.arena], next = P.ARENAS[profile.arena + 1];
  feldUi.zeile();
  renderHomeDeck();
  renderDayRow();
  const w = profile.dayWins;
  $('#playInfo').innerHTML = w < P.DAY_CHESTS.length ? `Ein Sieg bringt eine Schicksalstruhe ${fates(P.DAY_CHESTS[w])}` : w < P.DAY_PRIZES ? `Ein Sieg bringt eine Prämie, heute ${w} von ${P.DAY_PRIZES}` : 'Heute hast du alle Prämien geholt';
  const pi = P.passInfo(profile), ready = passReady();
  $('#passInfo').textContent = ready ? `${ready} bereit` : pi.done ? 'geschafft' : `Stufe ${pi.tier}`;
  $('#passDot').hidden = !ready; $('#passBtn').classList.toggle('go', ready > 0);
  $('#itemsInfo').textContent = profile.stash.length ? `${profile.stash.length} ${profile.stash.length === 1 ? 'Truhe' : 'Truhen'}` : `${fmt(P.jokerTotal(profile))} Joker`;
  $('#itemsDot').hidden = !profile.stash.length; $('#itemsBtn').classList.toggle('go', profile.stash.length > 0);
  $('#questBtn').classList.toggle('go', P.questsOpen(profile) > 0);
  $('#arenaName').textContent = a.name;
  $('#trophyNum').textContent = fmt(profile.trophies);
  $('#trophyFill').style.width = next ? `${Math.max(0, Math.min(100, 100 * (profile.trophies - a.at) / (next.at - a.at)))}%` : '100%';
  $('#arenaHint').textContent = next ? `Noch ${next.at - profile.trophies} bis ${next.name}` : 'Höher führt kein Weg mehr';
  for (const b of $('#levelSeg').children) b.classList.toggle('on', b.dataset.level === profile.level);
  const open = P.questsOpen(profile), left = profile.quests.filter(q => !q.claimed).length;
  $('#questInfo').textContent = open ? `${open} bereit` : left ? `${left} offen` : 'erledigt';
  $('#questDot').hidden = !open;
  $('#modeDot').hidden = !modiUi.dot();
}

$('#levelSeg').addEventListener('click', e => { const l = e.target.dataset.level; if (!l) return; profile.level = l; save(); sfx('click'); renderHome(); });
$('#playBtn').addEventListener('click', () => { sfx('click'); if (!profile.seenHelp) showHelp(); else startBattle(false); });
$('#modeBtn').addEventListener('click', () => { sfx('click'); showModes(); });
$('#arenaBox').addEventListener('click', () => { sfx('click'); wayView = 'road'; roadSeen = false; show('road'); });
$('#lvlPill').addEventListener('click', () => { sfx('click'); show('more'); });
$('#questBtn').addEventListener('click', () => { sfx('click'); showQuests(); });
$('#passBtn').addEventListener('click', () => { sfx('click'); wayView = 'pass'; roadSeen = false; show('road'); });
$('#itemsBtn').addEventListener('click', () => { sfx('click'); showItems(); });
$('#chestRow').addEventListener('click', e => { if (e.target.closest('.slot')) { sfx('click'); showFate(); } });

// Tagessiege und Schicksalstruhen erklärt: was heute noch wartet, wie die Würfe fallen, was in den Truhen steckt
const pct = v => `${dec(Math.round(v * 10) / 10)} %`;
function showFate() {
  const d = el('div', 'schicksal'), w = profile.dayWins;
  d.append(el('p', '', `Die ersten ${P.DAY_CHESTS.length} Siege des Tages bringen je eine Schicksalstruhe. Heute ${w ? `hast du ${w === 1 ? 'einmal' : `${w}-mal`} gesiegt` : 'steht der erste Sieg noch aus'}, in ${untilMidnight()} beginnt ein neuer Tag. Einsätze im Feldzug zählen hier nicht, sie haben ihren eigenen Lohn.`));
  const row = el('div', 'vier');
  P.DAY_CHESTS.forEach((s, i) => row.append(el('div', i < w ? 'got' : i === w ? 'next' : '', `<span class="chestIco los f${s}"></span>${fates(s)}<small>${i < w ? 'geholt' : `${i + 1}. Sieg`}</small>`)));
  d.append(row, el('dl', 'tafelwerk', `<div><dt>Gold oder Karten als Prämie</dt><dd>${Math.min(w, P.DAY_PRIZES)} von ${P.DAY_PRIZES}</dd></div><div><dt>Siege mit ${P.BONUS_CROWNS} Bonuskronen für den Runenpfad</dt><dd>${Math.min(w, P.BONUS_WINS)} von ${P.BONUS_WINS}</dd></div>`));
  d.append(el('h4', '', 'Was in den Truhen liegt'), el('p', '', 'Beim Öffnen fallen vier Schicksalswürfe. Jeder kann einen Funken dazugeben, und je mehr Funken, desto wertvoller die eine Belohnung darin.'));
  const what = { 1: 'Gold oder ein Stapel einer gewöhnlichen oder seltenen Karte', 2: 'Ein größerer Stapel, auch epische Karten', 3: 'Ein großer Stapel, auch legendäre Karten und Helden', 4: 'Ein sehr großer Stapel, Joker oder eine Wanderscherbe', 5: 'Ein riesiger Stapel, viele Joker oder eine ganze Runenform' };
  for (const s of [1, 2, 3, 4, 5]) d.append(el('div', 'mile', `<span class="wb"><span class="chestIco los f${s}"></span></span><span class="what">${fates(s, 5)}<small>${what[s]}</small></span>`));
  d.append(el('h4', '', 'Wie die Würfe fallen'), el('p', '', 'Links stehen die Funken zu Beginn, oben die Zahl der Funken am Ende.'), el('table', 'quoten', `<tr><th>Beginn</th>${[1, 2, 3, 4, 5].map(s => `<th>${s}</th>`).join('')}</tr>${[1, 2, 3].map(s => `<tr><th>${fates(s)}</th>${P.LUCKY_ODDS[s].map(v => `<td>${v ? pct(v) : ''}</td>`).join('')}</tr>`).join('')}`));
  d.append(el('p', 'small', 'Schicksalstruhen findest du auch auf dem Runenpfad, dem Trophäenweg, für die Sammlungsstufe, im Tagesgeschenk und beim Krämer. Sie wachsen mit deiner Arena.'));
  simpleSheet('Tagessiege', d, false);
}

// Sonderdinge: alles, was man außer Gold und Bernstein sammelt – mit Vorrat, Zweck und Fundort
function showItems() {
  const d = el('div', 'vorrat');
  const row = (ico, name, count, text) => { const r = el('div', 'mile', `<span class="wb">${ico}</span><span class="what"><span>${name}</span><small>${text}</small></span><em class="zahl">${count}</em>`); d.append(r); return r; };
  if (profile.stash.length) {   // alte Truhen zuerst: das Einzige hier, was man gleich tun kann
    d.append(el('p', '', 'Truhen mit Wartezeit gibt es nicht mehr. Was du noch hattest, steht hier und lässt sich sofort öffnen.'));
    const grid = el('div', 'lagertruhen');
    profile.stash.forEach((c, i) => {
      const b = el('button', 'press', `<span class="chestIco ${c.k}"></span><b>${P.CHESTS[c.k].name}</b>`);
      b.setAttribute('aria-label', `${P.CHESTS[c.k].name} öffnen: ${chestText(c.k, c.a)}`);
      b.addEventListener('click', () => { const loot = P.openStash(profile, i); if (!loot) return; save(); sfx('click'); closeSheet(); sheetDismiss = null; lootSheet(P.CHESTS[c.k].name, loot, profile.stash.length ? `Noch ${profile.stash.length} im Truhenlager` : '', c.k); });
      grid.append(b);
    });
    d.append(grid);
  }
  d.append(el('h4', '', 'Joker'), el('p', 'small', 'Ein Joker ersetzt eine fehlende Karte beim Aufwerten. Einsetzen kannst du ihn im Blatt der Karte. Ist der Vorrat voll, wird aus neuen Jokern ein Kartenstapel.'));
  for (const r of P.RARITIES) if (r === 'gewoehnlich' || profile.jk[r] || Object.keys(profile.cards).some(id => P.rarity(id) === r)) row(`<span class="ico joker r-${r}"></span>`, P.JOKER_NAME[r], `${fmt(profile.jk[r])}<small>von ${fmt(P.jokerCap(profile, r))}</small>`, `Für jede ${r === 'held' ? 'Heldenkarte' : `${P.RARITY_NAME[r].toLowerCase()}e Karte`}`);
  d.append(el('h4', '', 'Runen und Helden'));
  const done = Object.keys(RUNES).filter(id => P.hasRune(profile, id)).length, shards = Object.keys(RUNES).reduce((s, id) => s + (profile.cards[id] && !P.hasRune(profile, id) ? profile.runes[id] || 0 : 0), 0);
  row('<span class="ico shard"></span>', 'Runenscherben', `${fmt(shards)}`, `${P.RUNE_SHARDS} davon erwecken die Runenform einer Karte. Das hast du bei ${done} von ${Object.keys(RUNES).length} geschafft.`);
  row('<span class="ico wild"></span>', 'Wanderscherben', `${profile.wild}<small>von ${P.WILD_CAP}</small>`, 'Passen auf jede Karte mit Runenform.');
  row('<span class="ico heldm"></span>', 'Heldenmünzen', `${profile.heroCoins}<small>von ${P.HERO_FORM_PRICE}</small>`, 'Schalten die Heldenform einer Karte frei.');
  d.append(el('h4', '', 'Anderes'));
  const active = Object.keys(profile.boosts).filter(id => P.boosted(profile, id, Date.now()));
  row('<span class="ico trank"></span>', 'Stärkungstränke', `${profile.potions}<small>von ${P.POTION_CAP}</small>`, `Heben eine Karte ${P.POTION_HOURS} Stunden auf die Stufe deines Bergfrieds.${active.length ? ` Gerade gestärkt: ${undListe(active.map(id => CARDS[id].name))}.` : ''}`);
  row('<span class="ico marke"></span>', 'Furtmarken', fmt(profile.season.marks), 'Aus Spielmodi und Bosskämpfen. Du tauschst sie im Laden auf dem Saisonmarkt.');
  d.append(el('p', 'small', 'All das findest du auf dem Runenpfad und dem Trophäenweg, in Schicksalstruhen ab vier Funken, für die Sammlungsstufe, bei Bossen und im Laden.'));
  simpleSheet('Vorrat', d, false);
}

function showQuests() {
  const body = el('div', 'auftraege'), all = profile.questBonus === profile.day, fertig = profile.quests.filter(q => q.claimed || q.have >= q.need).length;
  profile.quests.forEach((q, i) => {
    const d = P.QUESTS[q.id], done = q.have >= q.need;
    const row = el('div', `auftrag${q.claimed ? ' weg' : done ? ' da' : ''}`, `<span><b>${d.text(q.need)}</b>${q.claimed ? '<small>Erledigt und abgeholt</small>' : done ? '<small>Erledigt</small>' : `<small>${q.have} von ${q.need}</small>${strecke(q.have / q.need)}`}</span>`);
    const lohn = `<span class="ico coin"></span>${fmt(P.questGold(profile, q.id))}${d.gems ? `<span class="ico gem"></span>${d.gems}` : ''}`;
    if (done && !q.claimed) {
      const b = el('button', 'btn primary', lohn); b.setAttribute('aria-label', 'Belohnung abholen');
      b.addEventListener('click', () => {
        const r = P.claimQuest(profile, i);
        if (!r) return;
        save(); collectFx(b, { gold: r.gold, gems: r.gems, marks: r.marks });
        if (r.lucky) { closeSheet(); sheetDismiss = null; lootSheet('Schicksalstruhe', r.lucky, 'Alle drei Tagesaufgaben erledigt', 'los'); } else { showQuests(); render(); }
      });
      row.append(b);
    } else row.append(q.claimed ? el('span', 'ico haken') : el('em', '', lohn));
    body.append(row);
  });
  body.append(el('div', `auftrag bonus${all ? ' weg' : ''}`, `<span class="chestIco los f2"></span><span><b>${all ? 'Alle drei erledigt' : fertig < 3 ? `Für alle drei zusammen` : 'Alle drei erledigt'}</b><small>${all ? 'Die Schicksalstruhe hast du schon.' : `Eine Schicksalstruhe mit zwei Funken und ${P.MARKS.quests} Furtmarken`}</small></span>`));
  const d = el('div'), tage = el('button', 'textBtn', 'Tagessiege und Schicksalstruhen'); tage.addEventListener('click', () => { sfx('click'); showFate(); });   // auf kleinen iPhones fehlt die Truhenreihe im Heerlager, dies ist dort der einzige Weg
  d.append(body, el('p', 'small', `In ${untilMidnight()} kommen neue Aufgaben.`), tage);
  simpleSheet('Aufgaben für heute', d, false);
}

// Einweisung in fünf Schritten (einweisung.js); then: wohin es danach geht, sonst in den ersten Einsatz des Feldzugs
const einweisung = createEinweisung({ el, sfx, cardEl, profile: () => profile, save, openSheet, closeSheet, setDismiss: fn => { sheetDismiss = fn; }, ruhig: () => calm(), start: o => startBattle(o), einsatzOffen: () => !Feld.geschafft(profile.feld, '1-1') });
function showHelp(then) { einweisung(then); }

// ---- Reiter „Karten“ ---------------------------------------------------------------------------
let swap = null; // Karte aus der Sammlung, die gerade ins Deck getauscht wird
let cardView = 'werte'; // zuletzt gewählte Ansicht im Kartenblatt (Werte, Erklärung, Geschichte)
let filter = 'alle', sort = 'arena';
const ready = id => { if (!profile.cards[id]) return -1; const u = P.upgradeInfo(profile, id); return u.max ? 0 : u.can ? 3 : Math.min(1, profile.cards[id].n / u.copies) + (profile.cards[id].n >= u.copies ? 1 : 0); };   // 3 = sofort aufwertbar, 2 = Karten reichen, nur das Gold fehlt
const SORTS = { arena: ['Arena', null], bereit: ['Aufwertbar', (a, b) => ready(b) - ready(a)], selten: ['Seltenheit', (a, b) => RAR_ORDER[P.rarity(b)] - RAR_ORDER[P.rarity(a)]], kraft: ['Kraft', (a, b) => CARDS[a].cost - CARDS[b].cost], stufe: ['Stufe', (a, b) => (profile.cards[b] ? profile.cards[b].lvl : 0) - (profile.cards[a] ? profile.cards[a].lvl : 0)] };
const FILTERS = { alle: ['Alle', () => true], rune: ['Runenform', (c, id) => !!RUNES[id]], form: ['Heldenform', (c, id) => !!HERO_FORMS[id]], troop: ['Truppen', c => c.type === 'troop' && !c.hero], hero: ['Helden', c => !!c.hero], spell: ['Zauber', c => c.type === 'spell'], building: ['Gebäude', c => c.type === 'building'] };
function renderDeck() {
  const ups = P.upgradable(profile);
  $('#upBox').hidden = !ups.length;
  $('#upSum').textContent = ups.length > 1 ? `${ups.length} Karten` : '';
  $('#upRow').replaceChildren(...ups.map(id => {
    const b = el('button', 'upItem press');
    b.append(cardEl(id, { tag: 'div', rune: null }), el('em', '', `<span class="ico coin"></span>${fmt(P.upgradeInfo(profile, id).gold)}`));
    b.dataset.id = id; b.setAttribute('aria-label', `${CARDS[id].name} auf Stufe ${profile.cards[id].lvl + 1} aufwerten`);
    return b;
  }));
  // Feldherr über dem Deck: er zieht mit diesem Heer
  const H = FELDHERREN[profile.feld.held] || FELDHERREN[FELDHERR_IDS[0]];
  $('#fuehrer').innerHTML = `<span class="fh ${profile.feld.held}"></span><span><b>${H.name}</b><small><strong>${H.befehl}.</strong> ${H.text}</small></span><span class="ico pfeilR"></span>`;
  $('#fuehrer').setAttribute('aria-label', `${H.name} führt dein Heer. Antippen, um den Feldherrn zu wechseln`);
  // Vorrat: Wunschkarte, Joker und Sonderdinge, wartende Belohnungen der Kartenmeisterschaft
  const w = profile.wish && CARDS[profile.wish] ? profile.wish : '';
  $('#wishBtn').innerHTML = `${w ? `<img src="${artUrl(w)}" alt="">` : '<span class="ico star"></span>'}<span><b>Wunschkarte</b><small>${w ? `${CARDS[w].name} steckt in jeder Truhe` : 'Noch keine gewählt'}</small></span><span class="ico pfeilR"></span>`;
  $('#jokerNum').textContent = [`${fmt(P.jokerTotal(profile))} Joker`, ...(profile.wild ? [`${profile.wild} ${profile.wild === 1 ? 'Wanderscherbe' : 'Wanderscherben'}`] : []), ...(profile.potions ? [`${profile.potions} ${profile.potions === 1 ? 'Trank' : 'Tränke'}`] : [])].join(', ');
  const mast = P.masteryOpen(profile);
  $('#mastBtn').hidden = !mast.length;
  $('#mastInfo').textContent = `${mast.length} ${mast.length === 1 ? 'Belohnung wartet' : 'Belohnungen warten'}: ${fmt(mast.reduce((s, id) => s + P.masteryInfo(profile, id).next.gold, 0))} Gold`;
  const seg = $('#slotSeg');
  seg.replaceChildren(...Array.from({ length: P.DECK_SLOTS }, (_, i) => { const b = el('button', i === profile.slot ? 'on' : '', `${esc(profile.names[i])}<small>${dec(avgCost(profile.decks[i]).toFixed(1))} Kraft im Schnitt</small>`); b.dataset.slot = i; return b; }));   // das gewählte noch einmal antippen: umbenennen und kopieren
  $('#heer').classList.toggle('waehlt', !!swap);
  const hint = $('#swapHint');
  hint.hidden = !swap;
  if (swap) {
    const no = el('button', 'zurueck', '<span class="ico zu"></span>'); no.setAttribute('aria-label', 'Abbrechen');
    no.addEventListener('click', () => { sfx('click'); swap = null; renderDeck(); });
    hint.replaceChildren(cardEl(swap, { tag: 'div', rune: null, fx: '' }), el('span', '', `Welche Karte weicht für <b>${CARDS[swap].name}</b>?`), no);
  }
  const meter = id => { const c = profile.cards[id], u = P.upgradeInfo(profile, id); return u.max ? 0 : Math.max(0.001, c.n / u.copies); };
  const dg = $('#deckGrid'); dg.replaceChildren(); dg.classList.remove('calm'); $('#collGrid').classList.remove('calm');
  profile.deck.forEach((id, i) => {
    const sl = P.SPECIAL_SLOTS[i]; // die ersten drei Plätze: Runenplatz, Heldenplatz, freier Platz
    const open = !!sl && P.slotOpen(profile, i), form = open && P.formActive(profile, id), rune = open && !form && P.runeActive(profile, id), hero = open && !!CARDS[id].hero && sl.kind !== 'rune';
    const e = cardEl(id, { lvl: profile.cards[id].lvl, meter: meter(id), wish: profile.wish === id, fx: form ? 'form' : rune ? 'rune' : hero ? 'held' : '' });   // Glanz nur, wenn die Karte auf ihrem Platz so spielt
    if (swap) e.classList.add('pick');
    if (sl) {
      e.classList.add('dslot', `slot-${sl.kind}`); if (!open) e.classList.add('slot-closed'); if (form || rune || hero) e.classList.add('live');
      e.append(el('span', 'platz', !open ? `ab Arena ${sl.arena + 1}` : form || hero ? 'Als Held' : rune ? 'In Runenform' : sl.name));   // steht unter der Karte: was dieser Platz gerade bewirkt
    }
    if (P.hasRune(profile, id) && !P.runeActive(profile, id)) e.classList.add('rune-asleep'); // erweckt, aber nicht auf einem Runenplatz
    dg.append(e);
  });
  // Türme: die gewählte Art gilt für beide Außentürme; der Bergfried steigt mit den Kartenstufen
  { const t = P.towerInfo(profile); $('#towerInfo').textContent = `Bergfried Stufe ${t.lvl}`; $('#towerText').textContent = `Die gewählte Art steht auf beiden Seiten.${t.max ? '' : ` Der Bergfried steigt, sobald ${t.need} Karten Stufe ${t.at} haben, bisher sind es ${t.have}.`}`; }
  $('#towerGrid').replaceChildren(...TOWER_IDS.map(id => {
    if (!profile.cards[id]) return cardEl(id, { locked: P.unlockArena(id) });
    const e = cardEl(id, { lvl: profile.cards[id].lvl, meter: meter(id), wish: profile.wish === id });
    if (profile.towerSel === id) { e.classList.add('sel'); e.append(el('span', 'platz', 'Aufgestellt')); }
    return e;
  }));
  const chips = $('#filterChips');
  chips.replaceChildren(...Object.entries(FILTERS).map(([k, [label]]) => { const b = el('button', k === filter ? 'on' : '', label); b.dataset.f = k; return b; }));
  { const an = chips.querySelector('.on').getBoundingClientRect(), r = chips.getBoundingClientRect(); if (r.width && (an.left < r.left + 14 || an.right > r.right - 40)) chips.scrollLeft += an.left - r.left - r.width / 3; }   // die gewählte Marke bleibt im Blick
  $('#sortChips').replaceChildren(...Object.entries(SORTS).map(([k, [label]]) => { const b = el('button', k === sort ? 'on' : '', label); b.dataset.s = k; return b; }));
  const cg = $('#collGrid'); cg.replaceChildren();
  const all = P.ARENAS.flatMap(a => a.unlock).filter(id => CARDS[id].type !== 'tower' && !profile.deck.includes(id) && FILTERS[filter][1](CARDS[id], id));
  const own = all.filter(id => profile.cards[id]), rest = all.filter(id => !profile.cards[id]);   // eigene Karten zuerst
  if (SORTS[sort][1]) { own.sort(SORTS[sort][1]); rest.sort(SORTS[sort][1]); }
  for (const id of own) cg.append(cardEl(id, { lvl: profile.cards[id].lvl, meter: meter(id), wish: profile.wish === id }));
  if (!own.length) cg.append(el('p', 'empty', rest.length ? 'Aus dieser Auswahl hast du noch keine weitere Karte.' : 'Alle Karten dieser Auswahl stehen in deinem Deck.'));
  if (rest.length) cg.append(el('p', 'teiler', `<b>Noch nicht gefunden</b>${rest.length === 1 ? 'Eine Karte wartet' : `${rest.length} Karten warten`} in späteren Arenen.`));
  for (const id of rest) cg.append(cardEl(id, { locked: P.unlockArena(id) }));
  $('#collCount').textContent = `${Object.keys(profile.cards).filter(id => CARDS[id].type !== 'tower').length} von ${CARD_IDS.length} Karten`;
}
$('#upRow').addEventListener('click', e => { const b = e.target.closest('.upItem'); if (b) doUpgrade(b.dataset.id, false); });
$('#fuehrer').addEventListener('click', () => { sfx('click'); feldUi.wahl(() => { closeSheet(); sheetDismiss = null; renderDeck(); }); });
$('#deckBtn').addEventListener('click', () => { sfx('click'); deckTools(); });
// Was die ersten drei Plätze des Decks bewirken
$('#platzBtn').addEventListener('click', () => {
  sfx('click');
  const what = { rune: 'Hier spielt eine Karte ihre erwachte Runenform aus.', hero: 'Hier darf ein Held stehen. Eine Karte mit freigeschalteter Heldenform zieht hier als Held aus.', wild: 'Nimmt eins von beidem: eine Runenform oder einen Helden.' };
  const d = el('div', 'plaetze', P.SPECIAL_SLOTS.map((sl, i) => `<div class="pz ${sl.kind}${P.slotOpen(profile, i) ? '' : ' zu'}"><i>${i + 1}</i><span><b>${sl.name}</b><small>${what[sl.kind]}${P.slotOpen(profile, i) ? '' : ` Öffnet sich in Arena ${sl.arena + 1}.`}</small></span></div>`).join('')
    + '<div class="pz zeichen"><i class="ico held"></i><span><b>Krone am Rand</b><small>Die Karte hat eine Heldenform. Grau heißt: noch nicht freigeschaltet.</small></span></div><div class="pz zeichen"><i class="ico rune"></i><span><b>Rune am Rand</b><small>Die Karte hat eine Runenform. Der Stein färbt sich mit jeder Scherbe, bis die Form erwacht.</small></span></div><p class="small">Auf den übrigen Plätzen ruhen beide Formen, und Helden dürfen dort nicht stehen. Zum Umstellen eine Karte gedrückt halten und auf eine andere ziehen.</p>');
  simpleSheet('Die Plätze im Heer', d, false);
});
$('#wishBtn').addEventListener('click', () => {
  sfx('click');
  if (profile.wish) { showCard(profile.wish); return; }
  simpleSheet('Wunschkarte', el('p', '', 'Eine Karte, die du schneller aufwerten willst, steckt als Wunschkarte in <b>jeder Truhe</b> und bekommt dort den größten Stapel. Tippe unten in der Sammlung eine Karte an, dort steht unter „Werte“ die Taste „Wünschen“.'), false);
});
$('#jokerBtn').addEventListener('click', () => { sfx('click'); showItems(); });
$('#mastBtn').addEventListener('click', () => { // alle gemeisterten Schritte abholen (eine Karte kann mehrere haben)
  let gold = 0;
  for (const id of P.masteryOpen(profile)) for (let r; (r = P.claimMastery(profile, id));) gold += r.gold;
  if (!gold) return;
  save(); collectFx($('#mastBtn'), { gold }); render();
});
$('#slotSeg').addEventListener('click', e => { const b = e.target.closest('[data-slot]'), s = b && b.dataset.slot; if (s == null) return; sfx('tab'); if (Number(s) === profile.slot) { deckTools(); return; } swap = null; P.setSlot(profile, Number(s)); save(); renderDeck(); });
$('#filterChips').addEventListener('click', e => { const f = e.target.dataset.f; if (!f) return; sfx('click'); filter = f; renderDeck(); });
$('#sortChips').addEventListener('click', e => { const k = e.target.dataset.s; if (!k) return; sfx('click'); sort = k; renderDeck(); });
$('#deckGrid').addEventListener('click', e => {
  const c = e.target.closest('.card'); if (!c) return;
  sfx('click');
  if (swap) {
    const at = profile.deck.indexOf(c.dataset.id);
    if (!P.canPlace(profile, swap, at)) { // Helden stehen nur auf dem Heldenplatz und dem freien Platz
      const hp = P.heroPlaces(profile.arena);
      sfx('error'); flash(c);
      $('#swapHint > span').textContent = hp.length ? `Ein Held steht nur auf dem Heldenplatz${hp.length > 1 ? ' oder dem freien Platz' : ''}. Tippe die Karte dort an.` : `Der Heldenplatz öffnet sich in Arena ${P.SPECIAL_SLOTS[1].arena + 1}.`;
      return;
    }
    profile.deck[at] = swap; swap = null; save(); renderDeck(); return;
  }
  showCard(c.dataset.id);
});
$('#towerGrid').addEventListener('click', e => { const c = e.target.closest('.card'); if (!c) return; sfx('click'); swap = null; showCard(c.dataset.id); });
$('#collGrid').addEventListener('click', e => { const c = e.target.closest('.card'); if (!c) return; sfx('click'); swap = null; showCard(c.dataset.id); });

// ---- Ziehen und Ablegen im Reiter „Karten“ ----
// Karte gedrückt halten, bis sie sich hebt (mit der Maus: einfach ziehen), dann ablegen:
//   Sammlung → Deck-Karte: ersetzt sie · Deck-Karte → Deck-Karte: die beiden tauschen die Plätze · Deck-Karte → Karte der Sammlung: die kommt an ihren Platz
// Kurzes Tippen öffnet weiter die Karte, Wischen schiebt weiter die Liste – deshalb hebt der Finger die Karte erst nach kurzem Halten.
// Helden stehen nur auf dem Heldenplatz und dem freien Platz (P.canPlace); was nicht geht, wird beim Ziehen blass.
let dd = null, ddClick = 0;
const DD_HOLD = 230, DD_SLOP = 9;
const cardsScroll = $('#tabCards .scroll'), deckGrid = $('#deckGrid'), collGrid = $('#collGrid');
const gridOf = c => (c.parentNode === deckGrid ? 'deck' : c.parentNode === collGrid ? 'coll' : null);
// Was geschieht, wenn die gezogene Karte auf dieser landet? { at: Platz im Deck, id: Karte, die dorthin kommt, swap: die alte rückt an den Platz der gezogenen } – oder null
function ddPlan(d, target) {
  const tid = target.dataset.id, where = gridOf(target);
  if (!where || tid === d.id || !profile.cards[tid]) return null;
  const j = profile.deck.indexOf(d.id);
  if (where === 'deck') {
    const at = profile.deck.indexOf(tid); if (at < 0) return null;
    if (d.from === 'coll') return P.canPlace(profile, d.id, at) ? { at, id: d.id } : null;
    return P.canPlace(profile, d.id, at) && P.canPlace(profile, tid, j) ? { at, id: d.id, swap: true } : null;
  }
  return d.from === 'deck' && j >= 0 && P.canPlace(profile, tid, j) ? { at: j, id: tid } : null;   // Sammlung auf Sammlung: nichts
}
function ddDown(e) {
  if (dd || (e.pointerType === 'mouse' && e.button !== 0)) return;
  const card = e.target.closest('.card'); if (!card || !gridOf(card) || !profile.cards[card.dataset.id]) return;
  const d = dd = { pid: e.pointerId, id: card.dataset.id, from: gridOf(card), card, x: e.clientX, y: e.clientY, cx: e.clientX, cy: e.clientY, touch: e.pointerType !== 'mouse', live: false, moved: false, el: null, over: null, plan: null, miss: null, goal: null, timer: 0, raf: 0 };
  if (d.touch) d.timer = setTimeout(() => { if (dd === d) ddBegin(d); }, DD_HOLD);
}
function ddBegin(d) {
  d.live = true;
  if (swap) { swap = null; $('#swapHint').hidden = true; $('#heer').classList.remove('waehlt'); for (const c of deckGrid.children) c.classList.remove('pick'); }
  const f = d.card.cloneNode(true); f.classList.remove('pick', 'shake'); f.classList.add('float', 'lift');
  f.style.width = `${d.card.offsetWidth}px`; f.style.height = `${d.card.offsetHeight}px`;
  document.body.append(f); d.el = f;
  d.card.classList.add('dragSrc'); document.body.classList.add('ddLive');
  for (const c of deckGrid.children) if (c !== d.card) c.classList.add(ddPlan(d, c) ? 'dropOk' : 'dropNo');
  if (d.from === 'coll') { const top = deckGrid.getBoundingClientRect().top - cardsScroll.getBoundingClientRect().top; if (top < 8) d.goal = Math.max(0, cardsScroll.scrollTop + top - 70); }   // das Deck ist aus dem Bild: die Liste fährt von selbst hin, die Karte bleibt am Finger
  sfx('pop'); if (navigator.vibrate) navigator.vibrate(12);
  const step = () => { if (dd !== d) return; ddScroll(d); ddTrack(d); d.raf = requestAnimationFrame(step); };
  step();
}
// Am oberen und unteren Rand schiebt sich die Liste von selbst weiter – so kommt eine Karte von weit unten bis zum Deck
function ddScroll(d) {
  if (d.goal != null) {   // Fahrt zum Deck (ddBegin)
    const diff = d.goal - cardsScroll.scrollTop, was = cardsScroll.scrollTop;
    if (Math.abs(diff) < 2) { cardsScroll.scrollTop = d.goal; d.goal = null; return; }
    cardsScroll.scrollTop += Math.sign(diff) * Math.max(2, Math.abs(diff) * 0.22);
    if (cardsScroll.scrollTop === was) d.goal = null;   // weiter geht es nicht
    return;
  }
  const r = cardsScroll.getBoundingClientRect(), edge = 84, up = r.top + edge - d.cy, down = d.cy - (r.bottom - edge);
  if (up > 0) cardsScroll.scrollTop -= Math.min(20, 4 + up / 4); else if (down > 0) cardsScroll.scrollTop += Math.min(20, 4 + down / 4);
}
function ddTrack(d) {
  d.el.style.transform = `translate(${d.cx}px, ${d.cy}px) translate(-50%, -58%) scale(1.1) rotate(-4deg)`;
  const hit = document.elementFromPoint(d.cx, d.cy), card = hit && hit.closest ? hit.closest('#deckGrid .card, #collGrid .card') : null;
  const plan = card && card !== d.card ? ddPlan(d, card) : null, over = plan ? card : null;
  if (over !== d.over) { if (d.over) d.over.classList.remove('dropOn'); if (over) over.classList.add('dropOn'); d.over = over; }
  d.plan = plan; d.miss = card && card !== d.card && !plan && gridOf(card) === 'deck' ? card : null;
}
function ddEnd(e) {
  const d = dd; if (!d || (e && d.pid !== e.pointerId)) return;
  dd = null; clearTimeout(d.timer);
  if (!d.live) return;   // nur getippt oder gewischt
  cancelAnimationFrame(d.raf);
  const up = !!e && e.type === 'pointerup';
  if (up) { d.cx = e.clientX; d.cy = e.clientY; ddTrack(d); }
  ddClick = (e ? e.timeStamp : performance.now()) + 450;   // der Klick, den der Browser nach dem Loslassen schickt, gehört zum Ziehen
  document.body.classList.remove('ddLive');
  for (const c of [...deckGrid.children, ...collGrid.children]) c.classList.remove('dropOk', 'dropNo', 'dropOn', 'dragSrc');
  const plan = up ? d.plan : null;
  if (plan) {
    const old = profile.deck[plan.at];
    if (plan.swap) P.moveInDeck(profile, d.id, plan.at); else profile.deck[plan.at] = plan.id;
    save(); sfx('flip'); d.el.remove(); renderDeck();
    deckGrid.classList.add('calm'); collGrid.classList.add('calm');   // nur die beiden bewegten Karten springen auf, nicht das ganze Blatt
    for (const c of [...deckGrid.children, ...collGrid.children]) if (c.dataset.id === plan.id || c.dataset.id === old || c.dataset.id === d.id) c.classList.add('dropped');
    return;
  }
  if (up && !d.moved) { d.el.remove(); sfx('click'); showCard(d.id); return; }   // gehalten und losgelassen, ohne zu ziehen: wie ein Tippen
  if (up && d.miss) { sfx('error'); flash(d.miss); toast(P.heroPlaces(profile.arena).length ? 'Ein Held steht nur auf dem Heldenplatz oder dem freien Platz.' : `Der Heldenplatz öffnet sich in Arena ${P.SPECIAL_SLOTS[1].arena + 1}.`, 2200); }
  if (up && d.card.isConnected) {   // nichts getroffen: die Karte fliegt zurück
    const r = d.card.getBoundingClientRect(), f = d.el;
    d.card.classList.add('dragSrc');
    f.style.transition = 'transform .18s ease-out, opacity .18s'; f.style.transform = `translate(${r.left + r.width / 2}px, ${r.top + r.height / 2}px) translate(-50%, -50%)`; f.style.opacity = '.7';
    setTimeout(() => { f.remove(); d.card.classList.remove('dragSrc'); }, 190);
  } else d.el.remove();
}
deckGrid.addEventListener('pointerdown', ddDown); collGrid.addEventListener('pointerdown', ddDown);
window.addEventListener('pointermove', e => {
  const d = dd; if (!d || d.pid !== e.pointerId) return;
  d.cx = e.clientX; d.cy = e.clientY;
  const far = Math.hypot(d.cx - d.x, d.cy - d.y);
  if (d.live) { if (far > DD_SLOP) d.moved = true; return; }   // gezeichnet wird in der Schleife von ddBegin
  if (d.touch) { if (far > DD_SLOP) ddEnd(null); }   // der Finger schiebt die Liste
  else if (far > 6) { d.moved = true; ddBegin(d); }
});
window.addEventListener('pointerup', ddEnd); window.addEventListener('pointercancel', ddEnd);
cardsScroll.addEventListener('touchmove', e => { if (dd && dd.live && e.cancelable) e.preventDefault(); }, { passive: false });   // hängt eine Karte am Finger, schiebt er die Liste nicht
for (const g of [deckGrid, collGrid]) g.addEventListener('contextmenu', e => e.preventDefault());   // langes Drücken soll kein Menü öffnen
for (const n of [$('#tabCards'), overlay]) n.addEventListener('click', e => { if (e.timeStamp < ddClick) { e.stopPropagation(); e.preventDefault(); } }, true);   // auch im Kartenblatt, das beim Loslassen unter dem Finger aufgeht; die Zeit des Tippens zählt, nicht die der Ankunft

const SPEED_NAME = v => (v <= 1.0 ? 'Langsam' : v <= 1.4 ? 'Mittel' : v <= 2.0 ? 'Schnell' : 'Sehr schnell'); // 0,9 · 1,2 · 1,8 · 2,4 Felder je Sekunde
const SPAWN_NAME = new Proxy({ wicht: ['Goblin', 'Goblins'] }, { get: (t, k) => t[k] || UNIT_NAMES[k] || [k, k] }); // Kurzformen für die Wertetabelle
function statRows(id, lvl) {
  const c = CARDS[id], m = sim.cardMult(lvl), up = lvl < P.MAX_LEVEL ? sim.cardMult(lvl + 1) : 0;
  const rows = [];
  const scaled = (label, base) => rows.push([label, fmt(Math.round(base * m)), up ? `+${fmt(Math.round(base * up) - Math.round(base * m))}` : '']);
  if (c.type === 'tower') { // Türme haben eigene Reihen für Leben und Schaden (sim.js: T_HP, T_DMG)
    const u = UNITS[c.unit], next = lvl < P.MAX_LEVEL;
    const grow = (label, base, f) => rows.push([label, fmt(Math.round(base * f(lvl))), next ? `+${fmt(Math.round(base * f(lvl + 1)) - Math.round(base * f(lvl)))}` : '']);
    const hp = l => sim.towerMult(l), dm = l => sim.towerDmg(l);
    grow('Leben', u.hp, hp); grow('Schaden', u.dmg, dm);
    rows.push(['Schlagtempo', `${dec(u.atk)} s`, '']); grow('Schaden je Sekunde', u.dmg / u.atk, dm);
    if (u.ammo) { rows.push(['Klingenvorrat', `${u.ammo.max}, neu alle ${dec(u.ammo.reload)} s`, '']); rows.push(['Wenn leer', `ein Wurf alle ${dec(u.ammo.reload + u.atk)} s`, '']); }
    if (u.bless) { rows.push(['Segen', `alle ${u.bless.every}–38 s`, '']); rows.push(['Wirkung', 'zäheste Truppe +1 Stufe', '']); }
    rows.push(['Reichweite', `${dec(u.range)} Felder`, '']); rows.push(['Ziele', 'Luft und Boden', '']);
    return rows;
  }
  if (c.type === 'spell') {
    if (c.dmg) { scaled(c.strikes ? 'Schaden je Blitz' : c.waves ? 'Schaden je Welle' : 'Schaden', c.dmg); scaled(c.waves ? 'Turmschaden je Welle' : 'Turmschaden', c.dmg * (c.towerF ?? TOWER_SPELL_FACTOR)); }
    if (c.waves) rows.push(['Wellen', `${c.waves.n} kurz nacheinander`, '']);
    if (c.vines) { scaled('Schaden je Schub', c.vines.dmg); scaled('Turmschaden je Schub', c.vines.dmg * (c.towerF ?? TOWER_SPELL_FACTOR)); rows.push(['Schübe', String(c.vines.hits), '']); rows.push(['Hält fest', `die ${c.vines.n} zähesten Ziele, ${dec(c.vines.dur)} s`, '']); rows.push(['Flieger', 'holt sie auf den Boden', '']); }
    if (c.strikes) rows.push(['Blitze', `${c.strikes} – auf die zähesten Ziele`, '']);
    if (c.heal) { scaled('Heilung je Schlag', c.heal); rows.push(['Dauer', `${c.dur} s`, '']); }
    if (c.mirror) { rows.push(['Wiederholt', 'deine letzte Karte', '']); rows.push(['Kosten', 'ihre Kraft + 1', '']); rows.push(['Stufe der Wiederholung', String(lvl + 1), lvl < P.MAX_LEVEL ? '+1' : '']); rows.push(['Nicht möglich', 'Helden', '']); return rows; }
    if (c.dot) { scaled('Schaden je Sekunde', c.dot / c.tick); if (c.buildF) scaled('Gebäudeschaden je Sek.', c.dot / c.tick * c.buildF); if (!c.pull) scaled('Turmschaden je Sek.', c.dot / c.tick * (c.towerF || TOWER_SPELL_FACTOR)); rows.push(['Dauer', `${c.dur} s`, '']); }
    if (c.ground) rows.push(['Trifft', 'nur am Boden', '']);
    if (c.slow) rows.push(['Bremst', `${c.dot ? 'solange es bebt' : `${dec(c.slow)} s`}, −30 %`, '']);
    if (c.snare) rows.push(['Bremst das Laufen', `−${Math.round((1 - c.snare) * 100)} %`, '']);
    if (c.amp) rows.push(['Gegner nehmen', `+${Math.round((c.amp - 1) * 100)} % Schaden`, '']);
    if (c.curse) rows.push(['Gefallene werden', SPAWN_NAME[c.curse][1], '']);
    if (c.clone) { rows.push(['Verdoppelt', 'eigene Truppen im Kreis', '']); rows.push(['Abbild', '1 Leben, voller Schaden', '']); }
    if (c.pulses) { scaled('Stoß bei 1 Gegner', c.pulses.dmg[0]); scaled('bei 2 bis 4', c.pulses.dmg[1]); scaled('ab 5', c.pulses.dmg[2]); rows.push(['Stöße', `${c.pulses.n}, alle ${dec(c.pulses.every)} s`, '']); }
    if (c.summonOver) { rows.push(['Bringt', `${c.summonOver.count} ${SPAWN_NAME[c.summonOver.unit][1]}`, '']); rows.push(['Takt', `alle ${dec(c.summonOver.every)} s einer`, '']); scaled(`${SPAWN_NAME[c.summonOver.unit][0]}: Schaden`, UNITS[c.summonOver.unit].dmg); scaled(`${SPAWN_NAME[c.summonOver.unit][0]}: Leben`, UNITS[c.summonOver.unit].hp); }
    if (c.rollSpawn) { rows.push(['Bringt', `${c.rollSpawn.count} ${SPAWN_NAME[c.rollSpawn.unit][0]}`, '']); scaled(`${SPAWN_NAME[c.rollSpawn.unit][0]}: Leben`, UNITS[c.rollSpawn.unit].hp); }
    if (c.ownSide) rows.push(['Wirken', 'nur auf eigener Seite', '']);
    if (c.root) rows.push(['Hält fest', `${dec(c.root)} s`, '']);
    if (c.freeze) rows.push(['Friert ein', `${dec(c.freeze)} s, auch Türme`, '']);
    if (c.stun) rows.push(['Betäubt', `${dec(c.stun)} s`, '']);
    if (c.haste) rows.push(['Treibt an', c.linger ? `${dec(c.haste)} s im Kreis, +30 %` : `${c.haste} s, +30 %`, '']);
    if (c.linger) rows.push(['Wirkt nach', `${dec(c.linger)} s, auch Gebäude und Türme`, '']);
    if (c.summon) { const sn = SPAWN_NAME[c.summon.unit]; rows.push(['Bringt', `${c.summon.count} ${sn[c.summon.count > 1 ? 1 : 0]}`, '']); scaled(`${sn[0]}: Schaden`, UNITS[c.summon.unit].dmg); scaled(`${sn[0]}: Leben`, UNITS[c.summon.unit].hp); }
    if (c.roll) { rows.push(['Rollt', `${c.roll.len} Felder weit`, '']); rows.push(['Breite', `${dec(c.roll.w)} Felder`, '']); }
    if (c.knock) rows.push(['Rückstoß', `${dec(c.knock)} Felder${c.knockOut ? ' von der Mitte weg' : ''}`, '']);
    if (c.pull) rows.push(['Zieht', 'Truppen zur Mitte', '']);
    if (!c.roll && c.radius) rows.push(['Radius', `${dec(c.radius)} Felder`, '']);
    if (c.fly) rows.push(['Fliegt vom Bergfried', `${dec(c.fly)} Felder je Sekunde`, '']);
    return rows;
  }
  const u = UNITS[c.unit], s = u.spawn ? UNITS[u.spawn.unit] : null;
  scaled('Leben', u.hp);
  if (u.shield) scaled('Schild', u.shield);
  if (u.ramp) { rows.push([u.rampMelee ? 'Schaden je Sek.' : 'Brennstrahl je Sek.', `${fmt(u.dmg / u.atk * m)} – ${fmt(u.dmg * u.ramp.at(-1)[1] / u.atk * m)}`, '']); rows.push(['Volle Hitze nach', `${u.ramp.at(-1)[0]} s am selben Ziel`, '']); }
  else if (u.scatter) { scaled('Schaden je Splitter', u.dmg); rows.push(['Splitter', `${u.scatter.n} im Fächer`, '']); rows.push(['Schlagtempo', `${dec(u.atk)} s`, '']); }
  else if (u.dmg) { scaled(u.splash || u.line || u.burst ? 'Flächenschaden' : 'Schaden', u.dmg); rows.push(['Schlagtempo', `${dec(u.atk)} s`, '']); }
  if (c.mix) for (const [bu, bk] of c.mix.slice(1)) { const b = UNITS[bu], sn = SPAWN_NAME[bu][0]; scaled(`${sn}: Leben`, b.hp); scaled(`${sn}: Schaden`, b.dmg); rows.push([`${sn}: Reichweite`, `${dec(b.range)} Felder`, '']); }
  if (u.melee) { scaled('Stich aus der Nähe', u.melee.dmg); rows.push(['· gegen Bodenziele', `näher als ${dec(u.melee.range)} Felder`, '']); }
  if (u.deployHeal) scaled('Heilt bei der Landung', u.deployHeal.amt);
  if (u.chain) rows.push(['Springt über', `auf ${u.chain.n - 1} weitere Ziele`, '']);
  if (u.line && u.line.back) rows.push(['Kehrt zurück', 'trifft zweimal', '']);
  if (u.burst) rows.push(['Streut', `${dec(u.burst.len)} Felder hinter das Ziel`, '']);
  if (u.recoil) rows.push(['Rückstoß', `wirft ihn ${dec(u.recoil)} Felder zurück`, '']);
  if (u.combo) scaled(`Jeder ${u.combo.every}. Schlag`, u.dmg * u.combo.f);
  if (u.frenzy && u.frenzy.reset) rows.push(['Wird schneller', `bis ${dec(u.atk * Math.pow(u.frenzy.f, u.frenzy.max))} s`, '']);
  if (u.stunArea) rows.push(['Vereist', `${dec(u.stunArea)} s, alles ringsum`, '']);
  if (u.healBurst) scaled('Heilt ringsum', u.healBurst.amt);
  if (u.second) { scaled(u.second.count > 1 ? 'Besatzung: Schaden' : 'Zweitangriff', u.second.dmg); rows.push(['· Takt und Weite', `${dec(u.second.atk)} s, ${u.second.minRange ? `${dec(u.second.minRange)}–` : ''}${dec(u.second.range)} Felder`, '']); if (u.second.root) rows.push(['· hält fest', `${dec(u.second.root)} s`, '']); }
  if (u.reflect) { scaled('Rückschlag', u.reflect.dmg); rows.push(['· trifft Angreifer', `bis ${dec(u.reflect.r)} Felder, ${dec(u.reflect.stun)} s betäubt`, '']); }
  if (u.enchant) { scaled('Zeichen: Zusatzschaden', u.enchant.bonus); rows.push(['· zeichnet', `${u.enchant.count} Verbündete, jeder ${u.enchant.every}. Treffer`, '']); }
  if (u.hook) rows.push(['Haken', `${dec(u.hook.min)}–${u.hook.max} Felder`, '']);
  if (u.curse) rows.push(['Fluch', `${dec(u.curse.dur)} s, wird ${SPAWN_NAME[u.curse.unit][0]}`, '']);
  if (u.morph) rows.push(['Bei halbem Leben', UNITS[u.morph.unit].building ? `wird Gebäude (${UNITS[u.morph.unit].life} s)` : 'zündet sich und rennt los', '']);
  if (u.morph && !UNITS[u.morph.unit].building) scaled('Sprengschaden', UNITS[u.morph.unit].dmg);
  if (u.bounty) rows.push(['Schenkt dem Gegner', 'bis zu 4 Kraft', '']);
  if (u.burrow) rows.push(['Besonderheit', 'vergraben unangreifbar', '']);
  if (u.dashGuard) rows.push(['Im Sprung', 'unverwundbar', '']);
  if (c.spread) rows.push(['Aufstellung', `Reihe über ${c.spread} Felder`, '']);
  if (u.towerDmg) scaled('Turmschaden', u.dmg * u.towerDmg);
  if (s) { if (!u.dmg) scaled(`${SPAWN_NAME[u.spawn.unit][0]}: Schaden`, s.dmg); rows.push(['Bringt hervor', `${u.spawn.count > 1 ? `${u.spawn.count} ${SPAWN_NAME[u.spawn.unit][1]}` : `1 ${SPAWN_NAME[u.spawn.unit][0]}`} alle ${dec(u.spawn.every)} s`, '']); }
  if (u.kraft) rows.push(['Liefert', `1 Kraft alle ${dec(u.kraft.every)} s`, '']);
  if (u.spin) rows.push(['Trifft', 'alles ringsum', '']);
  if (u.line) rows.push(['Trifft', 'alles auf seiner Bahn', '']);
  if (u.multi) rows.push(['Ziele zugleich', String(u.multi), '']);
  if (u.knock) rows.push(['Rückstoß', `${dec(u.knock)} Felder`, '']);
  if (u.stunHit) rows.push(['Betäubt', `${dec(u.stunHit)} s je Treffer`, '']);
  if (u.kamikaze) rows.push(['Besonderheit', 'zerplatzt beim Angriff', '']);
  if (u.stealth) rows.push(['Besonderheit', 'unsichtbar bis zum Angriff', '']);
  if (u.slow) rows.push(['Bremst', `${dec(u.slow)} s, −30 %`, '']);
  if (u.charge) rows.push(['Ansturm', 'doppeltes Tempo, doppelter Stoß', '']);
  if (u.leap) rows.push(['Sprung', `${dec(u.leap.min)}–${u.leap.max} Felder, doppelter Schaden`, '']);
  if (u.deployDmg) scaled('Schaden bei Landung', u.deployDmg.dmg);
  if (u.healHit) scaled('Heilt je Schlag', u.healHit.amt);
  if (u.load) rows.push(['Erste Ladung', `${u.load} s`, '']);
  if (u.deathDmg) { scaled('Schaden beim Tod', u.deathDmg.dmg); if (u.deathDmg.delay) rows.push(['Lunte', `${u.deathDmg.delay} s`, '']); if (u.deathDmg.slow) rows.push(['Bremst beim Tod', `${dec(u.deathDmg.slow)} s`, '']); }
  if (u.deathSpawn) rows.push([UNITS[u.deathSpawn.unit].targets === 'buildings' ? 'Zerbricht in' : UNITS[u.deathSpawn.unit].hatch ? 'Hinterlässt' : 'Beim Tod', `${u.deathSpawn.count} ${SPAWN_NAME[u.deathSpawn.unit][u.deathSpawn.count > 1 ? 1 : 0]}`, '']);
  if (u.deathZone) rows.push(['Beim Tod', CARDS[u.deathZone].name, '']);
  if (u.life) rows.push(['Lebensdauer', `${u.life} s`, '']);
  if (u.speed) rows.push(['Tempo', SPEED_NAME(u.speed), '']);
  if (u.dmg) rows.push(['Reichweite', u.range >= 2 ? `${u.minRange ? `${dec(u.minRange)}–` : ''}${dec(u.range)} Felder` : 'Nahkampf', '']);
  if (u.dmg) rows.push(['Ziele', u.targets === 'buildings' ? 'Gebäude' : u.hitsAir ? 'Luft und Boden' : 'Boden', '']);
  if (c.mix) rows.push(['Anzahl', c.mix.map(([, k]) => k).join(' + '), '']);
  else if (c.count > 1) rows.push(['Anzahl', `× ${c.count}`, '']);
  if (u.air) rows.push(['Bewegung', 'Fliegt', '']);
  if (u.ford) rows.push(['Bewegung', 'springt über den Fluss', '']);
  if (c.anywhere) rows.push(['Aufstellen', 'überall auf dem Feld', '']);
  return rows;
}

// Waffe und Rüstung (taktik.js) in Worten: wogegen die Truppe stark ist und was sie fürchten muss
const GEGEN = { leicht: 'leichte Rüstung', schwer: 'schwere Rüstung', knochen: 'Knochen', stein: 'Stein', geist: 'Geister' };
const RUEST_NAME = { leicht: 'Leichte Rüstung', schwer: 'Schwere Rüstung', knochen: 'Knochen', stein: 'Stein', geist: 'Geist' };
const HIEB = { klinge: ['Klingen', 'Klingen treffen'], stich: ['Stichen', 'Stiche treffen'], wucht: ['Wucht', 'Wucht trifft'], magie: ['Magie', 'Magie trifft'] };
const waffenSatz = w => `Stark gegen ${WAFFEN[w].gut.map(r => GEGEN[r]).join(' und ')}, schwach gegen ${WAFFEN[w].schlecht.map(r => GEGEN[r]).join(' und ')}.`;
const ruestSatz = r => {
  const haelt = Object.keys(WAFFEN).filter(w => WAFFEN[w].schlecht.includes(r)), bricht = Object.keys(WAFFEN).filter(w => WAFFEN[w].gut.includes(r));
  return `${haelt.length ? `Hält ${haelt.map(w => HIEB[w][0]).join(' und ')} stand. ` : ''}${bricht.map(w => HIEB[w][1]).join(' und ')} hart.`;
};
function wehrBox(id) {
  const c = CARDS[id]; if (c.type !== 'troop' && c.type !== 'building') return null;
  const ein = c.mix ? c.mix.map(m => m[0]) : [c.unit], u = UNITS[ein[0]], w = waffeVon(ein[0]), r = ruestungVon(ein[0]);
  const teil = (ico, name, text) => `<div><span class="ico ${ico}"></span><b>${name}</b><small>${text}</small></div>`;
  const box = el('div', 'wehr', (w ? teil(w, WAFFEN[w].name, waffenSatz(w)) : '') + (r ? teil(r, RUEST_NAME[r], ruestSatz(r)) : teil('gebaeude', 'Gemäuer', 'Jede Waffe trifft es gleich.')));
  const da = new Set([`${w}/${r}`]);   // weitere Truppen der Karte nur, wenn sie anders gerüstet sind
  for (const x of [...ein.slice(1), u.spawn && u.spawn.unit, u.deathSpawn && u.deathSpawn.unit]) {
    if (!x || !UNITS[x].dmg) continue;
    const xw = waffeVon(x), xr = ruestungVon(x), k = `${xw}/${xr}`; if (!xr || da.has(k)) continue; da.add(k);
    box.append(el('p', '', `<b>${SPAWN_NAME[x][1]}</b><span class="ico ${xw}"></span>${WAFFEN[xw].name}<span class="ico ${xr}"></span>${RUEST_NAME[xr]}`));
  }
  return box;
}

// Kartenvorschau (vorschau.js): entsteht beim ersten Kartenblatt; sie benutzt den Kampf-Zeichner, solange kein Kampf läuft
let preview = null;
const cardPreview = () => preview || (preview = createPreview({ renderer, restore: layout, arena: () => profile.arena, calm }));
// Das Kartenblatt: oben das Gemälde, dann Waffe und Rüstung, darunter Werte, Vorschau, Formen und Geschichte. Der Fuß mit dem Aufwerten bleibt immer in Reichweite.
function showCard(id) {
  const c = CARDS[id], own = profile.cards[id], lvl = own ? own.lvl : 1, rar = P.rarity(id), tower = c.type === 'tower';
  const d = el('div', `kblatt r-${rar}`), role = c.role.split(' · ').join(', ');
  d.append(el('div', 'bZu', `<div><b>${c.name}</b><button class="kreuz press" aria-label="Schließen"><span class="ico zu"></span></button></div>`));
  d.querySelector('.kreuz').addEventListener('click', () => { sfx('click'); closeSheet(); sheetDismiss = null; });
  d.append(el('div', 'bBild', `<img src="${artUrl(id)}" alt="">${tower ? '' : `<span class="kosten" aria-label="Kosten">${c.mirror ? '+1' : c.cost}</span>`}<div class="bName"><span><h3>${c.name}</h3><p><b>${rar === 'held' ? role : P.RARITY_NAME[rar]}</b>${rar === 'held' ? '' : role}</p></span>${own ? `<span class="stufe"><small>Stufe</small>${lvl}</span>` : ''}</div>`));
  const im = d.querySelector('.bBild img'); im.onerror = () => im.remove();
  const inn = el('div', 'bInnen', `<p class="bText">${c.desc}</p>`); d.append(inn);
  const wehr = wehrBox(id); if (wehr) inn.append(wehr);

  // Ansichten: Werte, im Kampf (laufende Vorschau und genaue Erklärung), Formen, Geschichte
  const views = [['werte', 'Werte'], ['kampf', 'Im Kampf'], ...(RUNES[id] || HERO_FORMS[id] || c.hero ? [['formen', c.hero ? 'Fähigkeit' : 'Formen']] : []), ['story', 'Geschichte']];
  const view = views.some(v => v[0] === cardView) ? cardView : 'werte', seg = el('div', 'seg'), panes = { werte: el('div', 'pane'), kampf: el('div', 'pane how'), formen: el('div', 'pane'), story: el('div', 'pane story') };
  let pv = null;
  const pick = v => { for (const b of seg.children) b.classList.toggle('on', b.dataset.view === v); for (const [k, pn] of Object.entries(panes)) pn.hidden = k !== v; if (v === 'kampf' && !pv && (pv = cardPreview().mount(id, { lvl }))) panes.kampf.prepend(pv); };   // die Vorschau lädt erst, wenn man sie sehen will
  for (const [k, label] of views) { const b = el('button', '', label); b.dataset.view = k; seg.append(b); }
  seg.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; sfx('click'); cardView = b.dataset.view; pick(cardView); const zuTief = seg.getBoundingClientRect().top - sheet.getBoundingClientRect().top - 66; if (zuTief > 90) sheet.scrollBy({ top: zuTief, behavior: calm() ? 'auto' : 'smooth' }); });   // die gewählte Ansicht soll nicht unter dem Fuß verschwinden
  inn.append(seg, ...views.map(([k]) => panes[k]));

  // Werte: die drei wichtigsten groß, der Rest als Liste; in Moosgrün der Zuwachs der nächsten Stufe. Werte einer zweiten Einheit („Speerwerfer: …“) stehen als eigene Gruppe darunter
  const rows = statRows(id, lvl), nextRows = own && lvl < P.MAX_LEVEL ? statRows(id, lvl + 1) : null;
  const KINDS = [[/Leben|Schild|Heil/, 'leben'], [/Schaden|Stich|Stoß|Blitz|schlag$/i, 'schaden'], [/tempo|Takt|schneller/i, 'takt'], [/Reichweite|Radius|Weite|Rollt|Breite|Fliegt/, 'weite'], [/Ziele|Trifft|Anzahl|Bringt/, 'ziel'], [/Tempo/, 'lauf']];
  const plusOf = ([k, v, plus], i) => { const nv = nextRows && nextRows[i] && nextRows[i][0] === k ? nextRows[i][1] : v; return nv === v ? '' : plus || nv; };
  const line = (r, i, label) => { const p = plusOf(r, i), sub = label.startsWith('· '); return `<div class="wert${sub ? ' unter' : ''}"><span>${sub ? label.slice(2) : label}</span><b>${String(r[1]).replace(/^1 Felder/, '1 Feld')}${p ? `<em>${p}</em>` : ''}</b></div>`; };
  const big = [], rest = [], groups = new Map();
  rows.forEach((r, i) => {
    const m = /^([^:·]{3,24}): (.+)$/.exec(r[0]);
    if (m) { if (!groups.has(m[1])) groups.set(m[1], []); groups.get(m[1]).push(line(r, i, m[2])); }
    else if (i === big.length && i < 3 && String(r[1]).length < 8) { const p = plusOf(r, i), kind = (KINDS.find(([re]) => re.test(r[0])) || [0, ''])[1]; big.push(`<div>${kind ? `<span class="ico ${kind}"></span>` : ''}<b>${r[1]}</b><small>${r[0]}</small>${p ? `<em>${p}</em>` : ''}</div>`); }
    else rest.push(line(r, i, r[0]));
  });
  panes.werte.append(el('div', 'werte', (big.length ? `<div class="gross">${big.join('')}</div>` : '') + rest.join('') + [...groups].map(([name, l]) => `<h5>${name}</h5>${l.join('')}`).join('') + (nextRows ? `<p class="zuwachs"><i></i>Zuwachs auf Stufe ${lvl + 1}</p>` : '')));

  // Formen: Fähigkeit eines Helden, Runenform, Heldenform; steht die Karte im Deck, rückt sie von hier auf den passenden Platz
  const ruecken = (box, plaetze) => {
    const at = profile.deck.indexOf(id); if (!own || at < 0) return;
    for (const i of plaetze) {
      if (i === at || !P.canPlace(profile, profile.deck[i], at)) continue;
      const b = el('button', 'btn', `Auf den ${P.SPECIAL_SLOTS[i].name.replace('Freier Platz', 'freien Platz')} stellen`);
      b.addEventListener('click', () => { if (P.moveInDeck(profile, id, i)) { sfx('deploy'); save(); render(); showCard(id); } });
      box.append(b);
    }
  };
  if (c.hero) { panes.formen.append(el('div', 'form held an', `<h4><span class="ico held"></span>${c.ability.name}</h4><p class="lage">Kostet ${c.ability.cost} Kraft, ${c.ability.once ? 'einmal je Einsatz' : `alle ${c.ability.cd} s bereit`}.</p><p>${c.ability.desc}</p>`)); ruecken(panes.formen.lastChild, P.heroPlaces(profile.arena)); }
  if (RUNES[id]) {
    const R = RUNES[id], ri = own ? P.runeInfo(profile, id) : { have: 0, need: P.RUNE_SHARDS, done: false }, spielt = own && P.runeActive(profile, id);
    const rb = el('div', `form rune${ri.done ? ' an' : ''}`, `<h4><span class="ico rune"></span>Runenform</h4><p class="lage">${ri.done ? spielt ? 'Erwacht. Sie spielt in deinem Deck mit.' : 'Erwacht. Sie spielt nur auf dem Runenplatz oder dem freien Platz.' : 'Schläft noch.'} Jede ${R.cycles + 1}. Karte erscheint in dieser Form.</p><p>${R.desc}</p>`);
    if (!ri.done) {
      rb.append(el('div', 'scherben', `${Array.from({ length: ri.need }, (_, k) => `<i class="${k < ri.have ? 'on' : ''}"></i>`).join('')}<span>${ri.have} von ${ri.need} Scherben</span>`));
      if (own) {
        const wb = el('button', 'btn rune', `<span class="ico wild"></span>Wanderscherbe einsetzen<small>${profile.wild} übrig</small>`);
        wb.disabled = profile.wild < 1;
        wb.addEventListener('click', () => {
          if (!P.useWild(profile, id)) { sfx('error'); return; }
          save(); sfx('rune'); render();
          if (P.hasRune(profile, id)) playRune(id, () => showCard(id)); else showCard(id);
        });
        rb.append(wb, el('p', 'small', `Scherben liegen in Runenkisten, auf dem Runenpfad, in Truhen mit fünf Funken, im Modus des Tages und auf Stufe ${P.runeLevel(id)} dieser Karte. Wanderscherben bringen beide Wege, Truhen mit vier Funken, Bosse und der Laden.`));
      }
    }
    if (!c.hero && !(own && P.runeActive(profile, id))) ruecken(rb, P.runePlaces(profile.arena));
    panes.formen.append(rb);
  }
  if (HERO_FORMS[id]) {
    const F = HERO_FORMS[id].ability, fi = own ? P.formInfo(profile, id) : { done: false, price: P.HERO_FORM_PRICE, can: false };
    const state = fi.done ? (P.formActive(profile, id) ? 'Freigeschaltet. Sie zieht in deinem Deck als Held aus.' : 'Freigeschaltet. Sie spielt nur auf dem Heldenplatz oder dem freien Platz.') : 'Noch nicht freigeschaltet.';
    const hb = el('div', `form held${fi.done ? ' an' : ''}`, `<h4><span class="ico held"></span>Heldenform: ${F.name}</h4><p class="lage">${state} Kostet ${F.cost} Kraft, einmal je Einsatz.</p><p>${F.desc}</p>`);
    if (!fi.done && own) {
      const b = el('button', 'btn', `<span class="ico heldm"></span>Freischalten für ${fi.price}<small>du hast ${profile.heroCoins}</small>`);
      b.disabled = !fi.can;
      b.addEventListener('click', () => { if (!P.buyForm(profile, id)) { sfx('error'); return; } save(); sfx('rune'); render(); showCard(id); });
      hb.append(b, el('p', 'small', 'Heldenmünzen liegen auf beiden Spuren des Runenpfads und im Saisonmarkt.'));
    }
    if (fi.done && !P.formActive(profile, id)) ruecken(hb, P.heroPlaces(profile.arena));
    panes.formen.append(hb);
  }

  // Im Kampf: genaue Erklärung, dazu die Regel für Waffe und Rüstung · Geschichte auf Pergament
  const pro = Math.round((WAFFE_GUT - 1) * 100), contra = Math.round((1 - WAFFE_SCHLECHT) * 100);
  panes.kampf.append(el('ul', '', [...explain(id, lvl).map(esc), ...(wehr ? [`Passt die Waffe zur Rüstung des Ziels, zählt der Treffer ${pro} % mehr, passt sie schlecht, ${contra} % weniger.`] : c.type === 'spell' && (c.dmg || c.dot) ? ['Zauber treffen jede Rüstung gleich.'] : [])].map(t => `<li>${t}</li>`).join('')), el('p', 'small', `Alle Zahlen gelten für Stufe ${lvl}.`));
  panes.story.append(el('p', '', esc(STORY[id] || '')));

  if (own && !tower) {
    // Kartenmeisterschaft: drei Schritte für oft gespielte Karten, jeder bringt Gold
    const zeilen = el('div', 'bestand'), zeile = (ico, name, text, btn, hell) => { const z = el('div', hell ? 'hell' : '', `<span class="ico ${ico}"></span><span><b>${name}</b><small>${text}</small></span>`); if (btn) z.append(btn); zeilen.append(z); return z; };
    const m = P.masteryInfo(profile, id); let mb = null;
    if (m.can) { mb = el('button', 'btn primary', `${fmt(m.next.gold)}<span class="ico coin"></span>`); mb.setAttribute('aria-label', `${m.next.gold} Gold abholen`); mb.addEventListener('click', () => { const r = P.claimMastery(profile, id); if (!r) return; save(); collectFx(mb, r); render(); showCard(id); }); }
    zeile('rang', `Bewährung ${m.step} von ${P.MASTERY.length}`, m.next ? `${fmt(Math.min(m.played, m.next.need))} von ${m.next.need}-mal ausgespielt${m.can ? '' : `, bringt ${fmt(m.next.gold)} Gold`}` : `Bewährt, ${fmt(m.played)}-mal ausgespielt`, mb, m.can);
    // Stärkungstrank: drei Stunden lang zählt die Karte im Kampf mit der Stufe des Bergfrieds
    const now = Date.now(), on = P.boosted(profile, id, now), tl = P.towerLevel(profile);
    if (on || profile.potions > 0) {
      let b = null;
      if (!on && tl > lvl) { b = el('button', 'btn', `Einsetzen<small>${profile.potions} übrig</small>`); b.addEventListener('click', () => { if (!P.usePotion(profile, id, Date.now())) { sfx('error'); return; } save(); sfx('rune'); render(); showCard(id); }); }
      zeile('trank', 'Stärkungstrank', on ? `Kämpft noch ${Math.max(1, Math.ceil((profile.boosts[id] - now) / 60000))} Minuten auf Stufe ${P.boostLevel(profile, id, now)}` : tl > lvl ? `${P.POTION_HOURS} Stunden lang Stufe ${tl}, wie dein Bergfried` : `Wirkt erst, wenn dein Bergfried (Stufe ${tl}) über der Karte liegt`, b, on);
    }
    if (!P.upgradeInfo(profile, id).max) {
      const wished = profile.wish === id, b = el('button', 'btn', wished ? 'Aufheben' : 'Wünschen');
      b.setAttribute('aria-label', wished ? 'Wunschkarte aufheben' : 'Als Wunschkarte'); b.addEventListener('click', () => { P.setWish(profile, id); save(); sfx('click'); render(); const y = sheet.scrollTop; showCard(id); sheet.scrollTop = y; });
      zeile('star', wished ? 'Deine Wunschkarte' : 'Als Wunschkarte', wished ? 'Steckt in jeder Truhe, mit dem größten Stapel' : 'Steckt dann in jeder Truhe', b, wished);
    }
    panes.werte.append(zeilen);
  }
  if (tower) panes.werte.append(el('p', 'small', 'Die gewählte Art steht auf beiden Seiten.'));

  // Fuß: Kartenstand, Aufwerten, Platz im Deck
  const fuss = el('div', 'bFuss'), btns = el('div', 'btns');
  if (!own) { const a = P.ARENAS[P.unlockArena(id)]; fuss.append(el('p', 'zu', `<span class="ico lock"></span><span>Wartet in Arena ${P.unlockArena(id) + 1}, ${a.name}, ab ${fmt(a.at)} Trophäen.</span>`)); }
  else {
    const u = P.upgradeInfo(profile, id), j = P.jokerInfo(profile, id);
    if (u.max) fuss.append(el('p', 'stand', '<b>Höchste Stufe erreicht</b>'));
    else {
      const lack = [];
      if (j.missing) lack.push(`${fmt(j.missing)} ${j.missing === 1 ? 'Karte' : 'Karten'}`);
      if (profile.gold < u.gold) lack.push(`${fmt(u.gold - profile.gold)} Gold`);
      fuss.append(el('div', `balken${j.missing ? '' : ' voll'}`, `<i style="width:${Math.min(100, 100 * own.n / u.copies)}%"></i><span>${fmt(own.n)} von ${fmt(u.copies)} Karten</span>`));
      if (lack.length) fuss.append(el('p', 'stand', `Es fehlen noch ${lack.join(' und ')}.${j.missing ? j.have ? ` Passende Joker: ${fmt(j.have)}.` : ' Passende Joker hast du keine.' : ''}`));
      if (j.use) { // Joker füllen auf, was fehlt; danach steht hier das Aufwerten
        const jb = el('button', 'btn', `<span class="ico joker r-${rar}"></span>${fmt(j.use)} Joker einsetzen`);
        jb.addEventListener('click', () => { if (P.useJokers(profile, id)) { save(); sfx('buy'); render(); showCard(id); } });
        btns.append(jb);
      } else {
        const ub = el('button', 'btn up', `Aufwerten<span class="gold"><span class="ico coin"></span>${fmt(u.gold)}</span>`);
        ub.disabled = !u.can;
        ub.addEventListener('click', () => doUpgrade(id, true));
        btns.append(ub);
      }
    }
    if (tower) { // Turmart für beide Außentürme wählen
      const on = profile.towerSel === id, b = el('button', 'btn', on ? '<span class="ico haken"></span>Aufgestellt' : 'Aufstellen');
      b.disabled = on;
      b.addEventListener('click', () => { P.setTower(profile, id); save(); sfx('deploy'); render(); showCard(id); });
      btns.append(b);
    } else if (!profile.deck.includes(id)) {
      const b = el('button', 'btn', 'Ins Deck');
      b.addEventListener('click', () => { sfx('click'); swap = id; closeSheet(); show('cards'); $('#tabCards .scroll').scrollTop = 0; });
      btns.append(b);
    }
  }
  if (btns.children.length) { btns.classList.toggle('one', btns.children.length === 1); fuss.append(btns); }
  d.append(fuss);
  pick(view);
  sheetDismiss = closeSheet;
  openSheet(d, false);
  blattAuge = new IntersectionObserver(([e]) => d.classList.toggle('weg', e.intersectionRatio < 0.98 && e.boundingClientRect.top < e.rootBounds.top), { root: sheet, rootMargin: '-56px 0px 0px 0px', threshold: [0, 0.25, 0.5, 0.75, 1] }); blattAuge.observe(d.querySelector('.bName'));   // Name aus dem Bild gescrollt: Er steht dann in der Leiste
}

// Glut: Funken auf einer Zeichenfläche im Element host. art „schlag“: ein Hieb, die Funken stieben und fallen · „auf“: Glut steigt eine Weile auf · „staub“: Staub weicht am Boden zur Seite.
// x, y als Anteil von host; bei wenig Bewegung geschieht nichts
function glut(host, { art = 'schlag', x = 0.5, y = 0.5, n = 46, farbe = '255,176,92', dauer = 0, vorn = true } = {}) {
  if (calm() || !host.isConnected) return;
  const cv = el('canvas', 'glut'), w = host.clientWidth, h = host.clientHeight, dpr = Math.min(2, window.devicePixelRatio || 1), c = cv.getContext('2d'), rnd = (a, b) => a + Math.random() * (b - a);
  if (!w || !h || !c) return;
  cv.width = w * dpr; cv.height = h * dpr; if (vorn) host.append(cv); else host.prepend(cv);
  c.scale(dpr, dpr); c.lineCap = 'round';
  const neu = spaet => {
    if (art === 'auf') return { x: rnd(0, w), y: h + rnd(0, 30), vx: rnd(-14, 14), vy: -rnd(50, 150), g: -8, d: rnd(0.8, 2.2), t: spaet ? -rnd(0, dauer) : 0, l: rnd(2.2, 4.5), s: rnd(0, 6) };
    const a = art === 'staub' ? (Math.random() < 0.5 ? rnd(-0.35, 0.05) : Math.PI + rnd(-0.05, 0.35)) : rnd(-Math.PI, 0) * 1.05, v = art === 'staub' ? rnd(60, 420) : rnd(90, 560);
    return { x: x * w + rnd(-8, 8), y: y * h, vx: Math.cos(a) * v, vy: Math.sin(a) * v, g: art === 'staub' ? -30 : 900, d: art === 'staub' ? rnd(5, 13) : rnd(0.8, 2.6), t: 0, l: art === 'staub' ? rnd(0.35, 0.9) : rnd(0.45, 1.25), s: 0 };
  };
  let teile = Array.from({ length: n }, () => neu(true)), last = performance.now();
  const zug = now => {
    if (!cv.isConnected) return;
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    c.clearRect(0, 0, w, h); c.globalCompositeOperation = art === 'staub' ? 'source-over' : 'lighter';
    teile = teile.filter(p => p.t < p.l);
    for (const p of teile) {
      p.t += dt; if (p.t <= 0) continue;
      const k = 1 - p.t / p.l; p.vy += p.g * dt; if (art !== 'schlag') p.vx *= 1 - 2.4 * dt * (art === 'staub' ? 1.6 : 0.1);
      const ox = p.x, oy = p.y; p.x += (p.vx + (p.s ? Math.sin(p.t * 1.7 + p.s) * 18 : 0)) * dt; p.y += p.vy * dt;
      if (art === 'staub') { c.fillStyle = `rgba(${farbe},${(k * 0.22).toFixed(3)})`; c.beginPath(); c.arc(p.x, p.y, p.d * (1.7 - k), 0, 6.3); c.fill(); continue; }
      c.strokeStyle = `rgba(${farbe},${(k * (p.s ? 0.55 : 0.95)).toFixed(3)})`; c.lineWidth = p.d; c.beginPath(); c.moveTo(ox - (p.x - ox), oy - (p.y - oy)); c.lineTo(p.x, p.y + 0.4); c.stroke();
    }
    if (teile.length) requestAnimationFrame(zug); else cv.remove();
  };
  requestAnimationFrame(zug);
}

// Aufwerten: ein Hammerschlag auf die Karte, die neue Stufe wird eingestempelt, dann zählen die Werte hoch.
const parseNum = s => (/^[\d.]+$/.test(s) ? Number(String(s).replace(/\./g, '')) : NaN);
function doUpgrade(id, reopen) {
  const own = profile.cards[id];
  if (!own || !fxLayer.hidden) return;
  const from = own.lvl, before = statRows(id, from);
  const r = P.upgrade(profile, id);
  if (!r) { sfx('error'); return; }
  save();
  const after = statRows(id, r.lvl);
  const changes = before.map((a, i) => [a[0], a[1], after[i] ? after[i][1] : a[1]]).filter(c => c[1] !== c[2]).slice(0, 4);
  const notes = [];
  if (r.shards) notes.push(P.hasRune(profile, id) ? ['rune', 'Die Runenform ist erwacht'] : ['shard', `${r.shards} Runenscherben dazu, jetzt ${P.runeInfo(profile, id).have} von ${P.RUNE_SHARDS}`]);
  if (r.tower) notes.push(['turm', `Der Bergfried steigt auf Stufe ${r.tower.lvl}. Dazu kommen ${fmt(r.tower.cards)} Karten für den Wachturm und ${fmt(r.tower.gold)} Gold.`]);
  playUpgrade(id, from, r.lvl, changes, notes, () => { render(); if (reopen) showCard(id); });
}
// Runenform erweckt: dieselbe Bühne, der Schlag brennt die Rune ein
function playRune(id, done) { playUpgrade(id, profile.cards[id].lvl, profile.cards[id].lvl, [], [['rune', `Jede ${RUNES[id].cycles + 1}. Karte erscheint jetzt in Runenform.`], ['text', RUNES[id].desc]], done, 'Die Runenform ist erwacht'); }
function playUpgrade(id, from, to, changes, notes, done, title) {
  const rune = notes.some(n => n[0] === 'rune');
  const box = el('div', `schmiede${rune ? ' rune' : ''}`), stage = el('div', 'amboss'), card = cardEl(id, { tag: 'div', rune: rune ? { have: 1, need: 1, done: true } : null, fx: '' });
  stage.append(card, el('span', 'brand', '<span class="ico rune"></span>'));
  const list = el('div', 'zuwachsListe');
  changes.forEach(([k, a, b], i) => { const na = parseNum(a), nb = parseNum(b), plus = Number.isFinite(na) && Number.isFinite(nb) ? `<em>+${fmt(nb - na)}</em>` : ''; const row = el('div', 'wert', `<span>${k.replace(/^· /, '')}</span><b><span data-a="${esc(a)}" data-b="${esc(b)}">${a}</span>${plus}</b>`); row.style.animationDelay = `${0.95 + i * 0.12}s`; list.append(row); });
  notes.forEach(([kind, text], i) => { const n = el('p', `merk ${kind}`, `${kind === 'text' ? '' : `<span class="ico ${kind}"></span>`}<span>${text}</span>`); n.style.animationDelay = `${1.05 + (changes.length + i) * 0.12}s`; list.append(n); });
  box.append(stage, el('div', 'stempel', title ? `<h2>${title}</h2>` : `<p>Stufe <span class="alt">${from}</span><b>${to}</b></p>`), list, el('p', 'weiter', 'Tippen, um fortzufahren'));
  fxLayer.replaceChildren(box); fxLayer.hidden = false;
  sfx('charge');
  let closed = false;
  const t1 = setTimeout(() => {
    box.classList.add('hieb'); sfx('upgrade'); if (rune) setTimeout(() => sfx('rune'), 280);
    const s = stage.getBoundingClientRect(), f = fxLayer.getBoundingClientRect();
    glut(fxLayer, { x: 0.5, y: (s.bottom - f.top - 14) / f.height, n: 80, farbe: rune ? '178,140,255' : '255,172,84' });
    const t0 = performance.now();
    const items = [...list.querySelectorAll('[data-a]')].map((n, i) => ({ n, a: parseNum(n.dataset.a), b: parseNum(n.dataset.b), raw: n.dataset.b, start: 420 + i * 120 }));
    const tick = now => { // Werte hochzählen
      let busy = false;
      for (const it of items) {
        const q = Math.min(1, (now - t0 - it.start) / 420);
        if (q < 1) busy = true;
        if (q > 0) it.n.textContent = Number.isFinite(it.a) && Number.isFinite(it.b) ? fmt(it.a + (it.b - it.a) * q) : it.raw;
      }
      if (busy && !closed) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }, 520);
  const close = () => { if (closed) return; closed = true; clearTimeout(t1); fxLayer.hidden = true; fxLayer.replaceChildren(); fxLayer.onclick = null; done(); };
  const armed = performance.now();
  fxLayer.onclick = () => { if (performance.now() - armed > 700) close(); };
}
function toastSheet(msg) { sheet.prepend(el('div', 'notice', msg)); }

// ---- Reiter „Laden“ ----------------------------------------------------------------------------
// Gekauftes zeigen: erst die einfachen Dinge als Flug zur Kopfzeile, dann jede Truhe nacheinander
function bought(src, got) {
  if (!got) return;
  save(); sfx('buy');
  if (Object.keys(got.sum).length > 1) collectFx(src, got.sum);
  render();
  const next = i => { // die nächste Truhe erst, wenn die vorige ganz geschlossen ist
    const l = got.boxes[i]; if (!l) return;
    lootSheet(l.box === 'runenkiste' ? 'Runenkiste' : 'Schicksalstruhe', l, '', l.box);
    const t = setInterval(() => { if (overlay.hidden && $('#fx').hidden) { clearInterval(t); next(i + 1); } }, 250);
  };
  next(0);
}
// Kasse der Kauf-Simulation: Angebot, Preis, deutlicher Hinweis – dann eine kurze „Zahlung“ und die Gutschrift
function simCheckout(o, src) {
  const d = el('div', 'kasse', `<h3>${o.name}</h3>`);
  for (const r of o.give) { const pt = rewardParts(r, profile.arena); d.append(el('div', 'mile lose', `<span class="wb">${pt.ico}</span><span class="what">${pt.name}</span>`)); }
  d.append(el('div', 'kasseSumme', `<span>Zu zahlen</span><b>${P.euro(o.cents)}</b>`), el('p', 'small', 'Das ist nur gespielt. Es wird kein Geld abgebucht und nichts gespeichert außer der Summe in deinem Profil.'));
  const btns = el('div', 'btns'), no = el('button', 'btn', 'Abbrechen'), yes = el('button', 'btn primary', 'Kaufen (gespielt)');
  no.addEventListener('click', () => { sfx('click'); closeSheet(); });
  yes.addEventListener('click', () => {
    if (yes.disabled) return;
    yes.disabled = no.disabled = true; yes.innerHTML = '<span class="spin"></span>Einen Moment'; sfx('click');
    setTimeout(() => { const got = P.buySim(profile, o.id); closeSheet(); if (got) { toast(`Gekauft: ${o.pack ? o.name : `${fmt(o.give[0].n)} Bernstein`}`, 1800); sfx('kasse'); bought($(`[data-sim="${o.id}"]`) || src, got); } }, 1100);
  });
  btns.append(no, yes); d.append(btns);
  openSheet(d);
}
// Drei Stände: der Krämer (Gold und Bernstein), der Saisonmarkt (Furtmarken) und die Schatzkammer (Kauf-Simulation)
let shopView = 'kraemer';
const LAEDEN = { kraemer: 'Krämer', markt: 'Saisonmarkt', schatz: 'Schatzkammer' };
$('#shopSeg').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; sfx('tab'); shopView = b.dataset.laden; renderShop(); $('#shopBody').scrollTop = 0; });
// Preisschild aus Pergament; „arm“ heißt: dafür reicht es gerade nicht
const preis = (ico, n, arm) => `<em class="preis${arm ? ' arm' : ''}">${ico ? `<span class="ico ${ico}"></span>` : ''}${typeof n === 'number' ? fmt(n) : n}</em>`;
const vergeben = text => `<em class="vergeben">${text}</em>`;
// Eine Ware als Zeile: Bild, Name, ein Satz, Preis. kauf() liefert die Beute oder null, wenn es nicht reicht.
function ware(ico, name, text, ende, kauf) {
  const b = el('button', 'ware', `<span class="wb">${ico}</span><span class="wt"><b>${name}</b><small>${text}</small></span>${ende}`);
  if (kauf) b.addEventListener('click', () => { if (kauf(b) === null) { sfx('error'); flash(b); } }); else { b.disabled = true; b.classList.add('fort'); }
  return b;
}
const shopHead = (body, t, s) => body.append(el('div', 'sub', `<b>${t}</b><span>${s || ''}</span>`));
function renderShop() {
  $('#shopSeg').replaceChildren(...Object.entries(LAEDEN).map(([k, label]) => { const b = el('button', k === shopView ? 'on' : '', label); b.dataset.laden = k; return b; }));
  const body = $('#shopBody'); body.replaceChildren(); body.dataset.laden = shopView;
  ({ kraemer: renderKraemer, markt: renderMarkt, schatz: renderSchatz })[shopView](body);
}
function renderKraemer(body) {
  const zahlt = r => { if (!r) return null; save(); sfx('buy'); return r; };
  // Tagesgeschenk: solange es daliegt, die Hauptsache des Ladens; danach nur noch eine Zeile
  if (profile.shop.gift) body.append(el('p', 'gabeWeg', `<span class="ico haken"></span>Das Tagesgeschenk ist abgeholt. Das nächste liegt in ${untilMidnight()} bereit.`));
  else {
    const gift = el('div', 'gabe', `<span class="chestIco los f1"></span><span><b>Heute liegt bereit</b><small>${P.giftGold(profile)} Gold, ${P.GIFT_GEMS} Bernstein und eine Schicksalstruhe</small></span>`), b = el('button', 'btn primary', 'Abholen');
    b.addEventListener('click', () => { const r = P.claimGift(profile); if (!r) return; save(); collectFx(gift, { gold: r.gold, gems: r.gems }); lootSheet('Schicksalstruhe', r.lucky, 'aus dem Tagesgeschenk', 'los'); });
    gift.append(b); body.append(gift);
  }

  shopHead(body, 'Angebote des Tages', `Neue Karten in ${untilMidnight()}`);
  const grid = el('div', 'auslage');
  for (const o of P.shopOffers(profile)) {
    const b = el('button', `posten${o.sold ? ' fort' : ''}`), arm = profile.gold < o.gold;
    b.append(cardEl(o.id, { tag: 'div', rune: null }), el('span', 'stk', `${o.n} Stück`)); b.insertAdjacentHTML('beforeend', o.sold ? vergeben('Gekauft') : preis('coin', o.gold, arm)); b.disabled = o.sold;
    b.addEventListener('click', () => { const r = arm ? null : zahlt(P.buyOffer(profile, o.i)); if (!r) { sfx('error'); flash(b); return; } collectFx(b, r); render(); });
    grid.append(b);
  }
  body.append(grid);

  shopHead(body, 'Truhen', 'Je mehr Funken zu Beginn, desto wertvoller der Inhalt');
  const regal = el('div', 'regal');
  P.SHOP_BOXES.forEach((x, i) => {
    const b = el('button', 'fach', `${rewardParts(x).ico}<span class="brett"></span><small>${x.t === 'runebox' ? 'Runenkiste' : fates(x.s, 5)}</small>${preis('gem', x.gems, profile.gems < x.gems)}`);
    b.setAttribute('aria-label', x.t === 'runebox' ? `Runenkiste mit 1, 2 oder 6 Runenscherben für ${x.gems} Bernstein` : `Schicksalstruhe mit ${x.s} Funken für ${x.gems} Bernstein`);
    b.addEventListener('click', () => { if (profile.gems < x.gems) { sfx('error'); flash(b); return; } collected(b, P.buyBox(profile, i)); });
    regal.append(b);
  });
  body.append(regal);

  shopHead(body, 'Vorräte');
  const voll = profile.wild >= P.WILD_CAP, pvoll = profile.potions >= P.POTION_CAP, dann = f => b => { const r = zahlt(f()); if (!r) return null; collectFx(b, r); render(); return r; };
  const wild = ware('<span class="ico wild"></span>', 'Wanderscherbe', profile.shop.wild ? 'Morgen gibt es wieder eine.' : voll ? 'Mehr kannst du nicht tragen.' : `Passt auf jede Karte mit Runenform. Eine am Tag, du hast ${profile.wild}.`, profile.shop.wild ? vergeben('Gekauft') : voll ? vergeben('Voll') : preis('gem', P.WILD_PRICE, profile.gems < P.WILD_PRICE), profile.shop.wild || voll ? null : dann(() => P.buyWild(profile))); wild.id = 'wildOffer';
  const potion = ware('<span class="ico trank"></span>', 'Stärkungstrank', pvoll ? 'Mehr kannst du nicht tragen.' : `Hebt eine Karte ${P.POTION_HOURS} Stunden lang auf die Stufe deines Bergfrieds. Du hast ${profile.potions}.`, pvoll ? vergeben('Voll') : preis('gem', P.POTION_PRICE, profile.gems < P.POTION_PRICE), pvoll ? null : dann(() => P.buyPotion(profile))); potion.id = 'potionOffer';
  body.append(wild, potion, ware('<span class="ico coin"></span>', `${fmt(P.packGold(profile))} Gold`, 'Für Aufwertungen und Angebote.', preis('gem', P.GOLD_PACK.gems, profile.gems < P.GOLD_PACK.gems), dann(() => P.buyGold(profile))));

  shopHead(body, 'Pakete');
  for (const o of P.PACKS) {
    const parts = o.give.map(r => rewardParts(r, profile.arena)), bild = parts.find(pt => pt.ico.includes('chestIco')) || parts[0];
    body.append(ware(bild.ico, o.name, inhalt(o.give), preis('gem', o.gems, profile.gems < o.gems), b => { if (profile.gems < o.gems) { toast('Dafür fehlt dir Bernstein'); return null; } bought(b, P.buyPack(profile, o.id)); return true; }));
  }
  body.append(el('p', 'fine', 'Bernstein findest du auf dem Runenpfad, dem Trophäenweg, für Sammlungsstufen, Aufgaben und neue Arenen.'));
}
// Saisonmarkt: Furtmarken aus Spielmodi und Bosskämpfen gegen Sonderdinge; die besten Stücke öffnen sich erst nach und nach
function renderMarkt(body) {
  const s = profile.season, tage = P.seasonLeft(profile.day);
  body.append(el('div', 'marktKopf', `<span class="ico marke"></span><b>${fmt(s.marks)}</b><span><strong>Furtmarken</strong><small>Der Markt schließt in ${tage} ${tage === 1 ? 'Tag' : 'Tagen'}. Was übrig ist, wird zu Gold.</small></span>`));
  const market = el('div', 'waren'); market.id = 'market';
  const stand = m => {
    const pt = rewardParts(m), leer = m.left <= 0;
    return ware(pt.ico, pt.name, leer ? 'Für diese Saison ausverkauft.' : m.left === 1 ? 'Das letzte Stück.' : `Noch ${m.left} auf Lager.`, leer ? vergeben('Weg') : m.locked ? `<em class="preis zu"><span class="ico lock"></span>${fmt(m.price)}</em>` : preis('marke', m.price, s.marks < m.price), leer ? null : b => { if (!m.can) return null; sfx('buy'); collected(b, P.buyMarket(profile, m.i)); return true; });
  };
  const all = P.marketInfo(profile);
  for (const m of all) if (!m.locked) market.append(stand(m));
  for (const gate of [...new Set(all.filter(m => m.locked).map(m => m.gate))].sort((a, b) => a - b)) {
    market.append(el('div', 'schranke', `<b>Unter Verschluss</b><span>Öffnet, sobald du ${fmt(gate)} Marken ausgegeben hast. Bisher sind es ${fmt(s.spent)}.</span><i style="--w:${Math.min(100, 100 * s.spent / gate)}%"></i>`));
    for (const m of all) if (m.locked && m.gate === gate) { const w = stand(m); w.classList.add('zu'); market.append(w); }
  }
  body.append(market);
  shopHead(body, 'So verdienst du Marken');
  body.append(el('dl', 'tafelwerk', [[`Sieg in einem Spielmodus, die ersten ${P.MARKS.modeWins} am Tag`, P.MARKS.mode], ['Modus des Tages, zusätzlich', P.MARKS.day], ['Einen Boss besiegen', P.MARKS.boss], ['Alle drei Tagesaufgaben', P.MARKS.quests]].map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')));
}
// Schatzkammer: Kauf-Simulation – Preise wie in einem echten Laden, aber es fließt kein Geld
function renderSchatz(body) {
  body.append(el('div', 'schatzKopf', `<b>Hier fließt kein Geld</b><small>Die Schatzkammer spielt einen echten Laden nur nach. Nichts wird abgebucht. ${profile.sim.spent ? `Bisher hast du ${P.euro(profile.sim.spent)} „ausgegeben“.` : ''}</small>`));
  const all = P.storeInfo(profile), marke = o => (o.tag ? ` <i class="tag">${o.tag}</i>` : '');
  const zeile = (o, ico, name, text) => { const w = ware(ico, name, text, o.sold ? vergeben('Gekauft') : preis('', P.euro(o.cents)), o.sold ? null : b => { sfx('click'); simCheckout(o, b); return true; }); w.dataset.sim = o.id; return w; };
  shopHead(body, 'Bernstein');
  all.filter(o => !o.pack).forEach((o, i) => body.append(zeile(o, `<span class="haufen h${i}">${'<span class="ico gem"></span>'.repeat(i + 1)}</span>`, `<span class="menge">${fmt(o.give[0].n)}</span>`, `${o.name}${marke(o)}`)));
  shopHead(body, 'Ausrüstung');
  for (const o of all.filter(q => q.pack)) { const parts = o.give.map(r => rewardParts(r, profile.arena)); body.append(zeile(o, parts[parts.length - 1].ico, `${o.name}${marke(o)}`, inhalt(o.give))); }
}
function flash(node) { node.classList.remove('shake'); void node.offsetWidth; node.classList.add('shake'); }

// ---- Reiter „Weg“: Trophäenweg, Runenpfad (Saison) und Sammlungsstufe ----------------------------------
let roadSeen = false, wayView = 'pass';
const WAYS = { road: 'Trophäenweg', pass: 'Runenpfad', coll: 'Sammlung' };
function renderRoad() {
  const counts = { road: P.roadOpen(profile).length, pass: passReady(), coll: P.collOpen(profile).length };
  $('#waySeg').replaceChildren(...Object.entries(WAYS).map(([k, label]) => { const b = el('button', k === wayView ? 'on' : '', `${label}${counts[k] ? ` <em>${counts[k]}</em>` : ''}`); b.dataset.way = k; return b; }));
  const body = $('#roadBody'); body.replaceChildren(); body.dataset.way = wayView;
  const target = wayView === 'pass' ? renderPass(body) : wayView === 'coll' ? renderColl(body) : renderTrophyRoad(body);
  if (!roadSeen) { roadSeen = true; if (target) requestAnimationFrame(() => target.scrollIntoView({ block: 'center' })); else body.scrollTop = 0; }
}
$('#waySeg').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; sfx('click'); wayView = b.dataset.way; roadSeen = false; renderRoad(); });

// Fortschritt als schmale Schiene; der Text steht daneben, nicht darauf
const strecke = (teil, cls = '') => `<div class="strecke${cls ? ` ${cls}` : ''}"><i style="width:${Math.max(0, Math.min(100, 100 * teil))}%"></i></div>`;
// Mehrere Belohnungen auf einmal: eine Messingtaste im Kopf, danach eine gemeinsame Übersicht
function alleAbholen(liste, hol) {
  const b = el('button', 'btn primary', `${liste.length} Belohnungen abholen`), zeile = el('div', 'btns one'); zeile.append(b);
  b.addEventListener('click', () => {
    const sum = { cards: [] }; let n = 0;
    for (const x of liste) { const l = hol(x); if (!l) continue; P.mergeLoot(sum, l); n++; }
    if (!n) return;
    save(); sfx('chest'); simpleSheet(`${n} Belohnungen`, lootBox('', sum), false); render();
  });
  return zeile;
}
// Meilenstein-Zeile für Trophäenweg, Sammlung, Rangliste und Überleben; leise: es gibt schon eine Taste für alle
function mileRow(at, r, can, got, arena, claim, leise) {
  const pt = rewardParts(r, arena), row = el('div', `mile${got ? ' got' : can ? ' can' : ''}`, `<span class="wb">${pt.ico}</span><span class="what"><small class="at">${at}</small><span>${pt.name}</span></span>`);
  if (can && !got) { const b = el('button', leise ? 'btn' : 'btn primary', r.t === 'choice' ? 'Wählen' : 'Abholen'); b.addEventListener('click', () => claim(b)); row.append(b); }
  else if (got) row.append(el('span', 'ico haken'));
  return row;
}
function renderTrophyRoad(body) {
  const now = P.ARENAS[profile.arena], nx = P.ARENAS[profile.arena + 1];
  body.append(el('div', 'wegKopf', `<h2><span class="ico trophy"></span>${fmt(profile.trophies)}</h2><p>${nx ? `Noch ${fmt(Math.max(0, nx.at - profile.trophies))} Trophäen bis ${nx.name}.` : 'Höher führt kein Weg mehr.'}${profile.best > profile.trophies ? ` Deine Bestmarke liegt bei ${fmt(profile.best)}.` : ''}</p>${strecke(nx ? (profile.trophies - now.at) / (nx.at - now.at) : 1)}`));
  const bereit = P.roadOpen(profile).filter(r => r.t !== 'choice'), viele = bereit.length > 3;
  if (viele) body.lastChild.append(alleAbholen(bereit, r => P.claimRoad(profile, r.at)));
  let here = null, firstOpen = null, stand = false;
  P.ARENAS.forEach((a, i) => {
    const reached = profile.arena >= i, next = P.ARENAS[i + 1];
    const box = el('section', `etappe${reached ? ' da' : ' zu'}${profile.arena === i ? ' jetzt' : ''}`), bild = el('div', 'etBild', `<div><h3>${a.name}</h3><small>${reached ? (profile.arena === i ? 'Hier steht dein Lager' : 'Durchquert') : `Ab ${fmt(a.at)} Trophäen`}</small></div>`), im = new Image();
    im.loading = 'lazy'; im.alt = ''; im.addEventListener('error', () => im.remove()); im.src = `./ui/orte/${String(i + 1).padStart(2, '0')}.webp`; bild.prepend(im); box.append(bild);
    const thumbs = el('div', 'thumbs');
    for (const id of a.unlock) { const t = cardEl(id, { tag: 'button', rune: null }); if (!reached) t.classList.add('locked'); t.setAttribute('aria-label', CARDS[id].name); thumbs.append(t); }
    box.append(thumbs);
    const L = P.ROAD.filter(r => r.at > a.at && !(next && r.at > next.at)), alle = L.length && L.every(r => profile.road.includes(r.at));
    if (alle) box.append(el('p', 'etFertig', '<span class="ico haken"></span>Alle Belohnungen dieser Strecke sind abgeholt.'));
    else for (const r of L) {
      const can = profile.best >= r.at, got = profile.road.includes(r.at);
      if (!can && !stand) { stand = true; box.append(el('div', 'standort', `<span>Deine Bestmarke: ${fmt(profile.best)}</span>`)); }
      const row = mileRow(`Bei ${fmt(r.at)} Trophäen`, r, can, got, Math.min(profile.arena, P.arenaIndex(r.at)), b => {
        if (r.t === 'choice') { showChoice(r.at); return; }
        collected(b, P.claimRoad(profile, r.at));
      }, viele);
      box.append(row);
      if (can && !got && !firstOpen) firstOpen = row;
    }
    body.append(box);
    if (profile.arena === i) here = bild;
  });
  return viele ? null : firstOpen || here; // zur ersten abholbereiten Belohnung springen, sonst zur eigenen Arena
}
// Kartenwahl auf dem Trophäenweg: eine von zwei Karten
function showChoice(at) {
  const pair = P.roadChoice(at), d = el('div', 'wahlPaar', '<h3>Eine darfst du behalten</h3><p>Die andere bleibt am Wegrand liegen.</p>');
  const row = el('div', 'paar');
  pair.forEach((c, k) => {
    const b = el('button', 'press'), own = profile.cards[c.id], u = own ? P.upgradeInfo(profile, c.id) : null;
    b.append(cardEl(c.id, { tag: 'div', lvl: own ? own.lvl : 0 }), el('b', '', `${c.n} Stück`), el('small', '', u && !u.max ? (own.n >= u.copies ? 'Für die nächste Stufe hast du schon genug.' : `Du hast ${own.n} von ${u.copies} für die nächste Stufe.`) : u ? 'Schon auf der höchsten Stufe.' : 'Noch nicht in deiner Sammlung.'));
    b.addEventListener('click', () => { const loot = P.claimRoad(profile, at, Math.random, k); if (!loot) return; closeSheet(); sheetDismiss = null; collected(b, loot); });
    row.append(b);
  });
  d.append(row);
  const btns = el('div', 'btns one'); btns.append(closeBtn('Später entscheiden')); d.append(btns);
  sheetDismiss = () => { closeSheet(); sheetDismiss = null; };
  openSheet(d, true);
}

// Runenpfad: 90 Stufen, links die freie Wegspur, rechts die Runenspur
function renderPass(body) {
  const s = profile.season, pi = P.passInfo(profile), open = P.passOpen(profile), left = P.seasonLeft(profile.day), runeId = P.seasonRune(s.id);
  const head = el('div', 'wegKopf', `<h2>${P.seasonName(s.id)}</h2><p>${pi.done ? 'Alle 90 Stufen geschafft.' : `Stufe ${pi.tier}. Noch ${pi.need - pi.into} ${pi.need - pi.into === 1 ? 'Krone' : 'Kronen'} bis Stufe ${pi.tier + 1}.`} Der Pfad endet in ${left} ${left === 1 ? 'Tag' : 'Tagen'}.</p>${strecke(pi.done ? 1 : pi.into / pi.need, 'zehn')}`);
  const cost = P.skipCost(profile), btns = el('div', 'btns');
  const all = el('button', 'btn primary', open.length === 1 ? 'Belohnung abholen' : `${open.length} Belohnungen abholen`); all.id = 'passAll'; all.hidden = !open.length;
  all.addEventListener('click', () => { const loot = P.claimPassAll(profile); if (!loot) return; save(); sfx('chest'); simpleSheet(loot.n === 1 ? 'Eine Belohnung' : `${loot.n} Belohnungen`, lootBox('', loot), false); render(); });
  const skip = el('button', 'btn', `Stufe kaufen <span class="ico gem"></span>${cost}`); skip.id = 'passSkip'; skip.disabled = profile.gems < cost; skip.hidden = pi.done;
  skip.addEventListener('click', () => { if (P.skipTier(profile)) { save(); sfx('buy'); roadSeen = false; render(); } else sfx('error'); });
  btns.append(all, skip); btns.classList.toggle('one', all.hidden || skip.hidden); head.append(btns); body.append(head);
  if (!s.open) {
    const rune = el('div', 'runenspur'), t = el('div', '', `<b>Die Runenspur</b><small>Stufe 1 erweckt die Runenform von ${CARDS[runeId].name}. Weiter hinten liegen Joker aller Seltenheiten, Truhen mit drei und fünf Funken und volle Goldkisten. Erreichte Stufen zählen mit.</small>`);
    const b = el('button', 'btn rune', `Freischalten <span class="ico gem"></span>${P.PASS_PRICE}`); b.id = 'passBuy'; b.disabled = profile.gems < P.PASS_PRICE;
    b.addEventListener('click', () => { if (P.buyPass(profile)) { save(); sfx('rune'); roadSeen = false; render(); } else sfx('error'); });
    t.append(b); if (profile.gems < P.PASS_PRICE) t.append(el('small', 'dim', `Dir fehlen ${P.PASS_PRICE - profile.gems} Bernstein. Die freie Spur bringt je Saison ${P.PASS_PRICE}.`));
    rune.append(cardEl(runeId, { tag: 'div', rune: { done: true, have: P.RUNE_SHARDS, need: P.RUNE_SHARDS } }), t); body.append(rune);
  }
  body.append(el('p', 'small dim', `Jede Krone aus einem Kampf zählt, auch wenn du verlierst. Die ersten ${P.BONUS_WINS} Siege des Tages bringen ${P.BONUS_CROWNS} zusätzlich.`));
  body.append(el('div', 'passCols', `<b>Freie Spur</b><b>Runenspur${s.open ? '' : ' <span class="ico lock"></span>'}</b>`));
  let target = null;
  const cell = (track, tier) => {
    const r = P.passReward(track, tier, s.id);
    if (!r) return el('span', 'pcell none');
    const list = track === 'rune' ? s.rune : s.free, got = list.includes(tier), reached = tier <= pi.tier, shut = track === 'rune' && !s.open, can = reached && !got && !shut;
    const pt = rewardParts(r), b = el('button', `pcell ${track}${got ? ' got' : can ? ' can' : shut ? ' shut' : ''}`, `<span class="wb">${pt.ico}</span><small>${got ? '<span class="ico haken"></span>' : ''}${pt.short}</small>`), klar = pt.name.replace(/<[^>]+>/g, '').trim();
    b.setAttribute('aria-label', `${track === 'rune' ? 'Runenspur' : 'Freie Spur'}, Stufe ${tier}: ${klar}${got ? ', abgeholt' : can ? ', abholen' : ''}`);
    b.addEventListener('click', () => {
      sfx('click');
      if (can) { collected(b, P.claimPass(profile, track, tier)); return; }
      toastWay(`Stufe ${tier}: ${klar}. ${got ? 'Schon abgeholt.' : shut ? 'Dafür musst du die Runenspur freischalten.' : `Noch ${(tier - pi.tier) * P.PASS_CROWNS - pi.into} Kronen.`}`);
    });
    if (can && !target) target = b;
    return b;
  };
  const list = el('div', 'passList');
  let nowRow = null;
  for (let t = 1; t <= P.PASS_TIERS; t++) {
    const row = el('div', `prow${t <= pi.tier ? ' reached' : ''}${t === pi.tier + 1 ? ' now' : ''}`);
    row.append(cell('free', t), el('b', 'stele', String(t)), cell('rune', t));
    list.append(row);
    if (t === pi.tier + 1 || (pi.done && t === P.PASS_TIERS)) nowRow = row;
  }
  body.append(list);
  // Kronenspeicher: nach Stufe 90 füllen Kronen ihn weiter
  const bank = P.bankInfo(profile), bk = el('div', `mile speicher${bank.can ? ' can' : ''}`, `<span class="wb"><span class="chestIco los f1"></span></span><span class="what"><span>Kronenspeicher</span><small>${pi.done ? `${bank.into} von ${P.BANK_CROWNS} Kronen bis zur nächsten Schicksalstruhe.${bank.ready && !bank.can ? ' Die nächste gibt es morgen.' : ''}` : `Hinter Stufe ${P.PASS_TIERS} bringen je ${P.BANK_CROWNS} Kronen eine Schicksalstruhe, eine am Tag.`}</small></span>`);
  if (bank.can) { const bb = el('button', 'btn primary', 'Abholen'); bb.addEventListener('click', () => collected(bb, P.claimBank(profile))); bk.append(bb); }
  body.append(bk);
  if (bank.can && !target) target = bk;
  return target ? target.closest('.prow') || target : pi.tier < 3 ? null : nowRow;   // ganz am Anfang bleibt der Kopf im Blick
}
let wayToastT = 0;
function toastWay(text) { let t = $('#wayToast'); if (!t) { t = el('div', 'wayToast'); t.id = 'wayToast'; $('#tabRoad').append(t); } t.textContent = text; t.hidden = false; clearTimeout(wayToastT); wayToastT = setTimeout(() => { t.hidden = true; }, 2600); }

// Sammlungsstufe: jede Kartenstufe zählt eins, jede Runenform fünf; alle zehn Stufen eine Belohnung
function renderColl(body) {
  const lvl = P.collLevel(profile), open = P.collOpen(profile), next = Math.max(P.COLL_FIRST, (Math.floor(lvl / P.COLL_STEP) + 1) * P.COLL_STEP);
  body.append(el('div', 'wegKopf', `<h2>Sammlungsstufe ${fmt(lvl)}</h2><p>${next <= P.COLL_MAX ? `Noch ${next - lvl} bis zur nächsten Belohnung.` : 'Mehr gibt es nicht zu sammeln.'} Jede Kartenstufe zählt einen Punkt, auch die erste einer neuen Karte. Jede erweckte Runenform zählt fünf.</p>${strecke((lvl - (next - P.COLL_STEP)) / P.COLL_STEP, 'zehn')}`));
  if (open.length) body.append(el('div', 'sub', `<b>Liegt bereit</b><span>${open.length} ${open.length === 1 ? 'Belohnung' : 'Belohnungen'}</span>`));
  const viele = open.length > 3; if (viele) body.firstChild.append(alleAbholen(open, n => P.claimColl(profile, n)));
  for (const n of open.slice(0, viele ? 5 : 3)) body.append(mileRow(`Stufe ${n}`, P.collReward(n), true, false, profile.arena, b => collected(b, P.claimColl(profile, n)), viele));
  if (open.length > 5) body.append(el('p', 'fine', `Und ${open.length - 5} weitere bis Stufe ${fmt(open[open.length - 1])}.`));
  const vor = Array.from({ length: 10 }, (_, k) => next + k * P.COLL_STEP).filter(n => n <= P.COLL_MAX);
  if (vor.length) body.append(el('div', 'sub', '<b>Als Nächstes</b>'));
  for (const n of vor) body.append(mileRow(`Stufe ${n}`, P.collReward(n), false, false, profile.arena, null));
  if (profile.coll.length) body.append(el('p', 'fine', `${profile.coll.length} Belohnungen hast du schon abgeholt.`));
  return null;
}
$('#roadBody').addEventListener('click', e => { const c = e.target.closest('.thumbs .card'); if (c) { sfx('click'); showCard(c.dataset.id); } });

// ---- Reiter „Mehr“: Profil, Statistik, Einstellungen ---------------------------------------------
function renderMore() {
  const body = $('#moreBody'); body.replaceChildren();
  const ti = P.towerInfo(profile), st = profile.stats, n = profile.wins + profile.losses + profile.draws;
  const fav = Object.entries(st.played).sort((a, b) => b[1] - a[1])[0];
  body.append(el('div', 'akte', `<span class="fh ${profile.feld.held}"></span><div><h2>${esc(profile.name)}</h2><p><span class="lvl"><b>${ti.lvl}</b></span>Bergfried Stufe ${ti.lvl}</p><small>${ti.max ? 'Höher lässt er sich nicht bauen.' : `Stufe ${ti.lvl + 1} steht, sobald ${ti.need} Karten Stufe ${ti.at} haben. Bisher sind es ${ti.have}.`}</small></div>`));
  if (n) {
    body.append(el('div', 'drei', [[fmt(profile.wins), profile.wins === 1 ? 'Sieg' : 'Siege'], [`${Math.round(100 * profile.wins / n)} %`, 'gewonnen'], [fmt(profile.best), 'Bestmarke']].map(([v, k]) => `<div><b>${v}</b><small>${k}</small></div>`).join('')));
    body.append(el('dl', 'tafelwerk', [['Schlachten', fmt(n)], ['Siege mit drei Kronen', fmt(st.three)], ['Längste Siegesserie', fmt(st.bestStreak)], ['Kronen insgesamt', fmt(st.crowns)], ['Karten gespielt', fmt(st.cards)], ...(fav ? [['Lieblingskarte', CARDS[fav[0]] ? CARDS[fav[0]].name : '–']] : [])].map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')));
  } else body.append(el('p', 'leerZeile', 'Noch keine Schlacht um Trophäen geschlagen. Hier steht später, wie es ausging.'));
  const gruppe = t => body.append(el('div', 'sub', `<b>${t}</b>`));
  const item = (ico, label, sub, fn) => { const b = el('button', 'lager', `<span class="ico ${ico}"></span><span><b>${label}</b><small>${sub}</small></span><span class="ico pfeilR"></span>`); b.addEventListener('click', () => { sfx('click'); fn(); }); body.append(b); };
  gruppe('Lager');
  item('zahnrad', 'Einstellungen', 'Ton, Grafik, Bedienung und dein Name', showSettings);
  item('nfight', 'Letzte Kämpfe', profile.log.length ? `Die letzten ${profile.log.length} mit Ergebnis und Trophäen` : 'Noch keiner', showLog);
  item('buch', 'Einweisung', 'Das Nötigste in fünf Schritten', () => showHelp());
  gruppe('Spielstand');
  item('sichern', 'Spielstand sichern', 'Auf ein anderes Gerät mitnehmen', showTransfer);
  item('rucksack', 'Für unterwegs laden', 'Alle Bilder speichern und ohne Netz spielen', showOffline);
  gruppe('Werkbank');
  item('befehl', 'Klangprobe', 'Jeden Klang einzeln anhören', showSoundTest);
  item('rang', 'Kartenstufen einstellen', 'Alle Karten und Türme auf eine Stufe setzen', showLevelTool);
  item('schluessel', 'Alles freischalten', 'Alle Karten, Formen und Arenen auf Höchststufe', showUnlockAll);
  item('qico', 'Über Runenfurt', 'Version, Quellen und Lizenzen', showAbout);
}

function showLog() {
  const body = el('div', 'kampflog');
  if (!profile.log.length) body.append(el('p', '', 'Noch keine Schlacht geschlagen. Nach der ersten steht sie hier.'));
  for (const e of profile.log) {
    const when = e.t ? new Date(e.t).toLocaleDateString('de-DE', { day: 'numeric', month: 'long' }) : '', wie = e.w === 0 ? 'Sieg' : e.w === 1 ? 'Niederlage' : 'Unentschieden';
    body.append(el('div', `logZeile ${e.w === 0 ? 'win' : e.w === 1 ? 'lose' : ''}`, `<b class="erg">${e.c[0]}<i>:</i>${e.c[1]}</b><span><b>${esc(e.foe || 'Gegner')}</b><small>${wie}${LEVELS[e.lv] ? ` auf ${LEVELS[e.lv].name}` : ''}${when ? ` am ${when}` : ''}</small></span><em>${e.d > 0 ? '+' : e.d < 0 ? '−' : '±'}${Math.abs(e.d)}<span class="ico trophy"></span></em>`));
  }
  simpleSheet('Letzte Kämpfe', body, false);
}

function showSettings() {
  const body = el('div', 'settings');
  const s = profile.set;
  const toggle = (label, sub, get, set) => {
    const b = el('button', `setRow${get() ? ' on' : ''}`, `<span><b>${label}</b>${sub ? `<small>${sub}</small>` : ''}</span><i class="switch"></i>`); b.setAttribute('role', 'switch'); b.setAttribute('aria-checked', String(!!get()));
    b.addEventListener('click', () => { set(!get()); b.classList.toggle('on', get()); b.setAttribute('aria-checked', String(!!get())); save(); applySettings(); sfx('click'); });
    body.append(b);
  };
  const gruppe = t => body.append(el('h4', '', t));
  gruppe('Klang');
  toggle('Ton', '', () => profile.sound, v => { profile.sound = v; });
  const vol = el('label', 'setRow', `<span><b>Lautstärke</b></span><input type="range" min="0" max="100" step="5" value="${Math.round(s.volume * 100)}" aria-label="Lautstärke">`);
  vol.querySelector('input').addEventListener('input', e => { s.volume = Number(e.target.value) / 100; applySettings(); });
  const mus = el('label', 'setRow', `<span><b>Musik und Wind</b></span><input type="range" min="0" max="100" step="5" value="${Math.round(s.musik * 100)}" aria-label="Musik und Wind">`);
  mus.querySelector('input').addEventListener('input', e => { s.musik = Number(e.target.value) / 100; applySettings(); });
  vol.querySelector('input').addEventListener('change', () => { save(); sfx('deploy'); });
  mus.querySelector('input').addEventListener('change', save);
  body.append(vol, mus);
  gruppe('Bild');
  const q = el('div', 'setRow col', '<span><b>Grafik</b><small>Niedrig spart Akku: Das Bild wird gröber, und im Menü bewegt sich nichts.</small></span>');
  const seg = el('div', 'seg small');
  for (const k of P.QUALITIES) { const b = el('button', s.quality === k ? 'on' : '', k[0].toUpperCase() + k.slice(1)); b.addEventListener('click', () => { s.quality = k; fit = 0; try { localStorage.setItem(GUETE, '0'); } catch { /* egal */ } save(); applySettings(); layout(); sfx('click'); for (const o of seg.children) o.classList.toggle('on', o === b); }); seg.append(b); }
  q.append(seg); body.append(q);
  toggle('Blut', 'Wunden spritzen, Gefallene hinterlassen Lachen', () => s.blut, v => { s.blut = v; });
  toggle('Bildschirmwackeln', 'Bei schweren Treffern', () => s.shake, v => { s.shake = v; });
  toggle('Bildrate anzeigen', 'Kleine Zahl oben im Kampf', () => s.fps, v => { s.fps = v; });
  gruppe('Bedienung');
  toggle('Für Linkshänder', 'Fähigkeiten links, Befehl rechts', () => s.lefty, v => { s.lefty = v; });
  const name = el('label', 'setRow name', `<span><b>Dein Name</b></span><input type="text" maxlength="16" value="${esc(profile.name)}" autocomplete="off" autocapitalize="words" spellcheck="false" aria-label="Name">`);
  name.querySelector('input').addEventListener('change', e => { const v = e.target.value.trim().slice(0, 16); profile.name = v || 'Runenwächter'; e.target.value = profile.name; save(); render(); });
  body.append(name);
  const reset = el('button', 'textBtn warnung', 'Spielstand löschen');
  reset.addEventListener('click', () => {
    const d = el('div', '', '<h3>Wirklich alles löschen?</h3><p>Trophäen, Karten, Gold und Bernstein sind danach weg. Zurückholen lässt sich nichts.</p>');
    const row = el('div', 'btns'), yes = el('button', 'btn danger', 'Alles löschen');
    yes.addEventListener('click', () => { const keep = profile.set, snd = profile.sound; profile = P.newProfile(); profile.set = keep; profile.sound = snd; profile.seenHelp = true; P.ensureDay(profile, today()); save(); closeSheet(); sheetDismiss = null; show('home'); });
    row.append(closeBtn('Behalten', showSettings), yes); d.append(row);
    sheetDismiss = null; openSheet(d, true);
  });
  body.append(reset);
  simpleSheet('Einstellungen', body, false);
}

// Deck-Würfel: schlägt ein bewährtes Deck vor (deckwuerfel.js) – ansehen, noch einmal würfeln oder in den gewählten Deck-Platz übernehmen
const rolled = [];
function showRoll() {
  const r = rollDeck(profile, Math.random, { avoid: rolled.slice(-5) });
  if (!r) { toast('Dafür brauchst du mindestens acht Karten.', 2200); return; }
  rolled.push(r.deck);
  const miss = r.swaps.length, far = miss > 4;
  const note = r.full ? 'Ein bewährtes Deck, und du hast alle acht Karten.'
    : far ? `Für „${r.name}“ fehlen dir noch ${miss} Karten. Dieses Deck ist aus deinen ähnlichsten gebaut.`
    : `Ein bewährtes Deck. ${miss === 1 ? 'Eine Karte fehlt dir noch' : `${miss} Karten fehlen dir noch`}, dafür springt ein: ${undListe(r.swaps.map(([a, b]) => `<b>${CARDS[b].name}</b> für ${CARDS[a].name}`))}.`;
  const d = el('div', 'wurf', `<h3>${far ? 'Gemischtes Deck' : r.name}</h3><p>${note}</p>`);
  const grid = el('div', 'grid');
  for (const id of r.deck) grid.append(cardEl(id, { lvl: profile.cards[id].lvl, tag: 'div' }));
  d.append(grid, el('dl', 'tafelwerk', `<div><dt>Kraft im Schnitt</dt><dd>${deckAvg(r.deck).toFixed(1).replace('.', ',')}</dd></div>${r.wr ? `<div><dt>Vorlage gewinnt in der höchsten Arena<small>${fmt(r.battles)} Kämpfe, Stand ${META_STAND.split('-').reverse().join('.')}</small></dt><dd>${String(r.wr).replace('.', ',')} %</dd></div>` : ''}<div><dt>Kommt auf den Platz</dt><dd>${esc(profile.names[profile.slot])}</dd></div>`));
  const row = el('div', 'btns'), again = el('button', 'btn', '<span class="ico wuerfel"></span>Neu würfeln'), ok = el('button', 'btn primary', 'Übernehmen');
  again.addEventListener('click', () => { sfx('flip'); showRoll(); });
  ok.addEventListener('click', () => { if (!applyDeck(profile, r.deck)) return; swap = null; save(); sfx('upgrade'); closeSheet(); renderDeck(); toast(`„${r.name}“ liegt jetzt in ${profile.names[profile.slot]}`, 2200); });
  row.append(again, ok); d.append(row);
  sheetDismiss = () => { closeSheet(); sheetDismiss = null; };
  const zu = el('button', 'textBtn', 'Mein Deck behalten'); zu.addEventListener('click', () => { sfx('click'); sheetDismiss(); }); d.append(zu);
  openSheet(d, false);
}
$('#rollBtn').addEventListener('click', () => { sfx('click'); showRoll(); });

// Entwickler-Werkzeug: alle Karten und Türme auf eine Stufe setzen – nach oben wie nach unten, sofort wirksam
function showLevelTool() {
  const d = el('div', '', '<p>Setzt <b>alle</b> deine Karten und Türme auf die gewählte Stufe. Über 16 geht es nur hier: Dort wächst jede Stufe um 5 statt um 10 Prozent. Kartenstände und Gold bleiben.</p>');
  const box = el('div', 'tasten');
  for (const l of [...Array.from({ length: P.MAX_LEVEL }, (_, i) => i + 1), 20, 25, 30, 35, 40, 45, 50]) { const b = el('button', '', String(l)); b.addEventListener('click', () => { P.setAllLevels(profile, l); save(); sfx('upgrade'); artCache.clear(); render(); toast(`Alle Karten auf Stufe ${l}`, 1800); for (const x of box.children) x.classList.toggle('on', x === b); }); box.append(b); }
  d.append(box);
  simpleSheet('Kartenstufen', d, false);
}

// Klangprobe: jeder Klang als Knopf – so lässt sich sagen, welcher nicht gefällt (der Name steht auf dem Knopf)
// Sichtbare Namen in der Klangprobe; was hier fehlt, heißt wie seine Kennung
const KLANGNAMEN = { click: 'Taste', tab: 'Reiter', error: 'Geht nicht', kasse: 'Kasse', buy: 'Kauf', chest: 'Truhe', coin: 'Münze', flip: 'Karte wenden', upgrade: 'Aufwertung', deploy: 'Aufstellen', deploy_leicht: 'Leichte Truppe', deploy_schwer: 'Schwere Truppe', deploy_schwarm: 'Schwarm', deploy_luft: 'Flieger', deploy_bau: 'Gebäude', hit: 'Treffer', heavy: 'Schwerer Hieb', shoot: 'Schuss', tower: 'Turmschuss', scatter: 'Schrot', hook: 'Haken', pulse: 'Welle', charge: 'Ansturm', shield: 'Schild', fuse: 'Lunte', morph: 'Verwandlung', pop: 'Zerplatzen', launch: 'Abschuss', cast: 'Zauber', ability: 'Fähigkeit', bless: 'Segen', wake: 'Erwachen', horn: 'Horn', tick: 'Uhr', tick_hoch: 'Uhr, letzte Sekunden', win: 'Sieg', lose: 'Niederlage', draw: 'Unentschieden', sitzt: 'Hieb sitzt', prallt: 'Hieb prallt ab', geroellfeld: 'Geröllfeld', pfeil_treffer: 'Pfeiltreffer', magie_treffer: 'Magietreffer', voll: 'Kraft voll', rune_tod: 'Runenform fällt', held_tod: 'Held fällt', rune_auf: 'Runenform tritt an', held_auf: 'Held tritt an' };
function showSoundTest() {
  const d = el('div', '', `<p>${samplesReady() ? 'Tippe einen Klang an. Manche haben mehrere Fassungen, dann lohnt es sich, öfter zu tippen.' : 'Die Aufnahmen laden noch. Bis dahin hörst du die erzeugten Töne.'}</p>`);
  const box = el('div', 'tasten breit');
  for (const n of SOUND_NAMES) { const b = el('button', '', KLANGNAMEN[n] || n[0].toUpperCase() + n.slice(1).replace(/_/g, ' ')); b.addEventListener('click', () => { unlock(); sfx(n); }); box.append(b); }
  d.append(box);
  simpleSheet('Klangprobe', d, false);
}

// Alles freischalten und auf Höchststufe setzen (zum Ausprobieren) – mit Rückfrage, weil es sich nicht zurücknehmen lässt
function showUnlockAll() {
  const d = el('div', '', `<h3>Alles freischalten?</h3><p>Du bekommst die letzte Arena, <b>alle Karten und Türme auf Stufe ${P.MAX_LEVEL}</b>, alle Runen- und Heldenformen, alle Feldherren, alle Grade der Belagerung und reichlich Gold, Bernstein und Heldenmünzen.</p><p class="small">Zurücknehmen lässt sich das nicht. Willst du den jetzigen Stand behalten, sichere ihn vorher unter „Spielstand sichern“.</p>`);
  const row = el('div', 'btns'), yes = el('button', 'btn primary', 'Freischalten');
  yes.addEventListener('click', () => {
    const n = P.unlockAll(profile);
    save(); sfx('upgrade'); closeSheet(); sheetDismiss = null; render(); show('cards');
    toast(`Alles freigeschaltet: ${n} Karten auf Stufe ${P.MAX_LEVEL}`, 2600);
  });
  row.append(closeBtn('Abbrechen'), yes); d.append(row);
  sheetDismiss = null; openSheet(d, true);
}

// Ein Spielstand, der sich nicht lesen ließ, liegt unter eigenem Schlüssel weiter bereit: beim Start gezeigt, später über „Spielstand sichern“
const alterText = () => { let t = kaputt; try { t = t || localStorage.getItem(`${KEY}-sicherung`) || ''; } catch { /* gesperrt */ } return t; };
function showAlt() {
  const d = el('div', 'transfer', `<p>${kaputt ? 'Der gespeicherte Spielstand ließ sich nicht lesen, das Spiel beginnt von vorn. Der alte Text ist aufgehoben und steht hier zum Kopieren.' : 'Dieser Spielstand ließ sich früher einmal nicht lesen. Sein Text ist aufgehoben.'}</p><p>Hast du früher unter „Spielstand sichern“ einen Text kopiert, setze ihn dort wieder ein.</p>`), ta = el('textarea');
  ta.value = alterText(); ta.readOnly = true; ta.rows = 6; ta.setAttribute('aria-label', 'Alter Spielstand als Text'); d.append(ta); simpleSheet(kaputt ? 'Spielstand nicht lesbar' : 'Alter Spielstand', d);
}
function showTransfer() {
  const body = el('div', 'transfer');
  const code = btoa(unescape(encodeURIComponent(JSON.stringify(profile))));
  body.append(el('p', '', 'Dein Spielstand liegt nur in diesem Browser. Kopiere diesen Text und füge ihn auf dem anderen Gerät an derselben Stelle ein.'));
  const ta = el('textarea'); ta.value = code; ta.rows = 6; ta.setAttribute('aria-label', 'Spielstand als Text'); ta.spellcheck = false;
  body.append(ta);
  const row = el('div', 'btns'), copy = el('button', 'btn primary', 'Kopieren'), load = el('button', 'btn', 'Text laden');
  const msg = el('p', 'meldung', 'Zum Laden: Text im Feld durch den vom anderen Gerät ersetzen, dann „Text laden“.');
  copy.addEventListener('click', async () => {
    ta.value = code; ta.select();
    try { await navigator.clipboard.writeText(code); msg.textContent = 'Kopiert.'; } catch { try { document.execCommand('copy'); msg.textContent = 'Kopiert.'; } catch { msg.textContent = 'Das Kopieren hat nicht geklappt. Markiere den Text von Hand und kopiere ihn.'; } }
  });
  load.addEventListener('click', () => {
    const raw = ta.value.trim();
    if (!raw || raw === code) { msg.textContent = 'Füge zuerst den Text vom anderen Gerät ein.'; return; }
    try {
      const data = JSON.parse(decodeURIComponent(escape(atob(raw))));
      if (!data || typeof data !== 'object' || !data.cards) throw new Error('kein Spielstand');
      profile = P.loadProfile(data); P.ensureDay(profile, today()); save(); applySettings();
      closeSheet(); sheetDismiss = null; show('home');
    } catch { msg.textContent = 'Das ist kein vollständiger Spielstand. Kopiere den Text noch einmal ganz, vom ersten bis zum letzten Zeichen.'; sfx('error'); }
  });
  row.append(copy, load); body.append(msg, row);
  if (alterText()) { const alt = el('button', 'textBtn', 'Text eines unlesbaren Spielstands zeigen'); alt.addEventListener('click', () => { sfx('click'); showAlt(); }); body.append(alt); }
  simpleSheet('Spielstand sichern', body);
}

// Alles für unterwegs: sämtliche Bilder (Figuren, Karten, Arenen) auf einmal in den Offline-Speicher holen (offline.js, sw.js); sonst kommen sie beim ersten Anblick
function showOffline() {
  const d = el('div', 'unterwegs'), bar = el('div', 'strecke', '<i style="width:0%"></i>'), fill = bar.querySelector('i'), text = el('p', 'standZeile', 'Wird geprüft …');
  const go = el('button', 'btn primary ganz', 'Jetzt laden'), note = el('p', 'small', '');
  const zeig = (da, alle) => { fill.style.width = `${alle ? Math.round(100 * da / alle) : 0}%`; text.textContent = `${fmt(da)} von ${fmt(alle)} Bildern gespeichert`; bar.classList.toggle('voll', alle > 0 && da >= alle); };
  const stand = s => {
    zeig(s.da, s.alle); const voll = s.da >= s.alle; go.disabled = voll; go.textContent = voll ? 'Alles gespeichert' : s.da ? 'Rest laden' : 'Jetzt laden';
    note.textContent = voll ? 'Du kannst jetzt ganz ohne Netz spielen.' : `Es fehlen noch etwa ${Math.max(1, Math.round(s.mb))} MB.`;
    return voll;
  };
  go.disabled = true;
  if (!offline.bereit()) { text.textContent = 'Der Speicher ist noch nicht bereit'; note.textContent = 'Schließe das Spiel einmal ganz und öffne es neu. Danach lässt sich hier alles laden.'; }
  else if (offline.laeuft()) hole();   // das Blatt war zu, das Laden lief weiter
  else offline.stand().then(stand, () => { text.textContent = 'Der Stand lässt sich gerade nicht lesen'; go.disabled = false; });
  go.addEventListener('click', () => { if (go.disabled) return; sfx('click'); hole(); });
  async function hole() {
    go.disabled = true; go.innerHTML = '<span class="spin"></span>Lädt'; note.textContent = 'Lass das Spiel so lange offen. Schon Geladenes bleibt, auch wenn es abbricht.'; offline.stand().then(s => zeig(s.da, s.alle), () => {});
    try { if (navigator.storage && navigator.storage.persist) await navigator.storage.persist(); } catch { /* ohne Zusage geht es auch */ }
    wakeLock(true);   // schläft der Bildschirm ein, hält das Handy das Laden an
    let s = null; try { s = await offline.laden(zeig); } catch { /* unten gemeldet */ }
    if ($('#battle').hidden) wakeLock(false);
    if (!d.isConnected) return;   // das Blatt ist zu
    if (s && stand(s)) sfx('upgrade');
    else { go.disabled = false; go.textContent = 'Weiterladen'; note.textContent = s && s.voll ? 'Der Speicher des Geräts ist voll. Schaffe Platz und tippe noch einmal.' : 'Einiges kam nicht an. Prüfe die Verbindung und tippe noch einmal.'; sfx('error'); }
  }
  d.append(el('p', '', 'Bilder kommen sonst erst, wenn du sie zum ersten Mal siehst. Hier holst du alle auf einmal, am besten im WLAN. Danach läuft das Spiel ohne Netz.'), text, bar, note, go);
  simpleSheet('Für unterwegs laden', d);
}
function showAbout() {
  const zeile = (k, v) => `<div><dt>${k}</dt><dd>${v}</dd></div>`;
  const body = el('div', 'impressum', `<p>Ein eigenständiges Kartenspiel in Echtzeit gegen den Computer. Es läuft ganz auf deinem Gerät: kein Konto, keine Werbung, keine Käufe, keine Datenübertragung.</p>
<dl class="tafelwerk">${zeile('Version', '<span id="ver">–</span>')}${zeile('Karten', CARD_IDS.length)}${zeile('Runenformen', Object.keys(RUNES).length)}${zeile('Turmarten', TOWER_IDS.length)}${zeile('Arenen', P.ARENAS.length)}${zeile('Einsätze im Feldzug', Feld.EINSAETZE.length)}</dl>
<h4>Fremde Arbeit, dankbar benutzt</h4>
<ul class="quellen">
<li><b>Schriften</b> Grenze Gotisch und Grenze (The Grenze Project Authors, Omnibus-Type) und Alegreya Sans (The Alegreya Sans Project Authors, Huerta Tipográfica), alle unter der SIL Open Font License 1.1.</li>
<li><b>Bodentexturen</b> von Poly Haven, gemeinfrei unter CC0.</li>
<li><b>Grundkörper der Figuren</b> aus den Human Base Meshes des Blender Studio, CC0.</li>
<li><b>Klänge</b> aus freien Sammlungen von OpenGameArt, CC0.</li>
<li><b>Darstellung</b> mit three.js, MIT-Lizenz, © three.js-Autoren.</li>
</ul>
<p class="small" id="viewInfo">Anzeige dieses Geräts: ${Object.entries(viewInfo).map(([k, v]) => `${k} ${v}`).join(', ')}</p>`);
  simpleSheet('Über Runenfurt', body, false);
  fetch('./sw.js').then(r => r.text()).then(t => { const m = t.match(/VERSION = '([^']+)'/); const v = $('#ver'); if (m && v) v.textContent = m[1].replace('runenfurt-', ''); }).catch(() => {});
}

// ---- Spielmodi und Bosskämpfe ------------------------------------------------------------------
// Auswahlseite der Spielmodi: Ereignisse, Serien, Rangliste, Bosse (modi-ui.js)
function showModes(tab) { modiUi.sheet(tab); }

// Kartenwahl: vier Runden, je zwei Karten – eine für mich, die andere für den Gegner
function startDraft(extra = {}) {   // extra: weitere Angaben für startBattle (Kartenwahl als Wochenereignis)
  let s = ((Number(params.get('seed')) || Date.now()) >>> 0) || 1;
  const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  const pairs = P.draftPairs(rnd), picks = [];
  for (const pr of pairs) for (const id of pr) art(id);
  const step = () => {
    const i = picks.length, d = el('div', 'draft');
    if (i === 4) {
      const [mine, foe] = P.draftDecks(pairs, picks, rnd);
      d.append(el('h3', '', 'Dein Deck steht'), el('p', 'small', 'Vier hast du gewählt, vier hat dir der Gegner überlassen. Beide Seiten spielen auf gleicher Stufe.'));
      const grid = el('div', 'grid'); for (const id of mine) grid.append(cardEl(id, { tag: 'div' })); d.append(grid);
      const row = el('div', 'btns'), go = el('button', 'btn primary', 'In den Kampf');
      go.addEventListener('click', () => { sfx('click'); startBattle({ mode: 'wahl', ...extra, decks: [mine, foe] }); });
      row.append(closeBtn('Abbrechen'), go); d.append(row);
    } else {
      d.append(modiUi.runde('Kartenwahl', i, 4, 'Nimm eine Karte. Die andere bekommt dein Gegner.'));
      const row = el('div', 'draftRow');
      pairs[i].forEach((id, k) => {
        const b = el('button', 'draftPick press');
        b.append(cardEl(id, { tag: 'div' }), modiUi.zettel(id));
        b.addEventListener('click', () => { sfx('click'); picks.push(k); step(); });
        row.append(b);
      });
      d.append(row, modiUi.reihe('Du nimmst', picks.map((k, j) => pairs[j][k]), 4), modiUi.reihe('Der Gegner bekommt', picks.map((k, j) => pairs[j][1 - k]), 4, 'foe'));
      const row2 = el('div', 'btns one'); row2.append(closeBtn('Abbrechen')); d.append(row2);
    }
    sheetDismiss = null; openSheet(d, false);
  };
  step();
}

// ---- Kampf -------------------------------------------------------------------------------------
const B = { arena: null, g: null, ai: null, auto: null, acc: 0, last: 0, sel: null, ghost: null, paused: false, running: false, endAt: 0, drag: null, flags: {}, hand: [], next: null };
// Belagerung (Überleben): Lager, Ansagen im Kampf und Morgenbericht stehen in ueberleben-ui.js
const survUi = createSurvUi({ el, fmt, esc, sfx, B, P, cardEl, kopf: blattKopf, ortBild: () => new URL(ortUrl(profile.arena), document.baseURI).href, banner: (t, a) => banner(t, a), toast: (t, ms) => toast(t, ms), openSheet, closeSheet, setDismiss: fn => { sheetDismiss = fn; }, profile: () => profile, save, today, start: o => startBattle(o),
  mileRow, collected: (b, loot, title, dann) => collected(b, loot, title, dann), askHelp: go => { if (!profile.seenHelp) showHelp(go); else go(); }, heim: () => { if (screen === 'battle') { B.running = false; show('home'); } else stageSync(); }, modi: () => { stageSync(); showModes(); } });
const modiUi = createModiUi({ el, fmt, sfx, P, profile: () => profile, save, today, start: o => startBattle(o), draft: o => startDraft(o), surv: () => survUi.sheet(), survOpen: () => survUi.open(), openSheet, closeSheet, setDismiss: fn => { sheetDismiss = fn; }, cardEl, art, gemaelde: (...a) => gemaelde(...a),
  rewardParts, mileRow, collected: (b, loot, title, dann) => collected(b, loot, title, dann), askHelp: go => { if (!profile.seenHelp) showHelp(go); else go(); }, untilMidnight, render: () => render(), home: () => { closeSheet(); B.running = false; show('home'); }, fast: () => SPEED > 1,
  rnd: () => { let q = ((Number(params.get('seed')) || Date.now()) >>> 0) || 1; return () => ((q = (q * 1664525 + 1013904223) >>> 0) / 4294967296); } });

const rand = { oben: 0, unten: 0, mehr: 0 };
const feldUi = createFeldzugUi({ el, sfx, P, profile: () => profile, save, start: o => { if (profile.seenHelp) startBattle(o); else showHelp(() => startBattle(o)); }, rewardParts, kopf: blattKopf, closeSheet: () => { closeSheet(); sheetDismiss = null; }, sheet: d => { sheetDismiss = () => { closeSheet(); sheetDismiss = null; }; openSheet(d, false); } });
function layout() {
  const cs = getComputedStyle($('#probe'));
  const sat = parseFloat(cs.paddingTop) || 0, sab = parseFloat(cs.paddingBottom) || 0;
  const vw = window.innerWidth, vh = appHeight(sat);
  const root = getComputedStyle(document.documentElement);
  const hud = parseFloat(root.getPropertyValue('--hud')) || 44, panel = parseFloat(root.getPropertyValue('--panel')) || 148;
  // Der feindliche Bergfried trägt Stufe und Leben über dem Dach: Die Zeile unter der Uhr und die Auftragsleiste (feldzug-ui.js) brauchen ihren Platz darüber, auch wenn der Anführer erst später kommt
  const m = B.g && B.g.regie && B.g.regie.m, leiste = B.nacht ? 42 : !m ? 10 : m.boss ? 52 : m.art === 'steine' ? 46 : m.wellen ? 28 : 10;
  rand.oben = sat + hud + leiste; rand.unten = sab + panel - 6;
  renderer.resize(vw, vh, Math.min(3, window.devicePixelRatio || 1), B.arena ?? profile.arena);   // das Bild füllt den Schirm, das Feld liegt zwischen Anzeige und Hand
  renderer.setInset(rand.oben + rand.mehr, rand.unten);
}
window.addEventListener('resize', layout);
window.addEventListener('orientationchange', () => setTimeout(layout, 300));

// opts: { training } Übungskampf · { mode } Spielmodus (bei 'wahl' mit decks) · { boss } Bosskampf der Arena
function startBattle(opts) {
  opts = opts === true ? { training: true } : opts || {};
  dayCheck();   // App über Mitternacht offen: der Kampf zählt für den neuen Tag
  closeSheet(); sheetDismiss = null;
  if (preview) preview.stop();   // die Kartenvorschau gibt den Zeichner frei
  unlock();
  const nacht = opts.mode === 'ansturm' ? U.beginne(opts.lauf) : null;   // Belagerung: der Laufstand sagt, was diese Nacht bringt
  if (opts.mode === 'ansturm') { if (!nacht) return survUi.sheet(); save(); }
  const seed = nacht ? nacht.seed : (Number(params.get('seed')) || Date.now()) >>> 0;
  let s = seed || 1;
  const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  const mode = opts.mode || null, boss = opts.boss ?? null;
  let ms = null, decks = [profile.deck, P.opponentDeck(profile, rnd)], levels = [P.playerLevels(profile, Date.now()), P.opponentLevels(profile, profile.level)], rules = {}, aiLevel = profile.level;
  B.foe = P.opponentName(rnd); B.label = '';
  const foeTower = P.opponentTower(profile, rnd);
  levels[1].towerType = foeTower; levels[1].outer = Math.max(P.startLevel(foeTower), levels[1].tower);   // keine Turmkarte steht unter der Startstufe ihrer Seltenheit
  const einsatz = opts.feld ? Feld.einsatz(opts.feld) : null;
  if (einsatz) {
    const A = Feld.aufstellung(einsatz, P.towerLevel(profile));
    decks[1] = A.deck; levels[1] = A.levels; rules = A.rules; aiLevel = A.ki; B.foe = einsatz.gegner; B.label = Feld.ART[einsatz.art][0];
  } else if (boss != null) {
    const set = P.bossSetup(profile, boss);
    decks[1] = set.deck; levels[1] = set.levels; rules = set.rules; aiLevel = 'schwer'; B.foe = P.BOSSES[boss].name; B.label = 'Bosskampf';
  } else if (mode) {
    const even = () => [P.evenLevels(profile, profile.towerSel), P.evenLevels(profile, mode === 'spiegel' ? profile.towerSel : foeTower)];
    ms = Modi.battle(profile, opts, today(), rnd);   // Regeln, Decks und Gegner des Modus (modi.js)
    if (ms) {
      rules = ms.rules || {}; B.label = ms.label;
      if (ms.decks) decks = ms.decks;
      if (ms.even) levels = even();
      if (ms.levels) levels[1] = { ...ms.levels, towerType: foeTower, outer: Math.max(P.startLevel(foeTower), ms.levels.tower) };
      if (ms.ai) aiLevel = ms.ai;
    } else { rules = P.modeRules(profile, mode); B.label = P.MODES[mode] ? P.MODES[mode].name : ''; }
    if (nacht) { decks = nacht.decks; levels = nacht.levels; rules = nacht.rules; B.foe = nacht.name; B.label = `Nacht ${opts.lauf.nacht}`; }
  }
  // Deck-Plätze gelten für beide Seiten: Helden und Runenformen nur auf ihren Plätzen. Das eigene Deck ist schon geordnet,
  // gewürfelte und gewählte Decks werden es hier. Bosse sind ausgenommen.
  const slotted = (s, order) => {
    if (order) decks[s] = P.slotOrder(decks[s], profile.arena, { runes: levels[s].runes || [], forms: levels[s].forms || [] });
    const forms = P.slotForms(decks[s], levels[s].forms || [], profile.arena);
    levels[s] = { ...levels[s], forms, runes: P.slotRunes(decks[s], levels[s].runes || [], profile.arena).filter(id => !forms.includes(id)) };
  };
  if (!nacht) slotted(0, !!(ms && ms.order));
  if (boss == null && !einsatz && !nacht) slotted(1, !(ms && ms.decks && !ms.order));   // Spiegelkampf: beide Decks bleiben, wie sie sind
  for (const id of decks[0]) art(id); // Kartenbilder vor dem Kampf erzeugen
  const opp = levels[1];
  if (!nacht) levels[0] = { ...levels[0], feldherr: profile.feld.held };   // Feldherren: der eigene immer, der Gegner ab der dritten Arena
  if (!einsatz && !nacht && profile.arena >= 2) levels[1] = { ...levels[1], feldherr: FELDHERR_IDS[Math.floor(rnd() * FELDHERR_IDS.length)] };
  B.g = sim.createGame({ seed, decks, levels, rules });
  B.nacht = nacht ? opts.lauf : null;
  B.ai = nacht || (einsatz && !aiLevel) ? null : createAi(aiLevel);
  B.auto = AUTO ? createAi(AUTO) : null;
  for (const a of [B.ai, B.auto]) if (a) a.capMs = 2.5;   // Vorausdenken des Gegners: höchstens 2,5 ms je Regeltakt, damit kein Bild ruckelt (denken.js)
  B.opts = opts;
  B.arena = einsatz ? einsatz.ort : boss != null ? boss : profile.arena; // ein Boss empfängt in seiner eigenen Arena
  B.level = profile.level; B.ki = aiLevel || ''; B.oppLvl = opp.lvl; B.training = !!opts.training;
  B.count = { played: {}, spells: 0, abilities: 0 };
  B.slowT = 0;
  B.acc = 0; B.last = performance.now(); B.sel = null; B.ghost = null; B.drag = null; B.fieldPtr = null; floatCard(null); B.paused = false; B.endAt = 0; B.flags = {}; B.hand = []; B.next = null; B.booked = false; rand.mehr = 0;
  $('#foeName').textContent = B.foe;
  renderer.reset();
  survUi.start(B.g);   // Belagerung: Lagerseite weg, Anzeige der Nacht an (sonst aus)
  show('battle');
  layout();
  updateHud(true);
  // Erst laden, dann kämpfen: Die Uhr läuft los, wenn alle Figuren beider Decks auf der Grafikkarte liegen (sonst ruckelt jede bei ihrem ersten Auftritt).
  const g0 = B.g, go = () => {
    if (B.g !== g0 || !B.loading) return;
    B.loading = false; B.last = performance.now(); B.fps = null; ladeWeg();
    banner(einsatz ? einsatz.name : boss != null ? `${B.foe}` : opts.training ? 'Übungskampf' : B.label || 'Die Furt ruft');
    const kurz = nacht ? survUi.kurz() : einsatz ? feldUi.kurz(einsatz) : boss != null ? P.BOSSES[boss].text : '';   // Der ganze Satz stand schon auf dem Ladebildschirm und steht im Pausenblatt
    if (kurz) toast(kurz, 3600);
    if (renderer.fehlend()) toast('Einige Bilder sind noch nicht geladen. Dafür stehen Scheiben im Feld.', 4500);
    sfx('horn');
  };
  B.loading = true;
  if (renderer.prepare) {
    const t0 = performance.now(), kurz = SPEED > 1 || AUTO ? 0 : 1100, dann = () => setTimeout(go, Math.max(0, kurz - (performance.now() - t0)));   // steht mindestens gut eine Sekunde, sonst blitzt er nur auf
    ladeBild({ ort: B.arena, titel: einsatz ? einsatz.name : nacht ? B.label : '', gegner: nacht ? nacht.gegner : B.foe, feldherr: levels[1].feldherr || '', banner: einsatz ? einsatz.banner : '', satz: einsatz ? Feld.ART[einsatz.art][1] : boss != null ? P.BOSSES[boss].text : nacht ? survUi.satz() || nacht.satz : `Die Karten drüben stehen auf Stufe ${opp.lvl}.` });
    Promise.resolve(renderer.prepare(B.g, (n, of) => { if (B.g === g0 && B.loading) ladeStand(n / of); })).then(dann, dann);
    setTimeout(go, 20000);   // hängt das Netz, geht es trotzdem los; fehlende Figuren erscheinen dann, sobald sie da sind
  } else go();
  wakeLock(true);
  if (!B.running) { B.running = true; requestAnimationFrame(frame); }
}

// Eine Krone springt aus dem Schutt des gefallenen Turms, hängt einen Augenblick und fällt im Bogen zur Anzeige oben: Messing, wenn sie mir gehört, Siegelrot beim Gegner
function flyCrown(ev) {
  if (!renderer.toScreen || SPEED > 1) return;
  const mein = ev.side === 1, target = $(mein ? '#crownMe' : '#crownFoe');
  const da = () => { bump(target); sfx('coin'); };
  if (calm()) return da();
  const from = renderer.toScreen(ev.x, ev.y, 2.4), to = target.getBoundingClientRect(), dx = to.left + to.width / 2 - from.x, dy = to.top + to.height / 2 - from.y, seit = (dx < 0 ? -1 : 1) * 52;
  const c = el('span', `ico crown kroneFlug${mein ? '' : ' feind'}`);
  c.style.left = `${from.x - 16}px`; c.style.top = `${from.y - 16}px`;
  document.body.append(c);
  const bahn = [{ transform: 'translate(0, 6px) scale(.3)', opacity: 0, offset: 0 }, { transform: 'translate(0, -30px) scale(2.7)', opacity: 1, offset: 0.15 }, { transform: 'translate(0, -34px) scale(2.4)', opacity: 1, offset: 0.42 }];
  for (let k = 1; k <= 8; k++) { const q = (k / 8) ** 1.7; bahn.push({ transform: `translate(${dx * q + Math.sin(Math.PI * q) * seit}px, ${-34 + (dy + 34) * q}px) scale(${2.4 - 1.5 * q})`, opacity: 1, offset: 0.42 + 0.58 * k / 8 }); }
  c.animate(bahn, { duration: 1100 }).onfinish = () => { c.remove(); da(); };
}

// ---- Ladebildschirm: das Gemälde des Orts, wer dort wartet und unter wessen Banner, darunter der Balken --------------------
const ortUrl = i => `./ui/orte/${String(i + 1).padStart(2, '0')}.webp`;
const gemaelde = (i, cls = '') => `<div class="gemaelde${cls ? ` ${cls}` : ''}"><i style="background-image:url(${ortUrl(i)})"></i></div>`;   // von oben gemaltes Feld, im Stil nach hinten gekippt
const RAT = [   // Ratschläge zum Lesen beim Laden: alles steht so in taktik.js
  'Stich durchbohrt schwere Rüstung. An Knochen gleitet er ab.', 'Wucht zertrümmert Knochen und Stein. Durch Geister geht sie hindurch.', 'Klingen gehen durch Leder und Stoff. An schwerem Stahl werden sie stumpf.', 'Magie zerreißt Geister. Stein lässt sie kalt.',
  'Jeder gehaltene Furtstein bringt dir zwölf Prozent mehr Kraft.', 'Wer Feinde bezwingt, steigt auf. Ein Veteran schlägt härter und hält mehr aus.', 'Der Befehl deines Feldherrn lädt sich mit der Kraft auf, die du ausgibst.',
];
function ladeBild({ ort, titel, gegner, feldherr, banner = '', satz }) {
  const L = $('#lade');
  L.className = ''; L.hidden = false;
  L.innerHTML = `${gemaelde(ort)}<div class="ladeText"><p class="ladeOrt">${titel ? P.ARENAS[ort].name : 'Dein Heer rückt aus nach'}</p><h2>${titel || P.ARENAS[ort].name}</h2>${gegner ? `<div class="ladeFeind"><small>Gegner</small><b>${esc(gegner)}</b></div>` : ''}${satz ? `<p class="ladeSatz">${satz}</p>` : ''}${feldherr ? `<div class="ladeBanner">${banner ? '' : `<span class="fh ${feldherr}"></span>`}<p><b>Unter dem Banner ${banner || `von ${FELDHERREN[feldherr].name}`}</b><strong>${FELDHERREN[feldherr].befehl}.</strong> ${FEIND_BEFEHL[feldherr]}</p></div>` : ''}<div class="ladeZug" role="progressbar" aria-label="Figuren werden geladen"><i></i></div><p class="ladeRat">${RAT[Math.floor(Math.random() * RAT.length)]}</p></div>`;
}
const ladeStand = q => { const b = $('#lade .ladeZug i'); if (b) b.style.transform = `scaleX(${q})`; };
function ladeWeg() { const L = $('#lade'); if (L.hidden) return; ladeStand(1); L.classList.add('weg'); setTimeout(() => { if (L.classList.contains('weg')) { L.hidden = true; L.replaceChildren(); } }, calm() || SPEED > 1 ? 0 : 320); }
let bannerT = 0;
// Die letzten zehn Sekunden (der Spielzeit und der Verlängerung): jede Sekunde springt als große Zahl in die Bildmitte
let countT = 0;
function countdown(n) { const c = $('#count'); c.hidden = true; void c.offsetWidth; c.textContent = n; c.classList.toggle('last', n <= 3); c.hidden = false; clearTimeout(countT); countT = setTimeout(() => { c.hidden = true; }, 940); }
function banner(text, art = '') { const b = $('#banner'); b.className = art; b.hidden = true; void b.offsetWidth; b.textContent = text; b.hidden = false; clearTimeout(bannerT); bannerT = setTimeout(() => { b.hidden = true; }, 2000); }
let toastT = 0;
// Hinweisstreifen: im Kampf der Streifen über der Kartenleiste, im Menü ein eigener über der Reiterleiste (der Streifen des Kampfs liegt im Kampfbildschirm und wäre dort unsichtbar)
function toast(text, ms = 1300) {
  let t = $('#toast'), m = $('#menuToast');
  if ($('#battle').hidden) {
    if (!m) { m = el('div', 'menuToast'); m.id = 'menuToast'; m.setAttribute('role', 'status'); $('#menu').append(m); }
    t.hidden = true; t = m; t.classList.remove('in'); void t.offsetWidth; t.classList.add('in');
  } else if (m) m.hidden = true;
  t.textContent = text; t.hidden = false; clearTimeout(toastT); toastT = setTimeout(() => { t.hidden = true; }, ms);
}

let lock = null;
async function wakeLock(on) {
  try {
    if (on && navigator.wakeLock && !lock) { lock = await navigator.wakeLock.request('screen'); lock.addEventListener('release', () => { lock = null; }); }
    else if (!on && lock) { await lock.release(); lock = null; }
  } catch { /* nicht überall verfügbar */ }
}

// ---- Welcher Klang zu welchem Ereignis (audio.js) ---------------------------------------------------------------
// Aufstellen klingt nach dem Gewicht der Karte, Treffer und Schüsse nach der Waffe, das Fallen nach der Größe.
const MELEE_SOUND = { slash: 'klinge', stich: 'klinge', bite: 'biss', slam: 'wucht', punch: 'hit', heilig: 'magie_treffer', blitz: 'funkenschlag', frost: 'magie_treffer', glutsplitter: 'magie_treffer', bomb: 'heavy', shell: 'heavy' };
const SHOT_SOUND = { arrow: 'bogen', orb: 'magie', rock: 'wurf', blade: 'klinge' }, SHOT_HIT = { arrow: 'pfeil_treffer', orb: 'magie_treffer' };
const shotOf = from => (from !== '_' && Object.hasOwn(PROJECTILES, from) ? PROJECTILES[from] : null);
function deploySound(ev) {
  const c = CARDS[ev.card], u = c && c.type !== 'spell' ? UNITS[c.mix ? c.mix[0][0] : c.unit] : null;
  if (!u) return 'deploy';
  const n = c.mix ? c.mix.reduce((s, m) => s + m[1], 0) : c.count || 1;
  return c.type === 'building' ? 'deploy_bau' : u.air ? 'deploy_luft' : u.hp + (u.shield || 0) >= 2500 || (u.mass || 0) >= 15 ? 'deploy_schwer' : n >= 3 ? 'deploy_schwarm' : u.hp < 900 ? 'deploy_leicht' : 'deploy';
}
function hitSound(ev) {
  if (ev.heavy || ev.splash) return MELEE[ev.from] === 'slam' ? 'wucht' : 'heavy';
  const p = shotOf(ev.from);
  return p ? SHOT_HIT[p.kind] || 'hit' : MELEE_SOUND[MELEE[ev.from]] || 'hit';
}
function shootSound(ev) {
  const u = UNITS[ev.from], p = shotOf(ev.from);
  if (u && u.tower) return p && p.kind === 'rock' ? 'kanone' : 'tower';
  if (u && u.building && p && p.kind === 'rock') return 'kanone';
  return (p && SHOT_SOUND[p.kind]) || 'shoot';
}
const dieSound = ev => { const u = UNITS[ev.type] || UNITS[ev.model]; return ev.kind === 'building' ? 'einsturz' : u && u.hp + (u.shield || 0) >= 2000 ? 'sturz' : 'pop'; };

function handleEvents() {
  const g = B.g;
  for (const ev of g.events) {
    renderer.onEvent(ev);
    if (survUi.onEvent(ev)) continue;   // Belagerung: Ansagen und Klänge der Nacht
    const at = ev.x != null ? { x: ev.x } : null;   // woher der Klang kommt: links klingt links
    if (ev.t === 'deploy') { sfx(deploySound(ev), 'deploy', at); if (ev.rune) sfx('rune_auf', 'rune', at); else if (ev.hero) sfx('held_auf', 'rune', at); }
    else if (ev.t === 'ability') sfx(ev.id, 'ability');
    else if (ev.t === 'burst' || ev.t === 'impact') sfx('heavy', null, at);
    else if (ev.t === 'launch') sfx('wucht', null, at);   // Aufwärtshaken
    else if (ev.t === 'healaura') sfx('magie', 'heal', at);
    else if (ev.t === 'cast') sfx(ev.fx != null ? 'launch' : 'cast');
    else if (ev.t === 'aura') sfx('aura');
    else if (ev.t === 'banner') sfx('rune');
    else if (ev.t === 'rise') sfx('erde', null, at);   // etwas gräbt sich aus dem Boden
    else if (ev.t === 'die' && ev.kind !== 'tower') { sfx(dieSound(ev), 'pop', at); if (ev.rune) sfx('rune_tod', null, at); else if (ev.hero) sfx('held_tod', null, at); }
    else if (ev.t === 'spell') sfx(ev.spell, null, at);
    else if (ev.t === 'hit') sfx(hitSound(ev), 'hit', at);
    else if (ev.t === 'shoot') sfx(shootSound(ev), 'shoot', at);
    else if (ev.t === 'waffe') sfx(ev.gut ? 'sitzt' : 'prallt', null, at);   // Waffe gegen Rüstung
    else if (ev.t === 'charge') sfx('charge', null, at);
    else if (ev.t === 'beam') sfx('strahl', null, at);
    else if (ev.t === 'bless') sfx('bless');
    else if (ev.t === 'chain') sfx('funkenschlag');
    else if (ev.t === 'scatter') sfx('scatter');
    else if (ev.t === 'hook') sfx('hook');
    else if (ev.t === 'pulse') sfx('pulse');
    else if (ev.t === 'morph' || ev.t === 'hatch' || ev.t === 'curse' || ev.t === 'clone') sfx('morph');
    else if (ev.t === 'ench') sfx('heavy');
    else if (ev.t === 'die' && ev.kind === 'tower') { sfx('fall', null, at); setTimeout(() => sfx('krone'), 850); if (!ev.main && !g.over) banner(ev.side === 1 ? 'Turm gefallen' : 'Turm verloren', ev.side === 1 ? 'gut' : 'boese'); if (!B.nacht) flyCrown(ev); }
    else if (ev.t === 'wake') sfx('wake');
    else if (ev.t === 'shield' || ev.t === 'fuse') sfx(ev.t);
    else if (ev.t === 'kraft') { if (ev.side === 0) sfx('kraft'); }
    else if (ev.t === 'overtime') { sfx('horn'); banner('Verlängerung. Der nächste Turm entscheidet'); }
    else if (ev.t === 'rang') { if (ev.side === 0) { sfx('upgrade', null, at); if (ev.n >= 2) toast(`${RANG.name[ev.n]}`, 900); } }
    else if (ev.t === 'stein') { sfx(ev.side < 0 ? 'click' : 'rune', null, at); if (ev.side === 0 && !B.flags.stein) { B.flags.stein = true; toast('Furtstein gehalten: deine Kraft fließt schneller', 2200); } else if (ev.side === 1) toast('Der Feind hält einen Furtstein', 1500); }
    else if (ev.t === 'befehl') { sfx('horn'); banner(FELDHERREN[ev.id].befehl, ev.side ? 'boese' : 'gut'); }
    else if (ev.t === 'befehlbereit') { if (ev.side === 0) sfx('rune_bereit'); }
    else if (ev.t === 'droh') sfx('fuse', null, at);
    else if (ev.t === 'schlag' || ev.t === 'phase') sfx('heavy', null, at);
    else if (ev.t === 'wave') { sfx('wake'); if (ev.n) banner(ev.n === ev.of ? 'Letzte Welle' : `Welle ${ev.n}`, 'boese'); }
  }
  g.events.length = 0;
  if (!B.flags.double && !g.kraftFixed && !g.kraftPlan && g.phase === 'main' && g.time >= g.duration - 60) { B.flags.double = true; banner('Doppelte Kraft'); sfx('horn'); }
  if (!B.flags.triple && !g.kraftFixed && !g.kraftPlan && g.phase === 'over' && g.time >= g.duration + g.overtime - 60) { B.flags.triple = true; banner('Dreifache Kraft'); sfx('horn'); }
  const left = Math.ceil(sim.timeLeft(g));
  if (left <= 10 && left > 0 && left !== B.flags.tick && !g.over) { B.flags.tick = left; sfx(left <= 3 ? 'tick_hoch' : 'tick'); countdown(left); }
}

const fpsBox = $('#fps');
let fpsN = 0, fpsT = 0;
function frame(now) {
  if (!B.running) return;
  requestAnimationFrame(frame);
  const g = B.g;
  const dt = Math.min(0.1, (now - B.last) / 1000); B.last = now;
  if (!B.paused && !B.loading && !g.over && SPEED === 1 && !document.hidden) { // kommt das Gerät nicht mit, sinkt die Grafikgüte um eine Stufe
    const f = B.fps || (B.fps = { n: 0, t: 0, max: 0, skip: 90 });
    if (f.skip > 0) f.skip--; else { f.n++; f.t += dt; f.max = Math.max(f.max, dt); }
    if (f.t >= 3) {
      const fps = f.n / f.t, capped = fps > 27 && fps < 33 && f.max < 0.045;   // gleichmäßige 30 Bilder: der Stromsparmodus bremst, nicht die Grafik
      B.fps = { n: 0, t: 0, max: 0, skip: 60 };
      if (fps < 45 && !capped && P.QUALITIES.indexOf(fitted()) < 2) { fit = P.QUALITIES.indexOf(fitted()) + 1; try { localStorage.setItem(GUETE, String(fit)); } catch { /* egal */ } applySettings(); layout(); }
    }
  }
  if (!B.paused && !B.loading && !g.over) {
    B.acc += dt * SPEED * (B.slowT > 0 ? 0.3 : 1); // kurze Zeitlupe, wenn ein Turm fällt
    if (B.slowT > 0) B.slowT -= dt;
    let n = 0;
    while (B.acc >= sim.DT && n++ < 60 && !g.over) {
      if (B.ai) aiUpdate(g, 1, B.ai, sim.DT);
      if (B.auto) aiUpdate(g, 0, B.auto, sim.DT);
      sim.step(g);
      B.acc -= sim.DT;
    }
    if (n >= 60) B.acc = 0;
    handleEvents();
  }
  renderer.draw(g, g.over || B.paused ? 1 : Math.min(1, B.acc / sim.DT), B, now);
  updateHud(false);
  feldUi.anzeige(g);
  survUi.update(g);
  if (profile.set.fps) { fpsN++; if (now - fpsT >= 500) { fpsBox.textContent = `${Math.round(fpsN * 1000 / (now - fpsT))} Bilder/s`; fpsN = 0; fpsT = now; } }
  if (g.over && !B.endAt) { B.endAt = now + 1700; B.sel = null; B.ghost = null; }
  if (g.over && B.endAt && now >= B.endAt && !B.booked) finishBattle();
}

function updateHud(force) {
  const g = B.g, S = g.sides[0];
  const left = g.over ? B.flags.left || 0 : Math.max(0, Math.ceil(sim.timeLeft(g)));
  B.flags.left = left;
  const txt = `${Math.floor(left / 60)}:${String(left % 60).padStart(2, '0')}`;
  if (force || B.flags.time !== txt) { B.flags.time = txt; $('#time').textContent = txt; }
  const rate = Math.round(sim.kraftRate(g) / sim.KRAFT_RATE);
  const ph = g.phase === 'over' ? `Verlängerung${rate > 1 ? ` · ${rate}×` : ''}` : g.kraftPlan ? `${B.label} · ${rate}×` : rate > 1 && !g.kraftFixed ? '2× Kraft' : B.label || '';
  if (force || B.flags.ph !== ph) { B.flags.ph = ph; $('#phase').textContent = ph; $('#clock').classList.toggle('hot', g.phase === 'over' || left <= 10); }
  const cr = `${g.sides[1].crowns}:${S.crowns}`;
  if (force || B.flags.cr !== cr) { B.flags.cr = cr; $('#crownFoe').textContent = g.sides[1].crowns; $('#crownMe').textContent = S.crowns; }
  $('#kraftFill').style.width = `${S.kraft * 10}%`;
  const k = Math.floor(S.kraft + 1e-6);
  if (force || B.flags.k !== k) { const voll = k >= (S.kraftMax || sim.MAX_KRAFT); B.flags.k = k; $('#kraftNum').textContent = k; $('#kraft').classList.toggle('full', voll); $('#hand').classList.toggle('full', voll); if (voll && !force && !g.over) sfx('voll'); }
  const bo = Math.round((sim.kraftBonus(g, 0) - 1) * 100), bt = bo ? `+${bo} %` : '';
  if (force || B.flags.bt !== bt) { B.flags.bt = bt; $('#kraftPlus').textContent = bt; }
  const bf = g.takt && g.takt.feld[0], bb = $('#befehl'); if (force) { bb.hidden = !bf; if (bf) { bb.className = ''; bb.children[0].className = `fh ${bf.id}`; bb.children[2].textContent = FELDHERREN[bf.id].befehl; bb.setAttribute('aria-label', `Befehl: ${FELDHERREN[bf.id].befehl}`); } }
  if (bf) { const l = (bf.ladung / FELDHERREN[bf.id].ladung).toFixed(2); if (force || B.flags.bl !== l) { B.flags.bl = l; bb.style.setProperty('--l', l); bb.classList.toggle('bereit', befehlBereit(g, 0)); } }
  // Der Feldherr drüben: sein Bild und wie weit sein Befehl geladen ist. Kurz davor pulst der Rahmen
  const ff = g.takt && g.takt.feld[1], fb = $('#befehlFeind'); if (force) { fb.hidden = !ff; if (ff) { const wer = B.opts.feld ? Feld.einsatz(B.opts.feld).banner : ''; fb.className = ''; fb.children[0].className = wer ? 'ico befehl' : `fh ${ff.id}`; fb.setAttribute('aria-label', `Befehl des Gegners: ${FELDHERREN[ff.id].befehl}`); } }
  if (ff) { const l = Math.min(1, ff.ladung / FELDHERREN[ff.id].ladung).toFixed(2); if (force || B.flags.fl !== l) { B.flags.fl = l; fb.style.setProperty('--l', l); fb.classList.toggle('droht', l >= 0.85); } }
  const zielt = B.sel != null && !g.over; if (force || B.flags.zielt !== zielt) { B.flags.zielt = zielt; $('#battle').classList.toggle('zielt', zielt); }   // Karte gewählt: Befehl und Fähigkeiten lassen das Tippen aufs Feld durch
  const hand = $('#hand');
  for (let i = 0; i < 4; i++) {
    const id = S.hand[i];
    if (!id) {   // leerer Platz: die nächste Karte rückt nach, sobald die Nachzieh-Sperre abgelaufen ist
      if (force || B.hand[i] !== '') { B.hand[i] = ''; const e = el('button', 'card gone', '<i></i>'); e.dataset.i = i; e.disabled = true; if (hand.children[i]) hand.replaceChild(e, hand.children[i]); else hand.append(e); if (B.sel === i) B.sel = null; }
      hand.children[i].style.setProperty('--left', Math.max(0, Math.min(1, S.refillT / sim.nextCardWait(g))).toFixed(2));
      continue;
    }
    const R = S.runes.has(id) ? RUNES[id] : null;
    const echo = CARDS[id].mirror, price = sim.cardCost(g, 0, id);
    const key = R ? `${id}|${Math.min(R.cycles, S.cycle[id] || 0)}` : echo ? `${id}|${S.last || ''}` : id;
    if (force || B.hand[i] !== key) {
      const fresh = !B.hand[i] || B.hand[i].split('|')[0] !== id;
      if (!force && R && (S.cycle[id] || 0) >= R.cycles && !g.over) sfx('rune_bereit');   // diese Karte kommt jetzt in Runenform
      B.hand[i] = key;
      const e = cardEl(id, { waffe: true, lvl: S.levels[id] || sim.STD_LEVEL, rune: null, pips: R ? { n: Math.min(R.cycles, S.cycle[id] || 0), of: R.cycles } : null, cost: echo ? (Number.isFinite(price) ? price : '?') : null, ability: CARDS[id].hero ? CARDS[id].ability : S.forms.has(id) ? HERO_FORMS[id].ability : null });
      if (S.forms.has(id)) e.classList.add('hero');
      if (echo && S.last) { const n = e.querySelector('.name'); n.textContent = `Wie ${kurzName(CARDS[S.last].name)}`; n.style.setProperty('--n', n.textContent.length); }
      e.dataset.i = i;
      if (!force && fresh) e.classList.add('new');
      if (hand.children[i]) hand.replaceChild(e, hand.children[i]); else hand.append(e);
    }
    const e = hand.children[i];
    const kost = e.querySelector('.cost'), preis = Number.isFinite(price) ? String(price) : '?';   // was sie gerade kostet: der Hinterhalt des Fuchses macht die nächste Karte billiger
    if (kost.textContent !== preis) { kost.textContent = preis; kost.classList.toggle('billig', !echo && price < CARDS[id].cost); }
    e.classList.toggle('poor', price > S.kraft);
    e.classList.toggle('sel', B.sel === i);
  }
  if (force || B.next !== S.next) { B.next = S.next; if (S.next) $('#nextCard').replaceChildren(cardEl(S.next, { tag: 'div', rune: null, waffe: true })); else $('#nextCard').replaceChildren(); }
  // Heldenfähigkeiten
  const abl = g.over ? [] : sim.abilities(g, 0), akey = abl.map(a => a.cardId).join();
  const box = $('#abilities');
  if (force || B.flags.abl !== akey) {
    B.flags.abl = akey;
    box.classList.toggle('many', abl.length > 2);
    box.replaceChildren(...abl.map(a => { const b = el('button', 'ability', `<span class="an">${a.ability.name.length > 10 ? a.ability.name.replace(/^(Schnee|Geschütz|Krallen|Skelett|Henkers|Flammen|Seiten)/, '$1&shy;') : a.ability.name}</span><span class="ac">${a.ability.cost}</span><span class="cdn"></span>`); b.dataset.id = a.cardId; b.setAttribute('aria-label', `${CARDS[a.cardId].name}: ${a.ability.name}, ${a.ability.cost} Kraft`); return b; }));
  }
  abl.forEach((a, i) => {
    const b = box.children[i];
    b.classList.toggle('ready', a.ready);
    b.classList.toggle('cool', a.cd > 0);
    const txt = a.cd > 0 ? `${Math.ceil(a.cd)} s` : '';
    if (b.lastChild.textContent !== txt) b.lastChild.textContent = txt;
  });
}

// Bedienung: Karte antippen und aufs Feld tippen – oder Karte aufs Feld ziehen.
const fieldPos = e => renderer.toField(e.clientX, e.clientY);
function tryPlay(pos) {
  const g = B.g;
  if (B.sel == null || !pos || g.over || B.paused) return;
  const id = g.sides[0].hand[B.sel], c = CARDS[id];
  if (c.mirror && !g.sides[0].last) { toast('Noch keine Karte zum Wiederholen'); sfx('error'); return; }
  if (g.sides[0].kraft < sim.cardCost(g, 0, id)) { toast('Zu wenig Kraft'); sfx('error'); return; }
  const p = sim.clampDeploy(g, 0, id, pos.x, pos.y);
  if (sim.playCard(g, 0, B.sel, p.x, p.y)) {
    B.sel = null; B.ghost = null;
    B.count.played[id] = (B.count.played[id] || 0) + 1;
    if (c.type === 'spell') B.count.spells++;
  }
}
$('#abilities').addEventListener('pointerdown', e => {
  const b = e.target.closest('.ability'); if (!b || B.g.over || B.paused) return;
  e.preventDefault(); e.stopPropagation(); unlock();
  if (sim.useAbility(B.g, 0, b.dataset.id)) { B.count.abilities++; return; }
  const st = sim.abilities(B.g, 0).find(a => a.cardId === b.dataset.id);
  toast(!st ? 'Held ist gefallen' : st.wait ? 'Erst wenn der letzte Goblin gefallen ist' : st.used ? 'Fähigkeit ist verbraucht' : st.cd > 0 ? 'Fähigkeit lädt noch' : B.g.sides[0].kraft < st.ability.cost ? 'Zu wenig Kraft' : st.ent.deployT > 0 || st.ent.digT > 0 ? 'Held ist noch nicht bereit' : st.ent.stunT > 0 ? 'Held ist betäubt' : 'Kein Gegner in Reichweite');
  sfx('error');
});
$('#befehl').addEventListener('pointerdown', e => {
  e.preventDefault(); e.stopPropagation(); unlock(); if (!B.g || B.g.over || B.paused) return;
  const F = B.g.takt && B.g.takt.feld[0]; if (!F) return;
  if (sim.gibBefehl(B.g, 0)) return;
  toast(!befehlBereit(B.g, 0) ? `${FELDHERREN[F.id].befehl}: noch ${Math.ceil(FELDHERREN[F.id].ladung - F.ladung)} Kraft ausgeben` : F.id === 'ysolde' ? 'Hier ist eben niemand gefallen' : F.id === 'malachar' ? 'Kein Feind in deiner Hälfte' : 'Dafür braucht es Truppen auf dem Feld', 1700); sfx('error');
});
$('#befehlFeind').addEventListener('pointerdown', e => {
  const F = B.g && B.g.takt && B.g.takt.feld[1]; if (!F || B.g.over || B.paused) return;
  e.preventDefault(); e.stopPropagation(); unlock(); sfx('click'); toast(`${FELDHERREN[F.id].befehl}: ${FEIND_BEFEHL[F.id]}`, 3600);
});
// Hängt schon eine Karte am Finger, gelten weitere Finger und der Handballen nicht (ein erster Finger gilt immer, falls ein Loslassen verloren ging)
const zweiter = e => !!(B.drag && B.drag.moved && !e.isPrimary);
$('#hand').addEventListener('pointerdown', e => {
  const c = e.target.closest('.card'); if (!c || B.g.over || B.paused) return;
  e.preventDefault(); unlock();
  if (zweiter(e)) return;
  const i = Number(c.dataset.i);
  if (!B.g.sides[0].hand[i]) return;   // leerer Platz
  B.drag = { id: e.pointerId, x: e.clientX, y: e.clientY, moved: false, was: B.sel === i };
  B.sel = i; B.ghost = null;
  sfx('click');
});
// Ziehen: Die Karte hängt am Finger, solange er über der Kartenleiste ist. Über dem Feld wird sie zur Vorschau,
// die auf Kacheln einrastet und ein Feld über dem Finger sitzt, damit man sie sieht. Loslassen über dem Feld spielt aus
// (auf dem nächsten erlaubten Feld), Loslassen über den Karten legt sie zurück – sie bleibt gewählt. Als Feld gilt der Finger erst
// über der Hand und ein Stück über der Stelle, an der er die Karte gefasst hat (eine gewählte Karte ragt über die Hand hinaus).
let floatEl = null;
const dragPos = (e, d) => (e.clientY > $('#hand').getBoundingClientRect().top || e.clientY > d.y - 12 ? null : renderer.toField(e.clientX, e.clientY - field.getBoundingClientRect().width / 19));
function floatCard(e) {
  const src = $('#hand').children[B.sel];
  if (!e || !src) { if (floatEl) { floatEl.remove(); floatEl = null; } for (const c of $('#hand').querySelectorAll('.held')) c.classList.remove('held'); return; }
  if (!floatEl) {
    floatEl = src.cloneNode(true); floatEl.classList.remove('sel', 'new'); floatEl.classList.add('float');
    floatEl.style.width = `${src.offsetWidth}px`; floatEl.style.height = `${src.offsetHeight}px`;
    document.body.append(floatEl);
  }
  src.classList.add('held');
  floatEl.style.transform = `translate(${e.clientX}px, ${e.clientY}px) translate(-50%, -80%) scale(.85)`;
}
window.addEventListener('pointermove', e => {
  const d = B.drag; if (!d || d.id !== e.pointerId) return;
  if (!d.moved && Math.hypot(e.clientX - d.x, e.clientY - d.y) > 6) d.moved = true;
  if (!d.moved) return;
  const pos = dragPos(e, d);
  B.ghost = pos; floatCard(pos ? null : e);
});
const endDrag = e => {
  const d = B.drag; if (!d || d.id !== e.pointerId) return;
  B.drag = null; floatCard(null);
  if (e.type === 'pointercancel') { B.ghost = null; return; }
  if (d.moved) { const pos = dragPos(e, d); if (pos) tryPlay(pos); B.ghost = null; }
  else if (d.was) B.sel = null; // zweites Antippen hebt die Auswahl auf
};
window.addEventListener('pointerup', endDrag);
window.addEventListener('pointercancel', endDrag);
field.addEventListener('pointerdown', e => {
  e.preventDefault(); unlock();
  if (B.g.over || B.paused || zweiter(e)) return;
  if (B.sel == null) { toast('Erst unten eine Karte wählen'); return; }
  B.fieldPtr = e.pointerId; B.ghost = fieldPos(e);
});
field.addEventListener('pointermove', e => { if (B.fieldPtr === e.pointerId) B.ghost = fieldPos(e); });
field.addEventListener('pointerup', e => { if (B.fieldPtr !== e.pointerId) return; B.fieldPtr = null; tryPlay(fieldPos(e)); B.ghost = null; });
field.addEventListener('pointercancel', () => { B.fieldPtr = null; B.ghost = null; });
document.addEventListener('contextmenu', e => { if (!e.target.closest('input, textarea')) e.preventDefault(); });
document.addEventListener('gesturestart', e => e.preventDefault());
document.addEventListener('touchmove', e => { if (screen === 'battle' && overlay.hidden) e.preventDefault(); }, { passive: false });   // nur das Feld: Pausenblatt und Abrechnung rollen
// Quer gehalten bleibt vom Feld ein Streifen: Der Kampf hält an, und #quer (index.html) bittet ums Drehen
const quer = matchMedia('(min-aspect-ratio: 3/2) and (max-height: 480px) and (pointer: coarse)');
quer.addEventListener('change', () => { if (quer.matches) pause(); });

function pause() {
  if (screen !== 'battle' || B.g.over || B.paused) return;
  B.paused = true; B.sel = null; B.ghost = null; B.drag = null; B.fieldPtr = null; floatCard(null);   // auch die Karte, die gerade am Finger hängt
  const g = B.g, o = B.opts, m = o.feld ? Feld.einsatz(o.feld) : null, d = el('div', 'pauseBlatt', '<h3>Pause</h3>');
  const verlust = profile.trophies - Math.max(P.ARENAS[profile.arena].at, profile.trophies + P.TROPHY[B.level][1]);
  d.append(el('div', 'pauseStand', B.nacht ? `<span class="uhr"><b>${$('#time').textContent}</b><small>bis zum Morgen</small></span>` : `<span class="me"><b>${g.sides[0].crowns}</b><span class="ico crown"></span><small>Du</small></span><span class="uhr"><b>${$('#time').textContent}</b><small>bleiben</small></span><span class="foe"><b>${g.sides[1].crowns}</b><span class="ico crown"></span><small>${esc(B.foe)}</small></span>`));
  if (m) { const z = el('ul', 'fzZiele'); for (const t of feldUi.ziele(m)) z.append(el('li', '', `<i></i><span>${t}</span>`)); d.append(z); }
  if (B.nacht) d.append(survUi.pause(g));
  const ton = el('button', `setRow${profile.sound ? ' on' : ''}`, '<span><b>Ton</b></span><i class="switch"></i>');
  ton.addEventListener('click', () => { profile.sound = !profile.sound; ton.classList.toggle('on', profile.sound); save(); applySettings(); sfx('click'); });
  d.append(ton);
  const row = el('div', 'btns'), quit = el('button', 'btn warn', B.nacht ? 'Abbrechen' : 'Aufgeben'), go = el('button', 'btn primary', 'Weiter');
  go.addEventListener('click', () => { sfx('click'); closeSheet(); sheetDismiss = null; B.paused = false; B.last = performance.now(); });
  quit.addEventListener('click', () => { sfx('click'); closeSheet(); sheetDismiss = null; B.paused = false; B.g.over = true; B.g.winner = 1; B.g.phase = 'end'; B.gaveUp = true; B.endAt = performance.now(); });
  row.append(quit, go);
  d.append(row, el('p', 'small pauseFolge', B.training ? 'Der Übungskampf zählt nicht, Aufgeben kostet dich nichts.' : m ? 'Wer abzieht, muss den Einsatz von vorn beginnen.' : B.nacht ? (U.abbruchFrei(B.nacht) <= 2 ? 'Diese Nacht wurde schon abgebrochen. Brichst du wieder ab, ist sie verloren und der Lauf zu Ende.' : 'Brichst du ab, beginnt diese Nacht von vorn. Das geht einmal.') : o.series ? 'Aufgeben zählt in der Serie als Niederlage.' : !o.mode && o.boss == null && verlust > 0 ? `Aufgeben kostet dich ${verlust} Trophäen.` : 'Aufgeben zählt als Niederlage.'));
  sheetDismiss = null;
  openSheet(d, true);
}
$('#pauseBtn').addEventListener('click', () => { sfx('click'); pause(); });
// Entzieht das Gerät dem Spiel die Grafik, hält der Kampf an. Meist kommt sie nach einem Augenblick wieder; sonst hilft nur Neuladen (Kasten aus boot.js)
let grafikT = 0;
renderer.onGrafik(da => {
  clearTimeout(grafikT); window.__kasten(null); if (da) return;
  pause(); const warte = () => { grafikT = setTimeout(() => (document.hidden ? warte() : window.__kasten('Das Gerät hat dem Spiel die Grafik entzogen. Dein Spielstand ist sicher. Lade neu, dann geht es weiter.')), 6000); }; warte();
});
document.addEventListener('visibilitychange', () => { stageSync(); if (document.hidden) pause(); else if (screen === 'battle' && !B.g.over) wakeLock(true); else if (screen === 'menu' && overlay.hidden) show(tab); });

// ---- Abrechnung nach dem Kampf -----------------------------------------------------------------------------------------------
// Ein Bericht in fester Reihenfolge: Urteil und Kronen über dem Gemälde des Orts, die tapferste Truppe, was der Kampf verändert hat
// (Trophäen, neues Gebiet, Feldzug, Serie …), Truhe, Beute, Runenpfad. Zeile für Zeile wird aufgestempelt; nach höchstens 2,4 Sekunden
// steht alles, ein Tippen überspringt den Rest. Aussehen: stil/modi.css (.abr)
const karteVon = typ => CARD_IDS.find(id => CARDS[id].unit === typ) || CARD_IDS.find(id => (CARDS[id].mix || []).some(m => m[0] === typ)) || null;   // Karte, die diese Truppe bringt (für ihr Bild)
// Belagerung: Die Nacht wird in den Laufstand geschrieben, der Bericht gehört ins Lager
function nachtEnde() {
  const L = B.nacht, auf = B.gaveUp; B.gaveUp = false; B.nacht = null;
  if (auf) { survUi.sheet(true); return; }   // abgebrochen: unterbrochen() entscheidet dort
  const b = U.nachNacht(L, B.g), buch = U.buche(profile, L, { wann: Date.now() }), res = P.applyResult(profile, { winner: b.sieg ? 0 : 1, nacht: !buch.zaehlt, level: B.level, ki: '', crowns: 0, foe: B.foe, when: Date.now(), mode: 'ansturm', dayMode: Modi.eventOfDay(today()) === 'ansturm', ...B.count });
  save(); sfx(b.sieg ? 'win' : 'lose'); survUi.morgen(L, b, buch, res);
}
function finishBattle() {
  B.booked = true;
  wakeLock(false);
  if (B.nacht) return nachtEnde();
  const g = B.g, w = g.winner, o = B.opts, ich = g.sides[0].crowns, er = g.sides[1].crowns, auf = B.gaveUp;
  const timeout = !auf && w !== 'draw' && ich === er && !o.feld;
  const questsBefore = P.questsOpen(profile), pfadVor = P.passInfo(profile);
  const special = o.mode || o.boss != null;
  const res = P.applyResult(profile, { winner: w, level: B.level, ki: B.ki, crowns: ich, foeCrowns: er, foe: B.foe, when: Date.now(), training: B.training, feld: o.feld, mode: o.mode, dayMode: !!o.mode && !o.series && !o.ranked && o.mode === Modi.eventOfDay(today()), boss: o.boss, ...B.count });
  B.gaveUp = false;
  const modiRes = B.training ? null : modiUi.book(o, w);   // Serie oder Rangliste: Stand fortschreiben
  save();

  const art3 = w === 0 ? 'sieg' : w === 1 ? 'nieder' : 'remis', m = o.feld ? Feld.einsatz(o.feld) : null;
  const d = el('div', `abr ${art3}`), leib = el('div', 'abrLeib'), beim = new Map();   // beim: was geschieht, wenn eine Zeile aufschlägt
  sfx(art3 === 'sieg' ? 'win' : art3 === 'nieder' ? 'lose' : 'draw');
  // Urteil
  const wort = w === 0 ? 'Sieg' : w === 1 ? 'Niederlage' : 'Unentschieden';
  const wo = m ? m.name : P.ARENAS[B.arena].name, wer = `Gegner: ${esc(B.foe)}`;
  const kopf = el('header', 'abrKopf', `${gemaelde(B.arena)}<div class="abrUrteil"><p class="abrOrt"><b>${wo}</b>${wer}</p><h3 class="${wort.length > 11 ? 'lang' : wort.length > 7 ? 'mittel' : ''}" data-t="${wort}">${wort}</h3></div>`);
  const kronenZeigen = !(m && !ich && !er);
  if (kronenZeigen) kopf.append(el('div', 'abrKronen', [[ich, 'me', 'Du'], [er, 'foe', esc(B.foe)]].map(([n, c, name]) => `<span class="${c}" aria-label="${name}: ${n} ${n === 1 ? 'Krone' : 'Kronen'}">${[0, 1, 2].map(i => `<i class="ico crown${i < n ? ' on' : ''}" style="--k:${i}"></i>`).join('')}<small>${name}</small></span>`).join('')));
  const warum = auf ? 'Du hast den Kampf aufgegeben.' : timeout ? 'Die Türme standen gleich. Der am schwersten beschädigte hat entschieden.' : '';
  if (warum) kopf.append(el('p', 'abrWarum', warum));

  // Tapferste Truppe
  const beste = g.takt && g.takt.beste[0]; let feldRes = null;
  if (beste && beste.n >= 2) {
    const kid = karteVon(beste.typ), name = UNIT_NAMES[beste.typ] ? UNIT_NAMES[beste.typ][0] : kid ? CARDS[kid].name : 'Eine Truppe';
    leib.append(el('div', `tapfer${kid ? '' : ' ohne'}`, `${kid ? `<img src="${artUrl(kid)}" alt=""${/^(glut|frost|funk)ling$/.test(kid) ? ' style="object-position:50% 60%"' : ''}>` : ''}<small>Tapferste Truppe</small><b>${name}</b><span>${beste.rang ? `<i class="rangz r${beste.rang}"></i>${RANG.name[beste.rang]}, ` : ''}${beste.n} Gegner bezwungen</span>`));
  }
  // Was der Kampf verändert hat
  const posten = [];   // Beute: [Symbol, Name, Zusatz, Wert]
  if (o.feld) { const z = el('div', 'abrFeld'); feldRes = feldUi.ergebnis(z, g, o.feld); leib.append(z); }
  else if (B.training) leib.append(el('p', 'abrSatz', 'Ein Übungskampf. Trophäen, Kronen und Truhen bleiben unberührt.'));
  else if (special) {
    if (!modiRes) leib.append(el('p', 'abrSatz', `${o.boss != null ? 'Bosskampf' : `Modus „${Modi.eventName(o.mode)}“`}, ohne Trophäen.`));
    const z = el('div', 'abrFeld');
    modiUi.result(z, modiRes);
    if (z.childNodes.length) leib.append(z);
    if (res.bonus) posten.push(['gem', 'Modus des Tages gewonnen', res.shards && res.shards.shards[0] ? `dazu eine Runenscherbe für ${CARDS[res.shards.shards[0].id].name}` : res.shards && res.shards.wild ? 'dazu eine Wanderscherbe' : '', `+${res.bonus}`]);
  } else {
    const nun = profile.trophies, vor = nun - res.delta, naechst = P.ARENAS[profile.arena + 1], ab = P.ARENAS[profile.arena].at, stand = t => (naechst ? Math.min(1, Math.max(0, (t - ab) / (naechst.at - ab))) : 1);
    const z = el('div', `abrTroph${res.delta < 0 ? ' minus' : ''}`, `<span class="ico trophy"></span><b class="tDelta">${res.delta > 0 ? '+' : res.delta < 0 ? '−' : ''}${Math.abs(res.delta)}</b><span class="tStand"><b class="tcount">${fmt(vor)}</b><small>${naechst ? `noch ${fmt(naechst.at - nun)} bis ${naechst.name}` : 'Trophäen'}</small></span><div class="abrZug"><i style="transform:scaleX(${res.arenaUp ? 0 : stand(vor)})"></i></div>`);
    leib.append(z);
    const tc = z.querySelector('.tcount'), balken = z.querySelector('.abrZug i');
    beim.set(z, sofort => { // Trophäen zählen hoch oder herunter
      balken.style.transform = `scaleX(${stand(nun)})`;
      if (sofort) { tc.textContent = fmt(nun); return; }
      const t0 = performance.now(), tick = now => { if (d.classList.contains('fertig')) return; const q = Math.min(1, Math.max(0, (now - t0) / 600)); tc.textContent = fmt(vor + res.delta * q); if (q < 1 && tc.isConnected) requestAnimationFrame(tick); };
      requestAnimationFrame(tick);
    });
  }
  if (res.arenaUp) {
    const z = el('div', 'abrGebiet', `${gemaelde(profile.arena)}<small>Der Weg ist frei nach</small><b>${res.arenaUp}</b><span><span class="ico gem"></span>${res.gems} Bernstein</span>`);
    leib.append(z);
    if (res.newCards.length) {
      const neu = el('div', 'abrKarten', `<p>${res.newCards.length === 1 ? 'Eine neue Karte' : `${res.newCards.length} neue Karten`}</p>`), grid = el('div', 'grid');
      for (const id of res.newCards) grid.append(cardEl(id, { tag: 'div', rune: null }));
      neu.append(grid); leib.append(neu);
    }
  }
  // Verschlossene Truhen: Bosstruhe, Schicksalstruhe eines Tagessiegs, Truhe aus dem Feldzug. Der Inhalt ist schon gutgeschrieben.
  const chestButton = (kind, cname, ico, loot, satz) => {
    const slot = el('div', 'chestSlot'), cb = el('button', 'chestBtn press', `<span class="chestIco ${ico}"></span><span><b>${cname}</b><small>${satz}</small></span><em>Öffnen</em>`);
    cb.addEventListener('click', () => {
      sfx('click');
      openChest(kind, cname, loot, () => {
        slot.replaceChildren(lootBox(cname, loot));
        if (canUpgradeAny()) slot.append(el('p', 'abrRat', '<span class="ico star"></span>Du kannst eine Karte aufwerten.'));
      });
    });
    slot.append(cb); leib.append(slot);
  };
  if (res.chest) chestButton('runen', 'Bosstruhe', 'runen', res.chest, `mit ${P.BOSS_REWARD.gems} Bernstein, ${P.BOSS_REWARD.wild} Wanderscherben und Karten`);
  if (res.lucky) chestButton('los', 'Schicksalstruhe', `los f${res.lucky.start}`, res.lucky, `für deinen ${profile.dayWins}. Tagessieg`);
  if (feldRes && feldRes.loot && feldRes.loot.box) chestButton('los', 'Schicksalstruhe', `los f${feldRes.loot.start || 1}`, feldRes.loot, 'Lohn für den Einsatz');
  // Beute
  if (res.prize) { const c = res.prize.cards[0]; posten.push(c ? ['ncards', CARDS[c.id].name, 'Siegprämie', `× ${c.n}`] : ['coin', 'Gold', 'Siegprämie', `+${fmt(res.prize.gold)}`]); }
  if (res.marks) posten.push(['marke', 'Furtmarken', 'für den Saisonmarkt', `+${res.marks}`]);
  if (res.tower) posten.push(['turm', `Bergfried Stufe ${res.tower.lvl}`, `dazu ${fmt(res.tower.gold)} Gold und ${fmt(res.tower.cards)} Karten für den Wachturm`, '']);
  if (P.questsOpen(profile) > questsBefore) posten.push(['qico', 'Tagesaufgabe erfüllt', 'Die Belohnung wartet im Heerlager', '']);
  if (posten.length) leib.append(el('ul', 'beute', posten.map(([ico, name, note, wert]) => `<li><span class="ico ${ico}"></span><span><b>${name}</b>${note ? `<small>${note}</small>` : ''}</span>${wert ? `<em>${wert}</em>` : ''}</li>`).join('')));
  // Runenpfad: Kronen dieses Kampfs, Stand der laufenden Stufe
  if (!B.training && res.crowns) {
    const pi = P.passInfo(profile), von = pi.done ? 1 : res.tiers ? 0 : pfadVor.into / pi.need, bis = pi.done ? 1 : pi.into / pi.need;
    const z = el('div', `abrPfad${res.tiers ? ' up' : ''}`, `<span class="ico pfad"></span><span><b>${pi.done ? 'Runenpfad geschafft' : `Runenpfad, Stufe ${pi.tier}`}</b><small>${res.tiers ? 'Neue Stufe erreicht, die Belohnung wartet unter „Weg“' : res.bonusCrowns ? `davon ${res.bonusCrowns} Kronen als Tagessieg ${profile.dayWins} von ${P.BONUS_WINS}` : `noch ${pi.need - pi.into} ${pi.need - pi.into === 1 ? 'Krone' : 'Kronen'} bis Stufe ${pi.tier + 1}`}</small></span><em>+${res.crowns}<span class="ico crown"></span></em><div class="abrZug"><i style="transform:scaleX(${von})"></i></div>`);
    beim.set(z, () => { z.querySelector('.abrZug i').style.transform = `scaleX(${bis})`; });
    leib.append(z);
  }

  // Tasten
  const row = el('div', 'btns'), menu = el('button', 'btn', 'Heerlager');
  const again = el('button', 'btn primary', feldRes ? (feldRes.sieg ? (feldRes.weiter ? 'Weiterziehen' : 'Zur Karte') : 'Noch einmal') : modiRes && modiRes.series ? (modiRes.series.done ? 'Zum Preis' : 'Weiterkämpfen') : w === 0 && (!special || o.ranked) && !B.training ? 'Nächste Schlacht' : 'Noch einmal');
  menu.addEventListener('click', () => { sfx('click'); closeSheet(); B.running = false; show('home'); });
  again.addEventListener('click', () => {
    sfx('click');
    if (feldRes && feldRes.sieg) { closeSheet(); B.running = false; show('home'); if (feldRes.weiter) feldUi.lage(feldRes.weiter); else feldUi.karte(); }
    else if (o.mode && o.boss == null && !B.training) modiUi.again(o); else startBattle(o);
  });
  row.append(menu, again);
  d.append(kopf, leib, row);

  // Ablauf: Urteil bei 0,1 s, Kronen ab 0,5 s, dann die Zeilen im gleichen Takt bis höchstens 2,1 s, zuletzt die Tasten
  const uhr = [], zeilen = [...leib.children], start = kronenZeigen ? 1000 : 750, takt = Math.min(190, 1080 / Math.max(1, zeilen.length));
  const wenn = (ms, fn) => uhr.push(setTimeout(() => { if (d.isConnected) fn(); }, ms));
  const fertig = () => {
    if (d.classList.contains('fertig')) return;
    d.classList.add('fertig'); for (const t of uhr) clearTimeout(t);
    for (const fn of beim.values()) fn(true);
    sperre(450);   // das Tippen zum Überspringen löst nicht gleich eine Taste aus
  };
  // Die Tasten liegen dort, wo eben noch die Handkarten waren: Wer noch auf seine Karten tippt, soll nicht blind die nächste Schlacht beginnen.
  // Sie greifen frühestens nach 1,2 Sekunden und erst, wenn der Finger kurz ruht; nach 2,4 Sekunden verlängert kein Tippen mehr
  const seit = performance.now(); let sperrT = 0;
  const sperre = ms => { const n = performance.now(); d.classList.add('sperre'); clearTimeout(sperrT); sperrT = setTimeout(() => d.classList.remove('sperre'), Math.max(seit + 1200, n + ms) - n); };
  sperre(0);
  d.addEventListener('pointerdown', () => { if (d.classList.contains('sperre') && performance.now() < seit + 2400) sperre(450); });
  zeilen.forEach((z, i) => { z.classList.add('st'); z.style.setProperty('--t', `${Math.round(start + i * takt)}ms`); if (beim.has(z)) wenn(start + i * takt + 80, () => beim.get(z)(false)); });
  row.style.setProperty('--t', `${Math.round(start + zeilen.length * takt)}ms`);
  if (kronenZeigen) for (let i = 0; i < ich; i++) wenn(560 + i * 150, () => sfx('coin'));
  wenn(2500, () => d.classList.add('fertig'));
  sheetDismiss = null;
  openSheet(d, false);
  if (SPEED > 1) { fertig(); d.classList.remove('sperre'); } else if (calm()) fertig(); else overlay.addEventListener('pointerdown', fertig, { once: true });
}

// ---- Start -------------------------------------------------------------------------------------
applySettings();
layout();
// Kartenbilder nach und nach vorab erzeugen, damit das Menü sofort da ist
const artQueue = [...profile.deck, ...Object.keys(CARDS)];
(function pump() { if (screen !== 'battle') for (let i = 0; i < 5 && artQueue.length; i++) art(artQueue.shift()); if (artQueue.length) setTimeout(pump, 25); })();
// Ton freigeben: Auf dem iPhone zählt erst das Loslassen, und Anruf, Sperre oder App-Wechsel halten ihn wieder an. Darum bei jedem Tippen.
for (const t of ['pointerdown', 'touchend', 'click']) document.addEventListener(t, unlock, { capture: true, passive: true });
document.addEventListener('visibilitychange', () => { if (!document.hidden) wecken(); });
// Musik: im Lager ruhig, im Kampf Trommeln, in der letzten Minute und der Verlängerung Sturm; Pause, Ende und Hintergrund schweigen
setInterval(() => {
  const g = B.g, kampf = screen === 'battle' && g, eng = kampf && (g.phase !== 'main' || g.time >= g.duration - 60 || (g.regie && g.regie.boss)), a = kampf ? B.arena ?? profile.arena : profile.arena;
  spiele(document.hidden || !profile.sound ? '' : kampf ? (g.over || B.paused ? '' : eng ? 'sturm' : 'kampf') : 'lager', ((kampf && WETTER[g.wetter]) || ARENEN[a] || ARENEN[0]).staub.art);
}, 400);
let reiter = 'home'; try { reiter = sessionStorage.getItem('runenfurt-reiter') || reiter; sessionStorage.removeItem('runenfurt-reiter'); } catch { /* egal */ }   // nach einem Update dort weiter, wo man stand
show(TABS[reiter] ? reiter : 'home');
if (kaputt) showAlt();
window.__runenfurt = { B, sim, renderer, stage, P, save, get profile() { return profile; }, get preview() { return preview; }, U, survUi, Modi, modiUi, start: startBattle, show };

// Offline-Betrieb: Service Worker anmelden; eine neue Version lädt die Seite neu, aber nie mitten im Kampf, in einem offenen Blatt, im Lager der Belagerung oder beim Tippen.
if ('serviceWorker' in navigator && location.protocol !== 'file:' && !params.has('nosw')) {
  let current = navigator.serviceWorker.controller, reloading = false;
  const ruhig = () => screen !== 'battle' && overlay.hidden && fxLayer.hidden && $('#belager').hidden && !document.querySelector('input:focus, textarea:focus');
  const maybeReload = () => {
    const w = navigator.serviceWorker.controller;
    if (!w || w === current) return;
    if (!current) { current = w; return; } // Erstinstallation
    current = w;
    if (reloading) return;
    reloading = true; const neu = () => { try { sessionStorage.setItem('runenfurt-reiter', tab); } catch { /* dann eben das Heerlager */ } location.reload(); };
    if (document.hidden && ruhig()) return neu();
    let still = 0; const t = setInterval(() => { still = ruhig() ? still + 1 : 0; if (still >= 3) { clearInterval(t); neu(); } }, 1000);   // drei ruhige Sekunden: nicht im Augenblick, in dem ein Blatt zugeht
  };
  navigator.serviceWorker.addEventListener('controllerchange', maybeReload);
  navigator.serviceWorker.register('./sw.js').then(reg => {
    document.addEventListener('visibilitychange', () => { if (!document.hidden && screen !== 'battle') reg.update().catch(() => {}); });
  }).catch(() => { /* ohne Offline-Cache weiterspielen */ });
  // Still nachholen, was der nächste Kampf ohne Netz braucht: eigenes Deck, Türme, eigene Arena. Nach einem Update sind die alten Bilder fort
  setTimeout(() => {
    const nr = String(profile.arena + 1).padStart(2, '0'), forms = new Set(Object.keys(profile.forms));
    const namen = renderer.figuren({ ents: [{ type: 'hauptturm' }, { type: CARDS[profile.towerSel].unit }], sides: [{ hand: profile.deck, queue: [], forms }], takt: { steine: [1], feld: [{ id: profile.feld.held }] } });
    const pfade = [`ui/orte/${nr}.webp`, `ui/feldherren/${profile.feld.held}.webp`, `engine/assets/arena/${nr}.webp`, `engine/assets/arena/${nr}_m.webp`, ...profile.deck.map(id => `ui/karten/${id}.webp`), ...[...namen].flatMap(n => ['.json', '.webp', '_m.webp'].map(e => `engine/assets/units/${n}${e}`))];
    offline.nachholen(pfade, () => screen !== 'battle').then(n => { const sag = () => (overlay.hidden ? screen !== 'battle' && toast('Seit dem Update fehlen Bilder für unterwegs. Unter „Mehr“ kannst du sie laden.', 5000) : setTimeout(sag, 1500)); if (n) sag(); }).catch(() => { /* beim nächsten Start wieder */ });
  }, 3000);
}
