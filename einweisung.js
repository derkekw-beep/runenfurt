// Einweisung: fünf Schritte mit gezeichneten Lageplänen statt einer Textwand. Jedes Bild zeigt genau eine Sache; was sich bewegt,
// bewegt sich einmal beim Aufschlagen und bleibt dann stehen (Antippen spielt es noch einmal). Stil: stil/wege.css, Abschnitt „Einweisung“.
import { WAFFEN, RUESTUNGEN, RANG, FELDHERREN, STEIN_KRAFT, WAFFE_GUT, WAFFE_SCHLECHT } from './taktik.js';
import { CARDS } from './cards.js';

// ---- Feder und Tinte: Striche mit leicht zittriger Hand, immer gleich gezeichnet -------------------------------------
const TINTE = '#33240f', BLAU = '#274a86', ROT = '#96281d';
let keim = 7; const zitter = n => { keim = (keim * 16807) % 2147483647; return (keim / 2147483647 - 0.5) * 2 * n; };
const r1 = v => Math.round(v * 10) / 10;
function bahn(p, n = 1.1) { let d = `M${r1(p[0][0])} ${r1(p[0][1])}`; for (let i = 1; i < p.length; i++) { const [ax, ay] = p[i - 1], [bx, by] = p[i]; d += `Q${r1((ax + bx) / 2 + zitter(n * 1.6))} ${r1((ay + by) / 2 + zitter(n * 1.6))} ${r1(bx + zitter(n * 0.5))} ${r1(by + zitter(n * 0.5))}`; } return d; }
const strich = (p, w = 1.6, f = TINTE, x = '') => `<path d="${bahn(p)}" fill="none" stroke="${f}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${x}/>`;
const flaeche = (p, f, o = 0.3) => `<path d="${bahn([...p, p[0]])}Z" fill="${f}" fill-opacity="${o}"/>`;
const doppelt = (p, w = 1.5, f = TINTE) => strich(p, w, f) + strich(p, w * 0.55, f, 'opacity=".6"');

