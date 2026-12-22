// Runenfurt – Oberfläche, Bedienung und Spielschleife.
import { CARDS, CARD_IDS, TOWER_IDS, UNITS, RUNES, RUNE_LEVEL, avgCost, TOWER_SPELL_FACTOR, UNIT_NAMES, MAX_HEROES, heroCount } from './cards.js';
import * as sim from './sim.js';
import { createAi, aiUpdate, LEVELS } from './ai.js';
import * as P from './progress.js';
import { HERO_FORMS } from './helden.js';
import { createRenderer } from './engine/zeichner.js';
import { sfx, unlock, setSound, setVolume, SOUND_NAMES, samplesReady } from './audio.js';
import { rollDeck, applyDeck, avgCost as deckAvg } from './deckwuerfel.js';
import { META_STAND } from './metadecks.js';
import { STORY, explain } from './lore.js';
import { createStage } from './arenabild.js';
import { createPreview } from './vorschau.js';
import { PROJECTILES, MELEE } from './engine/registry.js';
import * as U from './ueberleben.js';
import { createSurvUi } from './ueberleben-ui.js';
import * as Modi from './modi.js';
import { createModiUi } from './modi-ui.js';
import * as Feld from './feldzug.js';
import { createFeldzugUi } from './feldzug-ui.js';
import { FELDHERREN, FELDHERR_IDS, RANG, WAFFEN, RUESTUNGEN, waffeVon, ruestungVon, befehlBereit } from './taktik.js';

const $ = s => document.querySelector(s);
const KEY = 'runenfurt-v1';
const params = new URLSearchParams(location.search);

let profile;
try { profile = P.loadProfile(localStorage.getItem(KEY)); } catch { profile = P.newProfile(); }
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(profile)); } catch { /* privater Modus: dann eben ohne Speichern */ } };
const today = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
const dayCheck = () => { if (P.ensureDay(profile, today())) save(); };
dayCheck();

// Testhilfe: ?safe=47,34 simuliert die Ränder eines iPhones, ?speed=8 beschleunigt, ?auto=schwer lässt den Computer für mich spielen
if (params.get('safe')) { const [t, b] = params.get('safe').split(',').map(Number); document.documentElement.style.setProperty('--sat', `${t || 0}px`); document.documentElement.style.setProperty('--sab', `${b || 0}px`); }
const SPEED = Math.min(40, Math.max(1, Number(params.get('speed')) || 1));
const AUTO = LEVELS[params.get('auto')] ? params.get('auto') : null;

const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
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
let fit = 0;
try {
  const kept = localStorage.getItem('runenfurt-guete');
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
  setSound(profile.sound); setVolume(profile.set.volume);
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
function cardEl(id, opt = {}) {
  const c = CARDS[id];
  const rar = P.rarity(id);
  const e = el(opt.tag || 'button', `card r-${rar}${c.hero ? ' hero' : ''}`);
  const cv = el('span', 'bild'), im = new Image(); art(id); im.src = artUrl(id); im.alt = ''; im.draggable = false; im.decoding = 'sync';
  cv.append(im); e.append(cv);
  if (c.type !== 'tower') e.append(el('span', 'cost', opt.cost != null ? opt.cost : c.mirror ? '+1' : c.cost)); // Türme kosten keine Kraft
  e.append(el('span', c.name.length > 14 ? 'name xlang' : c.name.length > 11 ? 'name long' : 'name', c.name));
  e.lastChild.style.setProperty('--n', Math.max(10, c.name.length));   // Schriftgröße nach Länge des Namens (stil/karten.css)
  if (opt.locked != null) { e.classList.add('locked'); e.append(el('span', 'lv', `Arena ${opt.locked + 1}`)); }
  else if (opt.lvl) e.append(el('span', 'lv', `<i>Stufe</i> ${opt.lvl}`));
  if (opt.meter) {
    const m = el('span', 'meter'); const i = el('i'); i.style.width = `${Math.min(100, opt.meter * 100)}%`; m.append(i); e.append(m);
    if (profile.cards[id]) { const u = P.upgradeInfo(profile, id); m.dataset.n = u.max ? '' : `${profile.cards[id].n}/${u.copies}`; }   // Stand im Balken (Karten-Reiter)
    if (opt.meter >= 1) e.classList.add('up');
  }
  // Seltenheit: Rahmenfarbe und ein Stein oben in der Mitte (selten: Raute, episch: Doppelraute, legendär: Stern); Helden tragen ein Banner
  if (rar === 'held') e.append(el('span', 'heroMark', 'Held')); else if (rar !== 'gewoehnlich') e.append(el('span', `rar ${rar}`, ''));
  // Runenform: Zeichen unten links – blass mit Scherbenstand, solange sie noch nicht erweckt ist
  const rune = opt.rune === undefined ? (opt.locked == null && profile.cards[id] ? P.runeInfo(profile, id) : RUNES[id] ? { have: 0, need: P.RUNE_SHARDS, done: false } : null) : opt.rune;
  // Beschriftete Marken: „Rune“ violett, „Held“ gold; blass heißt: die Karte hat diese Form, sie ist aber noch nicht freigeschaltet
  if (rune) { const m = el('span', rune.done ? 'runeMark' : 'runeMark off', rune.done ? '' : `<i>${rune.have}/${rune.need}</i>`); m.style.setProperty('--f', rune.have / rune.need); m.title = rune.done ? 'Runenform erweckt' : `Runenform: ${rune.have} von ${rune.need} Scherben`; e.append(m); }
  if (HERO_FORMS[id] && opt.rune !== null) e.append(el('span', opt.locked == null && profile.cards[id] && P.hasForm(profile, id) ? 'formMark' : 'formMark off', ''));
  if (opt.ability) e.append(el('span', 'abil', `<b>${opt.ability.cost}</b>${opt.ability.name}`)); // Held in der Hand: Fähigkeit und ihre Kosten
  if (opt.wish) e.append(el('span', 'wishMark', 'Wunschkarte'));
  // Glanz (seit 2026-11-18): erweckte Runenform violett, Held und erweckte Heldenform golden – Holo-Schimmer, Funkeln, laufender Rahmen.
  // In der Hand zählt bei der Runenform nur, ob sie gerade bereit ist (alle Zyklen voll).
  const formFx = HERO_FORMS[id] && opt.rune !== null && opt.locked == null && profile.cards[id] && P.hasForm(profile, id);
  const runeFx = opt.pips ? opt.pips.n >= opt.pips.of : !!(rune && rune.done && opt.locked == null);
  // opt.fx: der Aufrufer weiß es genauer (im Deck glänzt nur, was auf seinem Platz wirklich so spielt)
  const fx = opt.fx !== undefined ? opt.fx : c.hero && opt.locked == null ? 'held' : runeFx ? 'rune' : formFx ? 'form' : '';
  if (fx) { e.classList.add('fx', `fx-${fx}`); cv.after(el('span', 'foil'), el('span', 'sparks'), el('span', 'fxRing')); }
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
  $('#nav').style.setProperty('--i', TAB_ORDER.indexOf(tab));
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
  const on = screen === 'menu' && tab === 'home' && overlay.hidden && fxLayer.hidden && !document.hidden;
  if (on) { stage.setArena(profile.arena); stage.start(); } else stage.stop();
}
// Entfernte Karten ohne Vorbild (cards.js: GONE): einmal sagen, was zurückerstattet wurde
const GONE_NAMES = { raufbold: 'Raufbold', ballistenturm: 'Ballistenturm', eisenmarschall: 'Eisenmarschall', sturmrufer: 'Sturmrufer' };
function goneNote() {
  const n = profile.gone;
  if (!n || !overlay.hidden || !fxLayer.hidden) return false;
  profile.gone = null; save();
  const names = n.ids.map(id => GONE_NAMES[id] || id);
  simpleSheet('Karten entfernt', el('div', 'chestCard', `<span class="ico cards huge"></span><p class="center">${names.length === 1 ? 'Eine Karte ist' : 'Einige Karten sind'} aus dem Spiel genommen: <b>${names.join(', ')}</b>. Deine Decks sind aufgefüllt – prüfe sie im Reiter „Karten“.</p><p class="center">Zurück bekommst du <b><span class="ico coin"></span>${fmt(n.gold)} Gold</b>${n.shards ? ` und <b>${n.shards} freie Runenscherben</b>` : ''}.</p>`));
  return true;
}
// Saisonwechsel: einmal sagen, was aus der alten Saison gutgeschrieben wurde
function seasonNote() {
  if (goneNote()) return;
  const n = profile.note;
  if (!n || !overlay.hidden || !fxLayer.hidden) return;
  profile.note = null; save();
  simpleSheet(`${P.seasonName(n.id)} ist vorbei`, el('div', 'chestCard', `<span class="ico pfad huge"></span><p class="center">Eine neue Saison beginnt: <b>${P.seasonName(profile.season.id)}</b>. Der Runenpfad und der Saisonmarkt fangen von vorn an.</p>${n.n ? `<p class="center">${n.n} nicht abgeholte ${n.n === 1 ? 'Belohnung wurde' : 'Belohnungen wurden'} dir gutgeschrieben.</p>` : ''}${n.marks ? `<p class="center">${fmt(n.marks)} übrige Furtmarken wurden zu Gold.</p>` : ''}${n.gold ? `<div class="notice"><span class="ico coin"></span> +${fmt(n.gold)} Gold</div>` : ''}`));
}
function render() {
  renderTop();
  if (tab === 'home') renderHome();
  else if (tab === 'cards') renderDeck();
  else if (tab === 'shop') renderShop();
  else if (tab === 'road') renderRoad();
  else renderMore();
}
for (const pill of document.querySelectorAll('.bar .pill:not(#lvlPill)')) pill.addEventListener('click', () => { if (screen === 'menu') { sfx('tab'); show('shop'); } });   // das Plus an Gold und Splittern führt in den Laden
$('#nav').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; sfx('click'); swap = null; roadSeen = false; show(b.dataset.tab); });

const overlay = $('#overlay'), sheet = $('#sheet'), fxLayer = $('#fx');
new MutationObserver(() => stageSync()).observe(overlay, { attributes: true, attributeFilter: ['hidden'] });
new MutationObserver(() => stageSync()).observe(fxLayer, { attributes: true, attributeFilter: ['hidden'] });
window.addEventListener('resize', () => stage.resize());
function openSheet(node, center) { sheet.replaceChildren(node); overlay.classList.toggle('center', !!center); overlay.hidden = false; sheet.scrollTop = 0; }
function closeSheet() { overlay.hidden = true; sheet.replaceChildren(); }
let sheetDismiss = null; // Tippen neben das Blatt schließt es, wenn erlaubt
overlay.addEventListener('click', e => { if (e.target === overlay && sheetDismiss) sheetDismiss(); });
const closeBtn = (label = 'Schließen', then) => { const b = el('button', 'btn', label); b.addEventListener('click', () => { sfx('click'); closeSheet(); sheetDismiss = null; if (then) then(); }); return b; };
// Blatt mit Überschrift, Inhalt und einem Schließen-Knopf
function simpleSheet(title, body, center = true) {
  const d = el('div');
  if (title) d.append(el('h3', '', title));
  d.append(body);
  const row = el('div', 'btns one'); row.append(closeBtn()); d.append(row);
  sheetDismiss = () => { closeSheet(); sheetDismiss = null; };
  openSheet(d, center);
  return d;
}

const canUpgradeAny = () => Object.keys(profile.cards).some(id => P.upgradeInfo(profile, id).can);
const untilMidnight = () => { const n = new Date(), m = new Date(n.getFullYear(), n.getMonth(), n.getDate() + 1); const min = Math.max(1, Math.ceil((m - n) / 60000)); return `${Math.floor(min / 60)} Std. ${min % 60} Min.`; };

// Was der Bergfried für die nächste Stufe braucht (wie im Vorbild: so viele Karten auf mindestens dieser Stufe)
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
  if (r.t === 'gold') return r.crate ? { ico: `<span class="chestIco goldkiste${r.crate > 1 ? ' voll' : ''}"></span>`, short: `${fmt(P.crateGold(arena, r.crate > 1))} Gold`, name: `${r.crate > 1 ? 'Volle Goldkiste' : 'Goldkiste'} mit ${fmt(P.crateGold(arena, r.crate > 1))} Gold` } : { ico: '<span class="ico coin"></span>', short: `${fmt(r.n)} Gold`, name: `${fmt(r.n)} Gold` };
  if (r.t === 'gems') return { ico: '<span class="ico gem"></span>', short: `${r.n} Splitter${r.wild ? ' + 1' : ''}`, name: `${fmt(r.n)} Runensplitter${r.wild ? ` und ${r.wild === 1 ? 'eine Wanderscherbe' : `${r.wild} Wanderscherben`}` : ''}` };
  if (r.t === 'lucky') return { ico: `<span class="chestIco los f${r.s}"></span>`, short: fates(r.s), name: `Schicksalstruhe ${fates(r.s)}` };
  if (r.t === 'runebox') return { ico: '<span class="chestIco runenkiste"></span>', short: 'Runenkiste', name: 'Runenkiste' };
  if (r.t === 'jk') return { ico: `<span class="ico joker r-${r.r}"></span>`, short: `${P.jokerCount(r, arena)} Joker`, name: `${P.jokerCount(r, arena)} ${P.jokerCount(r, arena) === 1 ? P.JOKER_NAME[r.r] : JOKER_SHORT[r.r]}` };
  if (r.t === 'hero') return { ico: '<span class="ico heldm"></span>', short: `${r.n} Heldenmünzen`, name: `${r.n} Heldenmünzen` };
  if (r.t === 'wild') return { ico: '<span class="ico wild"></span>', short: r.n > 1 ? `${r.n} Wanderscherben` : 'Wanderscherbe', name: r.n > 1 ? `${r.n} Wanderscherben` : 'Wanderscherbe' };
  if (r.t === 'potion') return { ico: '<span class="ico trank"></span>', short: r.n > 1 ? `${r.n} Tränke` : 'Trank', name: r.n > 1 ? `${r.n} Stärkungstränke` : 'Stärkungstrank' };
  if (r.t === 'rune') return { ico: '<span class="ico shard"></span>', short: `${r.n} Scherben`, name: `${r.n} Runenscherben für ${CARDS[r.id].name}` };
  if (r.t === 'choice') return { ico: '<span class="ico ncards"></span>', short: 'Kartenwahl', name: 'Eine von zwei Karten' };
  return { ico: '', short: '', name: '' };
}
// Aufzählung in einem Satz: „a, b und c“
const undListe = a => (a.length < 2 ? a.join('') : `${a.slice(0, -1).join(', ')} und ${a[a.length - 1]}`);

// Einsammeln: Münzen, Splitter, Joker … fliegen vom angetippten Feld in die Leiste, dort hüpft das Ziel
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
    pop.animate([{ transform: 'translate(-50%, 8px) scale(.6)', opacity: 0 }, { transform: 'translate(-50%, -10px) scale(1.1)', opacity: 1, offset: 0.25 }, { transform: 'translate(-50%, -46px) scale(1)', opacity: 0 }], { duration: 1100, delay: k * 90, fill: 'backwards', easing: 'ease-out' }).onfinish = () => pop.remove();
    const t = target.getBoundingClientRect(), tx = t.left + t.width / 2 - x0, ty = t.top + t.height / 2 - y0;
    if (calm()) { bump(target); return; }
    for (let i = 0, m = Math.min(7, Math.max(3, n)); i < m; i++) {
      const c = el('span', `ico ${cls} flyItem`), sx = (Math.random() - 0.5) * 70, sy = (Math.random() - 0.5) * 50 - 12;
      c.style.left = `${x0 - 13}px`; c.style.top = `${y0 - 13}px`;
      document.body.append(c);
      c.animate([{ transform: 'scale(.3)', opacity: 0 }, { transform: `translate(${sx}px, ${sy}px) scale(1.25)`, opacity: 1, offset: 0.3 }, { transform: `translate(${tx}px, ${ty}px) scale(.6)`, opacity: 1 }], { duration: 620 + i * 55, delay: k * 110 + i * 40, fill: 'backwards', easing: 'cubic-bezier(.5,0,.3,1)' }).onfinish = () => { c.remove(); if (i === 0) bump(target); };
    }
  });
}
// Nach dem Gutschreiben einer Belohnung: Truhen und Kisten öffnen sich, alles andere fliegt in die Leiste
function collected(src, loot, title = 'Schicksalstruhe') {
  if (!loot) return;
  save();
  if (loot.box) { lootSheet(loot.box === 'runenkiste' ? 'Runenkiste' : title, loot, '', loot.box); return; }
  collectFx(src, loot);
  render();
}

