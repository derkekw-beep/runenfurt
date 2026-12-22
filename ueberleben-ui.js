// Belagerung: das Lager zwischen den Nächten, die Anzeige im Kampf und der Bericht am Morgen. Schlichte Fassung: Sie zeigt alles, was
// lagerStand (ueberleben.js) hergibt, und ruft dessen Funktionen. main.js ruft sheet(), start(), onEvent(ev), update(now), morgen(…), stop(), open().
import { CARDS } from './cards.js';
import { FELDHERREN } from './taktik.js';
import { helden } from './feldzug.js';
import * as U from './ueberleben.js';

// ctx: { el, fmt, sfx, banner, toast, openSheet, closeSheet, setDismiss, B, P, profile(), save(), today(), start(opts), mileRow, rewardParts, collected, askHelp(go), back() }
export function createSurvUi(ctx) {
  const { el, fmt, sfx, B, P } = ctx, p = () => ctx.profile(), tag = () => ctx.today();
  let reiter = 'wege', heute = '';   // heute: Datum, wenn die Tagesbelagerung offen ist, sonst der gewöhnliche Lauf
  const taste = (text, fn, { cls = 'btn', zu = false, note = '' } = {}) => { const b = el('button', cls, `${text}${note ? ` <em>${note}</em>` : ''}`); b.disabled = zu; b.addEventListener('click', () => { sfx('click'); fn(b); }); return b; };
  const zeile = (titel, text, ...rechts) => { const d = el('div', 'dailyBox', `<b>${titel}</b>${text ? `<small>${text}</small>` : ''}`); for (const r of rechts) if (r) d.append(r); return d; };
  const tu = fn => { fn(); ctx.save(); sheet(); };
  const zeig = d => { ctx.setDismiss(() => ctx.closeSheet()); ctx.openSheet(d, false); };

  function sheet() {
    const L = U.laufVon(p(), heute);
    if (L && L.phase === 'nacht') { const wie = U.unterbrochen(L); if (wie === 'verloren') { U.buche(p(), L, { wann: Date.now() }); } ctx.save(); ctx.toast(wie === 'verloren' ? 'Zweimal abgebrochen: Diese Nacht gilt als verloren.' : 'Die Nacht beginnt von vorn. Ein zweites Mal geht das nicht.', 3600); }
    if (!L) return aufbruch(); if (L.phase === 'ende') return schluss(L); lager(L);
  }

  // ---- Aufbruch: Grad und Feldherr wählen, Tagesbelagerung, Bestenliste, Meilensteine ----
  function aufbruch() {
    const s = p().surv, offen = U.gradOffen(p()), d = el('div', 'survSheet', '<h3>Belagerung</h3><p class="center small">Zwölf Nächte an der Furt. Mauern, Vorräte und Getreue bleiben von Nacht zu Nacht, Verluste auch. Fällt der Bergfried, ist es vorbei.</p>');
    let grad = offen, held = s.feldherr || p().feld.held; const da = helden(p().feld);
    const grade = el('div', 'chips dangerChips'), gt = el('div', 'dangerInfo'), hz = el('div', 'chips dangerChips'), ht = el('div', 'dangerInfo');
    const mal = () => {
      grade.replaceChildren(...U.GRADE.map((g, i) => { const b = el('button', i === grad ? 'on' : '', String(i)); b.disabled = i > offen; b.addEventListener('click', () => { sfx('click'); grad = i; mal(); }); return b; })); gt.innerHTML = `<b>Grad ${grad}: ${U.GRADE[grad].name}</b><ul>${U.GRADE.slice(grad ? 1 : 0, grad + 1).map(g => `<li>${g.text}</li>`).join('')}</ul>`;
      hz.replaceChildren(...da.map(id => { const b = el('button', id === held ? 'on' : '', FELDHERREN[id].name); b.addEventListener('click', () => { sfx('click'); held = id; mal(); }); return b; })); ht.innerHTML = `<small>${FELDHERREN[held].wesen} Befehl ${FELDHERREN[held].befehl}: ${FELDHERREN[held].text}</small>`;
    }; if (!da.includes(held)) held = da[0]; mal();
    d.append(el('div', 'sub', '<b>Belagerungsgrad</b>'), grade, gt, el('div', 'sub', '<b>Wer führt</b>'), hz, ht);
    d.append(taste('Aufbrechen', () => { heute = ''; s.feldherr = held; U.neuerLauf(p(), { grad, feldherr: held, keim: (Date.now() ^ 0x5bd1e995) >>> 0 }); ctx.save(); reiter = 'wege'; sheet(); }, { cls: 'btn primary wide' }));
    const t = U.tagStand(p(), tag());
    d.append(zeile('Tagesbelagerung', `Grad ${t.grad}, für alle gleich: ${t.volk}, am Ende des ersten Abschnitts ${t.belagerer}. Ein Versuch. ${t.los ? `Heute: ${fmt(t.punkte)} Punkte, ${t.nacht} Nächte.` : ''}`,
      t.kann ? taste('Belohnung abholen', b => { const loot = U.claimTag(p(), tag(), P.grantReward); if (loot) { ctx.save(); ctx.collected(b, loot, 'Tagesbelagerung'); } }) : t.laeuft ? taste('Weiter', () => { heute = tag(); sheet(); }) : t.offen ? taste('Annehmen', () => { heute = tag(); U.neuerLauf(p(), { tag: heute, feldherr: held }); ctx.save(); sheet(); }) : null));
    if (s.liste.length) { d.append(el('div', 'sub', '<b>Deine besten Läufe</b>')); const z = el('div', 'topRuns'); s.liste.forEach((q, i) => z.append(el('div', 'topRow', `<i>${i + 1}</i><b>${fmt(q.punkte)}</b><span>${q.sieg ? 'Gehalten' : `Nacht ${q.nacht + 1}`}</span><span>${q.tag ? 'Tag' : `Grad ${q.grad}`}</span><small>${FELDHERREN[q.feldherr].name}</small>`))); d.append(z); }
    d.append(el('div', 'sub', '<b>Meilensteine</b>')); const l = el('div', 'survList');
    for (const m of U.meilen(p())) if (!m.geholt) l.append(ctx.mileRow(m.name, m, m.erreicht, m.geholt, p().arena, b => ctx.collected(b, P.claimSurv(p(), m.id), 'Meilenstein')));
    d.append(l, taste('Zurück', () => ctx.back())); zeig(d);
  }

  // ---- Lager ----
  function lager(L) {
    const S = U.lagerStand(L), d = el('div', 'survSheet', `<h3>Nacht ${S.nacht}${S.naechte ? ` von ${S.naechte}` : ''}</h3><p class="center small">${S.abschnittName}. Leitvolk ${S.karte.volkName}, in Nacht ${S.karte.erste + S.karte.naechte.length - 1}: ${S.karte.belagerer.name}.</p>`);
    d.append(el('div', 'svBest', `<span><b>${S.vorraete}</b>Vorräte</span>${S.mauern.map(m => `<span><b>${Math.round(m.hp / m.max * 100)} %</b>${m.name}</span>`).join('')}`));
    if (S.beute) { d.append(el('div', 'sub', '<b>Beute: eines davon</b>')); S.beute.forEach((b, i) => d.append(zeile(b.name, `${b.art}. ${b.text}${b.kehrseite ? ` <i>${b.kehrseite}</i>` : ''}`, taste('Nehmen', () => { if (b.t === 'karte' && L.deck.length >= U.DECK_MAX) return tausch(L, i); tu(() => { if (!U.nimmBeute(L, i)) ctx.toast('Dafür ist kein Platz.', 1600); }); })))); d.append(taste(`Liegen lassen (+${U.LIEGEN} Vorräte)`, () => tu(() => U.nimmBeute(L, -1)))); return zeig(d); }
    if (S.kandidaten) {
      const voll = S.getreue.length >= S.getreueMax; d.append(el('div', 'sub', `<b>Wer bleibt bei dir?</b><span>${S.getreue.length} von ${S.getreueMax}</span>`));
      const satz = t => `${t.einheit}, ${t.rangName}, ${t.siege} bezwungen, ${Math.round(t.hp * 100)} % Leben. ${t.merkmale.map(m => `${m.name}: ${m.text}.`).join(' ')}`;
      S.kandidaten.forEach((k, i) => { const z = zeile(k.name, satz(k)); if (!voll) z.append(taste('Aufnehmen', () => tu(() => U.nimmGetreuen(L, i)))); else for (const t of S.getreue) z.append(taste(`Statt ${t.name}`, () => tu(() => U.nimmGetreuen(L, i, t.nr)))); d.append(z); });
      d.append(taste('Niemanden aufnehmen', () => tu(() => U.nimmGetreuen(L, -1)))); return zeig(d);
    }
    const kopf = el('div', 'chips dangerChips'); for (const [id, name] of [['wege', 'Wege'], ['handwerk', 'Handwerk'], ['bauten', 'Bauten'], ['getreue', 'Getreue'], ['deck', 'Deck']]) { const b = el('button', reiter === id ? 'on' : '', name); b.addEventListener('click', () => { sfx('click'); reiter = id; lager(L); }); kopf.append(b); } d.append(kopf);
    const ware = q => zeile(q.name, q.text, taste('Kaufen', () => tu(() => U.kaufe(L, q.id)), { zu: !q.moeglich, note: q.moeglich ? q.preis : q.grund }));
    if (reiter === 'wege') for (const w of S.wege) d.append(zeile(`${S.wahl === w.k ? '&#10003; ' : ''}${w.name}${w.name === w.artName ? '' : ` (${w.artName})`}`, [w.text, w.wetter ? `<b>${w.wetter.name}:</b> ${w.wetter.text}` : '', w.herr ? w.herr.eigenschaften.map(e => `<b>${e.name}:</b> ${e.text}`).join(' ') : '', w.boss ? `<b>${w.boss.regel}</b> ${w.boss.rat} ${w.boss.eigenschaften.map(e => `<b>${e.name}:</b> ${e.text}`).join(' ')}` : '',
      ...w.wellen.map(x => `<b>${x.name}:</b> ${x.verbaende.map(v => `${v.name} (${v.trupp.map(q => `${q.n} ${U.einheitName(q.unit, q.n)}`).join(', ')}; ${['links', 'rechts', 'beide Brücken', 'aus dem Boden'][v.bruecke]})`).join(' und ')}`), `<b>Lohn:</b> ${w.lohn.vorraete} Vorräte. ${w.lohn.text}`, w.ziel ? `<b>${w.ziel.name}:</b> ${w.ziel.text} (+${w.ziel.lohn})` : ''].filter(Boolean).join('<br>'), S.wahl === w.k ? null : taste('Diesen Weg', () => tu(() => { const b = U.waehleWeg(L, w.k); if (b && b !== true) { U.buche(p(), L, { wann: Date.now() }); ctx.toast('Eine ruhige Nacht. Die Mauern sind geflickt, die Leute schlafen.', 2600); } }))));
    if (reiter === 'handwerk') for (const q of S.waren.filter(q => q.gruppe === 'mauer' || q.gruppe === 'turm')) d.append(ware(q));
    if (reiter === 'bauten') { S.plaetze.forEach(P0 => { const z = zeile(P0.name, P0.bau ? `${P0.bau.name}, ${Math.round(P0.bau.hp * 100)} %. ${P0.bau.text}` : 'Frei.'); if (P0.bau) z.append(taste(`Verkaufen (+${P0.bau.verkauf})`, () => tu(() => U.verkaufe(L, P0.i)))); else for (const [art, b] of Object.entries(U.BAUTEN)) z.append(taste(b.name, () => tu(() => U.baue(L, art, P0.i)), { zu: S.vorraete < U.bauPreis(L, art), note: U.bauPreis(L, art) })); d.append(z); }); for (const q of S.waren.filter(q => q.id.startsWith('bessern'))) d.append(ware(q)); }
    if (reiter === 'getreue') { for (const t of S.getreue) { const z = zeile(`${t.name}`, `${t.einheit}, ${t.rangName}, ${t.siege} bezwungen, ${Math.round(t.hp * 100)} % Leben. ${t.merkmale.map(m => `${m.name}: ${m.text}.`).join(' ')}`); for (const [pl, name] of [['links', 'Linke Brücke'], ['rechts', 'Rechte Brücke'], ['berg', 'Bergfried'], ['ruht', 'Ruht']]) z.append(taste(name, () => tu(() => U.getreueSetzen(L, t.nr, pl)), { cls: `btn${t.platz === pl ? ' primary' : ''}` })); d.append(z, ware(S.waren.find(q => q.id === `heile:${t.nr}`))); } if (!S.getreue.length) d.append(el('p', 'center small', 'Noch niemand. Wer sich in einer Nacht hervortut, bietet sich an.')); for (const f of S.gefallene) d.append(el('p', 'small', `Gefallen in Nacht ${f.nacht}: ${f.name}, ${U.einheitName(f.typ)}${f.von ? `, durch ${f.von}` : ''}.`)); }
    if (reiter === 'deck') { for (const c of S.deck) d.append(zeile(`${CARDS[c.id].name}, Stufe ${c.stufe}`, c.kraefte.map(k => `<b>${k.name}:</b> ${k.text}.`).join(' '), ...['schule', 'entlasse'].map(a => { const q = S.waren.find(x => x.id === `${a}:${c.id}`); return taste(a === 'schule' ? 'Schulen' : 'Entlassen', () => tu(() => U.kaufe(L, q.id)), { zu: !q.moeglich, note: q.moeglich ? q.preis : q.grund }); }))); for (const r of S.relikte) d.append(zeile(r.name, `${r.gut} <i>${r.schlecht}</i>`)); }
    const row = el('div', 'btns'); row.append(taste('Zurück', () => ctx.back()), taste(S.hindernis || 'Die Nacht erwarten', () => ctx.askHelp(() => ctx.start({ mode: 'ansturm', lauf: L })), { cls: 'btn primary', zu: !!S.hindernis }));
    d.append(row, taste('Lauf aufgeben', () => tu(() => { U.aufgeben(L); U.buche(p(), L, { wann: Date.now() }); }), { cls: 'btn warn' })); zeig(d);
  }
  function tausch(L, i) { const d = el('div', 'survSheet', '<h3>Das Deck ist voll</h3><p class="center small">Welche Karte geht?</p>'); for (const id of L.deck) d.append(taste(CARDS[id].name, () => tu(() => U.nimmBeute(L, i, id)))); d.append(taste('Zurück', () => lager(L))); zeig(d); }

  // ---- Ende eines Laufs und Morgenbericht ----
  function schluss(L) {
    const S = U.lagerStand(L), d = el('div', 'survSheet', `<h3>${L.gewonnen ? 'Der Morgen kommt' : L.ende === 'aufgegeben' ? 'Aufgegeben' : L.ende === 'verlassen' ? 'Verlassen' : 'Der Bergfried ist gefallen'}</h3><p class="center small">${L.nacht - 1} Nächte überstanden, Grad ${L.grad}, ${fmt(S.punkte)} Punkte, ${L.stat.besiegt} Feinde besiegt.</p>`);
    if (S.gefallene.length) { d.append(el('div', 'sub', '<b>Gefallenentafel</b>')); for (const f of S.gefallene) d.append(el('p', 'small', `${f.name}, ${U.einheitName(f.typ)}. Nacht ${f.nacht}${f.von ? `, durch ${f.von}` : ''}.`)); }
    if (L.gewonnen && L.ende === 'sieg' && !L.tag) d.append(taste('Weiter ausharren', () => tu(() => U.ausharren(L)), { cls: 'btn wide' }));
    d.append(taste('Neuer Lauf', () => { U.schliesse(p(), L); heute = ''; ctx.save(); sheet(); }, { cls: 'btn primary wide' }), taste('Zurück', () => { U.schliesse(p(), L); heute = ''; ctx.save(); ctx.back(); })); zeig(d);
  }
  // nach dem Kampf: b = Bericht (null: abgebrochen), buch = Verbuchung, res = applyResult
  function morgen(L, b, buch, res) {
    if (!b) return sheet();
    const d = el('div', 'survSheet', `<h3>${b.sieg ? `Nacht ${b.nacht} überstanden` : `Gefallen in Nacht ${b.nacht}`}</h3><p class="center small">${b.dauer} Sekunden, ${b.besiegt} Feinde besiegt. ${b.notiz.join(' ')}</p>`), liste = l => { if (l.length) d.append(el('ul', 'beute', l.map(([a, z]) => `<li><span><b>${a}</b></span><em>${z}</em></li>`).join(''))); };
    liste([...b.lohn.map(q => [q.text, `${q.n > 0 ? '+' : ''}${q.n} Vorräte`]), ...(b.ziel ? [[`${b.ziel.name}: ${b.ziel.text}`, b.ziel.ok ? 'erfüllt' : 'verfehlt']] : []), ...Object.keys(U.MAUERN).filter(m => b.mauer.nach[m] < b.mauer.vor[m]).map(m => [U.MAUERN[m], b.mauer.nach[m] ? `−${b.mauer.vor[m] - b.mauer.nach[m]} Leben` : 'gefallen']), ...b.bauten.map(q => [q.name, q.weg ? 'zerstört' : 'beschädigt']), ...b.gefallen.map(f => [f.name, f.von ? `gefallen durch ${f.von}` : 'gefallen']), ...b.befoerdert.map(q => [q.name, q.rangName]), ...b.merkmale.map(q => [q.name, U.MERKMALE[q.mk].name])]);
    if (buch.neuerGrad) d.append(el('div', 'notice', `Belagerungsgrad ${buch.neuerGrad} ist offen.`)); if (buch.meilen.length) d.append(el('div', 'notice', 'Ein Meilenstein ist erreicht. Die Belohnung wartet beim Aufbruch.')); if (res && res.lucky) d.append(el('div', 'notice', 'Tagessieg: Eine Schicksalstruhe ist geöffnet, der Inhalt liegt in deiner Sammlung.'));
    d.append(taste(L.phase === 'ende' ? 'Weiter' : 'Ins Lager', () => { reiter = 'wege'; sheet(); }, { cls: 'btn primary wide' })); ctx.setDismiss(null); ctx.openSheet(d, false);
  }

  // ---- Im Kampf: die Zeile oben zeigt feldzug-ui.js (regie.stand), hier nur Ansagen ----
  function onEvent(ev) {
    if (!B.nacht) return false;
    if (ev.t === 'wave') { sfx(ev.boss ? 'horn' : 'wake'); ctx.banner(ev.name, 'boese'); return true; }
    if (ev.t === 'getreufall') { const t = B.nacht.getreue.find(q => q.nr === ev.nr); sfx('lose'); ctx.toast(`${t ? t.name : 'Ein Getreuer'} ist gefallen.`, 2200); return true; }
    if (ev.t === 'glocke') { sfx('horn'); return true; }
    if (ev.t === 'falle') { sfx('heavy'); return true; }
    if (ev.t === 'abzug') { ctx.toast('Der Wehrturm ist gefallen. Die Welle plündert ihn und zieht ab.', 2600); return true; }
    if (ev.t === 'phase') { if (ev.herr) ctx.toast('Der Kriegsherr ist gefallen.', 2200); else if (ev.belagerer) ctx.toast('Der Belagerer ist gefallen. Sein Heer wankt.', 2600); return false; }
    return ev.t === 'poison' || ev.t === 'brand';
  }
  return { sheet, morgen, onEvent, start() {}, update() {}, stop() {}, open: () => U.wartend(p(), tag()), frisch() { heute = ''; } };
}
