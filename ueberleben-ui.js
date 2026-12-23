// Belagerung: Aufbruch, Lager, Morgenbericht und Ende auf einer eigenen Vollbildseite (#belager), dazu die Anzeige im Kampf.
// Die Regeln stehen in ueberleben.js. Hier wird gezeigt, was lagerStand(L) liefert, und gerufen, was dort steht. Aussehen: stil/belagerung.css.
// main.js ruft sheet() öffnen · start(g) die Nacht beginnt · update(g) je Bild · onEvent(ev) · satz() und kurz() Worte zum Laden und zum Kampfbeginn · pause() Zeilen fürs Pausenblatt ·
// morgen(L, b, buch, res) nach der Nacht · open() Zahl wartender Belohnungen
import { CARDS, UNITS, MAX_HEROES, heroCount } from './cards.js';
import { FELDHERREN, RANG, WAFFEN, RUESTUNGEN, waffeVon, ruestungVon } from './taktik.js';
import { helden } from './feldzug.js';
import * as U from './ueberleben.js';

const WEG = {   // Zeichen und kurzer Name jeder Wegart auf der Karte
  ueberfall: ['nfight', 'Überfall'], kriegsherr: ['held', 'Kriegsherr'], fluechtlinge: ['karren', 'Flüchtlinge'], steinwacht: ['furtstein', 'Steinwacht'], gegenstoss: ['zelt', 'Gegenstoß'], ruhe: ['mond', 'Ruhe'], belagerer: ['knochen', 'Belagerer'],
};
const ZWEIG = { bolzen: 'stich', oel: 'magie', zeughaus: 'takt', pech: 'feuerbecken' };
const BRUECKE = ['Linke Brücke', 'Rechte Brücke', 'Beide Brücken', 'Aus dem Boden'], PLATZ = [['links', 'Links'], ['berg', 'Bergfried'], ['rechts', 'Rechts'], ['ruht', 'Ruht']];
const REITER = [['wege', 'feldzug', 'Wege'], ['stellung', 'turm', 'Stellung'], ['getreue', 'truppe', 'Getreue'], ['deck', 'ncards', 'Deck']];
// Neue Regeln stehen in einem Satz dort, wo sie zum ersten Mal vorkommen
const HINWEIS = {
  wege: 'Tipp einen Ort an, dann berichtet der Späher. Von Nacht zu Nacht kommst du nur entlang der Linien weiter.',
  stellung: 'Nichts heilt von selbst. Ein gefallener Wehrturm bleibt Schutt. Fällt der Bergfried, ist alles vorbei.',
  getreue: 'Getreue stehen jede Nacht von Anfang an auf dem Feld und kosten keine Kraft. Fallen sie, sind sie tot.',
  deck: 'Kartenstufen aus der Sammlung zählen hier nicht. Ein kleines Deck bringt dir jede Karte schneller zurück.',
  beute: 'Eines der Stücke gehört dir und bleibt bis zum Ende der Belagerung.',
  wahl: 'Wer sich in der Nacht hervortut, bietet sich als Getreuer an. Er steht dir jede Nacht bei, bis er fällt.',
  relikt: 'Relikte ändern die Regeln. Jedes hat eine Kehrseite.',
  linie: 'Deine Truppen halten das Ufer. Über den Fluss gehen sie nur beim Gegenstoß.',
};