// Beute zeigen: Gold, Runensplitter, Karten
const RAR_ORDER = { gewoehnlich: 0, selten: 1, episch: 2, legendaer: 3, held: 4 };
const byRarity = (a, b) => RAR_ORDER[P.rarity(a.id)] - RAR_ORDER[P.rarity(b.id)];
function lootBox(title, loot) {
  const box = el('div', 'chest'); box.append(el('b', 't', title));
  const row = el('div', 'loot');
  if (loot.gold) row.append(el('div', 'item goldItem', `<span class="ico coin"></span>+${fmt(loot.gold)}`));
  if (loot.gems) row.append(el('div', 'item goldItem', `<span class="ico gem"></span>+${loot.gems}`));
  for (const r of P.RARITIES) if (loot.jk && loot.jk[r]) row.append(el('div', 'item goldItem', `<span class="ico joker r-${r}"></span>+${loot.jk[r]}`));
  if (loot.potions) row.append(el('div', 'item goldItem', `<span class="ico trank"></span>+${loot.potions}`));
  if (loot.marks) row.append(el('div', 'item goldItem', `<span class="ico marke"></span>+${loot.marks}`));
  if (loot.wild) row.append(el('div', 'item goldItem', `<span class="ico wild"></span>+${loot.wild}`));
  if (loot.hero) row.append(el('div', 'item goldItem', `<span class="ico heldm"></span>+${loot.hero}`));
  for (const s of [...(loot.cards || [])].sort(byRarity)) { const it = el('div', 'item'); it.append(cardEl(s.id, { tag: 'div' }), document.createTextNode(`× ${s.n}`)); row.append(it); }
  for (const s of loot.shards || []) { const it = el('div', 'item shardItem'); it.append(cardEl(s.id, { tag: 'div' }), el('span', '', `<span class="ico shard"></span>+${s.n}`)); row.append(it); }
  [...row.children].forEach((it, i) => it.style.setProperty('--i', i)); // Stück für Stück einblenden
  box.append(row);
  return box;
}
function lootSheet(title, loot, note, kind) {
  const summary = () => {
    const body = el('div');
    body.append(lootBox(title, loot));
    if (note) body.append(el('p', 'center', note));
    simpleSheet('', body);
    render();
  };
  if (kind && ((loot.cards || []).length || loot.path)) openChest(kind, title, loot, summary); else { sfx('chest'); summary(); }
}

// Truhe öffnen: Sie fällt herein, ein Antippen öffnet sie, dann kommt der Inhalt Stück für Stück heraus.
// Schicksalstruhen und Runenkisten (loot.path) werfen zuerst ihre Schicksalswürfe: Jeder kann einen Funken dazugeben.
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
  const box = el('div', `chestfx ${kind}${path ? ` f${stars}` : ''}`, `<button class="skip">Überspringen</button><div class="ctitle">${title}</div>${path ? '<div class="fates"></div>' : ''}<div class="cstage"><div class="rays"></div><div class="reveal"></div><div class="chestbox"><i class="glowin"></i><i class="lid"></i><i class="body"></i><i class="lock"></i><b class="ccount">${items.length}</b></div></div><div class="cinfo"></div><div class="uphint">${path ? 'Tippen für die Schicksalswürfe' : 'Tippen zum Öffnen'}</div>`);
  const reveal = box.querySelector('.reveal'), info = box.querySelector('.cinfo'), count = box.querySelector('.ccount'), hint = box.querySelector('.uphint'), fateRow = box.querySelector('.fates');
  const showStars = pop => { // fünf Rauten, die gefüllten leuchten
    if (!fateRow) return;
    fateRow.replaceChildren(...Array.from({ length: 5 }, (_, k) => el('i', k < stars ? (pop && k === stars - 1 ? 'on pop' : 'on') : '')));
    box.className = box.className.replace(/ f\d/, ` f${stars}`);
  };
  showStars(false);
  fxLayer.replaceChildren(box); fxLayer.hidden = false;
  sfx('deploy');
  let i = -1, closed = false, timer = 0, last = performance.now(), rolling = false;
  const close = () => { if (closed) return; closed = true; clearTimeout(timer); fxLayer.hidden = true; fxLayer.replaceChildren(); fxLayer.onclick = null; done(); };
  const roll = k => { // ein Schicksalswurf nach dem anderen; ein Antippen kürzt ab
    clearTimeout(timer);
    if (closed) return;
    if (k >= path.length) { rolled = true; rolling = false; hint.textContent = 'Tippen zum Öffnen'; timer = setTimeout(next, 900); return; }
    rolling = true;
    hint.textContent = `Schicksalswurf ${k + 1} von ${path.length}`;
    box.classList.remove('roll'); void box.offsetWidth; box.classList.add('roll');
    sfx('tick');
    timer = setTimeout(() => {
      if (path[k] > stars) { stars = path[k]; showStars(true); sfx('rune'); }
      timer = setTimeout(() => roll(k + 1), path[k] === (k ? path[k - 1] : loot.start) ? 260 : 520);
    }, 430);
  };
  const next = () => {
    clearTimeout(timer);
    if (!rolled) {
      if (rolling) { stars = loot.stars; showStars(true); rolled = true; rolling = false; box.classList.remove('roll'); hint.textContent = 'Tippen zum Öffnen'; timer = setTimeout(next, 900); } // abkürzen
      else roll(0);
      last = performance.now();
      return;
    }
    if (i < 0) { box.classList.add('open'); sfx('chest'); hint.textContent = 'Tippen für das nächste Stück'; }
    i++;
    if (i >= items.length) { close(); return; }
    const it = items[i], rar = it.id ? P.rarity(it.id) : '', node = el('div', `ritem ${it.t}${it.t === 'card' ? ` r-${rar}` : ''}`);
    box.dataset.rar = it.t === 'card' ? rar : it.t === 'shard' || it.t === 'wild' ? 'rune' : ''; // Strahlen in der Farbe der Seltenheit
    if (it.t === 'card') {
      node.append(cardEl(it.id, { tag: 'div', lvl: profile.cards[it.id].lvl }));
      const wish = profile.wish === it.id, fine = RAR_ORDER[rar] >= 2;
      if (fine) for (let k = 0; k < 14; k++) { const sp = el('i', 'rspark'), a = (k / 14) * 6.283; sp.style.setProperty('--x', `${Math.cos(a) * 120}px`); sp.style.setProperty('--y', `${Math.sin(a) * 150}px`); node.append(sp); } // Episches und Selteneres mit Funkenkranz
      info.innerHTML = `<small class="rword ${rar}">${P.RARITY_NAME[rar]}</small><b>${CARDS[it.id].name}</b><span>× ${it.n}</span>${wish ? '<em class="wish">★ Wunschkarte</em>' : ''}${P.upgradeInfo(profile, it.id).can ? '<em class="can">Bereit zum Aufwerten</em>' : ''}`;
      sfx(wish || fine ? 'rune' : 'flip');
    } else if (it.t === 'shard') {
      node.append(cardEl(it.id, { tag: 'div' }));
      const r = P.runeInfo(profile, it.id);
      info.innerHTML = `<small class="rword rune">Runenscherbe</small><b>${CARDS[it.id].name}</b><span>+ ${it.n} · ${r.have} / ${r.need}</span>${r.done ? '<em class="can">Runenform erweckt!</em>' : ''}`;
      sfx('rune');
    } else if (it.t === 'hero') {
      node.innerHTML = '<span class="ico heldm"></span>';
      info.innerHTML = `<small class="rword">für Heldenformen</small><b>Heldenmünzen</b><span>+ ${it.n} · ${profile.heroCoins} / ${P.HERO_FORM_PRICE}</span>`;
      sfx('rune');
    } else if (it.t === 'wild') {
      node.innerHTML = '<span class="ico wild"></span>';
      info.innerHTML = `<small class="rword rune">passt auf jede Karte</small><b>Wanderscherbe</b><span>+ ${it.n}</span>`;
      sfx('rune');
    } else if (it.t === 'joker') {
      node.innerHTML = `<span class="ico joker r-${it.r}"></span>`;
      info.innerHTML = `<small class="rword ${it.r}">ersetzt fehlende Kopien</small><b>${P.JOKER_NAME[it.r]}</b><span>+ ${fmt(it.n)}</span>`;
      sfx(RAR_ORDER[it.r] >= 2 ? 'rune' : 'coin');
    } else {
      node.innerHTML = `<span class="ico ${it.t === 'gold' ? 'coin' : it.t}"></span>`;
      info.innerHTML = `<b>${it.t === 'gold' ? 'Gold' : 'Runensplitter'}</b><span>+ ${fmt(it.n)}</span>`;
      sfx('coin');
    }
    reveal.replaceChildren(node);
    info.classList.remove('show'); void info.offsetWidth; info.classList.add('show');
    count.textContent = items.length - i - 1; count.classList.toggle('zero', i === items.length - 1);
    last = performance.now();
    timer = setTimeout(next, 2100);
  };
  box.querySelector('.skip').addEventListener('click', e => { e.stopPropagation(); sfx('click'); close(); });
  fxLayer.onclick = () => { if (performance.now() - last > 320) next(); };
  timer = setTimeout(next, path ? 1500 : 2800); // öffnet sich nach kurzem Warten von selbst
}

// ---- Reiter „Kampf“ ----------------------------------------------------------------------------
// Was in einer alten Truhe steckt, in einem Satz
function chestText(kind, arena = profile.arena) {
  const i = P.chestInfo(kind, arena);
  return `${i.cards} Karten · rund ${fmt(i.gold)} Gold · ${i.jokers} Joker${i.gems ? ` · ${i.gems} Runensplitter` : ''}`;
}
// Tagessiege: vier Plätze für die Schicksalstruhen der ersten vier Siege des Tages (geholt, als Nächstes, offen)
function renderDayRow() {
  const n = profile.dayWins;
  $('#chestRow').replaceChildren(...P.DAY_CHESTS.map((s, i) => {
    const b = el('button', `slot ${i < n ? 'got' : i === n ? 'next' : 'vacant'}`, `<span class="chestIco los f${s}"></span><b>${i < n ? 'geholt ✓' : `${i + 1}. Sieg`}</b><small>${fates(s)}</small>`);
    b.dataset.i = i;
    return b;
  }));
}
// Das gewählte Deck auf dem Hauptbildschirm: acht kleine Karten, mit den Pfeilen wechselt man das Deck, ein Tipp auf die Karten öffnet den Reiter „Karten“
function renderHomeDeck() {
  const box = $('#homeDeck'); if (!box) return;
  const arrow = (dir, label) => { const b = el('button', 'hdArrow', dir < 0 ? '‹' : '›'); b.setAttribute('aria-label', label); b.addEventListener('click', e => { e.stopPropagation(); sfx('tab'); P.setSlot(profile, (profile.slot + dir + P.DECK_SLOTS) % P.DECK_SLOTS); save(); render(); }); return b; };
  const row = el('div', 'hdCards thumbs');
  for (const id of profile.deck) row.append(cardEl(id, { tag: 'div', rune: null }));
  row.addEventListener('click', () => { sfx('click'); $('#nav [data-tab="cards"]').click(); });
  box.replaceChildren(arrow(-1, 'voriges Deck'), row, arrow(1, 'nächstes Deck'));
}
// Deck-Werkzeuge im Reiter „Karten“: umbenennen und auf einen anderen Platz kopieren
function deckTools() {
  const d = el('div', 'deckTools'), i = profile.slot;
  const inp = el('input', 'deckNameIn'); inp.value = profile.names[i]; inp.maxLength = 14; inp.setAttribute('aria-label', 'Name des Decks'); inp.enterKeyHint = 'done';
  const done = () => { P.renameDeck(profile, i, inp.value); save(); closeSheet(); render(); };
  inp.addEventListener('keydown', e => { if (e.key === 'Enter') done(); });
  const ok = el('button', 'btn primary', 'Namen speichern'); ok.addEventListener('click', () => { sfx('click'); done(); });
  d.append(el('p', 'small', 'Name des Decks (höchstens 14 Zeichen)'), inp, ok, el('div', 'sub', '<b>Dieses Deck kopieren</b><span>überschreibt den Platz</span>'));
  const row = el('div', 'btns');
  for (let k = 0; k < P.DECK_SLOTS; k++) { if (k === i) continue; const b = el('button', 'btn', `nach „${profile.names[k]}“`); b.addEventListener('click', () => { if (P.copyDeck(profile, k)) { save(); sfx('buy'); closeSheet(); toast(`Kopiert nach „${profile.names[k]}“`, 1600); render(); } }); row.append(b); }
  d.append(row);
  simpleSheet(`„${profile.names[i]}“ bearbeiten`, d);
}
function renderHome() {
  const a = P.ARENAS[profile.arena], next = P.ARENAS[profile.arena + 1];
  feldUi.zeile();
  renderHomeDeck();
  renderDayRow();
  const w = profile.dayWins;
  $('#playInfo').innerHTML = w < P.DAY_CHESTS.length ? `Sieg bringt: Schicksalstruhe ${fates(P.DAY_CHESTS[w])}` : w < P.DAY_PRIZES ? `Sieg bringt: Siegprämie · heute ${w} von ${P.DAY_PRIZES}` : 'Heute alle Prämien geholt';
  const pi = P.passInfo(profile), ready = passReady();
  $('#passInfo').textContent = ready ? `${ready} bereit` : pi.done ? 'Stufe 90 ✓' : `Stufe ${pi.tier} · ${pi.into}/${pi.need}`;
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
$('#playBtn').addEventListener('click', () => { sfx('click'); if (!profile.seenHelp) showHelp(() => startBattle(false)); else startBattle(false); });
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
  const d = el('div', 'chestCard'), w = profile.dayWins;
  d.append(el('p', 'center', `Die ersten ${P.DAY_CHESTS.length} Siege des Tages bringen je eine <b>Schicksalstruhe</b>, die ersten ${P.DAY_PRIZES} eine Siegprämie (Gold oder Karten), die ersten ${P.BONUS_WINS} dazu ${P.BONUS_CROWNS} Bonuskronen für den Runenpfad.`));
  const row = el('div', 'cycle four');
  P.DAY_CHESTS.forEach((s, i) => row.append(el('div', i < w ? 'got' : i === w ? 'next' : '', `<span class="chestIco los f${s}"></span><small>${i < w ? 'geholt' : `${i + 1}. Sieg`}</small>${fates(s)}`)));
  d.append(row, el('div', 'notice', `Heute: ${w} ${w === 1 ? 'Sieg' : 'Siege'} · Siegprämien ${Math.min(w, P.DAY_PRIZES)} von ${P.DAY_PRIZES}<br><small>Neuer Tag in ${untilMidnight()}</small>`));
  d.append(el('p', 'center', 'Beim Öffnen fallen vier <b>Schicksalswürfe</b>. Jeder kann der Truhe einen Funken dazugeben – je mehr Funken, desto wertvoller die eine Belohnung darin.'));
  const odds = el('div', 'oddsTable', `<div class="oh"><span>Beginn</span>${[1, 2, 3, 4, 5].map(s => `<b>${fates(s)}</b>`).join('')}</div>` + [1, 2, 3].map(s => `<div><span>${fates(s)}</span>${P.LUCKY_ODDS[s].map(v => `<i>${v ? pct(v) : '–'}</i>`).join('')}</div>`).join(''));
  d.append(odds);
  const list = el('div', 'kinds');
  const what = { 1: 'Gold oder ein Stapel einer gewöhnlichen oder seltenen Karte', 2: 'größer – auch epische Karten', 3: 'groß – auch legendäre Karten und Helden', 4: 'ein großer Kartenstapel, Joker oder eine Wanderscherbe', 5: 'ein riesiger Stapel, viele Joker oder eine ganze Runenform' };
  for (const s of [1, 2, 3, 4, 5]) list.append(el('div', '', `<span class="chestIco los f${s}"></span><span><b>${fates(s)}</b><small>${what[s]}</small></span>`));
  d.append(list, el('p', 'center small', 'Schicksalstruhen gibt es außerdem auf dem Runenpfad, dem Trophäenweg, für die Sammlungsstufe, im Tagesgeschenk und im Laden. Sie wachsen mit deiner Arena.'));
  simpleSheet('Tagessiege', d);
}