function turm(x, y, f, g = 1) {   // Türmchen in Ansicht: Zinnen, Schaft, Tor; getuscht in der Farbe seiner Seite
  const q = (a, b) => [x + a * g, y + b * g], um = [q(-11, 0), q(-9, -20), q(-13, -22), q(-13, -31), q(-8, -31), q(-8, -27), q(-3, -27), q(-3, -31), q(3, -31), q(3, -27), q(8, -27), q(8, -31), q(13, -31), q(13, -22), q(9, -20), q(11, 0), q(-11, 0)];
  return flaeche(um, '#e9dab4', 0.95) + flaeche(um, f, 0.5) + strich(um, 1.5) + flaeche([q(-4, 0), q(-4, -8), q(0, -11), q(4, -8), q(4, 0)], TINTE, 0.8) + [-14, -8, -3].map(s => strich([q(12, s), q(17, s + 5)], 1, TINTE, 'opacity=".55"')).join('');
}
const baum = (x, y) => strich([[x, y], [x, y - 6]], 1.4) + strich([[x - 6, y - 5], [x, y - 17], [x + 6, y - 5], [x - 6, y - 5]], 1.3) + strich([[x + 1, y - 13], [x + 4, y - 7]], 0.8);
const huegel = (x, y) => strich([[x - 13, y], [x - 5, y - 8], [x + 3, y - 8], [x + 12, y]], 1.2) + strich([[x + 3, y - 6], [x + 6, y - 1]], 0.8);
function bruecke(x, w = 21) { let s = flaeche([[x - w, 121], [x + w, 121], [x + w, 179], [x - w, 179]], '#d9c698', 1); for (let y = 127; y < 178; y += 7) s += strich([[x - w + 2, y], [x + w - 2, y + zitter(1)]], 1, TINTE, 'opacity=".7"'); return s + doppelt([[x - w, 119], [x - w, 181]], 2) + doppelt([[x + w, 119], [x + w, 181]], 2); }
function plan(mitte = true) {   // die Furt von oben: Fluss, zwei Brücken, je drei Türme
  keim = 7; let s = ''; const N = 9, ob = [], un = [];
  for (let i = -2; i <= N + 1; i++) { const x = -10 + i * 42; ob.push([x, 128 + zitter(4)]); un.push([x, 172 + zitter(4)]); }
  s += flaeche([...ob, ...un.slice().reverse()], '#4e6d78', 0.42) + doppelt(ob, 2) + doppelt(un, 2);
  for (const [x, y] of [[22, 146], [60, 158], [142, 143], [180, 152], [215, 163], [160, 164], [242, 147], [330, 144], [346, 160], [120 + 14, 156]]) s += strich([[x - 8, y], [x - 4, y - 2.5], [x, y], [x + 4, y - 2.5], [x + 8, y]], 1, '#2f4c57', 'opacity=".7"');
  s += bruecke(90) + bruecke(270);
  if (mitte) { for (const [x, y] of [[20, 60], [34, 68], [18, 84], [338, 54], [326, 66], [342, 78], [338, 214], [326, 226], [18, 212], [30, 222]]) s += baum(x, y); for (const [x, y] of [[146, 76], [232, 70], [140, 236], [234, 214]]) s += huegel(x, y); }
  s += `<g class="weg">${strich([[90, 182], [90, 214]], 1.3, TINTE, 'stroke-dasharray="4 5" opacity=".6"')}${strich([[270, 182], [270, 214]], 1.3, TINTE, 'stroke-dasharray="4 5" opacity=".6"')}${strich([[270, 118], [270, 92]], 1.3, TINTE, 'stroke-dasharray="4 5" opacity=".6"')}</g>`;
  if (mitte) s += turm(90, 84, ROT) + turm(270, 84, ROT) + turm(180, 57, ROT, 1.3) + turm(90, 250, BLAU) + turm(270, 250, BLAU) + turm(180, 281, BLAU, 1.25);
  return s;
}
const svg = (inhalt, passen = 'slice') => `<svg viewBox="0 0 360 300" preserveAspectRatio="xMidYMid ${passen}" aria-hidden="true">${inhalt}</svg>`;
const wort = (x, y, t, f, n = 19, a = 'start') => `<text x="${x}" y="${y}" fill="${f}" font-size="${n}" text-anchor="${a}">${t}</text>`;
const stein = (x, y, cls) => `<g class="furtstein ${cls}">${flaeche([[x - 15, y + 18], [x - 17, y - 14], [x - 8, y - 32], [x + 7, y - 35], [x + 16, y - 16], [x + 15, y + 18]], '#c9b98f', 1)}<path class="glut" d="M${x - 15} ${y + 18}L${x - 17} ${y - 14}L${x - 8} ${y - 32}L${x + 7} ${y - 35}L${x + 16} ${y - 16}L${x + 15} ${y + 18}Z"/>${doppelt([[x - 15, y + 18], [x - 17, y - 14], [x - 8, y - 32], [x + 7, y - 35], [x + 16, y - 16], [x + 15, y + 18], [x - 15, y + 18]], 1.8)}${strich([[x - 4, y + 9], [x - 4, y - 22]], 2.6)}${strich([[x - 4, y - 21], [x + 6, y - 13]], 2.4)}${strich([[x - 4, y - 10], [x + 6, y - 2]], 2.4)}</g>`;
const mann = (x, y, f, cls = '') => `<g class="mann ${cls}"><circle cx="${x}" cy="${y}" r="9.5" fill="${f}" stroke="${TINTE}" stroke-width="1.6"/><path d="M${x - 4.5} ${y + 4.5}L${x + 4.5} ${y - 4.5}M${x - 4.5} ${y + 0.5}L${x - 0.5} ${y + 4.5}" stroke="#f3e6c4" stroke-width="2" fill="none"/></g>`;

const pz = v => Math.round(Math.abs(v - 1) * 100);

