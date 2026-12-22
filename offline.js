// Bilder im Offline-Speicher (sw.js): was fehlt noch, und alles auf einmal holen („Für unterwegs laden“)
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
  await new Promise(r => setTimeout(r, 500)); return stand();
}
