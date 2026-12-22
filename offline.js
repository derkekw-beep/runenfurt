// Bilder im Offline-Speicher (sw.js): was fehlt noch, alles auf einmal holen („Für unterwegs laden“) und still nachholen, was der nächste Kampf braucht
export const MB_JE_BILD = /*MB*/0.25/*Ende*/;   // Durchschnitt, schreibt werkstatt/auslieferung.py
const ALLES = 'runenfurt-unterwegs';   // gemerkt, wenn einmal alles gespeichert war
const frage = () => new Promise((ok, nein) => {
  const w = 'serviceWorker' in navigator && navigator.serviceWorker.controller; if (!w) { nein(new Error('kein Offline-Speicher')); return; }
  const k = new MessageChannel(), t = setTimeout(() => nein(new Error('keine Antwort')), 6000); k.port1.onmessage = e => { clearTimeout(t); ok(e.data); }; w.postMessage({ t: 'bilder' }, [k.port2]);
});
export const bereit = () => 'serviceWorker' in navigator && !!navigator.serviceWorker.controller;
export async function stand() { const d = await frage(); return { alle: d.alle.length, da: d.alle.length - d.fehlen.length }; }
// Holt alles Fehlende, vier Dateien zugleich; schritt(da, alle) nach jeder Datei. Wirft nichts: fehlt am Ende etwas, sagt es stand()
export async function laden(schritt) {
  const d = await frage(), offen = [...d.fehlen]; let da = d.alle.length - offen.length;
  await Promise.all([0, 1, 2, 3].map(async () => { while (offen.length) { const p = offen.shift(); try { const r = await fetch(`./${p}`); if (r.ok) { await r.blob(); schritt(++da, d.alle.length); } } catch { /* später noch einmal */ } } }));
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
  const { fehlen } = await frage(), wenig = alles && fehlen.length <= 45, offen = wenig ? fehlen : fehlen.filter(p => pfade.includes(p)); let n = 0;
  for (const p of offen) { while (!darf()) await warte(2000); try { const r = await fetch(`./${p}`); if (r.ok) { await r.blob(); n++; } } catch { break; } }   // kein Netz: beim nächsten Start wieder
  return alles ? fehlen.length - n : 0;
}