// ctx: { el, fmt, esc, sfx, B, P, cardEl, kopf, ortBild(), banner, toast, openSheet, closeSheet, setDismiss, profile(), save(), today(), start(opts), mileRow, rewardParts,
//        collected(taste, loot, titel, dann), askHelp(go), heim() (Kampf verlassen), modi() (Blatt „Spielmodi“) }
export function createSurvUi(ctx) {
  const { el, fmt, esc, sfx, B, P } = ctx, $ = s => document.querySelector(s), p = () => ctx.profile();
  const seite = $('#belager'), kopf = $('#blKopf'), leib = $('#blLeib'), fuss = $('#blFuss');
  let tag = '', sicht = 'aufbruch', stelle = 'berg', blick = null, griff = -1, grad = -1, bericht = null, frisch = new Set(), alleMeilen = false, zuletzt = '';
  // Bilder, die es (noch) nicht gibt, machen dem Zeichen darunter Platz
  const ohneBild = d => d.addEventListener('error', e => { if (e.target.tagName === 'IMG') e.target.remove(); }, true);
  ohneBild(seite);

  // ---- Bausteine ----
  const imSatz = n => n.replace(/^(Der|Die|Das) /, a => a.toLowerCase()), VOLK = { Untote: 'die Untoten', 'Orden der Flamme': 'die Ritter des Ordens' };
  const ico = z => `<span class="ico ${z}"></span>`, pz = v => `${Math.round(v * 100)} %`, gross = t => t[0].toUpperCase() + t.slice(1), punkt = t => (/[.!?]$/.test(t) ? t : `${t}.`);
  const taste = (cls, html, fn, zu = false) => { const b = el('button', cls, html); b.disabled = zu; b.addEventListener('click', () => { sfx('click'); fn(b); }); return b; };
  const sub = (titel, rechts = '') => el('div', 'sub', `<b>${titel}</b>${rechts ? `<span>${rechts}</span>` : ''}`);
  const balken = (teil, cls = '', vor = 0) => `<span class="blBalken ${cls}">${vor > teil ? `<u style="width:${vor * 100}%"></u>` : ''}<i style="width:${Math.max(0, Math.min(1, teil)) * 100}%"></i></span>`;
  const merke = new Map();   // Einheit → Karte, die sie bringt: ihr Bild
  const karteZu = typ => { if (!merke.has(typ)) { const ids = Object.keys(CARDS); let k = ''; for (const t of [typ, (UNITS[typ] || {}).model]) if (t && !k) k = ids.find(id => CARDS[id].unit === t && CARDS[id].type !== 'tower') || ids.find(id => (CARDS[id].mix || []).some(m => m[0] === t)) || ''; merke.set(typ, k); } return merke.get(typ); };
  const bildnis = (typ, cls = '', karte = karteZu(typ)) => `<span class="blBildnis ${cls}">${ico('truppe')}${karte ? `<img src="./ui/karten/${karte}.webp" alt="" draggable="false">` : ''}</span>`;
  const merkmale = l => l.map(m => `<span class="blMk${m.gut ? '' : ' schlecht'}"><b>${m.name}</b> ${m.text}</span>`).join('');
  const hinweis = id => { const s = p().surv; if (s.tipps.includes(id) && !frisch.has(id)) return ''; if (!s.tipps.includes(id)) { s.tipps.push(id); frisch.add(id); ctx.save(); } return el('p', 'blTipp', `${ico('auge')}<span>${HINWEIS[id]}</span>`); };
  // Taste, die erst beim zweiten Tippen handelt: für alles, was sich nicht zurücknehmen lässt
  const sicher = (cls, html, frage, fn, zu = false) => { let scharf = 0; const b = taste(cls, html, () => { if (scharf) { clearTimeout(scharf); fn(b); return; } b.innerHTML = frage; b.classList.add('scharf'); scharf = setTimeout(() => { scharf = 0; b.innerHTML = html; b.classList.remove('scharf'); }, 3200); }, zu); return b; };
  let meldeT = 0;
  function melde(text, ms = 2600) { if (seite.hidden) return ctx.toast(text, ms); let m = seite.querySelector('.blMelde'); if (!m) { m = el('div', 'blMelde'); m.setAttribute('role', 'status'); seite.append(m); } m.textContent = text; m.hidden = false; clearTimeout(meldeT); meldeT = setTimeout(() => { m.hidden = true; }, ms); }
  const blatt = d => { ohneBild(d); ctx.setDismiss(zuBlatt); ctx.openSheet(d, false); }, zuBlatt = () => { ctx.closeSheet(); ctx.setDismiss(null); };
  const lauf = () => U.laufVon(p(), tag), buche = L => U.buche(p(), L, { wann: Date.now() });
  const tu = (fn, klang = '') => { const r = fn(); if (r === false) { sfx('error'); return r; } if (klang) sfx(klang); ctx.save(); zeig(); return r; };

  // ---- Öffnen und Schließen ----
  function sheet(knopf = false) {   // knopf: die Nacht wurde im Pausenblatt abgebrochen, nicht vom Telefon
    const L = lauf(); let wort = '';
    if (L && L.phase === 'nacht') { const lief = L.laeuft, wie = U.unterbrochen(L, knopf); if (wie === 'verloren') bericht = { buch: buche(L) }; ctx.save(); wort = wie === 'verloren' ? 'Zu oft abgebrochen. Diese Nacht gilt als verloren.' : knopf ? 'Die Nacht beginnt von vorn. Ein zweites Mal geht das nicht.' : lief ? 'Der Kampf wurde unterbrochen. Die Nacht beginnt von vorn.' : ''; }
    griff = -1; blick = null; geh(!L ? 'aufbruch' : L.phase === 'ende' ? 'schluss' : L.beute ? 'beute' : L.kandidaten ? 'wahl' : 'wege');
    if (wort) melde(wort, 4200);
  }
  function geh(neu) {
    const ort = s => (REITER.some(r => r[0] === s) ? 'lager' : s); if (seite.hidden || ort(neu) !== ort(sicht)) taub();
    sicht = neu; seite.style.setProperty('--ort', `url(${ctx.ortBild()})`); const da = !seite.hidden; seite.hidden = false; if (!da) { zuBlatt(); ctx.heim(); } zeig();
  }
  // Die Haupttaste liegt auf jeder Seite an derselben Stelle: Nach dem Wechsel ist sie kurz taub, sonst handelt ein Doppeltipp ungesehen weiter
  let taubT = 0;
  function taub() { for (const q of [kopf, leib, fuss]) q.style.pointerEvents = 'none'; clearTimeout(taubT); taubT = setTimeout(() => { for (const q of [kopf, leib, fuss]) q.style.pointerEvents = ''; }, 350); }
  function fort() { sfx('click'); seite.hidden = true; frisch.clear(); tag = ''; ctx.modi(); }
  function zeig() {
    const L = lauf(), art = `${sicht}${tag}`, oben = art === zuletzt ? leib.scrollTop : 0; zuletzt = art; seite.className = `screen s-${sicht}`;
    kopf.replaceChildren(); leib.replaceChildren(); fuss.replaceChildren();
    if (!L && sicht !== 'aufbruch' || L && L.phase === 'ende' && !['schluss', 'bericht', 'aufbruch'].includes(sicht)) sicht = L ? 'schluss' : 'aufbruch';
    if (sicht === 'aufbruch') aufbruch(L); else if (sicht === 'schluss') schluss(L); else if (sicht === 'bericht') morgenblatt(L); else lager(L);
    leib.scrollTop = oben; if (sicht === 'bericht' || sicht === 'schluss') [...leib.children].forEach((q, i) => q.style.setProperty('--n', Math.min(i, 9)));   // Zeile für Zeile
  }
  const kopfZeile = (titel, unter, zur, rechts = '') => { const z = el('div', 'blZeile', `<div class="blTitel"><h1>${titel}</h1>${unter ? `<p>${unter}</p>` : ''}</div>${rechts}`); if (zur) { const b = taste('blZur press', ico('pfeilL'), zur); b.setAttribute('aria-label', 'Zurück'); z.prepend(b); } (sicht === 'bericht' || sicht === 'schluss' ? leib : kopf).append(z); };   // Berichte rollen als Ganzes, im Lager bleibt der Kopf stehen
  const dazu = (...l) => leib.append(...l.filter(Boolean));

  // ---- Aufbruch: Grad, Feldherr, Tagesbelagerung, Bestenliste, Meilensteine ----
  function aufbruch() {
    const s = p().surv, L = U.laufVon(p()), offen = U.gradOffen(p()), da = helden(p().feld); let held = s.feldherr || p().feld.held; if (!da.includes(held)) held = da[0]; if (grad < 0 || grad > offen) grad = offen;
    kopfZeile('Belagerung', 'Überleben, zwölf Nächte lang', fort);
    if (L && L.phase !== 'ende') { // ein Lauf wartet
      const S = U.lagerStand(L), box = el('section', 'papier blLauf', `<span class="fh ${L.feldherr}"></span><div><h4>Vor Nacht ${L.nacht}</h4><p>${S.abschnittName}. Grad ${L.grad}, ${fmt(S.punkte)} Punkte.</p><p>Bergfried ${pz(L.mauer.berg / S.mauern[0].max)}, ${L.vorraete} Vorräte, ${L.getreue.length === 1 ? 'ein Getreuer' : `${L.getreue.length || 'keine'} Getreue`}.</p></div>`);
      box.append(sicher('btn', 'Aufgeben', 'Wirklich aufgeben?', () => { U.aufgeben(L); bericht = { buch: buche(L) }; ctx.save(); tag = ''; geh('schluss'); })); dazu(box);
      fuss.append(taste('btn primary blHaupt', `Weiter in Nacht ${L.nacht}`, () => { tag = ''; sheet(); }));
    } else {
      dazu(el('p', 'blVorwort', 'Mauern, Vorräte und Getreue nimmst du von Nacht zu Nacht mit, die Verluste auch. Jede vierte Nacht kommt ein Belagerer.'));
      // Belagerungsgrad: Pfeile und Kerben, darunter die Regel, die er bringt
      const g = el('section', 'blGrad'), dreh = n => { sfx('tab'); grad = n; zeig(); };
      const l = taste('blPfeil press', ico('pfeilL'), () => dreh(grad - 1), grad <= 0), r = taste('blPfeil press', ico('pfeilR'), () => dreh(grad + 1), grad >= offen); l.setAttribute('aria-label', 'Leichterer Grad'); r.setAttribute('aria-label', 'Schwererer Grad');
      g.append(l, el('div', 'blGradMitte', `<h4>Grad ${grad}: ${U.GRADE[grad].name}</h4><span class="kerben" role="img" aria-label="Grad ${grad} von 10, frei bis ${offen}">${U.GRADE.map((_, i) => `<i class="${i <= grad ? 'on' : i <= offen ? '' : 'zu'}"></i>`).join('')}</span>`), r);
      dazu(g, el('p', `blRegel${grad ? '' : ' mild'}`, grad ? U.GRADE[grad].text : 'Zwölf Nächte ohne Zusatzregel. Ein Sieg öffnet den nächsten Grad.'));
      if (grad > 1) dazu(el('ul', 'blRegeln', U.GRADE.slice(1, grad).map(q => `<li>${q.text}</li>`).join('')));
      const H = FELDHERREN[held], f = taste('fuehrer press', `<span class="fh ${held}"></span><span><b>${H.name}</b><small>${H.wesen}</small><small><strong>${H.befehl}.</strong> ${H.text}</small></span>${ico('pfeilR')}`, () => feldherrWahl(held)); f.setAttribute('aria-label', `${H.name} führt. Feldherrn wechseln`);
      const deck = p().deck.filter(id => CARDS[id]).slice(0, 8);
      dazu(sub('Wer führt'), f, sub('Womit du beginnst'), el('p', 'small dim', 'Dein Deck zieht mit, alle Karten auf gleicher Stufe. Unterwegs kommen Karten dazu und gehen welche.'), kartenreihe(deck));
      fuss.append(taste('btn primary blHaupt', 'Aufbrechen', () => { tag = ''; s.feldherr = held; U.neuerLauf(p(), { grad, feldherr: held, keim: (Date.now() ^ 0x5bd1e995) >>> 0 }); ctx.save(); sfx('horn'); sheet(); }));
    }
    // Tagesbelagerung
    const tg = U.tagJetzt(p(), ctx.today()), t = U.tagStand(p(), tg), wann = tg === ctx.today() ? 'Heute' : `Die vom ${new Date(`${tg}T12:00`).toLocaleDateString('de-DE', { day: 'numeric', month: 'long' })},`, tb = el('section', 'papier blTag', `<h4>Tagesbelagerung</h4><p>${wann} für alle gleich: dasselbe Deck, dieselben Wege, Grad ${t.grad}. Zuerst kommen ${VOLK[t.volk] || `die ${t.volk}`}, in Nacht 4 ${imSatz(t.belagerer)}.</p>${t.los && (t.nacht || !t.laeuft) ? `<p><b>${fmt(t.punkte)} Punkte, ${t.nacht ? zahlwort(t.nacht) : 'keine'} ${t.nacht > 1 ? 'Nächte' : 'Nacht'} gehalten.</b></p>` : ''}`);
    tb.append(kartenreihe(t.deck));
    if (t.kann) tb.append(taste('btn primary', 'Belohnung abholen', b => hole(b, U.claimTag(p(), tg, P.grantReward), 'Tagesbelagerung')));
    else if (t.laeuft) { const z = el('div', 'btns'), T = U.laufVon(p(), tg); z.append(sicher('btn', 'Aufgeben', 'Wirklich?', () => { U.aufgeben(T); bericht = { buch: buche(T) }; ctx.save(); tag = tg; geh('schluss'); }), taste('btn', `Weiter in Nacht ${T.nacht}`, () => { tag = tg; sheet(); })); tb.append(z); }
    else if (t.offen) tb.append(el('p', 'small', `Ein Versuch. ${gross(zahlwort(U.TAG_ZIEL))} Nächte bringen eine Schicksalstruhe.`), taste('btn', 'Annehmen', () => { tag = ctx.today(); U.neuerLauf(p(), { tag, feldherr: held }); ctx.save(); sfx('horn'); sheet(); }));
    else tb.append(el('p', 'small', t.geholt ? 'Belohnung geholt. Morgen wartet eine neue.' : 'Der Versuch ist vertan. Morgen wartet eine neue.'));
    dazu(tb);
    // Meilensteine: was wartet, zuerst; dann der nächste. Liegt eine Belohnung bereit, stehen sie vor der Bestenliste
    const M = U.meilen(p()), reif = M.filter(m => m.erreicht && !m.geholt), fern = M.filter(m => !m.erreicht), l = el('div', 'blMeilen'), zuL = () => {
      if (!reif.length && !fern.length) return; dazu(sub('Meilensteine')); for (const m of [...reif, ...(alleMeilen ? fern : fern.slice(0, 2))]) l.append(ctx.mileRow(m.name, m, m.erreicht, false, p().arena, b => hole(b, P.claimSurv(p(), m.id), 'Meilenstein'))); dazu(l); if (!alleMeilen && fern.length > 2) dazu(taste('blMehr press', 'Alle zeigen', () => { alleMeilen = true; zeig(); })); };
    if (reif.length) { zuL(); const b = taste('blWartet press', `${ico('truhe')}<b>${reif.length === 1 ? 'Eine Belohnung wartet' : `${reif.length} Belohnungen warten`}</b>${ico('pfeilR')}`, () => leib.scrollTo({ top: l.offsetTop - 70, behavior: 'smooth' })); leib.prepend(b); }
    // Bestenliste
    if (s.liste.length) { dazu(sub('Deine besten Läufe')); const z = el('div', 'blListe'); s.liste.forEach((q, i) => z.append(taste('blRang press', `<i>${i + 1}</i><span class="fh ${q.feldherr}"></span><span><b>${fmt(q.punkte)}</b><small>${q.sieg ? 'Den Morgen gesehen' : `Gefallen in Nacht ${q.nacht + 1}`}, ${q.tag ? 'Tagesbelagerung' : `Grad ${q.grad}`}</small></span>${q.tafel.length ? ico('grab') : ''}`, () => tafelBlatt(q)))); dazu(z); }
    if (s.alt) dazu(el('p', 'small dim blNeben', `Aus der früheren Fassung: Welle ${s.alt.welle}${s.alt.punkte ? `, ${fmt(s.alt.punkte)} Punkte` : ''}.`));
    if (!reif.length) zuL();
  }
  const zahlwort = n => ['null', 'eine', 'zwei', 'drei', 'vier', 'fünf', 'sechs'][n] || String(n);
  const wieder = () => { zuBlatt(); zeig(); };
  const hole = (b, loot, titel) => { if (!loot) return; ctx.collected(b, loot, titel, wieder); zeig(); };   // eine Truhe geht vor dem Blatt auf: Dahinter steht die Seite schon ohne den geholten Preis
  const kartenreihe = ids => { const r = el('div', 'hdCards blReihe'); for (const id of ids) r.append(ctx.cardEl(id, { tag: 'span', rune: null, fx: '' })); return r; };
  function feldherrWahl(held) {
    const d = el('div', 'fzWahl'); d.append(ctx.kopf('Wer führt?', zuBlatt), el('p', 'small', 'Sein Befehl lädt sich mit der Kraft auf, die du ausgibst.'));
    for (const id of helden(p().feld)) { const H = FELDHERREN[id]; d.append(taste(`fzFh press${id === held ? ' on' : ''}`, `<span class="fh ${id}"></span><span><b>${H.name}</b><em>${H.titel}</em><small>${H.wesen}</small><small><strong>${H.befehl}.</strong> ${H.text}</small></span>`, () => { p().surv.feldherr = id; ctx.save(); wieder(); })); }
    blatt(d);
  }
  const gefallen = f => `<li>${bildnis(f.typ, 'tot')}<span><b>${esc(f.name)}</b><small>${U.einheitName(f.typ)}${f.rang ? `, ${RANG.name[f.rang]}` : ''}${f.siege ? `, ${f.siege} bezwungen` : ''}</small><small>Gefallen in Nacht ${f.nacht}${f.von ? `. Gegner: ${esc(f.von)}` : ''}</small></span></li>`;
  function tafelBlatt(q) { const d = el('div', 'blTafelBlatt'); d.append(ctx.kopf(`${fmt(q.punkte)} Punkte`, zuBlatt), el('p', '', `${FELDHERREN[q.feldherr].name} hielt die Furt ${q.nacht === 1 ? 'eine Nacht' : `${q.nacht} Nächte`} lang${q.sieg ? ' und sah den Morgen' : ''}. ${q.tag ? 'Tagesbelagerung' : 'Belagerung'} auf Grad ${q.grad}${q.wann ? `, ${new Date(q.wann).toLocaleDateString('de-DE', { day: 'numeric', month: 'long' })}` : ''}.`)); if (q.tafel.length) d.append(sub('Gefallenentafel'), el('ul', 'blTafel', q.tafel.map(gefallen).join(''))); else d.append(el('p', 'small', 'Kein Getreuer ist gefallen.')); blatt(d); }

  // ---- Lager: Kopf mit Nacht, Mauern, Vorräten; Fuß mit Haupttaste und Reitern ----
  function lager(L) {
    if (L.wahl < 0 && !U.hindernis({ ...L, wahl: 0 })) { const w = U.offeneWege(L); if (w.length === 1 && w[0].art !== 'ruhe' && U.waehleWeg(L, w[0].k)) ctx.save(); }   // nur ein Weg: er ist gewählt
    const S = U.lagerStand(L), nach = { links: 'Links', berg: 'Bergfried', rechts: 'Rechts' };
    kopfZeile(`Nacht ${S.nacht}${S.naechte ? `<small> von ${S.naechte}</small>` : ''}`, `${S.abschnittName}${S.tag ? ', Tagesbelagerung' : S.grad ? `, Grad ${S.grad}` : ''}`, () => { tag = ''; geh('aufbruch'); }, `<div class="blVorrat" aria-label="${S.vorraete} Vorräte">${ico('vorrat')}<b>${S.vorraete}</b><small>Vorräte</small></div>`);
    const m = el('div', 'blMauern'); for (const id of ['links', 'berg', 'rechts']) { const q = S.mauern.find(x => x.id === id), t = q.hp / q.max, b = taste(`press${q.hp <= 0 ? ' tot' : t < 0.35 ? ' schwach' : ''}`, `<span>${nach[id]}<b>${q.hp > 0 ? pz(t) : 'Schutt'}</b></span>${balken(t)}`, () => { stelle = id; geh('stellung'); }); b.setAttribute('aria-label', `${q.name}: ${q.hp > 0 ? `${fmt(q.hp)} von ${fmt(q.max)} Leben` : 'Schutt'}`); m.append(b); } kopf.append(m);
    ({ wege, stellung, getreue, deck, beute, wahl })[sicht](L, S);
    // Haupttaste: was als Nächstes zu tun ist
    const ruht = ruheBlick(S), w = S.wege.find(q => q.k === S.wahl), stand = sicht === 'beute' || sicht === 'wahl' ? null : S.beute ? ['Beute wählen', '', () => geh('beute')] : S.kandidaten ? ['Wer bleibt bei dir?', '', () => geh('wahl')] : ruht ? ['Die Nacht ruhen', 'Kein Kampf, keine Beute', () => ruhen(L, ruht)] : w ? ['Die Nacht erwarten', `${w.boss ? w.name : w.artName}${w.wetter ? ` bei ${w.wetter.name}` : ''}`, () => ctx.askHelp(() => ctx.start({ mode: 'ansturm', lauf: L }))] : null;
    if (stand) fuss.append(taste('btn primary blHaupt', `${stand[0]}${stand[1] ? `<small>${stand[1]}</small>` : ''}`, stand[2])); else if (sicht !== 'beute' && sicht !== 'wahl') fuss.append(taste('btn off blHaupt', 'Wähl erst einen Weg', () => { if (sicht === 'wege') { leib.scrollTop = 0; const k = leib.querySelector('.blKarte'); k.classList.remove('bump'); void k.offsetWidth; k.classList.add('bump'); } else geh('wege'); }));
    const nav = el('nav', 'blNav'); nav.setAttribute('aria-label', 'Lager'); for (const [id, z, name] of REITER) { const b = el('button', sicht === id ? 'on' : '', `${ico(z)}<small>${name}</small>`); b.addEventListener('click', () => { sfx('tab'); geh(id); }); nav.append(b); } fuss.append(nav);
  }

  // ---- Wege: Karte des Abschnitts und Spähbericht ----
  const X = [12.5, 37.5, 62.5, 87], heute = S => S.karte.naechte.findIndex(q => q.some(x => x.heute));
  const ruheBlick = S => { if (!blick || blick[0] !== heute(S)) return null; const q = S.karte.naechte[blick[0]][blick[1]]; return q && q.waehlbar && q.art === 'ruhe' ? q : null; };
  function wege(L, S) {
    const N = S.karte.naechte, o = Math.max(0, heute(S)), breit = Math.max(...N.map(q => q.length)), allein = N.length === 1, hoch = allein ? 142 : breit * 68 + 40;
    if (!blick && S.wahl >= 0) blick = [o, S.wahl];
    const y = (i, k) => allein ? 78 : 40 + (breit * 68 - N[i].length * 68) / 2 + k * 68 + 24, x = i => (allein ? 50 : X[i]);
    // Was von hier aus noch zu erreichen ist (vom gewählten Weg an)
    const nah = N.map(() => new Set()); for (const q of N[o]) if (S.wahl >= 0 ? q.k === S.wahl : blick && blick[0] === o && N[o][blick[1]].waehlbar ? q.k === blick[1] : q.waehlbar) nah[o].add(q.k); for (let i = o; i + 1 < N.length; i++) for (const k of nah[i]) for (const z of N[i][k].zu) nah[i + 1].add(z);
    const linien = N.flatMap((q, i) => (i + 1 < N.length ? q.flatMap(a => a.zu.map(z => `<path class="${a.gegangen && i + 1 < o && N[i + 1][z].gegangen ? 'da' : i === o - 1 && a.gegangen ? (nah[o].has(z) ? 'nah' : '') : i < o ? 'alt' : nah[i].has(a.k) ? 'nah' : ''}" d="M${x(i)} ${y(i, a.k)}L${x(i + 1)} ${y(i + 1, z)}"/>`)) : [])).join('');
    const k = el('section', 'papier blKarte', `<svg viewBox="0 0 100 ${hoch}" preserveAspectRatio="none" aria-hidden="true">${linien}</svg>`); k.style.height = `${hoch}px`;
    N.forEach((q, i) => { k.append(Object.assign(el('b', `blTagNr${i === o ? ' jetzt' : ''}`, `Nacht ${S.karte.erste + i}`), { style: `left:${x(i)}%` }));
      for (const a of q) {
        const boss = a.art === 'belagerer', b = el('button', `blOrt${boss ? ' boss' : ''}${a.gegangen ? ' da' : i < o ? ' alt' : i === o ? (a.waehlbar ? ' offen' : ' zu') : nah[i].has(a.k) ? '' : ' fern'}${i === o && S.wahl === a.k || i === o && ruheBlick(S) === a ? ' jetzt' : ''}${blick && blick[0] === i && blick[1] === a.k ? ' blick' : ''}`, `<i class="marke">${boss ? '' : ico(a.gegangen ? 'haken' : WEG[a.art][0])}</i>${boss ? bildnis(U.BELAGERER[a.boss].unit, 'feind') : ''}${a.wetter ? `<span class="wtr">${ico(a.wetter)}</span>` : ''}<small>${boss ? U.BELAGERER[a.boss].titel : WEG[a.art][1]}</small>`);
        b.style.left = `${x(i)}%`; b.style.top = `${y(i, a.k)}px`; b.setAttribute('aria-label', `Nacht ${S.karte.erste + i}: ${boss ? U.BELAGERER[a.boss].name : a.artName}${a.wetter ? `, ${U.WETTER[a.wetter].name}` : ''}`);
        b.addEventListener('click', () => { sfx('click'); waehle(L, S, i, a); }); k.append(b);
      } });
    dazu(hinweis('wege'), k);
    if (blick) spaeher(L, S, blick[0], N[blick[0]][blick[1]], o); else dazu(el('p', 'blVolk', `<b>${S.karte.volkName}</b> ${S.karte.volkText} In Nacht ${S.karte.erste + N.length - 1} kommt ${imSatz(S.karte.belagerer.name)}.`));
    if (!blick && S.wege.length > 1) { const l = el('div', 'blHeute'); for (const w of S.wege) l.append(taste('press', `${ico(WEG[w.art][0])}<span><b>${w.name}${w.wetter ? ico(w.wetter.id) : ''}</b><small>${w.art === 'ruhe' ? 'Kein Kampf, die Mauern gewinnen ein Viertel zurück' : `${w.herr ? 'Kriegsherr, ' : ''}Stärke ${w.stark}, ${w.lohn.vorraete} Vorräte${w.lohn.mehr ? ` und bis zu ${w.lohn.mehr} mehr` : w.lohn.je ? ` und ${w.lohn.je} je Karren` : ''}`}</small></span>${ico('pfeilR')}`, () => waehle(L, S, o, N[o][w.k]))); dazu(sub(`${gross(['', 'ein', 'zwei', 'drei'][S.wege.length] || String(S.wege.length))} Wege heute`), l); }
  }
  // Ein Ort ist angetippt: ansehen und, wenn er heute erreichbar ist, wählen. Die Ruhige Nacht vergeht erst mit der Haupttaste
  function waehle(L, S, i, a) { blick = [i, a.k]; if (i === heute(S) && a.waehlbar && !S.beute && !S.kandidaten) { if (a.art === 'ruhe') L.wahl = -1; else U.waehleWeg(L, a.k); ctx.save(); } zeig(); }
  const gegner = (unit, name, unter, text) => el('div', 'blGegner', `${bildnis(unit, 'feind')}<span><b>${name}</b><small>${unter}</small>${text ? `<p>${text}</p>` : ''}</span>`);
  const eigenListe = l => el('ul', 'blEigen', l.map(e => `<li><b>${e.name}</b> ${e.text} <em>${punkt(e.rat)}</em></li>`).join(''));
  function spaeher(L, S, i, a, o) {
    const w = i === o ? S.wege.find(q => q.k === a.k) : null, d = el('section', 'blSpaeh'), boss = a.art === 'belagerer', B0 = boss ? U.BELAGERER[a.boss] : null, wt = a.wetter ? U.WETTER[a.wetter] : null;
    if (!boss) d.append(el('h4', '', a.artName));
    if (w && U.abbruchFrei(L) <= 2) d.append(el('p', 'blWarn', 'Diese Nacht wurde schon abgebrochen. Noch einmal, und sie ist verloren.'));
    if (boss) { d.append(gegner(B0.unit, B0.name, `Belagerer in Nacht ${S.karte.erste + i}`, B0.regel), el('p', 'blRat', `${ico('auge')}<span>${B0.rat}</span>`)); if (w && w.boss.eigenschaften.length) d.append(eigenListe(w.boss.eigenschaften)); if (w && w.boss.gestaerkt) d.append(el('p', 'blWarn', 'Die Ruhige Nacht hat ihm Zeit gelassen: ein Fünftel mehr Leben und zähes Blut.')); }
    else d.append(el('p', 'blText', U.ARTEN[a.art].text));
    if (w && w.herr) d.append(gegner(w.herr.unit, w.herr.name, `${U.einheitName(w.herr.unit)}, ${BRUECKE[w.herr.bruecke].replace(/^./, a => a.toLowerCase())}`, ''), eigenListe(w.herr.eigenschaften));
    if (wt) d.append(el('p', 'blWetter', `${ico(a.wetter)}<span><b>${wt.name}.</b> ${wt.text}</span>`));
    if (!w) { if (a.art !== 'ruhe' && !boss) d.append(el('p', 'small dim', i < o ? (a.gegangen ? 'Diese Nacht liegt hinter dir.' : 'Diesen Weg bist du nicht gegangen.') : i === o ? 'Von deinem letzten Lager führt keine Linie hierher.' : 'Welche Verbände dort liegen, sieht der Späher erst am Abend davor.')); return dazu(d); }
    if (w.art !== 'ruhe') {
      d.append(el('div', 'blZahlen', `<span><small>Stärke</small><b>${w.stark}</b></span><span><small>Dienstgrad</small><b>${w.rangName}</b></span><span><small>Volk</small><b>${w.volk === 'orden' ? 'Orden' : w.volkName}</b></span>`));
      if (w.druck > 0) d.append(el('p', 'blWarn', 'Die Steine waren nicht gehalten. Heute kommt ein Fünftel mehr.'));
      const z = el('div', 'blWellen', `<div class="bahnen"><span>Linke Brücke</span><span>Rechte Brücke</span></div>`);
      w.wellen.forEach((q, n) => { const mit = n === Math.min(1, w.wellen.length - 1) ? w.boss || w.herr : null, g = el('div', 'welle', `<h5>${q.name}${mit ? `<em>${mit.name}</em>` : ''}</h5>`); for (const v of q.verbaende) g.append(verbandTafel(v)); z.append(g); }); d.append(z);
    }
    if (w.art !== 'ruhe') d.append(el('ul', 'blLohn', `${w.lohn.vorraete ? `<li>${ico('vorrat')}<span><b>${w.lohn.vorraete} Vorräte.</b> ${w.lohn.text}</span></li>` : `<li>${ico('mond')}<span>${w.lohn.text}</span></li>`}${w.ziel ? `<li>${ico('ziel')}<span><b>${w.ziel.name}.</b> ${punkt(w.ziel.text)}</span><em>${ico('vorrat')}${w.ziel.lohn}</em></li>` : ''}`)); dazu(d);
  }
  const trupp = v => v.trupp.map(q => `${q.n}&nbsp;${U.einheitName(q.unit, q.n)}`).join(', ');
  function verbandTafel(v) { const b = taste(`blVerband b${v.bruecke} press`, `${bildnis(v.trupp[0].unit)}<span><b>${v.name}</b><small>${trupp(v)}</small>${v.bruecke > 1 ? `<small class="wo">${BRUECKE[v.bruecke]}</small>` : ''}</span>`, () => verbandBlatt(v)); b.setAttribute('aria-label', `${v.name}: ${trupp(v).replace(/&nbsp;/g, ' ')}, ${BRUECKE[v.bruecke]}`); return b; }
  function verbandBlatt(v) {
    const d = el('div', 'blVerbandBlatt'); d.append(ctx.kopf(v.name, zuBlatt), el('p', '', v.text));
    for (const q of v.trupp) { const wf = waffeVon(q.unit), r = ruestungVon(q.unit), gut = Object.keys(WAFFEN).find(k => WAFFEN[k].gut.includes(r)), schlecht = Object.keys(WAFFEN).find(k => WAFFEN[k].schlecht.includes(r)); d.append(el('div', 'blEinheit', `${bildnis(q.unit, 'feind')}<span><b>${q.n} ${U.einheitName(q.unit, q.n)}</b><small>${wf ? `${ico(wf)}${WAFFEN[wf].name}` : ''}${r ? `${ico(r)}${RUESTUNGEN[r].name}` : ''}${UNITS[q.unit].air ? `${ico('weite')}Fliegt` : ''}</small>${gut ? `<small>${WAFFEN[gut].name} trifft härter${schlecht ? `, ${WAFFEN[schlecht].name} schwächer` : ''}.</small>` : ''}</span>`)); }
    blatt(d);
  }
  function ruhen(L, q) { const b = tu(() => U.waehleWeg(L, q.k)); if (b && b !== true) { bericht = { b, buch: buche(L) }; ctx.save(); geh('bericht'); } }

  // ---- Stellung: Lageskizze der eigenen Hälfte, darunter Mauern, Ausbau und Bauten ----
  const SKIZZE = `<svg viewBox="0 0 360 250" preserveAspectRatio="none" aria-hidden="true"><path class="wald" d="M0 0h360v9l-9 5-12-6-10 8-14-7-11 6-13-8-12 7-14-6-11 8-13-7-15 6-10-7-14 8-13-7-12 6-14-7-11 7-13-6-14 7-12-8-13 7-11-6-14 8-12-7-13 6-10-7-14 7-12-6-8 5z"/><path class="fluss" d="M0 25c40-6 80 5 120 0s80-6 120 0 80 5 120-1v26c-40 6-80-4-120 1s-80 5-120-1-80-5-120 1z"/><path class="welle" d="M8 34c14-4 24 4 38 0M150 32c14-4 26 4 40 0M196 43c14-4 26 4 40 0M318 38c12-4 20 3 34 0M104 43c12-4 20 3 32 0"/><path class="steg" d="M52 21h36v32H52zM272 21h36v32h-36z"/><path class="planke" d="M59 21v32M66 21v32M73 21v32M80 21v32M279 21v32M286 21v32M293 21v32M300 21v32"/><path class="pfad" d="M70 56c-2 40 2 70 0 100 4 40 60 50 92 58M290 56c2 40-2 70 0 100-4 40-60 50-92 58"/><path class="busch" d="M6 236c6-10 12-10 16 0M20 242c6-12 14-12 20 0M326 240c6-12 14-12 20 0M342 230c5-9 10-9 14 0M172 130c4-8 10-8 14 0M160 138c5-9 11-9 16 0"/></svg>`;
  const ORT = { berg: [50, 82], links: [19.500, 66], rechts: [80.500, 66], p0: [19.500, 38], p1: [80.500, 38], p2: [38, 52], p3: [62, 52] };
  function stellung(L, S) {
    const k = el('section', 'papier blSkizze', SKIZZE); for (const x of [5, 95]) k.append(Object.assign(el('span', 'blStein', ico('furtstein')), { style: `left:${x}%` }));
    const setze = (id, cls, html, name, teil) => { const b = taste(`blPunkt ${cls}${stelle === id ? ' an' : ''}`, `${html}${teil == null ? '' : balken(teil)}`, () => { stelle = id; zeig(); const w = leib.querySelector('.blWerk'); leib.scrollTo({ top: Math.max(leib.scrollTop, Math.min(w.offsetTop + w.offsetHeight - leib.clientHeight + 10, w.offsetTop - leib.clientHeight * 0.38)), behavior: 'smooth' }); }); b.style.left = `${ORT[id][0]}%`; b.style.top = `${ORT[id][1]}%`; b.setAttribute('aria-label', name); k.append(b); };
    for (const m of S.mauern) setze(m.id, `turm${m.id === 'berg' ? ' berg' : ''}${m.hp <= 0 ? ' schutt' : m.hp / m.max < 0.35 ? ' schwach' : ''}`, `${ico(m.hp > 0 ? 'turm' : 'stein')}${m.zweig ? `<em>${ico(ZWEIG[m.zweig.id])}</em>` : ''}`, m.name, m.hp > 0 ? m.hp / m.max : null);
    for (const q of S.plaetze) setze(`p${q.i}`, q.bau ? 'bau' : 'leer', q.bau ? ico(q.bau.art) : '<i>+</i>', `${q.name}: ${q.bau ? q.bau.name : 'frei'}`, q.bau ? q.bau.hp : null);
    // Getreue, wo sie stehen
    const an = { links: 0, rechts: 0, berg: 0 }; for (const t of S.getreue) if (t.platz !== 'ruht') { const n = an[t.platz]++, b = taste('blWache', bildnis(t.typ), () => geh('getreue')); b.setAttribute('aria-label', `${t.name} steht hier`); b.style.left = t.platz === 'berg' ? `${66 + n * 12}%` : t.platz === 'links' ? 'max(23px, 5.5%)' : 'min(100% - 23px, 94.5%)'; b.style.top = t.platz === 'berg' ? '86%' : `${36 + n * 17}%`; k.append(b); }
    dazu(hinweis('stellung'), k);
    const w = el('section', 'blWerk'), W = id => S.waren.find(q => q.id === id), kauf = (q, z) => ware(q, z, () => tu(() => U.kaufe(L, q.id), 'upgrade'));
    if (stelle[0] !== 'p') {
      const m = S.mauern.find(q => q.id === stelle), wo = stelle === 'berg' ? 'berg' : 'wehr'; w.append(el('header', '', `<h4>${m.name}</h4><p>${m.hp > 0 ? `${fmt(m.hp)} von ${fmt(m.max)} Leben` : 'Liegt in Schutt'}</p>`));
      if (m.hp <= 0) w.append(kauf({ ...W(`turm:${m.id}`), name: 'Neu errichten' }, 'turm')); else if (m.hp < m.max) w.append(kauf({ ...W(`flicken:${m.id}`), name: 'Flicken' }, 'wucht')); else w.append(el('p', 'blText', 'Kein Stein fehlt.'));
      if (m.zweig) w.append(el('p', 'blHat', `${ico(ZWEIG[m.zweig.id])}<span><b>${m.zweig.name}</b> ${U.ZWEIGE[m.zweig.id].text}${m.zweig.stufe > 1 ? ` ${U.ZWEIGE[m.zweig.id].stufe2}` : ''}</span>`));
      const zw = Object.keys(U.ZWEIGE).filter(z => U.ZWEIGE[z].wo === wo).map(z => W(`zweig:${m.id}:${z}`)).filter(Boolean); if (zw.length && m.hp > 0) { if (!m.zweig) w.append(el('p', 'blEntweder', 'Ausbau: eines von beiden, das andere ist damit vertan.')); for (const q of zw) { const z = q.id.split(':')[2]; w.append(kauf({ ...q, name: m.zweig ? 'Zweite Stufe' : q.name, text: m.zweig ? U.ZWEIGE[z].stufe2 : U.ZWEIGE[z].text }, ZWEIG[z])); } }
    } else {
      const i = Number(stelle[1]), P0 = S.plaetze[i]; w.append(el('header', '', `<h4>${P0.bau ? P0.bau.name : `Bauplatz ${P0.name[0].toLowerCase()}${P0.name.slice(1)}`}</h4><p>${P0.bau ? `${P0.name}, ${P0.bau.hp >= 1 ? 'unbeschädigt' : pz(P0.bau.hp)}` : 'Was hier steht, bleibt, bis es fällt.'}</p>`));
      if (P0.bau) { const q = W(`bessern:${i}`); w.append(el('p', 'blText', P0.bau.text)); if (q) w.append(kauf({ ...q, text: 'Danach steht der Bau wieder heil.' }, 'wucht')); const v = sicher('btn', 'Abreißen', 'Wirklich abreißen?', () => tu(() => U.verkaufe(L, i), 'coin')), r = el('div', 'blWare', `${ico('vorrat')}<span><b>Abreißen</b><small>Bringt ${P0.bau.verkauf} Vorräte zurück.</small></span>`); r.append(v); w.append(r); }
      else for (const [art, b] of Object.entries(U.BAUTEN)) { const q = W(`bau:${art}`); w.append(ware({ ...q, grund: S.vorraete < q.preis ? 'Zu wenig Vorräte' : '', moeglich: S.vorraete >= q.preis }, art, () => tu(() => U.baue(L, art, i), 'deploy_bau'))); void b; }
    }
    dazu(w);
  }
  // Eine Zeile Handwerk: Zeichen, Name, Wirkung, Preis
  function ware(q, z, fn) { const d = el('div', `blWare${q.moeglich ? '' : ' zu'}`, `${ico(z)}<span><b>${q.name}</b><small>${q.text}</small></span>`); d.append(preis(q, fn)); return d; }
  function preis(q, fn, wort = '') { if (!q.moeglich && q.grund && q.grund !== 'Zu wenig Vorräte') return el('em', 'blGrund', q.grund); const b = taste('btn blPreis', `${wort}${ico('vorrat')}${q.preis}`, fn); if (!q.moeglich) { b.classList.add('off'); b.setAttribute('aria-disabled', 'true'); } b.setAttribute('aria-label', `${q.name || wort} für ${q.preis} Vorräte${q.moeglich ? '' : ', zu wenig Vorräte'}`); if (!q.moeglich) { const c = b.cloneNode(true); c.addEventListener('click', () => { sfx('error'); melde(`Dafür fehlen dir ${q.preis - lauf().vorraete} Vorräte.`, 1800); }); return c; } return b; }

  // ---- Getreue und Gefallenentafel ----
  const leben = t => `<span class="blHp">${balken(t.hp, t.hp < 0.4 ? 'rot' : '')}<i>${pz(t.hp)}</i></span>`;
  const dienst = t => `${t.einheit}, ${t.rangName}${t.siege ? `, ${t.siege} bezwungen` : ''}`;
  function getreue(L, S) {
    dazu(hinweis('getreue'));
    for (const t of S.getreue) {
      const d = el('section', 'blTreu', `${bildnis(t.typ, 'hoch')}<div><h4>${esc(t.name)}</h4><p>${dienst(t)}</p>${leben(t)}${merkmale(t.merkmale)}</div>`), seg = el('div', 'seg small'), q = S.waren.find(x => x.id === `heile:${t.nr}`), z = el('div', 'blTreuFuss');
      seg.setAttribute('role', 'group'); seg.setAttribute('aria-label', `Platz von ${t.name}`); for (const [id, name] of PLATZ) seg.append(taste(t.platz === id ? 'on' : '', name, () => tu(() => U.getreueSetzen(L, t.nr, id))));
      if (t.hp < 1) z.append(preis({ ...q, name: `${t.name} versorgen` }, () => tu(() => U.kaufe(L, q.id), 'heilquell'), 'Versorgen')); z.append(sicher('btn', 'Entlassen', 'Wirklich?', () => tu(() => U.entlasseGetreuen(L, t.nr)))); d.append(seg, z); dazu(d);
    }
    const frei = S.getreueMax - S.getreue.length; if (S.getreue.some(t => t.hp < 1)) dazu(el('p', 'small dim blNeben', 'Versorgen heilt die Hälfte. Wer eine Nacht ruht, kämpft nicht und ist danach gesund.'));
    if (frei > 0) dazu(el('p', 'blFrei', S.getreue.length ? `Platz für ${frei === 1 ? 'einen weiteren' : `${zahlwort(frei)} weitere`}.` : `Noch steht niemand fest bei dir. Bis zu ${zahlwort(S.getreueMax)} dürfen es sein.`));
    if (S.gefallene.length) dazu(sub('Gefallenentafel'), el('ul', 'blTafel', [...S.gefallene].reverse().map(gefallen).join('')));
  }

  // ---- Deck und Relikte ----
  function karteMitKraft(c, tag0) { const e = ctx.cardEl(c.id, { tag: tag0, lvl: c.stufe, rune: null, fx: '' }); if (c.kraefte.length) e.append(el('span', 'blKraft', c.kraefte.map(k => `<i class="r${k.rar}"></i>`).join(''))); return e; }
  function deck(L, S) {
    const g = el('div', 'grid blDeck'); for (const c of S.deck) { const e = karteMitKraft(c); e.addEventListener('click', () => { sfx('click'); karteBlatt(L, c.id); }); g.append(e); }
    dazu(hinweis('deck'), sub(`${S.deck.length} Karten`, `${U.DECK_MIN} bis ${U.DECK_MAX} sind erlaubt`), g, sub('Relikte'));
    if (S.relikte.length) { const h = hinweis('relikt'); if (h) dazu(h); for (const r of S.relikte) dazu(reliktZeile(r)); } else dazu(el('p', 'blFrei', 'Noch keines. Kriegsherren und Belagerer tragen welche bei sich.'));
  }
  const reliktZeile = r => el('div', 'blRelikt', `${ico('relikt')}<span><b>${r.name}</b><small>${r.gut}</small><small class="blKehr">${r.schlecht}</small></span>`);
  function karteBlatt(L, id) {
    const S = U.lagerStand(L), c = S.deck.find(q => q.id === id); if (!c) return zuBlatt();
    const d = el('div', 'blKarteBlatt'), sch = S.waren.find(q => q.id === `schule:${id}`), ent = S.waren.find(q => q.id === `entlasse:${id}`), oben = el('div', 'oben'), dann = fn => { if (tu(fn, 'upgrade') !== false) karteBlatt(L, id); }; d.append(ctx.kopf(CARDS[id].name, zuBlatt));
    oben.append(karteMitKraft(c, 'div'), el('div', '', c.kraefte.length ? c.kraefte.map(k => `<p class="blKr r${k.rar}"><b>${k.name}</b> ${gross(k.text)}.</p>`).join('') : '<p class="small">Trägt noch keine Kartenkraft. Zwei haben Platz.</p>')); d.append(oben);
    const zeile = (q, z, name, text, knopf) => { const r = el('div', `blWare${q.moeglich ? '' : ' zu'}`, `${ico(z)}<span><b>${name}</b><small>${text}</small></span>`); r.append(knopf); d.append(r); };
    zeile(sch, 'rang', 'Schulen', sch.text, preis(sch, () => dann(() => U.kaufe(L, sch.id)))); zeile(ent, 'zu', 'Entlassen', 'Verlässt das Deck für immer.', ent.moeglich ? sicher('btn blPreis', `${ico('vorrat')}${ent.preis}`, 'Sicher?', () => dann(() => U.kaufe(L, ent.id))) : preis(ent, () => {})); blatt(d);
  }

  // ---- Beute und neue Getreue: erst ansehen, dann nehmen ----
  const zurWahl = (i, html, cls = '') => { const b = taste(`blWahl press${griff === i ? ' on' : ''} ${cls}`, html, () => { griff = griff === i ? -1 : i; zeig(); }); b.setAttribute('aria-pressed', griff === i); return b; };
  const NICHTS = 99;   // griff: alles liegen lassen, niemanden nehmen
  function beute(L, S) {
    if (!S.beute) return geh(S.kandidaten ? 'wahl' : 'wege');
    const erste = L.nacht === 1 && !L.pfad.length, voll = L.deck.length >= U.DECK_MAX; dazu(el('h2', 'blFrage', erste ? 'Was nimmst du mit?' : 'Die Beute'), hinweis('beute'));
    S.beute.forEach((b, i) => {
      const bild = b.t === 'relikt' || b.t === 'vorrat' ? `<span class="blBildnis blDing">${ico(b.t)}</span>` : b.t === 'getreu' ? bildnis(b.typ, 'hoch') : bildnis('', 'hoch', b.id);
      dazu(zurWahl(i, `${bild}<span><small>${b.art}</small><b>${esc(b.name)}</b><span>${voll && b.t === 'karte' ? `${b.p ? `${b.text} ` : ''}Das Deck ist voll, eine andere Karte muss weichen.` : b.text}</span>${b.kehrseite ? `<span class="blKehr">${b.kehrseite}</span>` : ''}</span>`, b.t === 'kraft' || b.p ? `r${b.rar}` : ''));
    });
    dazu(zurWahl(NICHTS, `<span class="blBildnis blDing">${ico('vorrat')}</span><span><b>Liegen lassen</b><span>Dafür ${U.LIEGEN} Vorräte.</span></span>`, 'still'));
    if (S.deck.length) dazu(sub('Dein Deck'), (() => { const r = el('div', 'hdCards blReihe zehn'); for (const c of S.deck) r.append(karteMitKraft(c, 'span')); return r; })());
    const b = griff === NICHTS ? null : S.beute[griff];
    fuss.append(taste(`btn primary blHaupt${griff < 0 ? ' off' : ''}`, griff < 0 ? 'Wähl ein Stück' : griff === NICHTS ? 'Liegen lassen' : 'Nehmen', () => {
      if (griff < 0) return sfx('error'); if (griff === NICHTS) return nimm(() => U.nimmBeute(L, -1));
      if (b.t === 'karte' && L.deck.length >= U.DECK_MAX) return tausch(L, griff); nimm(() => U.nimmBeute(L, griff));
    }));
  }
  function nimm(fn) { if (fn() === false) { sfx('error'); return melde('Dafür ist kein Platz.', 1800); } sfx('chest'); griff = -1; ctx.save(); const L = lauf(); geh(L.beute ? 'beute' : L.kandidaten ? 'wahl' : 'wege'); }
  function tausch(L, i) {
    const S = U.lagerStand(L), neu = L.beute[i].id, d = el('div', 'blTausch'), g = el('div', 'grid blDeck'); d.append(ctx.kopf('Wer geht?', zuBlatt), el('p', '', `Das Deck ist voll. Für ${CARDS[neu].name} muss eine Karte weichen, mit allem, was sie gelernt hat.`));
    const taste0 = tauschTaste('Wähl eine Karte', id => nimm(() => U.nimmBeute(L, i, id)));
    for (const c of S.deck) { const e = karteMitKraft(c), geht = heroCount([...L.deck.filter(k => k !== c.id), neu]) <= MAX_HEROES; if (!geht) e.classList.add('zu'); e.addEventListener('click', () => { if (!geht) return sfx('error'); taste0.waehl(g, e, c.id, `${CARDS[c.id].name} fortschicken`); }); g.append(e); } d.append(g, taste0.reihe); blatt(d);
  }
  // Wer weicht, kommt nicht wieder: erst antippen, dann mit der Taste darunter bestätigen
  function tauschTaste(leer, tun) {
    let id = null; const b = taste('btn off', leer, () => { if (id == null) return sfx('error'); zuBlatt(); tun(id); }), reihe = el('div', 'btns one fzFuss'); reihe.append(b);
    return { reihe, waehl(liste, e, neu, wort) { sfx('click'); id = neu; for (const q of liste.querySelectorAll('.on')) q.classList.remove('on'); e.classList.add('on'); b.className = 'btn primary'; b.textContent = wort; } };
  }
  const treuText = (t, neu) => `${bildnis(t.typ, 'hoch')}<span><small>${t.rekrut ? 'Rekrut aus dem Flüchtlingszug' : neu ? 'Hat sich hervorgetan' : ''}</small><b>${esc(t.name)}</b><span>${dienst(t)}</span>${leben(t)}${merkmale(t.merkmale)}</span>`;
  function wahl(L, S) {
    if (!S.kandidaten) return geh(S.beute ? 'beute' : 'wege');
    const voll = S.getreue.length >= S.getreueMax; dazu(el('h2', 'blFrage', 'Wer bleibt bei dir?'), hinweis('wahl'));
    S.kandidaten.forEach((k, i) => dazu(zurWahl(i, treuText(k, true)))); dazu(zurWahl(NICHTS, `<span class="blBildnis blDing">${ico('zu')}</span><span><b>Niemand</b><span>${S.getreue.length ? 'Es bleibt, wer da ist.' : 'Du gehst ohne Getreue in die Nacht.'}</span></span>`, 'still'));
    if (S.getreue.length) dazu(sub('Bei dir stehen', `${S.getreue.length} von ${S.getreueMax}`), el('ul', 'blTafel hell', S.getreue.map(t => `<li>${bildnis(t.typ)}<span><b>${esc(t.name)}</b><small>${dienst(t)}, ${pz(t.hp)} Leben</small></span></li>`).join('')));
    fuss.append(taste(`btn primary blHaupt${griff < 0 ? ' off' : ''}`, griff < 0 ? 'Triff eine Wahl' : griff === NICHTS ? 'Niemanden aufnehmen' : `${esc(S.kandidaten[griff].name)} aufnehmen`, () => {
      if (griff < 0) return sfx('error'); if (griff === NICHTS) return nimm(() => U.nimmGetreuen(L, -1)); if (!voll) return nimm(() => U.nimmGetreuen(L, griff));
      const g = griff, d = el('div', 'blTausch'), taste0 = tauschTaste('Wähl, wer geht', nr => nimm(() => U.nimmGetreuen(L, g, nr))); d.append(ctx.kopf('Wer geht dafür?', zuBlatt), el('p', '', `Mehr als ${zahlwort(S.getreueMax)} kannst du nicht versorgen. Wer geht, kommt nicht wieder.`));
      for (const t of S.getreue) { const b = el('button', 'blWahl press', treuText(t)); b.addEventListener('click', () => taste0.waehl(d, b, t.nr, `${t.name} geht für ${S.kandidaten[g].name}`)); d.append(b); } d.append(taste0.reihe); blatt(d);
    }));
  }

  // ---- Morgenbericht ----
  // b = Bericht aus ueberleben.js (null: abgebrochen), buch = Verbuchung, res = applyResult
  function morgen(L, b, buch, res) { tag = L.tag; if (!b) return sheet(); bericht = { b, buch, res }; geh('bericht'); }
  function morgenblatt(L) {
    const { b, buch, res } = bericht || {}; if (!b) return sheet();
    const zeile = (cls, z, html, rechts = '') => el('li', cls, `${z}<span>${html}</span>${rechts ? `<em>${rechts}</em>` : ''}`), liste = (titel, l) => { if (!l.length) return; const u = el('ul', 'blBericht'); u.append(...l); dazu(sub(titel), u); };
    kopfZeile(b.art === 'ruhe' ? 'Eine stille Nacht' : b.sieg ? `Nacht ${b.nacht} gehalten` : `Nacht ${b.nacht} verloren`, b.art === 'ruhe' ? 'Die Mauern sind geflickt, die Leute haben geschlafen.' : `${b.name}. ${b.dauer} Sekunden, ${b.besiegt === 1 ? 'ein Feind' : `${b.besiegt} Feinde`} besiegt.`);
    for (const t of b.notiz) if (b.art !== 'ruhe') dazu(el('p', 'blWarn', t));
    // Mauern: das Verlorene bleibt als roter Rest stehen
    const m = Object.keys(U.MAUERN).filter(id => b.mauer.vor[id] > 0 || b.mauer.nach[id] > 0), hart = m.filter(id => b.mauer.vor[id] !== b.mauer.nach[id]);
    if (hart.length) liste('Mauern', hart.map(id => { const max = U.mauerMax(L, id), v = b.mauer.vor[id], n = b.mauer.nach[id]; return zeile('mauer', ico(n > 0 ? 'turm' : 'stein'), `<b>${U.MAUERN[id]}</b>${balken(n / max, n > v ? 'gut' : '', v / max)}`, n <= 0 ? 'Gefallen' : n < v ? `−${fmt(v - n)}` : `+${fmt(n - v)}`); })); else if (b.sieg && b.art !== 'ruhe') dazu(el('p', 'blGut', 'Kein Stein hat sich gelöst.'));
    // Leute
    const leute = [...b.gefallen.map(f => zeile('tot', bildnis(f.typ, 'tot'), `<b>${esc(f.name)} ist gefallen</b><small>${[f.von ? `Gegner: ${esc(f.von)}` : U.einheitName(f.typ), f.siege ? `Vorher ${f.siege} bezwungen` : ''].filter(Boolean).join('. ')}</small>`)),
      ...b.befoerdert.map(q => { const t = L.getreue.find(x => x.nr === q.nr); return zeile('auf', t ? bildnis(t.typ) : ico('rang'), `<b>${esc(q.name)} ist jetzt ${q.rangName}</b><small>Schlägt härter und hält mehr aus.</small>`, ico('rang')); }),
      ...b.merkmale.map(q => { const t = L.getreue.find(x => x.nr === q.nr), M = U.MERKMALE[q.mk]; return zeile(M.gut ? 'auf' : 'narbe', t ? bildnis(t.typ) : ico('auge'), `<b>${esc(q.name)}: ${M.name}</b><small>${gross(M.text)}.</small>`); }),
      ...(b.art === 'ruhe' ? b.geheilt.map(q => { const t = L.getreue.find(x => x.nr === q.nr); return zeile('auf', t ? bildnis(t.typ) : ico('leben'), `<b>${esc(q.name)} ist wieder gesund</b>`); }) : [])]; liste('Deine Getreuen', leute);
    liste('Bauten', b.bauten.map(q => zeile(q.weg ? 'tot' : 'narbe', ico(q.art), `<b>${q.name}</b><small>${U.PLAETZE[q.platz].name}</small>`, q.weg ? 'Zerstört' : `noch ${pz(q.hp)}`)));
    // Lohn
    if (b.ziel) liste('Zusatzziel', [zeile(b.ziel.ok ? 'auf' : 'aus', ico(b.ziel.ok ? 'haken' : 'zu'), `<b>${b.ziel.name}</b><small>${punkt(b.ziel.text)}</small>`, b.ziel.ok ? '' : 'Verfehlt')]);
    if (b.sieg && b.lohn.length) { liste('Vorräte', b.lohn.map(q => zeile('', ico('vorrat'), q.text, `${q.n > 0 ? '+' : '−'}${Math.abs(q.n)}`))); dazu(el('p', 'blSumme', `${ico('vorrat')}Im Lager liegen jetzt <b>${b.vorraete}</b>`)); }
    nachricht(buch, res);
    fuss.append(taste('btn primary blHaupt', L.phase === 'ende' ? 'Weiter' : 'Ins Lager', () => sheet()));
  }
  function nachricht(buch, res) {
    if (buch && buch.neuerGrad) dazu(el('p', 'blNeu', `${ico('rang')}<span><b>Belagerungsgrad ${buch.neuerGrad} ist offen.</b> ${U.GRADE[buch.neuerGrad].text}</span>`));
    if (buch && buch.meilen.length) dazu(el('p', 'blNeu', `${ico('truhe')}<span><b>${buch.meilen.length > 1 ? 'Meilensteine erreicht.' : 'Meilenstein erreicht.'}</b> Die Belohnung wartet auf der ersten Seite der Belagerung.</span>`));
    if (res && res.lucky) dazu(el('p', 'blNeu', `${ico('truhe')}<span><b>Tagessieg.</b> Eine Schicksalstruhe ist geöffnet, der Inhalt liegt in deiner Sammlung.</span>`));
  }

  // ---- Ende eines Laufs ----
  function schluss(L) {
    if (!L) return geh('aufbruch'); const S = U.lagerStand(L), buch = bericht && bericht.buch, n = L.nacht - 1, s = L.stat, sieg = L.gewonnen;
    kopfZeile(sieg && !L.endlos ? 'Der Morgen kommt' : sieg && L.ende === 'sieg' ? 'Genug gewacht' : L.ende === 'aufgegeben' ? 'Abgezogen' : L.ende === 'verlassen' ? 'Verlassen' : 'Der Bergfried ist gefallen', `${n === 1 ? 'Eine Nacht' : `${n || 'Keine'} ${n ? 'Nächte' : 'Nacht'}`} gehalten, ${L.tag ? 'Tagesbelagerung' : `Grad ${L.grad}`}${L.endlos ? '. Der Sieg bleibt dir' : ''}`);
    seite.classList.toggle('sieg', sieg);
    dazu(el('div', 'blPunkte', `<b>${fmt(S.punkte)}</b><span>${buch && buch.rekordPunkte ? 'Punkte, dein bestes Ergebnis' : buch && buch.platz ? `Punkte, Platz ${buch.platz} deiner Läufe` : 'Punkte'}</span>`));
    if (buch && buch.rekordNacht && !sieg) dazu(el('p', 'blGut', 'Weiter bist du noch nie gekommen.')); nachricht(buch);
    dazu(el('dl', 'blBilanz', [['Feinde besiegt', s.besiegt], ['Eigene Verluste', s.eigene], ['Kriegsherren', s.herren], ['Belagerer', s.belagerer], ['Zusatzziele', s.ziele], ['Türme verloren', s.tuerme]].map(([a, v]) => `<div><dt>${a}</dt><dd>${fmt(v)}</dd></div>`).join('')));
    dazu(sub('Gefallenentafel'), S.gefallene.length ? el('ul', 'blTafel', S.gefallene.map(gefallen).join('')) : el('p', 'blFrei', 'Kein Getreuer ist gefallen.'));
    if (S.getreue.length) dazu(sub(sieg ? 'Wer den Morgen sah' : 'Wer noch stand'), el('ul', 'blTafel hell', S.getreue.map(t => `<li>${bildnis(t.typ)}<span><b>${esc(t.name)}</b><small>${dienst(t)}</small></span></li>`).join('')));
    if (sieg && L.ende === 'sieg' && !L.tag && !L.endlos) { dazu(el('p', 'small dim blNeben', 'Du kannst weiter ausharren. Die Nächte werden schwerer, gezählt wird nur noch für die Bestenliste.')); fuss.append(taste('btn blNebenTaste', 'Weiter ausharren', () => { if (!U.ausharren(L)) return; bericht = null; ctx.save(); sfx('horn'); sheet(); })); }
    fuss.append(taste('btn primary blHaupt', 'Abschließen', () => { U.schliesse(p(), L); bericht = null; tag = ''; ctx.save(); geh('aufbruch'); }));
  }

  // ---- Im Kampf: Welle, Wetter, Ziel. Name und Leben des Belagerers zeigt die Auftragszeile (feldzug-ui.js) aus regie.stand ----
  const hud = $('#battle'), nW = $('#nWelle'), nK = nW.firstElementChild, nN = nW.lastElementChild, nR = $('#nWetter'), nZ = $('#nZiel'); let altHud = '', altZiel = '', zielAlt = 0, takt = 0, aus = false;
  function start(g) {
    seite.hidden = true; frisch.clear(); bericht = null; altHud = altZiel = ''; zielAlt = 0; takt = 0; aus = false; const an = !!B.nacht; hud.classList.toggle('nacht', an); nW.hidden = !an; nR.hidden = !an || !g.wetter; nZ.hidden = true;
    if (an && g.wetter) nR.innerHTML = `<small>${U.WETTER[g.wetter].name}</small>${ico(g.wetter)}`;
  }
  function update(g) {
    if (!B.nacht || !g.regie || ++takt % 6) return; if (!g.over && U.nachtLaeuft(B.nacht, g.time)) ctx.save(); if (g.over) { if (!aus && !B.gaveUp) ctx.banner(g.winner === 0 ? 'Der Morgen graut' : 'Der Bergfried ist gefallen', g.winner === 0 ? 'gut' : 'boese'); aus = true; nZ.hidden = true; return; }
    const s = g.regie.stand(g), bald = s.welle < s.von && s.naechste < 9.5 && s.naechste > 0 ? Math.ceil(s.naechste) : 0, name = ['Vorhut', 'Hauptmacht', 'Sturm', 'Nachzug'];
    const h = `${s.welle}|${bald}`; if (h !== altHud) { altHud = h; nK.innerHTML = Array.from({ length: s.von }, (_, i) => `<i class="${i < s.welle ? 'on' : ''}${i === s.welle - 1 ? ' jetzt' : ''}"></i>`).join(''); nN.textContent = bald ? `${name[s.welle]} in ${bald} s` : s.welle ? s.name : 'Stille'; nW.setAttribute('aria-label', `Welle ${s.welle} von ${s.von}`); }
    const A = $('#auftrag'); A.classList.toggle('eis', !!s.eis); A.classList.toggle('stumm', !s.boss && s.steine == null && !s.lager);   // ohne Belagerer, Steine oder Lager genügen Uhr und Wellenkerben
    const q = s.ziel, st = q ? q.stand : null, kar = s.karren != null ? `${s.karren} von 3 Karren` : '', z = `${kar}|${q ? `${q.name}|${st[0]}|${st[1]}` : ''}`;
    if (z !== altZiel) { altZiel = z; nZ.hidden = !z || z === '|'; nZ.innerHTML = `${kar ? `<span class="${s.karren ? '' : 'aus'}">${ico('karren')}${kar}</span>` : ''}${q ? `<span class="${st[1] < 0 ? 'aus' : st[1] > 0 ? 'gut' : ''}">${ico(st[1] < 0 ? 'zu' : st[1] > 0 ? 'haken' : 'ziel')}${st[1] < 0 ? q.name : st[0] ? `${q.name}, ${st[0]}` : kar || q.text.length > 38 ? q.name : q.text}</span>` : ''}`; }
    if (q && st[1] < 0 && !zielAlt) { zielAlt = 1; ctx.toast(`Zusatzziel verfehlt: ${q.name}`, 1800); }
    if (g.time > 6.5 && !p().surv.tipps.includes('linie') && g.linie) { p().surv.tipps.push('linie'); ctx.toast(HINWEIS.linie, 5200); }
  }
  // Ladebildschirm: was der Kriegsherr kann (sonst der Satz aus ueberleben.js) · Kampfbeginn: ein kurzer Satz, wo der Auftrag vom Gewohnten abweicht
  const jetzt = () => U.wegeHeute(B.nacht)[B.nacht.wahl], eigen = w => w.herr.eig.map(e => `${U.EIGENSCHAFTEN[e].name}: ${U.EIGENSCHAFTEN[e].text}`).join(' ');
  const satz = () => (jetzt().herr ? eigen(jetzt()) : '');
  const kurz = () => ({ fluechtlinge: 'Bring die drei Karren bis zum Morgen.', steinwacht: `Halt die Furtsteine, zusammen ${U.STEINWACHT_ZIEL} Sekunden.`, gegenstoss: 'Reiß drüben ihr Lager nieder.' }[jetzt().art] || '');
  // Was im Pausenblatt steht: Regel des Gegners, Wetter, Zusatzziel
  function pause(g) {
    const L = B.nacht, s = g.regie.stand(g), w = U.wegeHeute(L)[L.wahl], l = []; if (w.boss) l.push(['knochen', U.BELAGERER[w.boss].name, U.BELAGERER[w.boss].regel]); else l.push([WEG[w.art][0], w.herr ? w.herr.name : U.ARTEN[w.art].name, w.herr ? eigen(w) : U.ARTEN[w.art].text]);
    if (g.wetter) l.push([g.wetter, U.WETTER[g.wetter].name, U.WETTER[g.wetter].text]); if (s.ziel) l.push([s.ziel.stand[1] < 0 ? 'zu' : 'ziel', s.ziel.name, `${punkt(s.ziel.text)}${s.ziel.stand[1] < 0 ? ' Verfehlt.' : s.ziel.stand[0] ? ` Bisher ${s.ziel.stand[0]}.` : ''}`]);
    return el('ul', 'blPause', l.map(([z, a, t]) => `<li>${ico(z)}<span><b>${a}.</b> ${punkt(t)}</span></li>`).join(''));
  }
  function onEvent(ev) {
    if (!B.nacht) return false;
    if (ev.t === 'wave') { sfx(ev.boss ? 'horn' : 'wake'); ctx.banner(ev.name, 'boese'); if (ev.boss) { const w = jetzt(); ctx.toast(w.boss ? U.BELAGERER[w.boss].regel : w.herr.eig.map(e => U.EIGENSCHAFTEN[e].name).join(', '), 3600); } return true; }
    if (ev.t === 'getreufall') { const t = B.nacht.getreue.find(q => q.nr === ev.nr); sfx('held_tod'); ctx.toast(`${t ? t.name : 'Ein Getreuer'} ist gefallen.`, 2600); return true; }
    if (ev.t === 'glocke') { sfx('horn'); return true; }
    if (ev.t === 'falle') { sfx('heavy'); return true; }
    if (ev.t === 'abzug') { ctx.toast('Der Wehrturm ist gefallen. Die Welle plündert ihn und zieht ab.', 2800); return true; }
    if (ev.t === 'phase') { if (ev.herr) ctx.toast('Der Kriegsherr ist gefallen.', 2200); else if (ev.belagerer) ctx.toast('Der Belagerer ist gefallen. Sein Heer wankt.', 2600); else if (ev.eis) ctx.toast('Sein Eispanzer wächst nach. Wucht und Magie brechen ihn.', 2400); return false; }
    return ev.t === 'poison' || ev.t === 'brand';
  }
  return { sheet, morgen, onEvent, start, update, pause, satz, kurz, open: () => U.wartend(p(), ctx.today()), offen: () => !seite.hidden };
}