// Sonderdinge: alles, was man außer Gold und Runensplittern sammelt – mit Vorrat, Zweck und Fundort
function showItems() {
  const d = el('div', 'items');
  const row = (ico, name, count, text) => { const r = el('div', 'itemRow', `${ico}<span><b>${name}</b><small>${text}</small></span><em>${count}</em>`); d.append(r); return r; };
  d.append(el('div', 'sub', '<b>Joker</b><span>ersetzen fehlende Kopien beim Aufwerten</span>'));
  for (const r of P.RARITIES) if (r === 'gewoehnlich' || profile.jk[r] || Object.keys(profile.cards).some(id => P.rarity(id) === r)) row(`<span class="ico joker r-${r}"></span>`, P.JOKER_NAME[r], `${fmt(profile.jk[r])}<small>/ ${fmt(P.jokerCap(profile, r))}</small>`, `für jede ${r === 'held' ? 'Heldenkarte' : `${P.RARITY_NAME[r].toLowerCase()}e Karte`}`);
  d.append(el('p', 'small hintLine', 'Karte antippen und „Joker einsetzen“ wählen. Ist ein Vorrat voll, wird aus neuen Jokern ein Kartenstapel. Fundorte: Runenpfad, Schicksalstruhen ab vier Funken, Trophäenweg, Sammlungsstufe, Saisonmarkt, Bosse.'));
  d.append(el('div', 'sub', '<b>Runenformen</b><span></span>'));
  const done = Object.keys(RUNES).filter(id => P.hasRune(profile, id)).length, shards = Object.keys(RUNES).reduce((s, id) => s + (profile.cards[id] && !P.hasRune(profile, id) ? profile.runes[id] || 0 : 0), 0);
  row('<span class="ico shard"></span>', 'Runenscherben', `${done}<small>/ ${Object.keys(RUNES).length}</small>`, `Runenformen erweckt · ${shards} Scherben in Arbeit · ${P.RUNE_SHARDS} je Karte`);
  row('<span class="ico heldm"></span>', 'Heldenmünzen', `${profile.heroCoins}<small>/ ${P.HERO_FORM_PRICE}</small>`, 'schalten die Heldenform einer Karte frei (im Kartenblatt) · Runenpfad und Saisonmarkt');
  row('<span class="ico wild"></span>', 'Wanderscherben', `${profile.wild}<small>/ ${P.WILD_CAP}</small>`, 'passen auf jede Karte mit Runenform (im Kartenblatt einsetzen)');
  d.append(el('p', 'small hintLine', 'Fundorte: Runenkisten, Runenpfad, Schicksalstruhen mit vier und fünf Funken, Modus des Tages, Bosse, Laden und Saisonmarkt.'));
  d.append(el('div', 'sub', '<b>Weitere</b><span></span>'));
  const active = Object.keys(profile.boosts).filter(id => P.boosted(profile, id, Date.now()));
  row('<span class="ico trank"></span>', 'Stärkungstränke', `${profile.potions}<small>/ ${P.POTION_CAP}</small>`, `heben eine Karte ${P.POTION_HOURS} Stunden auf die Stufe deines Bergfrieds${active.length ? ` · gerade gestärkt: ${active.map(id => CARDS[id].name).join(', ')}` : ''}`);
  row('<span class="ico marke"></span>', 'Furtmarken', fmt(profile.season.marks), 'aus Spielmodi und Bosskämpfen · im Saisonmarkt (Laden) eintauschen · verfallen am Saisonende zu Gold');
  if (profile.stash.length) {
    d.append(el('div', 'sub', `<b>Truhenlager</b><span>${profile.stash.length} aus der Zeit der Truhenplätze</span>`));
    const grid = el('div', 'stash');
    profile.stash.forEach((c, i) => {
      const b = el('button', 'slot ready', `<span class="chestIco ${c.k}"></span><b>Öffnen</b><small>${P.CHESTS[c.k].name}</small>`);
      b.title = chestText(c.k, c.a);
      b.addEventListener('click', () => { const loot = P.openStash(profile, i); if (!loot) return; save(); sfx('click'); closeSheet(); sheetDismiss = null; lootSheet(P.CHESTS[c.k].name, loot, profile.stash.length ? `Noch ${profile.stash.length} im Truhenlager` : '', c.k); });
      grid.append(b);
    });
    d.append(grid, el('p', 'small hintLine', 'Truhen mit Wartezeit gibt es nicht mehr. Was du noch hattest, liegt hier und lässt sich sofort öffnen.'));
  }
  simpleSheet('Sonderdinge', d, false);
}

function showQuests() {
  const body = el('div', 'quests');
  profile.quests.forEach((q, i) => {
    const d = P.QUESTS[q.id], done = q.have >= q.need;
    const row = el('div', `quest${q.claimed ? ' claimed' : done ? ' done' : ''}`);
    row.append(el('div', 'qt', `<b>${d.text(q.need)}</b><div class="meterBig${done ? ' ok' : ''}"><i style="width:${100 * q.have / q.need}%"></i><span>${q.have} / ${q.need}</span></div>`));
    const b = el('button', 'btn primary', q.claimed ? 'Erledigt' : `<span class="ico coin"></span>${d.gold}${d.gems ? ` <span class="ico gem"></span>${d.gems}` : ''}`);
    b.disabled = q.claimed || !done;
    b.addEventListener('click', () => {
      const r = P.claimQuest(profile, i);
      if (!r) return;
      save(); collectFx(b, { gold: r.gold, gems: r.gems, marks: r.marks });
      if (r.lucky) { closeSheet(); sheetDismiss = null; lootSheet('Schicksalstruhe', r.lucky, 'Alle drei Tagesaufgaben erledigt', 'los'); } else { showQuests(); render(); }
    });
    row.append(b); body.append(row);
  });
  const all = profile.questBonus === profile.day;
  body.append(el('div', `qbonus${all ? ' claimed' : ''}`, `<div class="qt"><b>Alle drei erledigt</b><small>${all ? 'Schicksalstruhe erhalten' : `bringt eine Schicksalstruhe ${fates(2)} und ${P.MARKS.quests} Furtmarken`}</small></div><span class="chestIco los f2"></span>`));
  body.append(el('p', 'center small', `Neue Aufgaben in ${untilMidnight()}`));
  simpleSheet('Tagesaufgaben', body);
}

function showHelp(then) {
  const d = el('div', 'help', `<h3>So geht’s</h3>
<ul>
<li><b>Ziel:</b> Zerstöre mehr Türme als der Gegner. Fällt der <b>Bergfried</b>, ist der Kampf sofort entschieden.</li>
<li><b>Karten spielen:</b> Karte antippen und dann aufs Feld tippen – oder die Karte direkt aufs Feld ziehen. Truppen und Gebäude nur auf deine Hälfte, Zauber überallhin.</li>
<li><b>Kraft:</b> Jede Karte kostet Kraft (blaue Zahl). Der Balken füllt sich von selbst, ab Minute 2 doppelt so schnell.</li>
<li><b>Zeit:</b> 3 Minuten. Steht es dann gleich, gewinnt in der Verlängerung der nächste zerstörte Turm.</li>
<li><b>Türme:</b> Sie schießen erst, wenn ein Gegner die Brücke hinter sich gelassen hat.</li>
<li><b>Helden:</b> Steht ein Held auf dem Feld, erscheint ein goldener Knopf für seine Fähigkeit – sie kostet Kraft.</li>
<li><b>Runenform:</b> Manche Karten lassen sich mit sechs Runenscherben erwecken. Danach erscheinen sie jedes zweite oder dritte Mal in einer stärkeren Form (violette Rauten auf der Karte).</li>
<li><b>Fortschritt:</b> Siege bringen Trophäen, die ersten vier des Tages je eine Schicksalstruhe. Jede Krone füllt den Runenpfad der Saison; dazu kommen Trophäenweg, Sammlungsstufe und Tagesaufgaben. Im Laden gibt es täglich neue Angebote.</li>
</ul>`);
  const b = el('button', 'btn primary', then ? 'In den Kampf' : 'Verstanden');
  const row = el('div', 'btns one'); row.append(b); d.append(row);
  const done = () => { profile.seenHelp = true; save(); closeSheet(); sheetDismiss = null; if (then) then(); };
  b.addEventListener('click', () => { sfx('click'); done(); });
  sheetDismiss = then ? null : done;
  openSheet(d, true);
}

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
  const what = { rune: 'Eine Karte mit erweckter Runenform spielt sie nur hier aus.', hero: 'Nur hier darf ein Held stehen. Auch eine Karte mit freigeschalteter Heldenform zieht hier als Held aus.', wild: 'Nimmt eins von beidem: Runenform, Held oder Heldenform.' };
  const d = el('div', 'plaetze', P.SPECIAL_SLOTS.map((sl, i) => `<div class="pz ${sl.kind}${P.slotOpen(profile, i) ? '' : ' zu'}"><i>${i + 1}</i><span><b>${sl.name}</b><small>${what[sl.kind]}${P.slotOpen(profile, i) ? '' : ` Öffnet sich in Arena ${sl.arena + 1}.`}</small></span></div>`).join('')
    + '<div class="pz zeichen"><i class="ico held"></i><span><b>Krone am Rand</b><small>Die Karte hat eine Heldenform. Grau heißt: noch nicht freigeschaltet.</small></span></div><div class="pz zeichen"><i class="ico rune"></i><span><b>Rune am Rand</b><small>Die Karte hat eine Runenform. Der Stein färbt sich mit jeder Scherbe, bis die Form erwacht.</small></span></div><p class="small">Zum Umstellen eine Karte gedrückt halten und auf eine andere ziehen.</p>');
  simpleSheet('Die Plätze im Heer', d, false);
});
$('#wishBtn').addEventListener('click', () => {
  sfx('click');
  if (profile.wish) { showCard(profile.wish); return; }
  simpleSheet('Wunschkarte', el('p', '', 'Eine Karte, die du schneller aufwerten willst, steckt als Wunschkarte in <b>jeder Truhe</b> und bekommt dort den größten Stapel. Tippe dazu eine Karte an und wähle „Als Wunschkarte“.'), false);
});
$('#jokerBtn').addEventListener('click', () => { sfx('click'); showItems(); });
$('#mastBtn').addEventListener('click', () => { // alle gemeisterten Schritte abholen (eine Karte kann mehrere haben)
  let gold = 0;
  for (const id of P.masteryOpen(profile)) for (let r; (r = P.claimMastery(profile, id));) gold += r.gold;
  if (!gold) return;
  save(); collectFx($('#mastBtn'), { gold }); render();
});
$('#slotSeg').addEventListener('click', e => { const s = e.target.dataset.slot; if (s == null) return; sfx('tab'); if (Number(s) === profile.slot) { deckTools(); return; } swap = null; P.setSlot(profile, Number(s)); save(); renderDeck(); });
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
  ddClick = performance.now() + 450;   // der Klick, den der Browser nach dem Loslassen schickt, gehört zum Ziehen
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
$('#tabCards').addEventListener('click', e => { if (performance.now() < ddClick) { e.stopPropagation(); e.preventDefault(); } }, true);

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
    if (u.ammo) { rows.push(['Klingenvorrat', `${u.ammo.max} · neu alle ${dec(u.ammo.reload)} s`, '']); rows.push(['Wenn leer', `ein Wurf alle ${dec(u.ammo.reload + u.atk)} s`, '']); }
    if (u.bless) { rows.push(['Segen', `alle ${u.bless.every}–38 s`, '']); rows.push(['Wirkung', 'zäheste Truppe +1 Stufe', '']); }
    rows.push(['Reichweite', `${dec(u.range)} Felder`, '']); rows.push(['Ziele', 'Luft & Boden', '']);
    return rows;
  }
  if (c.type === 'spell') {
    if (c.dmg) { scaled(c.strikes ? 'Schaden je Blitz' : c.waves ? 'Schaden je Welle' : 'Schaden', c.dmg); scaled(c.waves ? 'Turmschaden je Welle' : 'Turmschaden', c.dmg * (c.towerF ?? TOWER_SPELL_FACTOR)); }
    if (c.waves) rows.push(['Wellen', `${c.waves.n} kurz nacheinander`, '']);
    if (c.vines) { scaled('Schaden je Schub', c.vines.dmg); scaled('Turmschaden je Schub', c.vines.dmg * (c.towerF ?? TOWER_SPELL_FACTOR)); rows.push(['Schübe', String(c.vines.hits), '']); rows.push(['Hält fest', `die ${c.vines.n} zähesten Ziele · ${dec(c.vines.dur)} s`, '']); rows.push(['Flieger', 'holt sie auf den Boden', '']); }
    if (c.strikes) rows.push(['Blitze', `${c.strikes} – auf die zähesten Ziele`, '']);
    if (c.heal) { scaled('Heilung je Schlag', c.heal); rows.push(['Dauer', `${c.dur} s`, '']); }
    if (c.mirror) { rows.push(['Wiederholt', 'deine letzte Karte', '']); rows.push(['Kosten', 'ihre Kraft + 1', '']); rows.push(['Stufe der Wiederholung', String(lvl + 1), lvl < P.MAX_LEVEL ? '+1' : '']); rows.push(['Nicht möglich', 'Helden', '']); return rows; }
    if (c.dot) { scaled('Schaden je Sekunde', c.dot / c.tick); if (c.buildF) scaled('Gebäudeschaden je Sek.', c.dot / c.tick * c.buildF); if (!c.pull) scaled('Turmschaden je Sek.', c.dot / c.tick * (c.towerF || TOWER_SPELL_FACTOR)); rows.push(['Dauer', `${c.dur} s`, '']); }
    if (c.ground) rows.push(['Trifft', 'nur am Boden', '']);
    if (c.slow) rows.push(['Bremst', `${c.dot ? 'solange es bebt' : `${dec(c.slow)} s`} · −30 %`, '']);
    if (c.snare) rows.push(['Bremst das Laufen', `−${Math.round((1 - c.snare) * 100)} %`, '']);
    if (c.amp) rows.push(['Gegner nehmen', `+${Math.round((c.amp - 1) * 100)} % Schaden`, '']);
    if (c.curse) rows.push(['Gefallene werden', SPAWN_NAME[c.curse][1], '']);
    if (c.clone) { rows.push(['Verdoppelt', 'eigene Truppen im Kreis', '']); rows.push(['Abbild', '1 Leben, voller Schaden', '']); }
    if (c.pulses) { scaled('Stoß bei 1 Gegner', c.pulses.dmg[0]); scaled('bei 2 bis 4', c.pulses.dmg[1]); scaled('ab 5', c.pulses.dmg[2]); rows.push(['Stöße', `${c.pulses.n} · alle ${dec(c.pulses.every)} s`, '']); }
    if (c.summonOver) { rows.push(['Bringt', `${c.summonOver.count} ${SPAWN_NAME[c.summonOver.unit][1]}`, '']); rows.push(['Takt', `alle ${dec(c.summonOver.every)} s einer`, '']); scaled(`${SPAWN_NAME[c.summonOver.unit][0]}: Schaden`, UNITS[c.summonOver.unit].dmg); scaled(`${SPAWN_NAME[c.summonOver.unit][0]}: Leben`, UNITS[c.summonOver.unit].hp); }
    if (c.rollSpawn) { rows.push(['Bringt', `${c.rollSpawn.count} ${SPAWN_NAME[c.rollSpawn.unit][0]}`, '']); scaled(`${SPAWN_NAME[c.rollSpawn.unit][0]}: Leben`, UNITS[c.rollSpawn.unit].hp); }
    if (c.ownSide) rows.push(['Wirken', 'nur auf eigener Seite', '']);
    if (c.root) rows.push(['Hält fest', `${dec(c.root)} s`, '']);
    if (c.freeze) rows.push(['Friert ein', `${dec(c.freeze)} s · auch Türme`, '']);
    if (c.stun) rows.push(['Betäubt', `${dec(c.stun)} s`, '']);
    if (c.haste) rows.push(['Treibt an', c.linger ? `${dec(c.haste)} s im Kreis · +30 %` : `${c.haste} s · +30 %`, '']);
    if (c.linger) rows.push(['Wirkt nach', `${dec(c.linger)} s · auch Gebäude und Türme`, '']);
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
  if (u.stunArea) rows.push(['Vereist', `${dec(u.stunArea)} s · alles ringsum`, '']);
  if (u.healBurst) scaled('Heilt ringsum', u.healBurst.amt);
  if (u.second) { scaled(u.second.count > 1 ? 'Besatzung: Schaden' : 'Zweitangriff', u.second.dmg); rows.push(['· Takt und Weite', `${dec(u.second.atk)} s · ${u.second.minRange ? `${dec(u.second.minRange)}–` : ''}${dec(u.second.range)} Felder`, '']); if (u.second.root) rows.push(['· hält fest', `${dec(u.second.root)} s`, '']); }
  if (u.reflect) { scaled('Rückschlag', u.reflect.dmg); rows.push(['· trifft Angreifer', `bis ${dec(u.reflect.r)} Felder · ${dec(u.reflect.stun)} s betäubt`, '']); }
  if (u.enchant) { scaled('Zeichen: Zusatzschaden', u.enchant.bonus); rows.push(['· zeichnet', `${u.enchant.count} Verbündete, jeder ${u.enchant.every}. Treffer`, '']); }
  if (u.hook) rows.push(['Haken', `${dec(u.hook.min)}–${u.hook.max} Felder`, '']);
  if (u.curse) rows.push(['Fluch', `${dec(u.curse.dur)} s · wird ${SPAWN_NAME[u.curse.unit][0]}`, '']);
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
  if (u.slow) rows.push(['Bremst', `${dec(u.slow)} s · −30 %`, '']);
  if (u.charge) rows.push(['Ansturm', 'doppeltes Tempo, doppelter Stoß', '']);
  if (u.leap) rows.push(['Sprung', `${dec(u.leap.min)}–${u.leap.max} Felder · doppelter Schaden`, '']);
  if (u.deployDmg) scaled('Schaden bei Landung', u.deployDmg.dmg);
  if (u.healHit) scaled('Heilt je Schlag', u.healHit.amt);
  if (u.load) rows.push(['Erste Ladung', `${u.load} s`, '']);
  if (u.deathDmg) { scaled('Schaden beim Tod', u.deathDmg.dmg); if (u.deathDmg.delay) rows.push(['Lunte', `${u.deathDmg.delay} s`, '']); if (u.deathDmg.slow) rows.push(['Bremst beim Tod', `${dec(u.deathDmg.slow)} s`, '']); }
  if (u.deathSpawn) rows.push([UNITS[u.deathSpawn.unit].targets === 'buildings' ? 'Zerbricht in' : UNITS[u.deathSpawn.unit].hatch ? 'Hinterlässt' : 'Beim Tod', `${u.deathSpawn.count} ${SPAWN_NAME[u.deathSpawn.unit][u.deathSpawn.count > 1 ? 1 : 0]}`, '']);
  if (u.deathZone) rows.push(['Beim Tod', CARDS[u.deathZone].name, '']);
  if (u.life) rows.push(['Lebensdauer', `${u.life} s`, '']);
  if (u.speed) rows.push(['Tempo', SPEED_NAME(u.speed), '']);
  if (u.dmg) rows.push(['Reichweite', u.range >= 2 ? `${u.minRange ? `${dec(u.minRange)}–` : ''}${dec(u.range)} Felder` : 'Nahkampf', '']);
  if (u.dmg) rows.push(['Ziele', u.targets === 'buildings' ? 'Gebäude' : u.hitsAir ? 'Luft & Boden' : 'Boden', '']);
  if (c.mix) rows.push(['Anzahl', c.mix.map(([, k]) => k).join(' + '), '']);
  else if (c.count > 1) rows.push(['Anzahl', `× ${c.count}`, '']);
  if (u.air) rows.push(['Bewegung', 'Fliegt', '']);
  if (u.ford) rows.push(['Bewegung', 'springt über den Fluss', '']);
  if (c.anywhere) rows.push(['Aufstellen', 'überall auf dem Feld', '']);
  return rows;
}

