// Auswahlseite der Spielmodi (Knopf „Modi“): vier Reiter – Ereignisse (täglich wechselnd), Serien (Herausforderungen),
// Rangliste (Ligen), Bosse. Dazu die Kartenwahl der Dreierwahl und der Großen Auswahl und die Zeilen in der Abrechnung.
// Die Regeln stehen in modi.js; main.js ruft sheet(), book(), result(), again(), dot() und benutzt runde(), reihe() und zettel() für die Kartenwahl.
// Aussehen: stil/modi.css. Was gerade läuft oder heute gilt, steht auf Pergament und trägt die eine Messingtaste; der Rest sind ruhige Zeilen.
import { CARDS, UNITS } from './cards.js';
import { WAFFEN, RUESTUNGEN, waffeVon, ruestungVon } from './taktik.js';
import * as M from './modi.js';
import { vorbei } from './ueberleben.js';

// ctx: { el, fmt, sfx, P, profile(), save(), today(), start(opts), draft(opts), surv(), survOpen(), openSheet, closeSheet, setDismiss, cardEl, art, gemaelde(ort),
//        rewardParts, mileRow, collected, lootSheet, askHelp, untilMidnight(), rnd() }
export function createModiUi(ctx) {
  const { el, fmt, sfx, P } = ctx;
  let tab = 'ereignisse';
  const TABS = { ereignisse: 'Ereignisse', serien: 'Serien', rang: 'Ligen', bosse: 'Bosse' };
  const ROEM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII'], ZAHL = ['', 'ein', 'zwei', 'drei', 'vier', 'fünf', 'sechs', 'sieben', 'acht', 'neun', 'zehn', 'elf', 'zwölf'];
  const viele = (n, eins, mehr) => `${n} ${n === 1 ? eins : mehr}`;
  // Zeichen eines Modus: die Kraftregeln zeigen ihre Zahl, der Rest ein Symbol
  const ZEICHEN = { doppelt: '2×', dreifach: '3×', flut: '7×', anschwellen: 'rang', tod: 'knochen', wahl: 'ncards', dreierwahl: 'auge', grosswahl: '36', spiegel: 'spiegel', raserei: 'magie', decks: 'joker', truppen: 'truppe', ansturm: 'riss', uebung: 'ziel' };
  const zeichen = id => { const z = ZEICHEN[id] || 'nfight'; return `<span class="mZ">${/^\d/.test(z) ? `<b>${z}</b>` : `<span class="ico ${z}"></span>`}</span>`; };
  // Preis als Reihe kleiner Marken; gleiche Belohnungen werden zusammengezählt („3× …“)
  const prize = list => { const n = new Map(); for (const r of list) { const k = JSON.stringify(r); n.set(k, [r, (n.get(k) ? n.get(k)[1] : 0) + 1]); } return [...n.values()].map(([r, k]) => { const pt = ctx.rewardParts(r); return `<span class="prz">${pt.ico}<small>${k > 1 ? `${k}× ` : ''}${pt.short}</small></span>`; }).join(''); };
  // Kerbholz: zwölf Kerben für Siege, drei für Niederlagen
  const kerbholz = i => `<div class="kerbholz" role="img" aria-label="${viele(i.wins, 'Sieg', 'Siege')}, ${viele(i.losses, 'Niederlage', 'Niederlagen')}"><span class="siege">${Array.from({ length: M.SERIES_WINS }, (_, k) => `<i class="${k < i.wins ? 'on' : ''}"></i>`).join('')}</span><span class="nieder">${Array.from({ length: M.SERIES_LOSSES }, (_, k) => `<i class="${k < i.losses ? 'on' : ''}"></i>`).join('')}</span></div>`;
  // Leiter einer Liga: eine Sprosse je Stufe, goldene Stufen halten, am Ende steht die nächste Liga
  const leiter = r => `<div class="leiter" role="img" aria-label="Stufe ${r.step} von ${r.steps}">${r.golden.map((g, i) => `<i class="${i < r.step ? 'done' : ''}${i === r.step ? ' here' : ''}${g ? ' gold' : ''}"></i>`).join('')}<b>${ROEM[r.league + 1] || ''}</b></div>`;

  // ---- Kampf starten: je nach Modus erst die Kartenwahl ----
  function launch(opts) {
    const p = ctx.profile(), ev = opts.series === 'woche' ? M.seriesInfo(p, 'woche', ctx.today()).mode : opts.series || opts.ranked ? '' : opts.mode, type = M.EVENTS[ev] ? M.EVENTS[ev].deck : 'eigen';
    if (ev === 'ansturm') return ctx.surv();
    const o = opts.series === 'woche' ? { ...opts, mode: ev } : opts;
    if (type === 'wahl') return ctx.draft(o);
    if (type === 'dreier') return tripleDraft(o);
    if (type === 'gross') return megaDraft(o);
    ctx.start(o);
  }
  const go = opts => ctx.askHelp(() => launch(opts));
  const taste = (cls, text, fn) => { const b = el('button', cls, text); b.addEventListener('click', () => fn(b)); return b; };

  // ---- Auswahlseite ----
  function sheet(to) {
    if (to && TABS[to]) tab = to;
    const p = ctx.profile(), day = ctx.today(), d = el('div', 'modes modi');
    const kopf = el('div', 'modiKopf', '<h3>Spielmodi</h3>'), zu = el('button', 'kreuz press', '<span class="ico zu"></span>');
    zu.setAttribute('aria-label', 'Schließen');
    zu.addEventListener('click', () => { sfx('click'); ctx.closeSheet(); ctx.setDismiss(null); });
    kopf.append(zu);
    const seg = el('div', 'seg small modiSeg');
    const dots = { serien: Object.keys(M.SERIES).some(id => { const i = M.seriesInfo(p, id, day); return i.done || i.once.some(o => o.reached && !o.got); }), rang: M.rankOpen(p) && (() => { const r = M.rankInfo(p); return r.once.some(o => o.reached && !o.got) || r.season.some(o => o.reached && !o.got); })(), bosse: P.bossNext(p) >= 0, ereignisse: P.modeBonusOpen(p) || ctx.survOpen() > 0 };
    for (const [k, name] of Object.entries(TABS)) { const b = el('button', k === tab ? 'on' : '', `${name}${dots[k] ? '<span class="dot"></span>' : ''}`); b.dataset.tab = k; seg.append(b); }
    seg.addEventListener('click', e => { const b = e.target.closest('button'); if (!b || b.dataset.tab === tab) return; sfx('tab'); sheet(b.dataset.tab); });
    kopf.append(seg); d.append(kopf);
    const body = el('div', 'modiBody');
    ({ ereignisse: events, serien: series, rang: rank, bosse: bosses })[tab](body, p, day);
    d.append(body);
    ctx.setDismiss(() => { ctx.closeSheet(); ctx.setDismiss(null); });
    ctx.openSheet(d, false);
  }

  // Zeile einer Liste: Zeichen, Name, Regel
  function modeRow(id, name, text, extra, fn) {
    const b = el('button', `modeRow press${extra.cls || ''}`, `${zeichen(id)}<span><b>${name}</b><small>${text}</small>${extra.note || ''}</span><span class="ico pfeilR"></span>`);
    b.dataset.mode = id; b.addEventListener('click', () => { sfx('click'); fn(); });
    return b;
  }
  function events(body, p, day) {
    const [top, ...rest] = M.eventsToday(day), E = M.EVENTS[top], offen = P.modeBonusOpen(p);
    const a = el('section', 'papier dayMode', `${zeichen(top)}<div><p>Modus des Tages, noch ${ctx.untilMidnight()}</p><h4>${E.name}</h4></div><p class="regel">${E.text}</p>${offen ? `<p class="lohn"><span class="ico gem"></span><b>${P.MODE_BONUS} Bernstein</b> und eine Runenscherbe für den ersten Sieg heute</p>` : '<p class="lohn">Den Tageslohn hast du schon.</p>'}`);
    const los = taste('btn primary', 'Antreten', () => { sfx('click'); go({ mode: top }); }); los.dataset.mode = top;
    a.append(los); body.append(a);
    const n = ctx.survOpen(), L = p.surv.lauf, list = el('div', 'zeilen');
    const stand = L ? (vorbei(L) ? 'Dein Lauf ist zu Ende, die Abrechnung steht aus' : `Dein Lauf wartet vor Nacht ${L.nacht}`) : p.surv.nacht && !n ? `Du hast ${p.surv.nacht} ${p.surv.nacht === 1 ? 'Nacht' : 'Nächte'} überstanden` : '';
    list.append(modeRow('ansturm', M.EVENTS.ansturm.name, M.EVENTS.ansturm.text, { cls: ' survRow', note: (stand ? `<em>${stand}</em>` : '') + (n ? `<em class="ok">${n === 1 ? 'Eine Belohnung liegt' : `${n} Belohnungen liegen`} bereit</em>` : '') }, () => ctx.surv()));
    list.append(modeRow('uebung', 'Übungskampf', 'Ein gewöhnlicher Kampf, der nicht zählt. Zum Ausprobieren neuer Decks.', {}, () => ctx.askHelp(() => ctx.start({ training: true }))));
    body.append(el('div', 'sub', '<b>Immer offen</b>'), list);
    const heute = el('div', 'zeilen');
    for (const id of rest) heute.append(modeRow(id, M.EVENTS[id].name, M.EVENTS[id].text, {}, () => go({ mode: id })));
    body.append(el('div', 'sub', '<b>Nur heute</b><span>morgen gelten andere Regeln</span>'), heute);
    body.append(el('p', 'small fuss', `Hier geht es nie um Trophäen. Siege zählen als Tagessiege, und die ersten ${ZAHL[P.MARKS.modeWins] || P.MARKS.modeWins} am Tag bringen je ${P.MARKS.mode} Furtmarken.`));
  }

  function series(body, p, day) {
    const infos = ['woche', 'klassisch', 'gross'].map(id => M.seriesInfo(p, id, day)), laeuft = infos.some(i => i.run);
    infos.sort((a, b) => (b.done - a.done) || (!!b.run - !!a.run));   // was läuft, steht oben
    for (const i of infos) {
      const id = i.id, an = !!i.run, box = el('section', `serie${an ? ' on papier' : ''}${i.done ? ' done' : ''}${id === 'woche' ? ' week' : ''}`);
      box.dataset.series = id;
      box.append(el('h4', '', id === 'woche' ? M.EVENTS[i.mode].name : i.name), el('p', 'regel', id === 'woche' ? `Wochenereignis. ${M.EVENTS[i.mode].text}` : i.text));
      if (an || i.once.length) box.append(el('div', '', kerbholz(i)));
      if (i.once.length) { // einmalige Belohnungen hängen unter ihrer Kerbe
        const row = el('div', 'sOnce');
        for (const o of i.once) {
          const pt = ctx.rewardParts(o.r), b = el('button', `once${o.got ? ' got' : o.reached ? ' can' : ''}`, `${o.got ? '<span class="ico haken"></span>' : pt.ico}<small>${o.at} Siege</small>`);
          b.disabled = !o.reached || o.got; b.setAttribute('aria-label', `${o.at} Siege: ${pt.name.replace(/<[^>]+>/g, '')}${o.got ? ', abgeholt' : ''}`);
          b.addEventListener('click', () => { const loot = M.weekClaim(p, o.at, day, P.grantReward); if (!loot) return; ctx.save(); ctx.collected(b, loot, 'Wochenereignis', () => sheet('serien')); });
          row.append(b);
        }
        box.append(row);
      }
      if (an) {
        const rest = M.SERIES_LOSSES - i.losses;
        box.append(el('p', 'sStand', i.done ? (i.wins >= M.SERIES_WINS ? 'Zwölf Siege. Die Serie ist gewonnen.' : 'Die dritte Niederlage. Die Serie ist zu Ende.') : `${viele(i.wins, 'Sieg', 'Siege')}. ${rest === 1 ? 'Die nächste Niederlage beendet die Serie.' : `Du darfst noch ${ZAHL[rest - 1]}mal verlieren.`}`));
        box.append(el('div', 'sPrize', `<span>Dein Preis</span>${prize(i.prize)}`));
        if (i.next) box.append(el('div', 'sPrize dann', `<span>Nach dem nächsten Sieg</span>${prize(i.next)}`));
      } else box.append(el('div', 'sPrize', `<span>Zwölf Siege bringen</span>${prize(i.top)}`));
      const btns = el('div', 'sBtns');
      if (!i.run) {
        const b = taste(`btn${id === 'woche' && !i.fee && !laeuft ? ' primary' : ''}`, i.fee ? `Antreten für ${i.fee}<span class="ico gem"></span>` : 'Antreten, der erste Versuch ist frei', () => { if (!M.seriesEnter(p, id, day)) { sfx('error'); return; } ctx.save(); sfx('buy'); ctx.render(); sheet('serien'); });
        b.disabled = !i.can;
        btns.append(b);
        if (!i.can) btns.append(el('small', 'lackGems', `Dir fehlen ${i.fee - p.gems} Bernstein.`));
        else if (i.best) btns.append(el('small', '', `Deine beste Serie: ${viele(i.best, 'Sieg', 'Siege')}`));
      } else if (i.done) btns.append(taste('btn primary', 'Preis abholen', () => claim(id)));
      else btns.append(taste('btn', 'Beenden', () => claim(id)), taste('btn primary', i.wins + i.losses ? 'Weiterkämpfen' : 'Erster Kampf', () => { sfx('click'); go({ mode: id === 'woche' ? i.mode : id, series: id }); }));
      box.append(btns);
      body.append(box);
    }
    body.append(el('p', 'small fuss', `Eine Serie läuft bis ${ZAHL[M.SERIES_WINS]} Siege oder ${ZAHL[M.SERIES_LOSSES]} Niederlagen. Mit jedem Sieg wächst der Preis, und die Gegner werden stärker.`));
  }
  // Serie abrechnen: alle Belohnungen des erreichten Preises gutschreiben und zusammen zeigen
  function claim(id) {
    const p = ctx.profile(), got = M.seriesClaim(p, id, ctx.today(), P.grantReward);
    if (got) preis(got, 'Dein Preis', '', () => sheet('serien'));
  }
  // Preis eines Wochenereignisses, das beim Wochenwechsel noch offen war; true, wenn das Blatt aufgeht
  function altePreise() {
    const got = M.altClaim(ctx.profile(), ctx.today(), P.grantReward);
    if (got) preis(got, 'Das Wochenereignis ist um', 'Du hattest noch einen offenen Lauf. Sein Preis gehört dir.', () => { ctx.closeSheet(); ctx.setDismiss(null); ctx.render(); });   // man bleibt in dem Reiter, in dem die Nachricht kam
    return !!got;
  }
  function preis(got, titel, satz, weiter) {
    ctx.save(); sfx('chest'); ctx.render();
    const d = el('div', 'serieLoot');
    d.append(el('h3', '', titel)); if (satz) d.append(el('p', 'dim', satz));
    got.forEach((g, k) => {
      const pt = ctx.rewardParts(g.r), l = g.loot, parts = [];
      if (l.gold && g.r.t !== 'gold') parts.push(`${fmt(l.gold)} Gold`);
      if (l.gems && g.r.t !== 'gems') parts.push(`${l.gems} Bernstein`);
      for (const c of l.cards || []) parts.push(`${c.n}× ${CARDS[c.id].name}`);
      for (const s of l.shards || []) parts.push(`${viele(s.n, 'Runenscherbe', 'Runenscherben')} für ${CARDS[s.id].name}`);
      if (l.wild) parts.push(viele(l.wild, 'Wanderscherbe', 'Wanderscherben'));
      if (l.hero && g.r.t !== 'hero') parts.push(`${l.hero} Heldenmünzen`);
      if (l.jk && g.r.t !== 'jk') for (const [r, n] of Object.entries(l.jk)) if (n) parts.push(`${viele(n, 'Joker', 'Joker')} (${P.RARITY_NAME[r] || r})`);
      if (l.potions) parts.push(viele(l.potions, 'Stärkungstrank', 'Stärkungstränke'));
      const z = el('div', 'lootRow st', `<span class="lootIco">${pt.ico}</span><span><b>${pt.name}</b>${g.at ? `<small>Einmalig für ${g.at} Siege</small>` : ''}${parts.length ? `<small>${parts.join(', ')}</small>` : ''}</span>`);
      z.style.setProperty('--t', `${80 + k * Math.min(120, 900 / got.length)}ms`);
      d.append(z);
    });
    const row = el('div', 'btns one');
    row.append(taste('btn primary', 'Weiter', () => { sfx('click'); weiter(); })); d.append(row);
    ctx.setDismiss(null);
    ctx.openSheet(d, true);
  }

  function rank(body, p) {
    const r = M.rankInfo(p);
    if (!r.open) {
      const a = P.ARENAS[M.RANK_ARENA];
      body.append(el('section', 'zuTafel', `${ctx.gemaelde(M.RANK_ARENA)}<span class="ico lock"></span><h4>Noch verschlossen</h4><p>Die Ligen öffnen sich, sobald du die ${a.name} erreichst. Dir fehlen noch ${fmt(Math.max(0, a.at - p.best))} Trophäen.</p><p>Danach steigst du durch sieben Ligen: Ein Sieg bringt dich eine Stufe hinauf, eine Niederlage eine hinab.</p>`));
      return;
    }
    const box = el('section', 'papier liga');
    box.append(el('div', 'lgHead', `<span class="lgBadge"><b>${ROEM[r.league]}</b></span><div><h4>${r.name}</h4><p>${P.seasonName(p.season.id)}: ${viele(r.w, 'Sieg', 'Siege')}, ${viele(r.l, 'Niederlage', 'Niederlagen')}</p></div>`));
    if (r.top) box.append(el('div', 'lgRating', `<b>${fmt(r.rating)}</b><span>Wertung, jeder Kampf zählt</span>`));
    else {
      box.append(el('div', '', leiter(r)));
      box.append(el('p', 'regel', `Stufe ${r.step} von ${r.steps}. ${r.golden[r.step] ? 'Hier stehst du sicher, eine Niederlage kostet nichts.' : 'Eine Niederlage kostet eine Stufe.'}${r.boost > 1 ? ` Bis zur alten Höhe (${M.LEAGUES[r.last].name}) bringt jeder Sieg ${ZAHL[r.boost] || r.boost} Stufen.` : ''}`));
    }
    box.append(taste('btn primary', 'Antreten', () => { sfx('click'); go({ mode: 'rang', ranked: true }); }));
    body.append(box);
    body.append(el('div', 'sub', '<b>Die sieben Ligen</b><span>mit einmaligem Lohn und Saisonlohn</span>'));
    const list = el('div', 'lgList');
    M.LEAGUES.forEach((L, i) => {
      const once = r.once.find(o => o.league === i), sea = r.season.find(o => o.league === i), s = el('section', `lg${i === r.league ? ' here' : i < r.league ? ' done' : ''}`);
      s.append(el('div', 'lgName', `<span class="lgBadge"><b>${ROEM[i]}</b></span><b>${L.name}</b><small>${L.steps ? `${L.steps} Stufen${L.gold ? `, jede ${L.gold}. hält` : ''}` : 'Wertung statt Stufen'}</small>`));
      if (once) s.append(ctx.mileRow('Einmalig', once.r, once.reached, once.got, p.arena, btn => { const loot = M.rankClaim(p, 'once', i, P.grantReward); if (loot) ctx.collected(btn, loot, L.name, () => sheet('rang')); }));
      s.append(ctx.mileRow('Saison', sea.r, sea.reached, sea.got, p.arena, btn => { const loot = M.rankClaim(p, 'season', i, P.grantReward); if (loot) ctx.collected(btn, loot, L.name, () => sheet('rang')); }));
      list.append(s);
    });
    body.append(list);
    body.append(el('p', 'small fuss', 'Aus einer Liga steigst du nie ab. Am Monatsanfang beginnen alle wieder unten.'));
  }

  function bosses(body, p) {
    const naechster = P.bossNext(p), list = el('div', 'bossList'), L = P.BOSSES.map((b, i) => i).filter(i => i <= p.arena + 1);
    const rang = i => (i === naechster ? 0 : P.bossOpen(p, i) && !p.bosses.includes(i) ? 1 : !P.bossOpen(p, i) ? 2 : 3);   // der nächste zuerst, dann die offenen, der verschlossene, zuletzt die besiegten
    for (const i of L.sort((a, b) => rang(a) - rang(b) || a - b)) {
      const b = P.BOSSES[i], k = rang(i), r = el('button', `bossRow press${k === 0 ? ' jetzt' : k === 2 ? ' shut' : k === 3 ? ' won' : ''}`, `${ctx.gemaelde(i)}<span class="bossText"><small>${k === 2 ? `Erst ab ${fmt(P.ARENAS[i].at)} Trophäen` : P.ARENAS[i].name}</small><b>${b.name}</b>${k < 2 ? `<span>${b.text}</span>` : ''}</span>${k === 2 ? '<span class="ico lock"></span>' : k === 3 ? '<em class="ok"><span class="ico haken"></span>besiegt</em>' : k === 1 ? '<span class="ico pfeilR"></span>' : `<span class="bossLohn"><span class="ico gem"></span>${P.BOSS_REWARD.gems}<span class="ico wild"></span>${P.BOSS_REWARD.wild}<span class="chestIco runen"></span></span><span class="btn primary">Herausfordern</span>`}`);
      r.dataset.boss = i; r.disabled = k === 2;
      r.addEventListener('click', () => { sfx('click'); ctx.askHelp(() => ctx.start({ boss: i })); });
      list.append(r);
    }
    body.append(list);
    body.append(el('p', 'small fuss', `In jeder Arena wartet ein Wächter mit festem Deck und eigener Verstärkung. ${p.bosses.length ? `${p.bosses.length} von ${P.BOSSES.length} sind besiegt.` : 'Noch keiner ist besiegt.'}`));
  }

  // ---- Bausteine der Kartenwahl (auch für die Kartenwahl in main.js) ----
  // Kopf einer Runde: Name, Kerben für die Runden, ein Satz, was zu tun ist
  function runde(name, i, of, satz) {
    return el('header', 'draftKopf', `<h3>${name}</h3><span class="kerben" role="img" aria-label="Runde ${i + 1} von ${of}">${Array.from({ length: of }, (_, k) => `<i class="${k < i ? 'on' : k === i ? 'jetzt' : ''}"></i>`).join('')}</span><p>${satz}</p>`);
  }
  // Reihe kleiner Karten mit leeren Plätzen: was schon gewählt ist und wie viel noch fehlt
  function reihe(titel, ids, of, cls = '') {
    const r = el('div', `draftReihe ${cls}`, `<small>${titel}</small>`), t = el('div', 'thumbs');
    t.style.setProperty('--n', of);
    for (let i = 0; i < of; i++) t.append(ids[i] ? ctx.cardEl(ids[i], { tag: 'div', rune: null }) : el('i', 'leer'));
    r.append(t); return r;
  }

  // Unter einer Karte, die zur Wahl steht: Waffe und Rüstung als Zeichen, dann was sie tut. Zur Wahl stehen auch Karten, die man nie besaß
  function zettel(id) {
    const c = CARDS[id], u = c.mix ? c.mix[0][0] : c.unit, w = UNITS[u] ? waffeVon(u) : '', r = UNITS[u] ? ruestungVon(u) : '';
    const z = (ico, name) => `<span><i class="ico ${ico}"></i>${name}</span>`;
    return el('small', 'zettel', `${w || r ? `<em>${w ? z(w, WAFFEN[w].name) : ''}${r ? z(r, RUESTUNGEN[r].name) : ''}</em>` : ''}${c.desc}`);
  }

  // ---- Dreierwahl: acht Mal eine aus drei ----
  function tripleDraft(opts) {
    const rnd = ctx.rnd(), sets = M.tripleSets(rnd), picks = [];
    for (const t of [...sets.mine, ...sets.foe]) for (const id of t) ctx.art(id);
    const step = () => {
      const i = picks.length, d = el('div', 'draft');
      if (i === 8) {
        const [mine, foe] = M.tripleDecks(sets, picks, rnd);
        d.append(el('h3', '', 'Dein Deck steht'), el('p', 'small', 'Was dein Gegner genommen hat, zeigt erst der Kampf. Beide Seiten spielen auf gleicher Stufe.'));
        const grid = el('div', 'grid'); for (const id of mine) grid.append(ctx.cardEl(id, { tag: 'div' })); d.append(grid);
        const row = el('div', 'btns');
        row.append(taste('btn', 'Abbrechen', () => { sfx('click'); sheet(); }), taste('btn primary', 'In den Kampf', () => { sfx('click'); ctx.start({ ...opts, decks: [mine, foe] }); })); d.append(row);
      } else {
        d.append(runde('Dreierwahl', i, 8, 'Nimm eine Karte. Die anderen beiden verfallen.'));
        const row = el('div', 'draftRow three');
        sets.mine[i].forEach((id, k) => {
          const b = el('button', 'draftPick press');
          b.append(ctx.cardEl(id, { tag: 'div' }), zettel(id));
          b.addEventListener('click', () => { sfx('click'); picks.push(k); step(); });
          row.append(b);
        });
        d.append(row, reihe('Dein Deck', picks.map((k, j) => sets.mine[j][k]), 8), reihe('Daraus wählt gerade dein Gegner', sets.foe[i], 3, 'foe'));
        const row2 = el('div', 'btns one');
        row2.append(taste('btn', 'Abbrechen', () => { sfx('click'); sheet(); })); d.append(row2);
      }
      ctx.setDismiss(null); ctx.openSheet(d, false);
    };
    step();
  }

  // ---- Große Auswahl: 36 offene Karten, abwechselnd ----
  function megaDraft(opts) {
    const rnd = ctx.rnd(), pool = M.megaPool(rnd), order = M.megaOrder(rnd() < 0.5), decks = [[], []], taken = [];
    for (const id of pool) ctx.art(id);
    let timer = 0, alive = true, steht = false;
    const turn = () => order[taken.length];
    const take = (side, id) => { decks[side].push(id); taken.push(id); };
    const draw = () => {
      if (!alive) return;
      const done = taken.length >= order.length, d = el('div', 'draft mega');
      const mineTurn = !done && turn() === 0, rest = order.slice(taken.length), bis = rest.findIndex(s => s !== turn()), left = bis < 0 ? rest.length : bis;   // so viele Karten nimmt, wer gerade dran ist; beim letzten Zug kommt niemand mehr danach
      const kopf = el('div', 'megaKopf');
      kopf.append(el('h3', '', done ? 'Dein Deck steht' : 'Große Auswahl'));
      kopf.append(el('p', 'megaTurn' + (mineTurn ? ' me' : ''), done ? 'Beide Decks stehen. Gleiche Stufe für beide.' : mineTurn ? `Du bist dran. Wähle ${left > 1 ? 'zwei Karten' : 'eine Karte'}.` : 'Dein Gegner wählt …'));
      kopf.append(reihe('Du', decks[0], 8), reihe('Gegner', decks[1], 8, 'foe')); d.append(kopf);
      if (!done) {
        const grid = el('div', 'grid megaGrid');
        for (const id of pool) {
          const side = decks[0].includes(id) ? 0 : decks[1].includes(id) ? 1 : -1, c = ctx.cardEl(id, { rune: null });
          if (side >= 0) { c.classList.add('gone', `s${side}`); c.disabled = true; }
          else if (!mineTurn || (CARDS[id].hero && decks[0].filter(x => CARDS[x].hero).length >= 2)) c.disabled = true;
          else c.addEventListener('click', () => { sfx('click'); take(0, id); advance(); });
          grid.append(c);
        }
        d.append(grid);
      }
      const row = el('div', done ? 'btns' : 'btns one');
      row.append(taste('btn', 'Abbrechen', () => { sfx('click'); alive = false; clearTimeout(timer); sheet(); }));
      if (done) row.append(taste('btn primary', 'In den Kampf', () => { sfx('click'); alive = false; ctx.start({ ...opts, decks: [decks[0], decks[1]] }); }));
      d.append(row);
      const blatt = document.querySelector('#sheet'), oben = steht && !done ? blatt.scrollTop : 0; steht = true;   // der Rollstand bleibt von Zug zu Zug, aber nicht von der Modi-Liste davor
      ctx.setDismiss(null); ctx.openSheet(d, false, !done && taken.length > 0); blatt.scrollTop = oben;
    };
    const advance = () => {
      draw();
      if (taken.length < order.length && turn() === 1) timer = setTimeout(() => { if (!alive) return; take(1, M.megaAiPick(pool, taken, decks[1], rnd)); sfx('flip'); advance(); }, ctx.fast() ? 30 : 650);
    };
    advance();
  }

  // ---- nach dem Kampf ----
  // Ergebnis in Serie oder Rangliste verbuchen (vor dem Speichern)
  function book(opts, winner) {
    const p = ctx.profile();
    if (opts.series) return { series: M.seriesResult(p, opts.series, winner, ctx.today()), id: opts.series };
    if (opts.ranked) return { rank: M.rankResult(p, winner), info: M.rankInfo(p) };
    return null;
  }
  function result(box, r) {
    if (!r) return;
    if (r.series) {
      const i = r.series, d = el('div', 'serie result', `<h4>${i.name.replace('Wochenereignis: ', '')}</h4>${kerbholz(i)}`), rest = M.SERIES_LOSSES - i.losses;
      d.append(el('p', 'sStand', i.done ? (i.wins >= M.SERIES_WINS ? 'Zwölf Siege. Die Serie ist gewonnen.' : 'Die dritte Niederlage. Die Serie ist zu Ende.') : `${viele(i.wins, 'Sieg', 'Siege')} bisher. ${rest === 1 ? 'Die nächste Niederlage beendet die Serie.' : `Du darfst noch ${ZAHL[rest - 1]}mal verlieren.`}`));
      d.append(el('div', 'sPrize', `<span>Dein Preis</span>${prize(i.prize)}`));
      if (i.once.some(o => o.reached && !o.got)) d.append(el('p', 'abrRat', 'Eine einmalige Belohnung wartet unter „Modi“ bei den Serien.'));
      box.append(d);
    } else if (r.rank) {
      const k = r.rank, f = r.info, n = k.step - k.before.step, d = el('div', 'liga result');
      d.append(el('div', 'lgHead', `<span class="lgBadge"><b>${ROEM[k.league]}</b></span><div><h4>${f.name}</h4><p>${k.up ? 'Du bist aufgestiegen.' : f.top ? `Wertung ${fmt(k.rating)}, vorher ${fmt(k.before.rating)}` : n > 0 ? `${n === 1 ? 'Eine Stufe' : `${n} Stufen`} hinauf` : k.held ? 'Die Stufe hält, du stehst sicher' : n < 0 ? 'Eine Stufe hinab' : 'Unentschieden, die Stufe bleibt'}</p></div>`));
      if (!f.top) d.append(el('div', '', leiter(f)));
      if (k.up && f.once.some(o => o.league === k.league && !o.got)) d.append(el('p', 'abrRat', 'Eine Belohnung für die neue Liga wartet unter „Modi“ bei den Ligen.'));
      box.append(d);
    }
  }
  // „Nochmal“ nach einem Kampf im Modus
  function again(opts) {
    const p = ctx.profile();
    if (opts.series) { const i = M.seriesInfo(p, opts.series, ctx.today()); if (!i.run || i.done) { ctx.home(); sheet('serien'); return; } }
    const { decks, ...rest } = opts; void decks;
    const ev = opts.series === 'woche' ? M.seriesInfo(p, 'woche', ctx.today()).mode : opts.mode, type = M.EVENTS[ev] ? M.EVENTS[ev].deck : 'eigen';
    if (type === 'wahl' || type === 'dreier' || type === 'gross') { ctx.home(); launch(rest); } else ctx.start(rest);
  }
  const dot = () => { const p = ctx.profile(); return P.modeBonusOpen(p) || P.bossNext(p) >= 0 || M.openCount(p, ctx.today()) > 0 || ctx.survOpen() > 0; };

  return { sheet, launch, book, result, again, dot, runde, reihe, zettel, altePreise };
}
