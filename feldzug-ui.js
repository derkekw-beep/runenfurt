// Feldzug und Feldherren: Marschkarte, Lagebesprechung, Feldherrenwahl, Auftragsanzeige im Kampf und Abrechnung.
// Die Regeln stehen in feldzug.js und taktik.js; main.js reicht seine Bausteine als ctx herein.
import * as F from './feldzug.js';
import * as TK from './taktik.js';

export function createFeldzugUi(ctx) {
  const { el, sfx, P } = ctx, feld = () => ctx.profile().feld;
  const roem = ['I', 'II', 'III', 'IV', 'V'];
  const kerben = (n, of = 3) => `<span class="kerben" aria-label="${n} von ${of} Zielen">${Array.from({ length: of }, (_, i) => `<i class="${i < n ? 'on' : ''}"></i>`).join('')}</span>`;
  const lohnText = r => { const t = ctx.rewardParts(r); return `${t.ico}<b>${t.name}</b>`; };

  // Zeile auf dem Hauptbildschirm
  function zeile() {
    const f = feld(), m = F.naechster(f);
    document.querySelector('#feldKopf').className = `fh kopf ${f.held}`;
    document.querySelector('#feldName').textContent = m ? m.name : 'Der Feldzug ist gewonnen';
    document.querySelector('#feldInfo').textContent = m ? `Feldzug, Kapitel ${roem[m.kap]}: ${F.KAPITEL[m.kap].name}` : `${F.alleSterne(f)} von ${F.EINSAETZE.length * 3} Zielen erreicht`;
  }

  // Marschkarte: Kapitel untereinander, Einsätze als Wegmarken
  function karte() {
    const f = feld(), d = el('div', 'fzKarte'), nx = F.naechster(f);
    d.append(el('div', 'fzKopf', `<h3>Feldzug</h3><p class="small">${F.alleSterne(f)} von ${F.EINSAETZE.length * 3} Zielen erreicht</p>`));
    const h = el('button', 'fzHeld press', `<span class="fh ${f.held}"></span><span><b>${TK.FELDHERREN[f.held].name}</b><small>führt dein Heer. Tippe, um zu wechseln.</small></span><span class="ico pfeilR"></span>`); h.addEventListener('click', () => { sfx('click'); wahl(karte); }); d.append(h);
    F.KAPITEL.forEach((k, i) => {
      const L = F.EINSAETZE.filter(m => m.kap === i), auf = F.offen(f, L[0].id), box = el('section', `fzKap${auf ? '' : ' zu'}`, `<h4><span>${roem[i]}</span>${k.name}</h4><p>${auf ? k.text : 'Noch weiß niemand, was dahinter liegt.'}</p>`);
      if (auf) { const w = el('div', 'fzWeg'); for (const m of L) {
        const o = F.offen(f, m.id), n = F.sterne(f, m.id), b = el('button', `fzEin press${nx === m ? ' jetzt' : ''}${o ? '' : ' zu'}${n ? ' da' : ''}`, `<i class="marke"></i><span><b>${o ? m.name : 'Unbekannt'}</b><small>${o ? `${F.ART[m.art][0]}${m.frei && !F.geschafft(f, m.id) ? ' · ein Feldherr wartet' : ''}` : 'Erst den Einsatz davor gewinnen'}</small></span>${o ? kerben(n) : '<span class="ico lock"></span>'}`);
        b.disabled = !o; b.addEventListener('click', () => { sfx('click'); lage(m); }); w.append(b); } box.append(w); }
      d.append(box);
    });
    const r = el('div', 'btns one'); r.append(ctx.closeBtn()); d.append(r); ctx.sheet(d);
    const j = d.querySelector('.fzEin.jetzt'); if (j) j.scrollIntoView({ block: 'center' });
  }

  // Lagebesprechung vor einem Einsatz
  function lage(m) {
    const f = feld(), bits = f.st[m.id] || 0, d = el('div', 'fzLage'), A = F.aufstellung(m, P.towerLevel(ctx.profile()), P.startLevel), lvl = A.levels.lvl, mein = P.towerLevel(ctx.profile());
    d.append(el('div', 'fzBild', `<h3>${m.name}</h3>`)); d.firstChild.style.backgroundImage = `url(./ui/orte/${String(m.ort + 1).padStart(2, '0')}.webp)`;
    d.append(el('p', 'fzText', m.text));
    const zeig = m.boss ? [m.boss.unit] : [], feind = el('div', 'fzFeind', `${m.feldherr ? `<span class="fh ${m.feldherr}"></span>` : ''}<span><small>Gegner</small><b>${m.gegner}</b><small>${m.feldherr ? `folgt dem Banner von ${TK.FELDHERREN[m.feldherr].name}, ` : ''}Stufe ${lvl}${lvl > mein + 1 ? ', deutlich über deiner' : ''}</small></span>`); void zeig;
    d.append(feind);
    const z = el('ul', 'fzZiele'); [[F.ART[m.art][1] + (m.punkte ? ` Bis ${m.punkte}.` : ''), 1], [F.zielText(m.ziele[0]), 2], [F.zielText(m.ziele[1]), 4]].forEach(([t, b], i) => z.append(el('li', bits & b ? 'on' : '', `<i></i><span>${t}</span>${i ? `<em>${bits & b ? '' : '<span class="ico gem"></span>5'}</em>` : ''}`))); d.append(z);
    if (!(bits & 1)) d.append(el('p', 'fzLohn', `<span>Für den Sieg</span>${lohnText(m.lohn)}${m.frei ? `<span class="fzFrei"><span class="fh ${m.frei}"></span>${TK.FELDHERREN[m.frei].name} schließt sich an</span>` : ''}`));
    const h = el('button', 'fzHeld press', `<span class="fh ${f.held}"></span><span><b>${TK.FELDHERREN[f.held].name}</b><small>${TK.FELDHERREN[f.held].befehl}: ${TK.FELDHERREN[f.held].text}</small></span><span class="ico pfeilR"></span>`); h.addEventListener('click', () => { sfx('click'); wahl(() => lage(m)); }); d.append(h);
    const r = el('div', 'btns'), zur = el('button', 'btn', 'Zur Karte'), los = el('button', 'btn primary', 'Ausrücken');
    zur.addEventListener('click', () => { sfx('click'); karte(); }); los.addEventListener('click', () => { sfx('horn'); ctx.start({ feld: m.id }); }); r.append(zur, los); d.append(r); ctx.sheet(d);
  }

  // Feldherr wählen
  function wahl(dann) {
    const f = feld(), hat = F.helden(f), d = el('div', 'fzWahl', '<h3>Wer führt?</h3><p class="small">Ein Feldherr gilt in jeder Schlacht. Sein Befehl lädt sich mit der Kraft auf, die du ausgibst.</p>');
    for (const id of TK.FELDHERR_IDS) {
      const H = TK.FELDHERREN[id], da = hat.includes(id), ab = F.heldAb(id), b = el('button', `fzFh press${f.held === id ? ' on' : ''}${da ? '' : ' zu'}`, `<span class="fh ${id}"></span><span><b>${H.name}</b><em>${H.titel}</em>${da ? `<small>${H.wesen}</small><small class="bef"><span class="ico ${id}"></span><strong>${H.befehl}</strong> ${H.text}</small>` : `<small>Schließt sich nach „${ab ? ab.name : ''}“ an (Kapitel ${ab ? roem[ab.kap] : ''}).</small>`}</span>`);
      b.disabled = !da; b.addEventListener('click', () => { f.held = id; ctx.save(); sfx('click'); zeile(); if (dann) dann(); else ctx.closeSheet(); }); d.append(b);
    }
    const r = el('div', 'btns one'), z = el('button', 'btn', 'Zurück'); z.addEventListener('click', () => { sfx('click'); if (dann) dann(); else ctx.closeSheet(); }); r.append(z); d.append(r); ctx.sheet(d);
  }

  // Auftragszeile im Kampf
  const box = document.querySelector('#auftrag'), tx = box.firstElementChild, za = box.querySelector('.a'), zb = box.querySelector('.b'); let alt = '';
  function anzeige(g) {
    const s = g && g.regie && !g.over ? g.regie.stand(g) : null; box.hidden = !s; if (!s) { alt = ''; return; }
    if (alt !== s.text) { alt = s.text; tx.textContent = s.text; box.classList.toggle('boss', !!s.boss); }
    za.style.width = `${Math.min(100, (s.a || 0) * 100)}%`; zb.style.width = `${Math.min(100, (s.b || 0) * 100)}%`;
  }

  // Nach dem Kampf: buchen und Belohnung zeigen
  function ergebnis(d, g, id) {
    const m = F.einsatz(id), bits = F.auswertung(g), f = feld(), r = F.buche(f, id, bits), p = ctx.profile();
    const z = el('ul', 'fzZiele'); [[F.ART[m.art][1], 1], [F.zielText(m.ziele[0]), 2], [F.zielText(m.ziele[1]), 4]].forEach(([t, b]) => z.append(el('li', `${bits & b ? 'on' : ''}${r.neu & b ? ' neu' : ''}`, `<i></i><span>${t}</span>`))); d.append(z);
    let loot = null; if (r.lohn) loot = P.grantReward(p, m.lohn); if (r.stern) p.gems += r.stern;
    if (r.lohn || r.stern) d.append(el('p', 'fzLohn', `${r.lohn ? lohnText(m.lohn) : ''}${r.stern ? `<span class="ico gem"></span><b>${r.stern} Runensplitter</b>` : ''}`));
    if (r.frei) d.append(el('div', 'fzNeu', `<span class="fh ${r.frei}"></span><span><b>${TK.FELDHERREN[r.frei].name}</b><em>${TK.FELDHERREN[r.frei].titel}</em><small>${TK.FELDHERREN[r.frei].lore}</small><small>Ab sofort kannst du ${TK.FELDHERREN[r.frei].name.split(' ')[0]} als Feldherrn wählen.</small></span>`));
    ctx.save(); zeile(); return { loot, weiter: g.winner === 0 ? F.naechster(f) : m, sieg: g.winner === 0 };
  }
  document.querySelector('#feldBtn').addEventListener('click', () => { sfx('click'); karte(); });
  return { zeile, karte, lage, wahl, anzeige, ergebnis };
}