// Kartenvorschau (vorschau.js): entsteht beim ersten Kartenblatt; sie benutzt den Kampf-Zeichner, solange kein Kampf läuft
let preview = null;
const cardPreview = () => preview || (preview = createPreview({ renderer, restore: layout, arena: () => profile.arena, calm }));
function showCard(id) {
  const c = CARDS[id], own = profile.cards[id];
  const d = el('div');
  const top = el('div', 'detail');
  top.append(cardEl(id, { tag: 'div', lvl: own ? own.lvl : 0 }));
  const lvl = own ? own.lvl : 1;
  const rar = P.rarity(id);
  top.append(el('div', '', `<h4>${c.name}</h4><div class="rword ${rar}">${P.RARITY_NAME[rar]}</div><div class="role">${c.type === 'tower' ? c.role : c.mirror ? `${c.role} · kostet 1 Kraft mehr als die wiederholte Karte` : `${c.role} · ${c.cost} Kraft`}</div><p>${c.desc}</p>`));
  d.append(top);
  const pv = cardPreview().mount(id, { lvl }); if (pv) d.append(pv);   // laufende Vorschau: so spielt die Karte
  // Drei Ansichten: Werte, genaue Erklärung, Geschichte
  const seg = el('div', 'seg small infoSeg'), panes = { werte: el('div', 'pane'), wirkung: el('div', 'pane how'), story: el('div', 'pane story') };
  for (const [k, label] of [['werte', 'Werte'], ['wirkung', 'Erklärung'], ['story', 'Geschichte']]) { const b = el('button', k === cardView ? 'on' : '', label); b.dataset.view = k; seg.append(b); panes[k].hidden = k !== cardView; }
  seg.addEventListener('click', e => { const v = e.target.dataset.view; if (!v) return; sfx('click'); cardView = v; for (const b of seg.children) b.classList.toggle('on', b.dataset.view === v); for (const [k, pn] of Object.entries(panes)) pn.hidden = k !== v; });
  d.append(seg);
  // Werte: bei einer eigenen Karte unter der Höchststufe steht in jeder Zeile, die wächst, „alt → neu“ mit dem Zuwachs
  const rows = statRows(id, lvl), nextRows = own && lvl < P.MAX_LEVEL ? statRows(id, lvl + 1) : null;
  if (nextRows) panes.werte.append(el('div', 'lvlLine', `<span>Stufe ${lvl}</span><i>→</i><b>Stufe ${lvl + 1}</b><small>Vorschau der Aufwertung</small>`));
  // Werteliste: kompakt in zwei Spalten, farbig nach Art des Werts; die Werte einer zweiten Einheit („Speergoblin: …“) stehen als eigene Gruppe darunter
  const KINDS = [[/Leben|Schild/, 'hp'], [/Schaden|Stich|Stoß|Heil|Blitz|Rückschlag|Splitter/, 'dmg'], [/tempo|Takt|schneller/i, 'spd'], [/Reichweite|Radius|Weite|Rollt|Breite|Fliegt/, 'rng'], [/Ziele|Trifft|Anzahl|Bringt/, 'tgt']];
  const cellOf = ([k, v, plus], i, label) => {
    const nv = nextRows && nextRows[i] && nextRows[i][0] === k ? nextRows[i][1] : v, kind = (KINDS.find(([re]) => re.test(label)) || [0, 'misc'])[1], wide = String(v).replace(/<[^>]+>/g, '').length > 15 ? ' wide' : '';
    return nv !== v ? `<div class="st ${kind} chg${wide}"><span>${label}</span><b><s>${v}</s><i>→</i><u>${nv}</u>${plus ? `<em>${plus}</em>` : ''}</b></div>` : `<div class="st ${kind}${wide}"><span>${label}</span><b>${v}</b></div>`;
  };
  const mainCells = [], groups = new Map();
  rows.forEach((r, i) => { const m = /^([^:·]{3,24}): (.+)$/.exec(r[0]); if (m) { if (!groups.has(m[1])) groups.set(m[1], []); groups.get(m[1]).push(cellOf(r, i, m[2])); } else mainCells.push(cellOf(r, i, r[0])); });
  panes.werte.append(el('div', 'statlist compact', mainCells.join('') + [...groups].map(([name, cells]) => `<h5>${name}</h5>${cells.join('')}`).join('')));
  if (c.hero) panes.werte.append(el('div', 'extra heroBox', `<b>Fähigkeit: ${c.ability.name}</b><small>${c.ability.cost} Kraft · ${c.ability.once ? 'einmal je Einsatz' : `alle ${c.ability.cd} s`}</small><p>${c.ability.desc}</p>`));
  if (RUNES[id]) {
    const R = RUNES[id], ri = own ? P.runeInfo(profile, id) : { have: 0, need: P.RUNE_SHARDS, done: false };
    const rb = el('div', `extra runeBox${ri.done ? ' on' : ''}`, `<b><span class="runeMark${ri.done ? '' : ' off'}"></span>Runenform</b><small>${ri.done ? 'erweckt' : 'noch nicht erweckt'} · jede ${R.cycles + 1}. Karte erscheint in dieser Form</small><p>${R.desc}</p>`);
    if (!ri.done) {
      rb.append(el('div', 'shards', `<div class="shardRow">${Array.from({ length: ri.need }, (_, k) => `<i class="${k < ri.have ? 'on' : ''}"></i>`).join('')}</div><span>${ri.have} / ${ri.need} Runenscherben</span>`));
      if (own) {
        const wb = el('button', 'btn wildBtn', `<span class="ico wild"></span>Wanderscherbe einsetzen <em>${profile.wild}</em>`);
        wb.disabled = profile.wild < 1;
        wb.addEventListener('click', () => {
          if (!P.useWild(profile, id)) { sfx('error'); return; }
          save(); sfx('rune'); render();
          if (P.hasRune(profile, id)) playRune(id, () => showCard(id)); else showCard(id);
        });
        rb.append(wb, el('small', 'src', `Scherben: Runenkisten, Runenform der Saison auf dem Runenpfad, Schicksalstruhe mit fünf Funken, Modus des Tages, Stufe ${P.runeLevel(id)} der Karte. Wanderscherben: Runenpfad, Schicksalstruhe mit vier Funken, Trophäenweg, Bosse, Laden, Saisonmarkt.`));
      }
    }
    panes.werte.append(rb);
  }
  if (HERO_FORMS[id]) {
    const F = HERO_FORMS[id].ability, fi = own ? P.formInfo(profile, id) : { done: false, price: P.HERO_FORM_PRICE, can: false };
    const state = fi.done ? (P.formActive(profile, id) ? 'spielt mit: die Karte steht auf einem Heldenplatz' : 'freigeschaltet · spielt nur auf dem Heldenplatz oder dem freien Platz') : 'noch nicht freigeschaltet';
    const hb = el('div', `extra heroBox formBox${fi.done ? ' on' : ''}`, `<b><span class="formMark${fi.done ? '' : ' off'}"></span>Heldenform · ${F.name}</b><small>${state} · ${F.cost} Kraft, einmal je Einsatz</small><p>${F.desc}</p>`);
    if (!fi.done && own) {
      const b = el('button', 'btn', `<span class="ico heldm"></span>Freischalten für ${fi.price} <em>${profile.heroCoins}</em>`);
      b.disabled = !fi.can;
      b.addEventListener('click', () => { if (!P.buyForm(profile, id)) { sfx('error'); return; } save(); sfx('rune'); render(); showCard(id); });
      hb.append(b, el('small', 'src', 'Heldenmünzen gibt es auf dem Runenpfad (beide Spuren) und im Saisonmarkt.'));
    }
    panes.werte.append(hb);
  }
  if (own && c.type !== 'tower') {
    // Kartenmeisterschaft: drei Schritte für oft gespielte Karten, jeder bringt Gold
    const m = P.masteryInfo(profile, id), mb = el('div', `extra mastBox${m.can ? ' can' : ''}`, `<b>Kartenmeisterschaft <em>${m.step} / ${P.MASTERY.length}</em></b><small>${m.next ? `${fmt(Math.min(m.played, m.next.need))} von ${m.next.need}-mal ausgespielt · bringt ${m.next.gold} Gold` : `gemeistert · ${fmt(m.played)}-mal ausgespielt`}</small>`);
    if (m.next) mb.append(el('div', `meterBig${m.can ? ' ok' : ''}`, `<i style="width:${Math.min(100, 100 * m.played / m.next.need)}%"></i>`));
    if (m.can) { const b = el('button', 'btn primary', `Abholen <span class="ico coin"></span>${m.next.gold}`); b.addEventListener('click', () => { const r = P.claimMastery(profile, id); if (!r) return; save(); collectFx(b, r); render(); showCard(id); }); mb.append(b); }
    panes.werte.append(mb);
    // Stärkungstrank: drei Stunden lang zählt die Karte im Kampf mit der Stufe des Bergfrieds
    const now = Date.now(), on = P.boosted(profile, id, now), tl = P.towerLevel(profile);
    if (on || profile.potions > 0) {
      const pb = el('div', `extra potionBox${on ? ' on' : ''}`, `<b><span class="ico trank"></span>Stärkungstrank</b><small>${on ? `wirkt noch ${Math.max(1, Math.ceil((profile.boosts[id] - now) / 60000))} Min. · die Karte kämpft auf Stufe ${P.boostLevel(profile, id, now)}` : tl > lvl ? `hebt die Karte ${P.POTION_HOURS} Stunden lang auf Stufe ${tl} (Stufe deines Bergfrieds)` : `wirkt erst, wenn dein Bergfried (Stufe ${tl}) über der Karte liegt`}</small>`);
      if (!on) { const b = el('button', 'btn', `Trank einsetzen <em>${profile.potions}</em>`); b.disabled = tl <= lvl; b.addEventListener('click', () => { if (!P.usePotion(profile, id, Date.now())) { sfx('error'); return; } save(); sfx('rune'); render(); showCard(id); }); pb.append(b); }
      panes.werte.append(pb);
    }
  }
  panes.wirkung.append(el('ul', '', explain(id, lvl).map(t => `<li>${esc(t)}</li>`).join('')), el('small', '', `Zahlen für Stufe ${lvl}.`));
  panes.story.append(el('p', '', esc(STORY[id] || '')));
  d.append(panes.werte, panes.wirkung, panes.story);
  const btns = el('div', 'btns');
  if (!own) {
    d.append(el('div', 'notice', `Wird in Arena ${P.unlockArena(id) + 1} (${P.ARENAS[P.unlockArena(id)].name}, ${P.ARENAS[P.unlockArena(id)].at} Trophäen) freigeschaltet.`));
    btns.classList.add('one');
  } else {
    const u = P.upgradeInfo(profile, id);
    if (u.max) d.append(el('div', 'notice', 'Höchste Stufe erreicht'));
    else {
      d.append(el('div', 'upline', `<div class="meterBig${own.n >= u.copies ? ' ok' : ''}"><i style="width:${Math.min(100, 100 * own.n / u.copies)}%"></i><span>${own.n} / ${u.copies} Karten</span></div>`));
      const ub = el('button', 'btn primary up', `Aufwerten <span class="ico coin"></span>${fmt(u.gold)}`);
      ub.disabled = !u.can;
      ub.addEventListener('click', () => doUpgrade(id, true));
      btns.append(ub);
      // Was fehlt noch – und wie kommt man schneller hin: Joker einsetzen, Wunschkarte festlegen
      const j = P.jokerInfo(profile, id), lack = [];
      if (j.missing) lack.push(`${j.missing} ${j.missing === 1 ? 'Karte' : 'Karten'}`);
      if (profile.gold < u.gold) lack.push(`${fmt(u.gold - profile.gold)} Gold`);
      if (lack.length) d.append(el('p', 'center small lack', `Es fehlen noch ${lack.join(' und ')}.`));
      const tools = el('div', 'tools');
      const jb = el('button', 'btn jokerBtn', `<span class="ico joker r-${rar}"></span>${j.use ? `${j.use} Joker einsetzen` : 'Joker einsetzen'}`);
      if (j.missing) d.append(el('p', 'center small', `${P.JOKER_NAME[rar]}: du hast ${fmt(j.have)} – einer ersetzt eine Kopie.`));
      jb.disabled = !j.use;
      jb.addEventListener('click', () => { if (P.useJokers(profile, id)) { save(); sfx('buy'); render(); showCard(id); } });
      const wb = el('button', `btn wishBtn${profile.wish === id ? ' wished' : ''}`, `<span class="ico star"></span>${profile.wish === id ? 'Wunschkarte ✓' : 'Als Wunschkarte'}`);
      wb.addEventListener('click', () => { P.setWish(profile, id); save(); sfx('click'); render(); showCard(id); });
      tools.append(jb, wb);
      d.append(tools);
    }
    if (c.type === 'tower') { // Turmart für beide Außentürme wählen
      const on = profile.towerSel === id, b = el('button', 'btn', on ? 'Aufgestellt ✓' : 'Aufstellen');
      b.disabled = on;
      b.addEventListener('click', () => { P.setTower(profile, id); save(); sfx('deploy'); render(); showCard(id); });
      btns.append(b);
      d.insertBefore(el('p', 'center small', `Gilt für beide Außentürme. Der Bergfried steigt mit deinen Karten: jetzt Stufe ${P.towerLevel(profile)}, ${towerNext()}.`), d.querySelector('.upline, .notice') || null);
    } else if (!profile.deck.includes(id)) {
      const b = el('button', 'btn', 'Ins Deck');
      b.addEventListener('click', () => { sfx('click'); swap = id; closeSheet(); show('cards'); $('#tabCards .scroll').scrollTop = 0; });
      btns.append(b);
    } else { // im Deck: auf einen der besonderen Plätze rücken
      const at = profile.deck.indexOf(id), fits = [...new Set([...(c.hero || P.hasForm(profile, id) ? P.heroPlaces(profile.arena) : []), ...(RUNES[id] && !c.hero ? P.runePlaces(profile.arena) : [])])].sort();
      for (const i of fits) {
        if (i === at || !P.canPlace(profile, profile.deck[i], at)) continue;
        const b = el('button', 'btn', `Auf den ${P.SPECIAL_SLOTS[i].name.replace('Freier Platz', 'freien Platz')}`);
        b.addEventListener('click', () => { if (P.moveInDeck(profile, id, i)) { sfx('deploy'); save(); render(); showCard(id); } });
        btns.append(b);
      }
      if (RUNES[id] && !c.hero && P.hasRune(profile, id)) d.insertBefore(el('p', 'center small', P.runeActive(profile, id) ? `Steht auf dem ${P.SPECIAL_SLOTS[at].name.replace('Freier Platz', 'freien Platz')}: Die Runenform spielt mit.` : 'Die Runenform ruht: Sie spielt nur auf dem Runenplatz oder dem freien Platz.'), d.querySelector('.upline, .notice') || null);
    }
  }
  btns.append(closeBtn());
  if (btns.children.length === 1) btns.classList.add('one');
  d.append(btns);
  sheetDismiss = closeSheet;
  openSheet(d, false);
}

