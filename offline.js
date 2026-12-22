// Bilder im Offline-Speicher (sw.js): was fehlt noch, alles auf einmal holen („Für unterwegs laden“) und still nachholen, was der nächste Kampf braucht
const MB = /*MB*/{"ui/karten":0.068,"ui/orte":0.052,"ui/feldherren":0.187,"engine/assets/arena":0.027,"engine/assets/units":0.267}/*Ende*/;   // mittlere Größe einer Datei je Ordner, schreibt werkstatt/auslieferung.py
const ALLES = 'runenfurt-unterwegs';   // gemerkt, wenn einmal alles gespeichert war
const frage = (neu = false) => new Promise((ok, nein) => {
  const w = 'serviceWorker' in navigator && navigator.serviceWorker.controller; if (!w) { nein(new Error('kein Offline-Speicher')); return; }
  const k = new MessageChannel(), t = setTimeout(() => nein(new Error('keine Antwort')), 6000); k.port1.onmessage = e => { clearTimeout(t); ok(e.data); }; w.postMessage({ t: 'bilder', neu }, [k.port2]);
});
export const bereit = () => 'serviceWorker' in navigator && !!navigator.serviceWorker.controller;
const lage = d => ({ alle: d.alle.length, da: d.alle.length - d.fehlen.length, voll: !!d.voll, mb: d.fehlen.reduce((s, p) => s + (MB[p.slice(0, p.lastIndexOf('/'))] || 0.2), 0) });   // voll: Das Gerät hat keinen Platz mehr · mb: was noch fehlt
export const stand = async () => lage(await frage());
// Holt alles Fehlende, vier Dateien zugleich; schritt(da, alle) nach jeder Datei. Wirft nichts: fehlt am Ende etwas, sagt es stand()
// Angekommen heißt nicht abgelegt: Alle zwanzig Dateien zählt es nach, was wirklich im Speicher liegt, und hört auf, wenn der voll ist
// Läuft schon ein Vorgang (das Blatt ging zu und wieder auf), hängt sich der zweite Aufruf an, statt neu zu beginnen
let lauf = null;
export const laeuft = () => !!lauf;
export function laden(schritt) {
  if (lauf) { lauf.schritt = schritt; return lauf.ende; }
  const L = lauf = { schritt }; L.ende = hole((da, alle) => L.schritt(da, alle)).finally(() => { lauf = null; });
  return L.ende;
}
async function hole(schritt) {
  const d = await frage(true), offen = [...d.fehlen]; let da = d.alle.length - offen.length, n = 0;
  await Promise.all([0, 1, 2, 3].map(async () => { while (offen.length) { const p = offen.shift(); try { const r = await fetch(`./${p}`); if (r.ok) { await r.blob(); schritt(++da, d.alle.length); if (++n % 20 === 0) { const s = await stand(); if (s.voll) { offen.length = 0; da = s.da; } } } } catch { /* später noch einmal */ } } }));
  await new Promise(r => setTimeout(r, 500)); const s = await stand();
  if (s.da >= s.alle) try { localStorage.setItem(ALLES, '1'); } catch { /* dann eben ohne */ }
  return s;
}
// Still im Hintergrund, eine Datei nach der anderen: die fehlenden aus pfade. War schon einmal alles gespeichert, holt es nach einem Update auch alles
// wieder – außer es ist viel, dann nur pfade (niemand lädt ungefragt große Mengen über Mobilfunk). darf(): gerade kein Kampf. Gibt zurück, wie viele Bilder dem, der alles hatte, noch fehlen
export async function nachholen(pfade, darf) {
  if (!('serviceWorker' in navigator)) return 0;
  await navigator.serviceWorker.ready; const warte = ms => new Promise(r => setTimeout(r, ms));
  for (let i = 0; i < 20 && !bereit(); i++) await warte(500);
  let alles = false; try { alles = localStorage.getItem(ALLES) === '1'; } catch { /* egal */ }
  const { fehlen, hatteAlles } = await frage(); if (hatteAlles && !alles) { alles = true; try { localStorage.setItem(ALLES, '1'); } catch { /* dann eben ohne */ } }   // schon in der alten Fassung alles geladen (sw.js)
  const wenig = alles && fehlen.length <= 45, offen = wenig ? fehlen : fehlen.filter(p => pfade.includes(p)); let n = 0;
  for (const p of offen) { while (!darf()) await warte(2000); try { const r = await fetch(`./${p}`); if (r.ok) { await r.blob(); n++; } } catch { break; } }   // kein Netz: beim nächsten Start wieder
  return alles ? fehlen.length - n : 0;
}