// ctx: { el, sfx, cardEl, profile(), save(), openSheet, closeSheet, setDismiss, start(opts), einsatzOffen() }
export function createEinweisung(ctx) {
  const { el, sfx } = ctx;
  const icon = (n, cls = '') => `<span class="ico ${n}${cls ? ` ${cls}` : ''}"></span>`;
  // Die Bilder: jede Funktion füllt das Bildfeld
  const bilder = {
    feld(b) {
      b.classList.add('perg');
      b.innerHTML = svg(plan() + wort(180, 112, 'Feind', ROT, 20, 'middle') + wort(180, 200, 'Deine Seite', BLAU, 20, 'middle')
        + `<path class="route" pathLength="1" d="M90 206C88 190 91 165 90 150S91 118 90 101" fill="none" stroke="${BLAU}" stroke-width="3" stroke-linecap="round"/><path class="spitze" d="M83 108L90 95L97 108Z" fill="${BLAU}"/><path class="zug" pathLength="1" d="M262 262C222 262 150 240 104 216" fill="none" stroke="${TINTE}" stroke-width="2.6" stroke-linecap="round"/><path class="spitze a" d="M113 212L99 213L108 225Z" fill="${TINTE}"/>` + mann(90, 206, BLAU, 'los'), 'meet');   // ganz zeigen: Fluss und Ufer laufen über den Rand des Plans hinaus
      const k = ctx.cardEl(CARDS.eisenwaechter ? 'eisenwaechter' : ctx.profile().deck[0], { tag: 'div', rune: null }); k.classList.add('hand'); const zieh = k.cloneNode(true); zieh.classList.replace('hand', 'zieh'); b.append(k, zieh);
    },
    kraft(b) {
      const d = [...ctx.profile().deck].sort((x, y) => CARDS[x].cost - CARDS[y].cost), wahl = [d[0], d[3], d[d.length - 1]], ziel = Math.max(2, CARDS[wahl[2]].cost - 1);
      const reihe = el('div', 'kReihe'); for (const id of wahl) { const c = ctx.cardEl(id, { tag: 'div', rune: null }); c.dataset.kosten = CARDS[id].cost; reihe.append(c); }
      const leiste = el('div', 'kLeiste', `<b>${ziel}</b><span><i style="width:${ziel * 10}%"></i></span>`); b.append(reihe, leiste);
      const zahl = leiste.firstChild, balken = leiste.querySelector('i'), setze = v => { zahl.textContent = Math.floor(v); balken.style.width = `${v * 10}%`; for (const c of reihe.children) c.classList.toggle('arm', Number(c.dataset.kosten) > v + 0.001); };
      if (ctx.ruhig()) { setze(ziel); return; }
      const t0 = performance.now(), lauf = now => { if (!leiste.isConnected) return; const v = Math.min(ziel, 0.6 + (now - t0) / 620); setze(v); if (v < ziel) requestAnimationFrame(lauf); }; setze(0.6); requestAnimationFrame(lauf);
    },
    steine(b) {
      b.classList.add('perg');
      b.innerHTML = svg(`<g transform="translate(66 -106) scale(1.72)">${plan(false)}${baum(-22, 104)}${baum(-10, 99)}${huegel(20, 96)}${huegel(150, 208)}</g><circle class="kreis blau" cx="178" cy="152" r="98"/><g transform="translate(-24 -82) scale(1.55)">${stein(98, 154, 'mein')}</g>`
        + `<g transform="translate(-10 -80) scale(1.5)">${mann(166, 101, ROT)}</g><g transform="translate(-10 -80) scale(1.5)">${mann(150, 172, BLAU, 'an')}</g><g class="plus">${wort(18, 272, `+${Math.round(STEIN_KRAFT * 100)} % Kraft`, BLAU, 26)}</g>`);
    },
    waffen(b) {
      b.classList.add('perg');
      b.append(el('table', 'waffenPlan', `<tr><th>Waffe</th><th class="gut">stark gegen</th><th class="schlecht">schwach gegen</th></tr>${Object.entries(WAFFEN).map(([k, w]) => { const zelle = (l, c) => `<td class="${c}">${l.map(r => `<span>${icon(r)}${RUESTUNGEN[r].name}</span>`).join('')}</td>`; return `<tr><th>${icon(k)}${w.name}</th>${zelle(w.gut, 'gut')}${zelle(w.schlecht, 'schlecht')}</tr>`; }).join('')}`));
    },
    befehl(b) {
      const id = ctx.profile().feld.held, H = FELDHERREN[id];
      b.append(el('div', 'befehlBild', `<span class="siegel"><span class="fh ${id}"></span><span class="lad"></span></span><span><small>${H.name}</small><b>${H.befehl}</b><small>${H.text}</small></span>`),
        el('div', 'range', RANG.name.map((n, i) => `<div style="--h:${i}"><span class="winkel">${'<i></i>'.repeat(i)}</span><span class="sockel">${i ? `+${i * Math.round(RANG.leben * 100)} %` : ''}</span><small>${n}</small></div>`).join('')));
    },
  };
  const SCHRITTE = [
    ['feld', 'Schick Truppen ins Feld', () => 'Zieh eine Karte auf deine Seite des Flusses. Die Truppe marschiert von allein los und greift an, was im Weg steht. Zauber wirken auf dem ganzen Feld. Jeder gebrochene Turm bringt eine Krone. Nach drei Minuten gewinnt, wer mehr davon hat. Fällt ein Bergfried, ist es sofort vorbei.'],
    ['kraft', 'Teil dir die Kraft ein', () => 'Jede Karte kostet Kraft, die Zahl steht oben links. Der Balken füllt sich von selbst, in der letzten Minute doppelt so schnell. Gib nicht alles auf einmal aus: Wer leer ist, kann nicht antworten.'],
    ['steine', 'Halte die Furtsteine', () => `Neben jeder Brücke steht ein Furtstein. Bleibt deine Truppe dort kurz unter sich, gehört er dir, auch wenn sie weiterzieht. Jeder Stein füllt deine Kraft ${Math.round(STEIN_KRAFT * 100)} Prozent schneller. Fliegende Truppen zählen nicht.`],
    ['waffen', 'Nimm die richtige Waffe', () => `Jede Truppe führt eine Waffe, ihr Zeichen steht auf der Karte in deiner Hand. Jede trägt auch eine Rüstung. Die richtige Waffe trifft ${pz(WAFFE_GUT)} Prozent härter, die falsche ${pz(WAFFE_SCHLECHT)} Prozent schwächer. Schick Speere gegen Stahl und Hämmer gegen Knochen.`],
    ['befehl', 'Führe sie an', () => 'Ausgegebene Kraft lädt den Befehl deines Feldherrn auf. Leuchtet sein Bild, tipp darauf. Truppen, die Gegner fällen, steigen im Dienstgrad und werden mit jedem Rang zäher und stärker. Hol sie heil zurück.'],
  ];

  // then: wohin es danach geht (Modi); ohne then führt der letzte Schritt in den ersten Einsatz des Feldzugs
  return function zeige(then) {
    let i = 0; const erst = !then && ctx.einsatzOffen();
    const merke = () => { ctx.profile().seenHelp = true; ctx.save(); ctx.closeSheet(); ctx.setDismiss(null); };
    const d = el('div', 'einweisung'), bild = el('div', 'ewBild'), kopf = el('h3'), text = el('p'), kerben = el('span', 'ewStand'), zur = el('button', 'btn', 'Zurück'), vor = el('button', 'btn primary'), aus = el('button', 'ewAus', then ? 'Überspringen' : 'Schließen');
    const zeig = () => {
      const [k, t, s] = SCHRITTE[i]; bild.className = `ewBild ${k}`; bild.replaceChildren(); bilder[k](bild); kopf.textContent = t; text.textContent = s();
      kerben.innerHTML = SCHRITTE.map((_, n) => `<i class="${n <= i ? 'on' : ''}"></i>`).join(''); kerben.setAttribute('aria-label', `Schritt ${i + 1} von ${SCHRITTE.length}`);
      zur.disabled = i === 0; vor.textContent = i < SCHRITTE.length - 1 ? 'Weiter' : erst ? 'In den ersten Einsatz' : then ? 'In die Schlacht' : 'Verstanden'; aus.hidden = i === SCHRITTE.length - 1 && !erst;
    };
    const geh = n => { if (n < 0) return; if (n >= SCHRITTE.length) { sfx(erst || then ? 'horn' : 'click'); merke(); if (then) then(); else if (erst) ctx.start({ feld: '1-1' }); return; } sfx('flip'); i = n; zeig(); };
    zur.addEventListener('click', () => geh(i - 1)); vor.addEventListener('click', () => geh(i + 1)); aus.addEventListener('click', () => { sfx('click'); merke(); if (then) then(); });
    bild.addEventListener('click', zeig);
    let x0 = null; d.addEventListener('pointerdown', e => { x0 = e.clientX; }); d.addEventListener('pointerup', e => { const w = x0 == null ? 0 : e.clientX - x0; x0 = null; if (Math.abs(w) > 60 && !(w < 0 && i === SCHRITTE.length - 1)) geh(i + (w < 0 ? 1 : -1)); });
    const btns = el('div', 'btns'); btns.append(zur, vor); const fuss = el('div', 'ewText'); fuss.append(kopf, text); d.append(bild, aus, kerben, fuss, btns);
    ctx.setDismiss(then ? null : merke); zeig(); ctx.openSheet(d, false);
  };
}