// Aufwerten mit Animation: Karten fliegen ein, die Karte blitzt auf, die Werte zählen hoch.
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
  if (r.shards) notes.push(P.hasRune(profile, id) ? ['rune', 'Runenform erweckt!'] : ['shard', `+${r.shards} Runenscherben · ${P.runeInfo(profile, id).have} / ${P.RUNE_SHARDS}`]);
  if (r.tower) notes.push(['turm', `Bergfried Stufe ${r.tower.lvl} – dazu ${fmt(r.tower.cards)} Karten für den Wachturm und ${fmt(r.tower.gold)} Gold`]);   // nicht „lvl“: so heißt schon die Raute der Kopfzeile
  playUpgrade(id, from, r.lvl, changes, notes, () => { render(); if (reopen) showCard(id); });
}
// Runenform erweckt: dieselbe Bühne in Violett
function playRune(id, done) { playUpgrade(id, profile.cards[id].lvl, profile.cards[id].lvl, [], [['rune', `Jede ${RUNES[id].cycles + 1}. Karte erscheint jetzt in Runenform`], ['text', RUNES[id].desc]], done, '<b class="runeTitle">Runenform erweckt!</b>'); }
function playUpgrade(id, from, to, changes, notes, done, title) {
  const rune = notes.some(n => n[0] === 'rune');
  const box = el('div', `upfx${rune ? ' rune' : ''}`), stage = el('div', 'stage');
  const card = cardEl(id, { tag: 'div', lvl: from });
  stage.append(el('div', 'rays'), card);
  for (let i = 0; i < 6; i++) { // Kartenkopien fliegen von außen in die Karte
    const c = el('i', 'copy'), a = (i / 6) * 6.283 + 0.4;
    c.style.setProperty('--x', `${Math.cos(a) * 150}px`); c.style.setProperty('--y', `${Math.sin(a) * 190}px`); c.style.animationDelay = `${i * 0.05}s`;
    stage.append(c);
  }
  for (let i = 0; i < 28; i++) { // Funken beim Aufblitzen
    const s = el('i', 'spark'), a = (i / 28) * 6.283 + Math.random() * 0.3, dist = 90 + Math.random() * 120;
    s.style.setProperty('--x', `${Math.cos(a) * dist}px`); s.style.setProperty('--y', `${Math.sin(a) * dist}px`); s.style.animationDelay = `${0.62 + Math.random() * 0.12}s`;
    stage.append(s);
  }
  const list = el('div', 'uplist');
  changes.forEach(([k, a, b], i) => { const na = parseNum(a), nb = parseNum(b), plus = Number.isFinite(na) && Number.isFinite(nb) ? `<em>+${fmt(nb - na)}</em>` : ''; const row = el('div', 'uprow', `<span>${k}</span><span class="vals"><s>${a}</s><i>→</i><b data-a="${esc(a)}" data-b="${esc(b)}">${a}</b>${plus}</span>`); row.style.animationDelay = `${0.9 + i * 0.16}s`; list.append(row); });
  notes.forEach(([kind, text], i) => { const n = el('div', `upnote ${kind}`, text); n.style.animationDelay = `${1.05 + (changes.length + i) * 0.16}s`; list.append(n); });
  box.append(stage, el('div', 'uptitle', `<small>${CARDS[id].name}</small>${title || `<b>Stufe <span class="old">${from}</span><span class="arrow">→</span><span class="new">${to}</span></b>`}`), list, el('div', 'uphint', 'Tippen zum Fortfahren'));
  fxLayer.replaceChildren(box); fxLayer.hidden = false;
  sfx('charge');
  let closed = false;
  const t1 = setTimeout(() => {
    sfx('upgrade'); if (rune) setTimeout(() => sfx('rune'), 280);
    card.querySelector('.lv').textContent = `St. ${to}`;
    const t0 = performance.now();
    const items = [...list.querySelectorAll('b[data-a]')].map((n, i) => ({ n, a: parseNum(n.dataset.a), b: parseNum(n.dataset.b), raw: n.dataset.b, start: 300 + i * 160 }));
    const tick = now => { // Werte hochzählen
      let busy = false;
      for (const it of items) {
        const q = Math.min(1, (now - t0 - it.start) / 450);
        if (q < 1) busy = true;
        if (q <= 0) continue;
        it.n.textContent = Number.isFinite(it.a) && Number.isFinite(it.b) ? fmt(it.a + (it.b - it.a) * q) : it.raw;
        if (q >= 1) it.n.classList.add('done');
      }
      if (busy && !closed) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }, 620);
  const close = () => { if (closed) return; closed = true; clearTimeout(t1); clearTimeout(t2); fxLayer.hidden = true; fxLayer.replaceChildren(); done(); };
  const t2 = setTimeout(close, 4300 + notes.length * 700);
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
  const d = el('div', 'kasse', `<h3>${o.pack ? o.name : `${fmt(o.give[0].n)} Runensplitter`}</h3>`);
  for (const r of o.give) { const pt = rewardParts(r, profile.arena); d.append(el('div', 'mile lose', `<span class="wb">${pt.ico}</span><span class="what">${pt.name}</span>`)); }
  d.append(el('div', 'kasseSumme', `<span>Zu zahlen</span><b>${P.euro(o.cents)}</b>`), el('p', 'small', 'Das ist nur gespielt. Es wird kein Geld abgebucht und nichts gespeichert außer der Summe in deinem Profil.'));
  const btns = el('div', 'btns'), no = el('button', 'btn', 'Abbrechen'), yes = el('button', 'btn primary', 'Kaufen (gespielt)');
  no.addEventListener('click', () => { sfx('click'); closeSheet(); });
  yes.addEventListener('click', () => {
    if (yes.disabled) return;
    yes.disabled = no.disabled = true; yes.innerHTML = '<span class="spin"></span>Einen Moment'; sfx('click');
    setTimeout(() => { const got = P.buySim(profile, o.id); closeSheet(); if (got) { toast(`Gekauft: ${o.pack ? o.name : `${fmt(o.give[0].n)} Runensplitter`}`, 1800); sfx('kasse'); bought($(`[data-sim="${o.id}"]`) || src, got); } }, 1100);
  });
  btns.append(no, yes); d.append(btns);
  openSheet(d);
}
// Drei Stände: der Krämer (Gold und Splitter), der Saisonmarkt (Furtmarken) und die Schatzkammer (Kauf-Simulation)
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
    const gift = el('div', 'gabe', `<span class="chestIco los f1"></span><span><b>Heute liegt bereit</b><small>${P.giftGold(profile)} Gold, ${P.GIFT_GEMS} Runensplitter und eine Schicksalstruhe</small></span>`), b = el('button', 'btn primary', 'Abholen');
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
    b.setAttribute('aria-label', x.t === 'runebox' ? `Runenkiste mit 1, 2 oder 6 Runenscherben für ${x.gems} Runensplitter` : `Schicksalstruhe mit ${x.s} Funken für ${x.gems} Runensplitter`);
    b.addEventListener('click', () => { if (profile.gems < x.gems) { sfx('error'); flash(b); return; } collected(b, P.buyBox(profile, i)); });
    regal.append(b);
  });
  body.append(regal);

  shopHead(body, 'Vorräte');
  const voll = profile.wild >= P.WILD_CAP, pvoll = profile.potions >= P.POTION_CAP, dann = f => b => { const r = zahlt(f()); if (!r) return null; collectFx(b, r); render(); return r; };
  const wild = ware('<span class="ico wild"></span>', 'Wanderscherbe', profile.shop.wild ? 'Morgen gibt es wieder eine.' : voll ? 'Mehr kannst du nicht tragen.' : `Passt auf jede Karte mit Runenform. Eine am Tag, du hast ${profile.wild}.`, profile.shop.wild ? vergeben('Gekauft') : voll ? vergeben('Voll') : preis('gem', P.WILD_PRICE, profile.gems < P.WILD_PRICE), profile.shop.wild || voll ? null : dann(() => P.buyWild(profile))); wild.id = 'wildOffer';
  const potion = ware('<span class="ico trank"></span>', 'Stärkungstrank', pvoll ? 'Mehr kannst du nicht tragen.' : `Hebt eine Karte ${P.POTION_HOURS} Stunden lang auf die Stufe deines Bergfrieds. Du hast ${profile.potions}.`, pvoll ? vergeben('Voll') : preis('gem', P.POTION_PRICE, profile.gems < P.POTION_PRICE), pvoll ? null : dann(() => P.buyPotion(profile))); potion.id = 'potionOffer';
  body.append(wild, potion, ware('<span class="ico coin"></span>', `${P.GOLD_PACK.gold} Gold`, 'Für Aufwertungen und Angebote.', preis('gem', P.GOLD_PACK.gems, profile.gems < P.GOLD_PACK.gems), dann(() => P.buyGold(profile))));

  shopHead(body, 'Pakete');
  for (const o of P.PACKS) {
    const parts = o.give.map(r => rewardParts(r, profile.arena)), bild = parts.find(pt => pt.ico.includes('chestIco')) || parts[0];
    body.append(ware(bild.ico, o.name, `${undListe(parts.map(pt => pt.name))}`, preis('gem', o.gems, profile.gems < o.gems), b => { if (profile.gems < o.gems) { toast('Dafür fehlen dir Runensplitter'); return null; } bought(b, P.buyPack(profile, o.id)); return true; }));
  }
  body.append(el('p', 'fine', 'Runensplitter findest du auf dem Runenpfad, dem Trophäenweg, für Sammlungsstufen, Aufgaben und neue Arenen.'));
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
  shopHead(body, 'Runensplitter');
  all.filter(o => !o.pack).forEach((o, i) => body.append(zeile(o, `<span class="haufen h${i}">${'<span class="ico gem"></span>'.repeat(i + 1)}</span>`, `<span class="menge">${fmt(o.give[0].n)}</span>`, `${o.name}${marke(o)}`)));
  shopHead(body, 'Ausrüstung');
  for (const o of all.filter(q => q.pack)) { const parts = o.give.map(r => rewardParts(r, profile.arena)); body.append(zeile(o, parts[parts.length - 1].ico, `${o.name}${marke(o)}`, undListe(parts.map(pt => pt.name)))); }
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
// Meilenstein-Zeile für Trophäenweg, Sammlung, Rangliste und Überleben
function mileRow(at, r, can, got, arena, claim) {
  const pt = rewardParts(r, arena), row = el('div', `mile${got ? ' got' : can ? ' can' : ''}`, `<span class="wb">${pt.ico}</span><span class="what"><small class="at">${at}</small><span>${pt.name}</span></span>`);
  if (can && !got) { const b = el('button', 'btn primary', r.t === 'choice' ? 'Wählen' : 'Abholen'); b.addEventListener('click', () => claim(b)); row.append(b); }
  else if (got) row.append(el('span', 'ico haken'));
  return row;
}
function renderTrophyRoad(body) {
  const now = P.ARENAS[profile.arena], nx = P.ARENAS[profile.arena + 1];
  body.append(el('div', 'wegKopf', `<h2><span class="ico trophy"></span>${fmt(profile.trophies)}</h2><p>${nx ? `Noch ${fmt(Math.max(0, nx.at - profile.trophies))} Trophäen bis ${nx.name}.` : 'Höher führt kein Weg mehr.'}${profile.best > profile.trophies ? ` Deine Bestmarke liegt bei ${fmt(profile.best)}.` : ''}</p>${strecke(nx ? (profile.trophies - now.at) / (nx.at - now.at) : 1)}`));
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
      });
      box.append(row);
      if (can && !got && !firstOpen) firstOpen = row;
    }
    body.append(box);
    if (profile.arena === i) here = bild;
  });
  return firstOpen || here; // zur ersten abholbereiten Belohnung springen, sonst zur eigenen Arena
}
// Kartenwahl auf dem Trophäenweg: eine von zwei Karten
function showChoice(at) {
  const pair = P.roadChoice(at), d = el('div', 'wahlPaar', '<h3>Eine darfst du behalten</h3><p>Die andere bleibt am Wegrand liegen.</p>');
  const row = el('div', 'paar');
  pair.forEach((c, k) => {
    const b = el('button', 'press'), own = profile.cards[c.id], u = own ? P.upgradeInfo(profile, c.id) : null;
    b.append(cardEl(c.id, { tag: 'div', lvl: own ? own.lvl : 0 }), el('b', '', `${c.n} Stück`), el('small', '', u && !u.max ? `Du hast ${own.n} von ${u.copies} für die nächste Stufe.` : u ? 'Schon auf der höchsten Stufe.' : 'Noch nicht in deiner Sammlung.'));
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
  all.addEventListener('click', () => { const loot = P.claimPassAll(profile); if (!loot) return; save(); sfx('chest'); const b = el('div'); b.append(lootBox(`${loot.n} Belohnungen vom Runenpfad`, loot)); simpleSheet('', b); render(); });
  const skip = el('button', 'btn', `Stufe kaufen <span class="ico gem"></span>${cost}`); skip.id = 'passSkip'; skip.disabled = profile.gems < cost; skip.hidden = pi.done;
  skip.addEventListener('click', () => { if (P.skipTier(profile)) { save(); sfx('buy'); roadSeen = false; render(); } else sfx('error'); });
  btns.append(all, skip); btns.classList.toggle('one', all.hidden || skip.hidden); head.append(btns); body.append(head);
  if (!s.open) {
    const rune = el('div', 'runenspur'), t = el('div', '', `<b>Die Runenspur</b><small>Stufe 1 erweckt die Runenform von ${CARDS[runeId].name}. Weiter hinten liegen Joker aller Seltenheiten, Truhen mit drei und fünf Funken und volle Goldkisten. Erreichte Stufen zählen mit.</small>`);
    const b = el('button', 'btn rune', `Freischalten <span class="ico gem"></span>${P.PASS_PRICE}`); b.id = 'passBuy'; b.disabled = profile.gems < P.PASS_PRICE;
    b.addEventListener('click', () => { if (P.buyPass(profile)) { save(); sfx('rune'); roadSeen = false; render(); } else sfx('error'); });
    t.append(b); if (profile.gems < P.PASS_PRICE) t.append(el('small', 'dim', `Dir fehlen ${P.PASS_PRICE - profile.gems} Runensplitter. Die freie Spur bringt je Saison ${P.PASS_PRICE}.`));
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
  return target ? target.closest('.prow') || target : nowRow;
}
let wayToastT = 0;
function toastWay(text) { let t = $('#wayToast'); if (!t) { t = el('div', 'wayToast'); t.id = 'wayToast'; $('#tabRoad').append(t); } t.textContent = text; t.hidden = false; clearTimeout(wayToastT); wayToastT = setTimeout(() => { t.hidden = true; }, 2600); }

// Sammlungsstufe: jede Kartenstufe zählt eins, jede Runenform fünf; alle zehn Stufen eine Belohnung
function renderColl(body) {
  const lvl = P.collLevel(profile), open = P.collOpen(profile), next = Math.max(P.COLL_FIRST, (Math.floor(lvl / P.COLL_STEP) + 1) * P.COLL_STEP);
  body.append(el('div', 'wegKopf', `<h2>Sammlungsstufe ${fmt(lvl)}</h2><p>${next <= P.COLL_MAX ? `Noch ${next - lvl} bis zur nächsten Belohnung.` : 'Mehr gibt es nicht zu sammeln.'} Jede Kartenstufe zählt einen Punkt, auch die erste einer neuen Karte. Jede erweckte Runenform zählt fünf.</p>${strecke((lvl - (next - P.COLL_STEP)) / P.COLL_STEP, 'zehn')}`));
  if (open.length) body.append(el('div', 'sub', `<b>Liegt bereit</b><span>${open.length} ${open.length === 1 ? 'Belohnung' : 'Belohnungen'}</span>`));
  let first = null;
  for (const n of open) { const row = mileRow(`Stufe ${n}`, P.collReward(n), true, false, profile.arena, b => collected(b, P.claimColl(profile, n))); body.append(row); if (!first) first = row; }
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
  const pl = P.towerInfo(profile), st = profile.stats, n = profile.wins + profile.losses + profile.draws;
  const fav = Object.entries(st.played).sort((a, b) => b[1] - a[1])[0];
  const card = el('div', 'profile');
  card.append(el('div', 'ph', `<span class="lvl big"><b>${pl.lvl}</b></span><div><b>${esc(profile.name)}</b><small>Arena ${profile.arena + 1} · ${P.ARENAS[profile.arena].name}</small></div>`));
  card.append(el('div', 'statlist', [
    ['Trophäen', fmt(profile.trophies)], ['Bestmarke', fmt(profile.best)], ['Kämpfe', fmt(n)], ['Siegquote', n ? `${Math.round(100 * profile.wins / n)} %` : '–'],
    ['Siege', fmt(profile.wins)], ['Drei-Kronen-Siege', fmt(st.three)], ['Längste Siegesserie', fmt(st.bestStreak)], ['Kronen gesamt', fmt(st.crowns)],
    ['Karten gespielt', fmt(st.cards)], ['Lieblingskarte', fav ? CARDS[fav[0]].name : '–'],
    ['Bergfried', `Stufe ${pl.lvl}`], ['Nächste Turmstufe', pl.max ? 'erreicht' : `${pl.have} / ${pl.need} Karten ab Stufe ${pl.at}`],
  ].map(([k, v]) => `<div>${k}<b>${v}</b></div>`).join('')));
  body.append(card);
  const list = el('div', 'list');
  const item = (label, sub, fn) => { const b = el('button', 'btn item', `<span><b>${label}</b><small>${sub}</small></span><i></i>`); b.addEventListener('click', () => { sfx('click'); fn(); }); list.append(b); };
  item('Einstellungen', 'Ton, Grafik, Bedienung, Name', showSettings);
  item('Letzte Kämpfe', profile.log.length ? `${profile.log.length} Einträge` : 'noch keine', showLog);
  item('So geht’s', 'Regeln in Kürze', () => showHelp());
  item('Spielstand sichern', 'Auf ein anderes Gerät übertragen', showTransfer);
  item('Für unterwegs laden', 'Alle Figuren speichern – dann läuft alles auch ohne Netz', showOffline);
  item('Klangprobe', 'Jeden Klang des Spiels einzeln anhören', showSoundTest);
  item('Kartenstufen einstellen', 'Entwickler-Werkzeug: alle Karten und Türme auf eine Stufe', showLevelTool);
  item('Alles freischalten', 'Alle Karten, Formen und Arenen – alles auf Höchststufe', showUnlockAll);
  item('Über Runenfurt', 'Version und Hinweise', showAbout);
  body.append(list);
}

function showLog() {
  const body = el('div', 'log');
  if (!profile.log.length) body.append(el('p', 'center', 'Noch kein Kampf bestritten.'));
  for (const e of profile.log) {
    const when = e.t ? new Date(e.t).toLocaleDateString('de-DE', { day: '2-digit', month: '2-digit' }) : '';
    body.append(el('div', `logRow ${e.w === 0 ? 'win' : e.w === 1 ? 'lose' : ''}`, `<b>${e.w === 0 ? 'Sieg' : e.w === 1 ? 'Niederlage' : 'Unentschieden'}</b><span>${e.c[0]} : ${e.c[1]}</span><small>${esc(e.foe || 'Gegner')} · ${LEVELS[e.lv].name}${when ? ` · ${when}` : ''}</small><em>${e.d > 0 ? '+' : ''}${e.d} <span class="ico trophy"></span></em>`));
  }
  simpleSheet('Letzte Kämpfe', body);
}

function showSettings() {
  const body = el('div', 'settings');
  const s = profile.set;
  const toggle = (label, sub, get, set) => {
    const b = el('button', `setRow${get() ? ' on' : ''}`, `<span><b>${label}</b>${sub ? `<small>${sub}</small>` : ''}</span><i class="switch"></i>`);
    b.addEventListener('click', () => { set(!get()); b.classList.toggle('on', get()); save(); applySettings(); sfx('click'); });
    body.append(b);
  };
  toggle('Ton', '', () => profile.sound, v => { profile.sound = v; });
  const vol = el('label', 'setRow', `<span><b>Lautstärke</b></span><input type="range" min="0" max="100" step="5" value="${Math.round(s.volume * 100)}" aria-label="Lautstärke">`);
  vol.querySelector('input').addEventListener('input', e => { s.volume = Number(e.target.value) / 100; applySettings(); });
  vol.querySelector('input').addEventListener('change', () => { save(); sfx('deploy'); });
  body.append(vol);
  const q = el('div', 'setRow col', '<span><b>Grafik</b><small>Niedrig spart Akku: geringere Auflösung, keine Schatten</small></span>');
  const seg = el('div', 'seg small');
  for (const k of P.QUALITIES) { const b = el('button', s.quality === k ? 'on' : '', k[0].toUpperCase() + k.slice(1)); b.addEventListener('click', () => { s.quality = k; fit = 0; try { localStorage.setItem('runenfurt-guete', '0'); } catch { /* egal */ } save(); applySettings(); layout(); sfx('click'); for (const o of seg.children) o.classList.toggle('on', o === b); }); seg.append(b); }
  q.append(seg); body.append(q);
  toggle('Bildschirmwackeln', 'bei schweren Treffern', () => s.shake, v => { s.shake = v; });
  toggle('Fähigkeitsknöpfe links', 'für Linkshänder', () => s.lefty, v => { s.lefty = v; });
  toggle('Bildrate anzeigen', 'kleine Zahl oben im Kampf', () => s.fps, v => { s.fps = v; });
  const name = el('label', 'setRow', `<span><b>Name</b></span><input type="text" maxlength="16" value="${esc(profile.name)}" autocomplete="off" autocapitalize="words" spellcheck="false" aria-label="Name">`);
  name.querySelector('input').addEventListener('change', e => { const v = e.target.value.trim().slice(0, 16); profile.name = v || 'Runenwächter'; e.target.value = profile.name; save(); render(); });
  body.append(name);
  const reset = el('button', 'btn warn', 'Spielstand zurücksetzen');
  reset.addEventListener('click', () => {
    const d = el('div', '', '<h3>Wirklich alles löschen?</h3><p class="center">Trophäen, Karten, Gold und Runensplitter gehen verloren. Das lässt sich nicht rückgängig machen.</p>');
    const row = el('div', 'btns'), yes = el('button', 'btn warn', 'Ja, löschen');
    yes.addEventListener('click', () => { const keep = profile.set, snd = profile.sound; profile = P.newProfile(); profile.set = keep; profile.sound = snd; profile.seenHelp = true; P.ensureDay(profile, today()); save(); closeSheet(); sheetDismiss = null; show('home'); });
    row.append(closeBtn('Abbrechen', showSettings), yes); d.append(row);
    sheetDismiss = null; openSheet(d, true);
  });
  body.append(reset);
  simpleSheet('Einstellungen', body);
}

// Deck-Würfel: schlägt ein bewährtes Deck vor (deckwuerfel.js) – ansehen, noch einmal würfeln oder in den gewählten Deck-Platz übernehmen
const rolled = [];
function showRoll() {
  const r = rollDeck(profile, Math.random, { avoid: rolled.slice(-5) });
  if (!r) { toast('Dafür brauchst du mindestens acht Karten.', 2200); return; }
  rolled.push(r.deck);
  const miss = r.swaps.length, far = miss > 4;
  const proof = r.wr ? ` Die Vorlage gewann zuletzt ${String(r.wr).replace('.', ',')} % seiner ${fmt(r.battles)} Kämpfe in der höchsten Arena (Stand ${META_STAND.split('-').reverse().join('.')}).` : '';
  const note = (r.full ? 'Ein bewährtes Deck – alle acht Karten hast du.'
    : far ? `Für „${r.name}“ fehlen dir noch ${miss} Karten – das Deck ist aus deinen ähnlichsten Karten gebaut.`
    : `Ein bewährtes Deck. ${miss === 1 ? 'Eine Karte fehlt dir noch' : `${miss} Karten fehlen dir noch`} – an ihrer Stelle: ${r.swaps.map(([a, b]) => `<b>${CARDS[b].name}</b> statt ${CARDS[a].name}`).join(', ')}.`) + proof;
  const d = el('div', 'rollSheet', `<h3>${far ? 'Gemischtes Deck' : r.name}</h3><p class="center small">${note}</p>`);
  const grid = el('div', 'grid rollGrid');
  for (const id of r.deck) grid.append(cardEl(id, { lvl: profile.cards[id].lvl, tag: 'div' }));
  d.append(grid, el('p', 'center rollAvg', `Ø ${deckAvg(r.deck).toFixed(1).replace('.', ',')} Kraft · kommt in „${profile.names[profile.slot]}“`));
  const row = el('div', 'btns three'), again = el('button', 'btn', 'Noch eins'), ok = el('button', 'btn primary', 'Übernehmen');
  again.addEventListener('click', () => { sfx('flip'); showRoll(); });
  ok.addEventListener('click', () => { if (!applyDeck(profile, r.deck)) return; swap = null; save(); sfx('upgrade'); closeSheet(); renderDeck(); toast(`„${r.name}“ liegt jetzt in ${profile.names[profile.slot]}`, 2200); });
  row.append(closeBtn('Abbrechen'), again, ok); d.append(row);
  openSheet(d, true);
}
$('#rollBtn').addEventListener('click', () => { sfx('click'); showRoll(); });

// Entwickler-Werkzeug: alle Karten und Türme auf eine Stufe setzen – nach oben wie nach unten, sofort wirksam
function showLevelTool() {
  const d = el('div', '', '<h3>Kartenstufen</h3><p class="center small">Setzt <b>alle</b> deine Karten und Türme auf diese Stufe. Über 16 geht es nur hier: bis Stufe 50, dort wächst jede Stufe um 5 % statt 10 %. Kartenstände und Gold bleiben.</p>');
  const box = el('div', 'lvlTool');
  for (const l of [...Array.from({ length: P.MAX_LEVEL }, (_, i) => i + 1), 20, 25, 30, 35, 40, 45, 50, 0].filter(Boolean)) { const b = el('button', 'btn', String(l)); b.addEventListener('click', () => { P.setAllLevels(profile, l); save(); sfx('upgrade'); artCache.clear(); render(); toast(`Alle Karten auf Stufe ${l}`, 1800); for (const x of box.children) x.classList.toggle('primary', x === b); }); box.append(b); }
  d.append(box);
  simpleSheet('', d, false);
}

// Klangprobe: jeder Klang als Knopf – so lässt sich sagen, welcher nicht gefällt (der Name steht auf dem Knopf)
function showSoundTest() {
  const d = el('div', '', `<h3>Klangprobe</h3><p class="center small">${samplesReady() ? 'Tippe einen Klang an. Mehrmals tippen: manche haben mehrere Fassungen.' : 'Die Aufnahmen laden noch – bis dahin hörst du die erzeugten Töne.'}</p>`);
  const box = el('div', 'soundTest');
  for (const n of SOUND_NAMES) { const b = el('button', 'btn', n); b.addEventListener('click', () => { unlock(); sfx(n); }); box.append(b); }
  d.append(box);
  simpleSheet('', d, false);
}

// Alles freischalten und auf Höchststufe setzen (zum Ausprobieren) – mit Rückfrage, weil es sich nicht zurücknehmen lässt
function showUnlockAll() {
  const d = el('div', '', `<h3>Alles freischalten?</h3><p class="center">Du bekommst die letzte Arena, <b>alle Karten und Türme auf Stufe ${P.MAX_LEVEL}</b>, alle Runen- und Heldenformen, alle Gefahrenstufen des Überlebens, dazu reichlich Gold, Runensplitter und Heldenmünzen.</p><p class="center small">Das lässt sich nicht zurücknehmen. Wer den jetzigen Stand behalten will, sichert ihn vorher unter „Spielstand sichern“.</p>`);
  const row = el('div', 'btns'), yes = el('button', 'btn primary', 'Ja, alles freischalten');
  yes.addEventListener('click', () => {
    const n = P.unlockAll(profile);
    save(); sfx('upgrade'); closeSheet(); sheetDismiss = null; render(); show('cards');
    toast(`Alles freigeschaltet: ${n} Karten auf Stufe ${P.MAX_LEVEL}`, 2600);
  });
  row.append(closeBtn('Abbrechen'), yes); d.append(row);
  sheetDismiss = null; openSheet(d, true);
}

function showTransfer() {
  const body = el('div', 'transfer');
  const code = btoa(unescape(encodeURIComponent(JSON.stringify(profile))));
  body.append(el('p', '', 'Kopiere diesen Text und füge ihn auf dem anderen Gerät hier wieder ein. So ziehst du mit deinem Spielstand um – zum Beispiel von der Adresse im WLAN auf die veröffentlichte Seite.'));
  const ta = el('textarea'); ta.value = code; ta.rows = 5; ta.setAttribute('aria-label', 'Spielstand als Text'); ta.spellcheck = false;
  body.append(ta);
  const row = el('div', 'btns'), copy = el('button', 'btn', 'Kopieren'), load = el('button', 'btn primary', 'Text laden');
  const msg = el('p', 'center small', '');
  copy.addEventListener('click', async () => {
    ta.value = code; ta.select();
    try { await navigator.clipboard.writeText(code); msg.textContent = 'Kopiert.'; } catch { try { document.execCommand('copy'); msg.textContent = 'Kopiert.'; } catch { msg.textContent = 'Bitte den Text von Hand markieren und kopieren.'; } }
  });
  load.addEventListener('click', () => {
    const raw = ta.value.trim();
    if (!raw || raw === code) { msg.textContent = 'Füge zuerst den Text vom anderen Gerät ein.'; return; }
    try {
      const data = JSON.parse(decodeURIComponent(escape(atob(raw))));
      if (!data || typeof data !== 'object' || !data.cards) throw new Error('kein Spielstand');
      profile = P.loadProfile(data); P.ensureDay(profile, today()); save(); applySettings();
      closeSheet(); sheetDismiss = null; show('home');
    } catch { msg.textContent = 'Das ist kein gültiger Spielstand.'; sfx('error'); }
  });
  row.append(copy, load); body.append(row, msg);
  simpleSheet('Spielstand sichern', body);
}

// Alles für unterwegs: die Bildfolgen aller Figuren in den Offline-Speicher holen (sonst kommen sie erst, wenn eine Karte zum ersten Mal im Kampf auftaucht)
function showOffline() {
  const d = el('div', 'offlineBox'), info = el('p', '', 'Das Spiel selbst ist schon gespeichert. Die Bildfolgen der Figuren kommen sonst erst, wenn eine Karte zum ersten Mal im Kampf auftaucht. Hier holst du alle auf einmal – rund 70 MB, am besten im WLAN.');
  const bar = el('div', 'meterBig', '<i style="width:0%"></i><span>wird geprüft …</span>'), fill = bar.querySelector('i'), text = bar.querySelector('span');
  const go = el('button', 'btn primary up', 'Jetzt laden'), note = el('p', 'small center', '');
  const show = (n, of) => { fill.style.width = `${of ? Math.round(100 * n / of) : 0}%`; text.textContent = `${n} von ${of} Figuren gespeichert`; bar.classList.toggle('ok', of > 0 && n >= of); };
  const ready = 'serviceWorker' in navigator && navigator.serviceWorker.controller && renderer.warmFigures && 'caches' in window;
  const count = async () => { // wie viele liegen schon im Speicher?
    const names = await renderer.figureNames(), keys = new Set();   // alle Speicher ansehen: die Figuren des Startdecks liegen beim Spiel selbst
    for (const k of await caches.keys()) for (const r of await (await caches.open(k)).keys()) keys.add(new URL(r.url).pathname.split('/').pop());
    const have = names.filter(n => keys.has(`${n}.json`) && keys.has(`${n}.webp`) && keys.has(`${n}_m.webp`)).length;
    show(have, names.length);
    if (have >= names.length) { go.disabled = true; go.textContent = 'Alles gespeichert ✓'; note.textContent = 'Du kannst jetzt ganz ohne Netz spielen.'; }
    return [have, names.length];
  };
  if (!ready) { go.disabled = true; text.textContent = 'Offline-Speicher noch nicht bereit'; note.textContent = 'Schließe das Spiel einmal ganz und öffne es neu – danach lässt sich hier alles laden.'; }
  else count().catch(() => { text.textContent = 'Stand unbekannt'; });
  go.addEventListener('click', async () => {
    if (go.disabled) return;
    go.disabled = true; go.innerHTML = '<span class="spin"></span>Lädt …'; note.textContent = 'Lass das Spiel so lange offen. Schon Geladenes bleibt, auch wenn es abbricht.'; sfx('click');
    try { if (navigator.storage && navigator.storage.persist) await navigator.storage.persist(); } catch { /* ohne Zusage geht es auch */ }
    let done = 0, all = 0;
    wakeLock(true);   // schläft der Bildschirm ein, hält das Handy das Laden an
    try { done = await renderer.warmFigures((n, of) => { all = of; show(n, of); }); } catch { /* unten gemeldet */ }
    if ($('#battle').hidden) wakeLock(false);
    await new Promise(res => setTimeout(res, 700));   // die letzte Datei wird noch fertig abgelegt
    const [have, of] = await count().catch(() => [done, all]);
    if (have >= of && of > 0) { sfx('upgrade'); }
    else { go.disabled = false; go.textContent = 'Weiterladen'; note.textContent = `Bei ${have} von ${of} unterbrochen – Verbindung prüfen und noch einmal antippen.`; sfx('error'); }
  });
  d.append(info, bar, go, note);
  simpleSheet('Für unterwegs laden', d);
}
function showAbout() {
  const body = el('div', '', `<p>Runenfurt ist ein eigenständiges Echtzeit-Kartenspiel gegen den Computer. Es läuft ganz auf deinem Gerät: kein Konto, keine Werbung, keine Käufe, keine Datenübertragung. Der Spielstand liegt nur in diesem Browser.</p>
<p>${CARD_IDS.length} Karten · ${TOWER_IDS.length} Turmarten · ${P.ARENAS.length} Arenen · ${P.BOSSES.length} Bosse · ${Object.keys(RUNES).length} Runenformen</p>
<p class="small">3D-Darstellung mit three.js (MIT-Lizenz, © three.js-Autoren). <span id="ver"></span></p>
<p class="small" id="viewInfo">Anzeige: ${Object.entries(viewInfo).map(([k, v]) => `${k} ${v}`).join(' · ')}</p>`);
  simpleSheet('Über Runenfurt', body);
  fetch('./sw.js').then(r => r.text()).then(t => { const m = t.match(/VERSION = '([^']+)'/); const v = $('#ver'); if (m && v) v.textContent = `Version ${m[1].replace('runenfurt-', '')}.`; }).catch(() => {});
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
        b.append(cardEl(id, { tag: 'div' }), el('small', '', `${CARDS[id].role}`));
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
// Überleben: Anzeige, Segen-Wahl, Startblatt und Abrechnung stehen in ueberleben-ui.js
const survUi = createSurvUi({ el, fmt, sfx, B, P, art, inset: px => { rand.mehr = px; renderer.setInset(rand.oben + px, rand.unten); }, banner: t => banner(t), toast: (t, ms) => toast(t, ms), openSheet, closeSheet, setDismiss: fn => { sheetDismiss = fn; }, profile: () => profile, save, today, start: o => startBattle(o), auto: () => !!B.auto || SPEED > 1,
  mileRow, rewardParts, collected: (b, loot, title) => { collected(b, loot, title); if (loot && !loot.box) survUi.sheet(); }, askHelp: go => { if (!profile.seenHelp) showHelp(go); else go(); }, back: () => showModes() });
const modiUi = createModiUi({ el, fmt, sfx, P, profile: () => profile, save, today, start: o => startBattle(o), draft: o => startDraft(o), surv: () => survUi.sheet(), survOpen: () => survUi.open(), openSheet, closeSheet, setDismiss: fn => { sheetDismiss = fn; }, cardEl, art, gemaelde: (...a) => gemaelde(...a),
  rewardParts, mileRow, collected: (b, loot, title) => collected(b, loot, title), askHelp: go => { if (!profile.seenHelp) showHelp(go); else go(); }, untilMidnight, render: () => render(), home: () => { closeSheet(); B.running = false; show('home'); }, fast: () => SPEED > 1,
  rnd: () => { let q = ((Number(params.get('seed')) || Date.now()) >>> 0) || 1; return () => ((q = (q * 1664525 + 1013904223) >>> 0) / 4294967296); } });

const rand = { oben: 0, unten: 0, mehr: 0 };
const feldUi = createFeldzugUi({ el, sfx, P, profile: () => profile, save, start: o => startBattle(o), rewardParts, closeBtn: (...a) => closeBtn(...a), closeSheet: () => { closeSheet(); sheetDismiss = null; }, sheet: d => { sheetDismiss = () => { closeSheet(); sheetDismiss = null; }; openSheet(d, false); } });
function layout() {
  const cs = getComputedStyle($('#probe'));
  const sat = parseFloat(cs.paddingTop) || 0, sab = parseFloat(cs.paddingBottom) || 0;
  const vw = window.innerWidth, vh = appHeight(sat);
  const root = getComputedStyle(document.documentElement);
  const hud = parseFloat(root.getPropertyValue('--hud')) || 44, panel = parseFloat(root.getPropertyValue('--panel')) || 148;
  rand.oben = sat + hud + (B.g && B.g.regie && B.g.regie.stand(B.g) ? 24 : 0); rand.unten = sab + panel - 6;
  renderer.resize(vw, vh, Math.min(3, window.devicePixelRatio || 1), B.arena ?? profile.arena);   // das Bild füllt den Schirm, das Feld liegt zwischen Anzeige und Hand
  renderer.setInset(rand.oben + rand.mehr, rand.unten);
}
window.addEventListener('resize', layout);
window.addEventListener('orientationchange', () => setTimeout(layout, 300));

// opts: { training } Übungskampf · { mode } Spielmodus (bei 'wahl' mit decks) · { boss } Bosskampf der Arena
function startBattle(opts) {
  opts = opts === true ? { training: true } : opts || {};
  closeSheet(); sheetDismiss = null;
  if (preview) preview.stop();   // die Kartenvorschau gibt den Zeichner frei
  unlock();
  const seed = opts.daily ? U.dailyConfig(opts.daily).seed : (Number(params.get('seed')) || Date.now()) >>> 0;   // Tagesherausforderung: fester Keim
  let s = seed || 1;
  const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  const mode = opts.mode || null, boss = opts.boss ?? null;
  let ms = null, decks = [profile.deck, P.opponentDeck(profile, rnd)], levels = [P.playerLevels(profile, Date.now()), P.opponentLevels(profile, profile.level)], rules = {}, aiLevel = profile.level;
  B.foe = P.opponentName(rnd); B.label = '';
  const foeTower = P.opponentTower(profile, rnd);
  levels[1].towerType = foeTower; levels[1].outer = Math.max(P.startLevel(foeTower), levels[1].tower);   // keine Turmkarte steht unter der Startstufe ihrer Seltenheit
  const einsatz = opts.feld ? Feld.einsatz(opts.feld) : null;
  if (einsatz) {
    const A = Feld.aufstellung(einsatz, P.towerLevel(profile), P.startLevel);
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
    if (mode === 'ansturm') { B.foe = opts.daily ? 'Tagesherausforderung' : opts.danger ? `Überleben · Gefahr ${opts.danger}` : 'Überleben'; rules.waves = U.setup(rules.waves, { seed, danger: opts.danger || 0, daily: opts.daily || '' }); }
  }
  // Deck-Plätze gelten für beide Seiten: Helden und Runenformen nur auf ihren Plätzen. Das eigene Deck ist schon geordnet,
  // gewürfelte und gewählte Decks werden es hier. Bosse sind ausgenommen.
  const slotted = (s, order) => {
    if (order) decks[s] = P.slotOrder(decks[s], profile.arena, { runes: levels[s].runes || [], forms: levels[s].forms || [] });
    const forms = P.slotForms(decks[s], levels[s].forms || [], profile.arena);
    levels[s] = { ...levels[s], forms, runes: P.slotRunes(decks[s], levels[s].runes || [], profile.arena).filter(id => !forms.includes(id)) };
  };
  slotted(0, !!(ms && ms.order));
  if (boss == null && !einsatz) slotted(1, !(ms && ms.decks && !ms.order));   // Spiegelkampf: beide Decks bleiben, wie sie sind
  for (const id of decks[0]) art(id); // Kartenbilder vor dem Kampf erzeugen
  const opp = levels[1];
  levels[0] = { ...levels[0], feldherr: profile.feld.held };   // Feldherren: der eigene immer, der Gegner ab der dritten Arena
  if (!einsatz && mode !== 'ansturm' && profile.arena >= 2) levels[1] = { ...levels[1], feldherr: FELDHERR_IDS[Math.floor(rnd() * FELDHERR_IDS.length)] };
  if (mode === 'ansturm') rules.takt = { steine: false };   // am Riss gibt es keine Furt zu halten
  B.g = sim.createGame({ seed, decks, levels, rules });
  B.ai = mode === 'ansturm' || (einsatz && !aiLevel) ? null : createAi(aiLevel);
  B.auto = AUTO ? createAi(AUTO) : null;
  for (const a of [B.ai, B.auto]) if (a) a.capMs = 2.5;   // Vorausdenken des Gegners: höchstens 2,5 ms je Regeltakt, damit kein Bild ruckelt (denken.js)
  B.opts = opts;
  B.arena = einsatz ? einsatz.ort : boss != null ? boss : profile.arena; // ein Boss empfängt in seiner eigenen Arena
  B.level = profile.level; B.oppLvl = opp.lvl; B.training = !!opts.training;
  B.count = { played: {}, spells: 0, abilities: 0 };
  B.slowT = 0;
  B.acc = 0; B.last = performance.now(); B.sel = null; B.ghost = null; B.paused = false; B.endAt = 0; B.flags = {}; B.hand = []; B.next = null; B.booked = false; rand.mehr = 0;
  $('#foeName').textContent = B.foe;
  renderer.reset();
  show('battle');
  layout();
  updateHud(true);
  survUi.start();
  // Erst laden, dann kämpfen: Die Uhr läuft los, wenn alle Figuren beider Decks auf der Grafikkarte liegen (sonst ruckelt jede bei ihrem ersten Auftritt).
  const g0 = B.g, go = () => {
    if (B.g !== g0 || !B.loading) return;
    B.loading = false; B.last = performance.now(); B.fps = null; ladeWeg();
    banner(einsatz ? einsatz.name : boss != null ? `${B.foe}` : opts.training ? 'Übungskampf' : B.label || 'Kampf!');
    if (mode === 'ansturm') { $('#toast').hidden = true; sfx('horn'); return; }   // Überleben beginnt mit der Wahl des Startsegens
    if (einsatz || boss != null) toast(einsatz ? Feld.ART[einsatz.art][1] : P.BOSSES[boss].text, 4500);   // Ort, Gegner und Stufe standen schon auf dem Ladebildschirm
    sfx('horn');
  };
  B.loading = true;
  if (renderer.prepare) {
    const t0 = performance.now(), kurz = SPEED > 1 || AUTO ? 0 : 1100, dann = () => setTimeout(go, Math.max(0, kurz - (performance.now() - t0)));   // steht mindestens gut eine Sekunde, sonst blitzt er nur auf
    ladeBild({ ort: B.arena, titel: einsatz ? einsatz.name : mode === 'ansturm' ? 'Überleben' : '', gegner: mode === 'ansturm' ? '' : B.foe, feldherr: mode === 'ansturm' ? '' : levels[1].feldherr, satz: einsatz ? Feld.ART[einsatz.art][1] : boss != null ? P.BOSSES[boss].text : mode === 'ansturm' ? (profile.surv.best ? `Deine Bestleistung ist Welle ${profile.surv.best}.` : 'Halte den Bergfried, so lange du kannst.') : `Seine Karten stehen auf Stufe ${opp.lvl}.` });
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
function ladeBild({ ort, titel, gegner, feldherr, satz }) {
  const L = $('#lade');
  L.className = ''; L.hidden = false;
  L.innerHTML = `${gemaelde(ort)}<div class="ladeText"><p class="ladeOrt">${titel ? P.ARENAS[ort].name : 'Dein Heer rückt aus nach'}</p><h2>${titel || P.ARENAS[ort].name}</h2>${gegner ? `<div class="ladeFeind">${feldherr ? `<span class="fh ${feldherr}"></span>` : ''}<span><small>Gegner</small><b>${esc(gegner)}</b>${feldherr ? `<small>unter dem Banner von ${FELDHERREN[feldherr].name}</small>` : ''}</span></div>` : ''}${satz ? `<p class="ladeSatz">${satz}</p>` : ''}<div class="ladeZug" role="progressbar" aria-label="Figuren werden geladen"><i></i></div><p class="ladeRat">${RAT[Math.floor(Math.random() * RAT.length)]}</p></div>`;
}
const ladeStand = q => { const b = $('#lade .ladeZug i'); if (b) b.style.transform = `scaleX(${q})`; };
function ladeWeg() { const L = $('#lade'); if (L.hidden) return; ladeStand(1); L.classList.add('weg'); setTimeout(() => { if (L.classList.contains('weg')) { L.hidden = true; L.replaceChildren(); } }, calm() || SPEED > 1 ? 0 : 320); }
let bannerT = 0;
// Die letzten zehn Sekunden (der Spielzeit und der Verlängerung): jede Sekunde springt als große Zahl in die Bildmitte, wie im Vorbild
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
const MELEE_SOUND = { slash: 'klinge', bite: 'biss', slam: 'wucht', punch: 'hit' };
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
    if (survUi.onEvent(ev)) continue;   // Überleben: Ansagen und Klänge des Laufs
    const at = ev.x != null ? { x: ev.x } : null;   // woher der Klang kommt: links klingt links
    if (ev.t === 'deploy') { sfx(deploySound(ev), 'deploy', at); if (ev.rune) sfx('rune_auf', 'rune', at); else if (ev.hero) sfx('held_auf', 'rune', at); }
    else if (ev.t === 'ability') sfx(ev.id, 'ability');
    else if (ev.t === 'burst' || ev.t === 'impact') sfx('heavy', null, at);
    else if (ev.t === 'launch') sfx('wucht', null, at);   // Aufwärtshaken
    else if (ev.t === 'riftbolt') sfx('magie_treffer', null, at);   // Überleben: der Riss schießt
    else if (ev.t === 'healaura') sfx('magie', 'heal', at);
    else if (ev.t === 'cast') sfx(ev.fx != null ? 'launch' : 'cast');
    else if (ev.t === 'aura') sfx('aura');
    else if (ev.t === 'banner') sfx('rune');
    else if (ev.t === 'die' && ev.kind !== 'tower') { sfx(dieSound(ev), 'pop', at); if (ev.rune) sfx('rune_tod', null, at); else if (ev.hero) sfx('held_tod', null, at); }
    else if (ev.t === 'spell') sfx(ev.spell, null, at);
    else if (ev.t === 'hit') sfx(hitSound(ev), 'hit', at);
    else if (ev.t === 'shoot') sfx(shootSound(ev), 'shoot', at);
    else if (ev.t === 'bless') sfx('bless');
    else if (ev.t === 'chain') sfx('funkenschlag');
    else if (ev.t === 'scatter') sfx('scatter');
    else if (ev.t === 'hook') sfx('hook');
    else if (ev.t === 'pulse') sfx('pulse');
    else if (ev.t === 'morph' || ev.t === 'hatch' || ev.t === 'curse' || ev.t === 'clone') sfx('morph');
    else if (ev.t === 'ench') sfx('heavy');
    else if (ev.t === 'die' && ev.kind === 'tower') { sfx('fall', null, at); setTimeout(() => sfx('krone'), 850); if (!ev.main && !g.over) banner(ev.side === 1 ? 'Turm gefallen' : 'Turm verloren', ev.side === 1 ? 'gut' : 'boese'); flyCrown(ev); }
    else if (ev.t === 'wake') sfx('wake');
    else if (ev.t === 'shield' || ev.t === 'fuse') sfx(ev.t);
    else if (ev.t === 'kraft') { if (ev.side === 0) sfx('kraft'); }
    else if (ev.t === 'overtime') { sfx('horn'); banner('Verlängerung – der nächste Turm gewinnt!'); }
    else if (ev.t === 'rang') { if (ev.side === 0) { sfx('upgrade', null, at); if (ev.n >= 2) toast(`${RANG.name[ev.n]}!`, 900); } }
    else if (ev.t === 'stein') { sfx(ev.side < 0 ? 'click' : 'rune', null, at); if (ev.side === 0 && !B.flags.stein) { B.flags.stein = true; toast('Furtstein gehalten: deine Kraft fließt schneller', 2200); } else if (ev.side === 1) toast('Der Feind hält einen Furtstein', 1500); }
    else if (ev.t === 'befehl') { sfx('horn'); banner(FELDHERREN[ev.id].befehl, ev.side ? 'boese' : 'gut'); }
    else if (ev.t === 'befehlbereit') { if (ev.side === 0) sfx('rune_bereit'); }
    else if (ev.t === 'droh') sfx('fuse', null, at);
    else if (ev.t === 'schlag' || ev.t === 'phase') sfx('heavy', null, at);
    else if (ev.t === 'wave' && g.regie) { sfx('wake'); if (ev.n) banner(ev.n === ev.of ? 'Letzte Welle' : `Welle ${ev.n}`, 'boese'); }
    else if (ev.t === 'wave') { sfx('wake'); banner(ev.boss ? `Welle ${ev.n} · Boss` : `Welle ${ev.n}`); if (B.g.endless) $('#foeName').textContent = `Welle ${ev.n} · Stufe ${ev.lvl}`; }
  }
  g.events.length = 0;
  if (!B.flags.double && !g.kraftFixed && !g.kraftPlan && g.phase === 'main' && g.time >= g.duration - 60) { B.flags.double = true; banner('Doppelte Kraft!'); sfx('horn'); }
  if (!B.flags.triple && !g.kraftPlan && g.phase === 'over' && g.time >= g.duration + g.overtime - 60) { B.flags.triple = true; banner('Dreifache Kraft!'); sfx('horn'); }
  const left = Math.ceil(sim.timeLeft(g));
  if (left <= 10 && left > 0 && left !== B.flags.tick && !g.over && !g.endless) { B.flags.tick = left; sfx(left <= 3 ? 'tick_hoch' : 'tick'); countdown(left); }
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
      if (fps < 45 && !capped && P.QUALITIES.indexOf(fitted()) < 2) { fit = P.QUALITIES.indexOf(fitted()) + 1; try { localStorage.setItem('runenfurt-guete', String(fit)); } catch { /* egal */ } applySettings(); layout(); }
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
  survUi.update(now); feldUi.anzeige(g);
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
  const ph = g.phase === 'over' ? `Verlängerung${rate > 2 ? ' · 3×' : ' · 2×'}` : g.waves && g.waves.n ? `Welle ${g.waves.n}` : g.kraftPlan ? `${B.label} · ${rate}×` : rate > 1 && !g.kraftFixed ? '2× Kraft' : B.label || '';
  if (force || B.flags.ph !== ph) { B.flags.ph = ph; $('#phase').textContent = ph; $('#clock').classList.toggle('hot', g.phase === 'over' || left <= 10); }
  const cr = `${g.sides[1].crowns}:${S.crowns}`;
  if (force || B.flags.cr !== cr) { B.flags.cr = cr; $('#crownFoe').textContent = g.sides[1].crowns; $('#crownMe').textContent = S.crowns; }
  $('#kraftFill').style.width = `${S.kraft * 10}%`;
  const k = Math.floor(S.kraft + 1e-6);
  if (force || B.flags.k !== k) { B.flags.k = k; $('#kraftNum').textContent = k; $('#kraft').classList.toggle('full', k >= sim.MAX_KRAFT); $('#hand').classList.toggle('full', k >= sim.MAX_KRAFT); if (k >= sim.MAX_KRAFT && !force && !g.over) sfx('voll'); }
  const bo = Math.round((sim.kraftBonus(g, 0) - 1) * 100), bt = bo ? `+${bo} %` : '';
  if (force || B.flags.bt !== bt) { B.flags.bt = bt; $('#kraftPlus').textContent = bt; }
  const bf = g.takt && g.takt.feld[0], bb = $('#befehl'); if (force) { bb.hidden = !bf; if (bf) { bb.className = ''; bb.children[0].className = `fh ${bf.id}`; bb.children[2].textContent = FELDHERREN[bf.id].befehl; bb.setAttribute('aria-label', `Befehl: ${FELDHERREN[bf.id].befehl}`); } }
  if (bf) { const l = (bf.ladung / FELDHERREN[bf.id].ladung).toFixed(2); if (force || B.flags.bl !== l) { B.flags.bl = l; bb.style.setProperty('--l', l); bb.classList.toggle('bereit', befehlBereit(g, 0)); } }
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
      const e = cardEl(id, { lvl: S.levels[id] || sim.STD_LEVEL, rune: null, pips: R ? { n: Math.min(R.cycles, S.cycle[id] || 0), of: R.cycles } : null, cost: echo ? (Number.isFinite(price) ? price : '?') : null, ability: CARDS[id].hero ? CARDS[id].ability : S.forms.has(id) ? HERO_FORMS[id].ability : null });
      if (S.forms.has(id)) e.classList.add('hero');
      if (echo && S.last) e.querySelector('.name').textContent = `↺ ${CARDS[S.last].name}`;
      e.dataset.i = i;
      if (!force && fresh) e.classList.add('new');
      if (hand.children[i]) hand.replaceChild(e, hand.children[i]); else hand.append(e);
    }
    const e = hand.children[i];
    e.classList.toggle('poor', price > S.kraft);
    e.classList.toggle('sel', B.sel === i);
  }
  if (force || B.next !== S.next) { B.next = S.next; if (S.next) $('#nextCard').replaceChildren(cardEl(S.next, { tag: 'div', rune: null })); else $('#nextCard').replaceChildren(); }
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
  toast(!st ? 'Held ist gefallen' : st.wait ? 'Erst wenn der letzte Goblin gefallen ist' : st.used ? 'Fähigkeit ist verbraucht' : st.cd > 0 ? 'Fähigkeit lädt noch' : B.g.sides[0].kraft < st.ability.cost ? 'Zu wenig Kraft' : st.ent.deployT > 0 ? 'Held ist noch nicht bereit' : 'Kein Gegner in Reichweite');
  sfx('error');
});
$('#befehl').addEventListener('pointerdown', e => {
  e.preventDefault(); e.stopPropagation(); unlock(); if (!B.g || B.g.over || B.paused) return;
  const F = B.g.takt && B.g.takt.feld[0]; if (!F) return;
  if (sim.gibBefehl(B.g, 0)) return;
  toast(!befehlBereit(B.g, 0) ? `${FELDHERREN[F.id].befehl}: noch ${Math.ceil(FELDHERREN[F.id].ladung - F.ladung)} Kraft ausgeben` : F.id === 'ysolde' ? 'Hier ist eben niemand gefallen' : F.id === 'malachar' ? 'Kein Feind in deiner Hälfte' : 'Dafür braucht es Truppen auf dem Feld', 1700); sfx('error');
});
$('#hand').addEventListener('pointerdown', e => {
  const c = e.target.closest('.card'); if (!c || B.g.over || B.paused) return;
  e.preventDefault(); unlock();
  const i = Number(c.dataset.i);
  if (!B.g.sides[0].hand[i]) return;   // leerer Platz
  B.drag = { id: e.pointerId, x: e.clientX, y: e.clientY, moved: false, was: B.sel === i };
  B.sel = i; B.ghost = null;
  sfx('click');
});
// Ziehen wie beim Vorbild: Die Karte hängt am Finger, solange er über der Kartenleiste ist. Über dem Feld wird sie zur Vorschau,
// die auf Kacheln einrastet und ein Feld über dem Finger sitzt, damit man sie sieht. Loslassen über dem Feld spielt aus
// (auf dem nächsten erlaubten Feld), Loslassen über der Leiste legt die Karte zurück – sie bleibt gewählt.
let floatEl = null;
const dragPos = e => renderer.toField(e.clientX, e.clientY - field.getBoundingClientRect().width / 19);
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
  const pos = dragPos(e);
  B.ghost = pos; floatCard(pos ? null : e);
});
const endDrag = e => {
  const d = B.drag; if (!d || d.id !== e.pointerId) return;
  B.drag = null; floatCard(null);
  if (e.type === 'pointercancel') { B.ghost = null; return; }
  if (d.moved) { const pos = dragPos(e); if (pos) tryPlay(pos); B.ghost = null; }
  else if (d.was) B.sel = null; // zweites Antippen hebt die Auswahl auf
};
window.addEventListener('pointerup', endDrag);
window.addEventListener('pointercancel', endDrag);
field.addEventListener('pointerdown', e => {
  e.preventDefault(); unlock();
  if (B.g.over || B.paused) return;
  if (B.sel == null) { toast('Erst unten eine Karte wählen'); return; }
  B.fieldPtr = e.pointerId; B.ghost = fieldPos(e);
});
field.addEventListener('pointermove', e => { if (B.fieldPtr === e.pointerId) B.ghost = fieldPos(e); });
field.addEventListener('pointerup', e => { if (B.fieldPtr !== e.pointerId) return; B.fieldPtr = null; tryPlay(fieldPos(e)); B.ghost = null; });
field.addEventListener('pointercancel', () => { B.fieldPtr = null; B.ghost = null; });
document.addEventListener('contextmenu', e => { if (!e.target.closest('input, textarea')) e.preventDefault(); });
document.addEventListener('gesturestart', e => e.preventDefault());
document.addEventListener('touchmove', e => { if (screen === 'battle') e.preventDefault(); }, { passive: false });

function pause() {
  if (screen !== 'battle' || B.g.over || B.paused) return;
  B.paused = true; B.sel = null; B.ghost = null; B.drag = null;
  const g = B.g, o = B.opts, m = o.feld ? Feld.einsatz(o.feld) : null, d = el('div', 'pauseBlatt', '<h3>Pause</h3>');
  const wellen = !!g.waves && !!g.endless, verlust = profile.trophies - Math.max(P.ARENAS[profile.arena].at, profile.trophies + P.TROPHY[B.level][1]);
  d.append(el('div', 'pauseStand', wellen ? `<span><b>${g.waves.n || 0}</b><small>${g.waves.n === 1 ? 'Welle' : 'Wellen'}</small></span>` : `<span class="me"><b>${g.sides[0].crowns}</b><span class="ico crown"></span><small>Du</small></span><span class="uhr"><b>${$('#time').textContent}</b><small>bleiben</small></span><span class="foe"><b>${g.sides[1].crowns}</b><span class="ico crown"></span><small>${esc(B.foe)}</small></span>`));
  if (m) { const z = el('ul', 'fzZiele'); for (const t of [Feld.ART[m.art][1], Feld.zielText(m.ziele[0]), Feld.zielText(m.ziele[1])]) z.append(el('li', '', `<i></i><span>${t}</span>`)); d.append(z); }
  const ton = el('button', `setRow${profile.sound ? ' on' : ''}`, '<span><b>Ton</b></span><i class="switch"></i>');
  ton.addEventListener('click', () => { profile.sound = !profile.sound; ton.classList.toggle('on', profile.sound); save(); applySettings(); sfx('click'); });
  d.append(ton);
  const row = el('div', 'btns'), quit = el('button', 'btn warn', 'Aufgeben'), go = el('button', 'btn primary', 'Weiter');
  go.addEventListener('click', () => { sfx('click'); closeSheet(); sheetDismiss = null; B.paused = false; B.last = performance.now(); });
  quit.addEventListener('click', () => { sfx('click'); closeSheet(); sheetDismiss = null; B.paused = false; B.g.over = true; B.g.winner = 1; B.g.phase = 'end'; B.gaveUp = true; B.endAt = performance.now(); });
  row.append(quit, go);
  d.append(row, el('p', 'small pauseFolge', B.training ? 'Der Übungskampf zählt nicht, Aufgeben kostet dich nichts.' : m ? 'Wer abzieht, muss den Einsatz von vorn beginnen.' : wellen ? 'Gibst du auf, endet der Lauf mit dieser Welle.' : o.series ? 'Aufgeben zählt in der Serie als Niederlage.' : !o.mode && o.boss == null && verlust > 0 ? `Aufgeben kostet dich ${verlust} Trophäen.` : 'Aufgeben zählt als Niederlage.'));
  sheetDismiss = null;
  openSheet(d, true);
}
$('#pauseBtn').addEventListener('click', () => { sfx('click'); pause(); });
document.addEventListener('visibilitychange', () => { stageSync(); if (document.hidden) pause(); else if (screen === 'battle' && !B.g.over) wakeLock(true); else if (screen === 'menu' && overlay.hidden) show(tab); });

// ---- Abrechnung nach dem Kampf -----------------------------------------------------------------------------------------------
// Ein Bericht in fester Reihenfolge: Urteil und Kronen über dem Gemälde des Orts, die tapferste Truppe, was der Kampf verändert hat
// (Trophäen, neues Gebiet, Feldzug, Serie …), Truhe, Beute, Runenpfad. Zeile für Zeile wird aufgestempelt; nach höchstens 2,4 Sekunden
// steht alles, ein Tippen überspringt den Rest. Aussehen: stil/modi.css (.abr)
const karteVon = typ => CARD_IDS.find(id => CARDS[id].unit === typ) || CARD_IDS.find(id => (CARDS[id].mix || []).some(m => m[0] === typ)) || null;   // Karte, die diese Truppe bringt (für ihr Bild)
function finishBattle() {
  B.booked = true;
  wakeLock(false);
  const g = B.g, w = g.winner, o = B.opts, ich = g.sides[0].crowns, er = g.sides[1].crowns, auf = B.gaveUp;
  const timeout = !auf && w !== 'draw' && ich === er && !o.feld && !g.endless;
  const questsBefore = P.questsOpen(profile), pfadVor = P.passInfo(profile);
  const special = o.mode || o.boss != null;
  const res = P.applyResult(profile, { winner: w, level: B.level, crowns: ich, foeCrowns: er, foe: B.foe, when: Date.now(), training: B.training, feld: o.feld, mode: o.mode, dayMode: !!o.mode && !o.series && !o.ranked && o.mode === Modi.eventOfDay(today()), boss: o.boss, wave: g.waves ? g.waves.n : undefined, ...B.count });
  B.gaveUp = false;
  const survSum = U.summary(g), survBook = survSum ? U.bookRun(profile, survSum, Date.now(), today()) : null;   // Überleben: Punkte, Bestenliste, Gefahrenstufe, Tagesherausforderung
  survUi.stop();
  const modiRes = B.training ? null : modiUi.book(o, w);   // Serie oder Rangliste: Stand fortschreiben
  save();
  sfx(w === 0 ? 'win' : w === 1 ? 'lose' : 'draw');

  const art3 = w === 0 ? 'sieg' : w === 1 ? 'nieder' : 'remis', m = o.feld ? Feld.einsatz(o.feld) : null;
  const d = el('div', `abr ${art3}`), leib = el('div', 'abrLeib'), beim = new Map();   // beim: was geschieht, wenn eine Zeile aufschlägt
  // Urteil
  const wort = res.surv ? `Welle ${res.surv.wave}` : w === 0 ? 'Sieg' : w === 1 ? 'Niederlage' : 'Unentschieden';
  const wo = m ? m.name : P.ARENAS[B.arena].name, wer = res.surv ? B.foe.replace(' · ', ', ') : `gegen ${esc(B.foe)}`;
  const kopf = el('header', 'abrKopf', `${gemaelde(B.arena)}<div class="abrUrteil"><p class="abrOrt"><b>${wo}</b>${wer}</p><h3 class="${wort.length > 11 ? 'lang' : wort.length > 7 ? 'mittel' : ''}" data-t="${wort}">${wort}</h3></div>`);
  const kronenZeigen = !res.surv && !(m && !ich && !er);
  if (kronenZeigen) kopf.append(el('div', 'abrKronen', [[ich, 'me', 'Du'], [er, 'foe', esc(B.foe)]].map(([n, c, name]) => `<span class="${c}" aria-label="${name}: ${n} ${n === 1 ? 'Krone' : 'Kronen'}">${[0, 1, 2].map(i => `<i class="ico crown${i < n ? ' on' : ''}" style="--k:${i}"></i>`).join('')}<small>${name}</small></span>`).join('')));
  const warum = auf ? 'Du hast den Kampf aufgegeben.' : timeout ? 'Die Türme standen gleich. Der am schwersten beschädigte hat entschieden.' : '';
  if (warum) kopf.append(el('p', 'abrWarum', warum));

  // Tapferste Truppe
  const beste = g.takt && g.takt.beste[0]; let feldRes = null;
  if (beste && beste.n >= 2) {
    const kid = karteVon(beste.typ), name = UNIT_NAMES[beste.typ] ? UNIT_NAMES[beste.typ][0] : kid ? CARDS[kid].name : 'Eine Truppe';
    leib.append(el('div', `tapfer${kid ? '' : ' ohne'}`, `${kid ? `<img src="${artUrl(kid)}" alt="">` : ''}<small>Tapferste Truppe</small><b>${name}</b><span>${beste.rang ? `<i class="rangz r${beste.rang}"></i>${RANG.name[beste.rang]}, ` : ''}${beste.n} Gegner bezwungen</span>`));
  }
  // Was der Kampf verändert hat
  const posten = [];   // Beute: [Symbol, Name, Zusatz, Wert]
  if (o.feld) { const z = el('div', 'abrFeld'); feldRes = feldUi.ergebnis(z, g, o.feld); leib.append(z); }
  else if (B.training) leib.append(el('p', 'abrSatz', 'Ein Übungskampf. Trophäen, Kronen und Truhen bleiben unberührt.'));
  else if (special) {
    if (!res.surv && !modiRes) leib.append(el('p', 'abrSatz', `${o.boss != null ? 'Bosskampf' : `Modus „${Modi.eventName(o.mode)}“`}, ohne Trophäen.`));
    const z = el('div', 'abrFeld');
    modiUi.result(z, modiRes);
    if (res.surv) { // Überleben: erreichte Welle, Bestleistung, neu erreichte Meilensteine
      z.append(el('p', 'abrSatz', `${res.surv.record ? 'Das ist deine neue Bestleistung.' : `Deine Bestleistung bleibt Welle ${res.surv.best}.`}${res.surv.wave < P.SURV_GOAL ? ` Ab Welle ${P.SURV_GOAL} zählt der Lauf als Sieg.` : ''}`));
      if (survSum) survUi.result(z, survSum, survBook);
      if (res.surv.fresh.length) z.append(el('div', 'notice', `${res.surv.fresh.length === 1 ? 'Meilenstein' : 'Meilensteine'} erreicht: Welle ${res.surv.fresh.join(', ')}. Die Belohnung wartet unter „Modi“.`));
    }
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
    const z = el('div', 'abrGebiet', `${gemaelde(profile.arena)}<small>Der Weg ist frei nach</small><b>${res.arenaUp}</b><span><span class="ico gem"></span>${res.gems} Runensplitter</span>`);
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
  if (res.chest) chestButton('runen', 'Bosstruhe', 'runen', res.chest, `mit ${P.BOSS_REWARD.gems} Runensplittern, ${P.BOSS_REWARD.wild} Wanderscherben und Karten`);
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
  const again = el('button', 'btn primary', feldRes ? (feldRes.sieg ? (feldRes.weiter ? 'Weiterziehen' : 'Zur Karte') : 'Noch einmal') : modiRes && modiRes.series ? (modiRes.series.done ? 'Zum Preis' : 'Weiterkämpfen') : w === 0 && !special && !B.training ? 'Nächste Schlacht' : 'Noch einmal');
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
    d.classList.add('sperre'); setTimeout(() => d.classList.remove('sperre'), 300);   // das Tippen zum Überspringen löst nicht gleich eine Taste aus
  };
  zeilen.forEach((z, i) => { z.classList.add('st'); z.style.setProperty('--t', `${Math.round(start + i * takt)}ms`); if (beim.has(z)) wenn(start + i * takt + 80, () => beim.get(z)(false)); });
  row.style.setProperty('--t', `${Math.round(start + zeilen.length * takt)}ms`);
  if (kronenZeigen) for (let i = 0; i < ich; i++) wenn(560 + i * 150, () => sfx('coin'));
  wenn(2500, () => d.classList.add('fertig'));
  sheetDismiss = null;
  openSheet(d, false);
  if (calm() || SPEED > 1) { fertig(); d.classList.remove('sperre'); } else overlay.addEventListener('pointerdown', fertig, { once: true });
}

// ---- Start -------------------------------------------------------------------------------------
applySettings();
layout();
// Kartenbilder nach und nach vorab erzeugen, damit das Menü sofort da ist
const artQueue = [...profile.deck, ...Object.keys(CARDS)];
(function pump() { if (screen !== 'battle') for (let i = 0; i < 5 && artQueue.length; i++) art(artQueue.shift()); if (artQueue.length) setTimeout(pump, 25); })();
document.addEventListener('pointerdown', unlock, { once: true });
show('home');
window.__runenfurt = { B, sim, renderer, stage, P, save, get profile() { return profile; }, get preview() { return preview; }, U, survUi, Modi, modiUi, start: startBattle, show };

// Offline-Betrieb: Service Worker anmelden; eine neue Version lädt die Seite neu, aber nie mitten im Kampf.
if ('serviceWorker' in navigator && location.protocol !== 'file:' && !params.has('nosw')) {
  let current = navigator.serviceWorker.controller, reloading = false;
  const maybeReload = () => {
    const w = navigator.serviceWorker.controller;
    if (!w || w === current) return;
    if (!current) { current = w; return; } // Erstinstallation
    current = w;
    if (reloading) return;
    if (screen === 'battle') { const t = setInterval(() => { if (screen !== 'battle') { clearInterval(t); location.reload(); } }, 1000); reloading = true; return; }
    reloading = true; location.reload();
  };
  navigator.serviceWorker.addEventListener('controllerchange', maybeReload);
  navigator.serviceWorker.register('./sw.js').then(reg => {
    document.addEventListener('visibilitychange', () => { if (!document.hidden && screen !== 'battle') reg.update().catch(() => {}); });
  }).catch(() => { /* ohne Offline-Cache weiterspielen */ });
}
