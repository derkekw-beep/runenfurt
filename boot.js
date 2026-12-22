// Läuft vor allem anderen, deshalb nur einfaches JavaScript.
// Bis das Spiel läuft, bleibt das Menü verdeckt: Es stünde sonst mit Stufe 1 und null Gold da, als wäre der Spielstand fort. Dauert es länger als
// zwei Sekunden (erster Besuch, große Bilddateien), sagt ein kleiner Hinweis, dass es lädt.
// Notbremse: Bricht der Start mit einem Fehler ab oder ist nach 25 Sekunden noch nichts da (z. B. Datei fehlt nach einem Update), kommt ein Hinweis
// mit „Neu laden“. Der Knopf setzt nur den Spiel-Code (Service Worker + Cache) zurück, und nur mit Netz: ohne wäre
// danach gar nichts mehr da. Bilder und der Spielstand im localStorage bleiben unangetastet.
(function () {
  // Übernimmt eine neue Fassung, während das Spiel noch lädt, gleich neu laden – sonst mischen sich alte und neue Dateien.
  // Sobald es läuft, entscheidet main.js (nie mitten im Kampf).
  var sw = navigator.serviceWorker, wurzel = document.documentElement, hint = null, box = null, SCHRIFT = '"Runenfurt Text",-apple-system,system-ui,sans-serif';
  if (sw && sw.controller) sw.addEventListener('controllerchange', function () { if (!window.__runenfurt) location.reload(); });
  // Fertig ist es auch, wenn das Gerät keine 3D-Grafik hat: Dann erklärt main.js, woran es liegt, und Neuladen hülfe nicht
  function fertig() { return !!window.__runenfurt || !!(document.body && document.body.classList.contains('ohneGl')); }
  var stil = document.createElement('style'); stil.textContent = '.startet #menu{visibility:hidden}'; document.head.appendChild(stil); wurzel.classList.add('startet');
  (function schau() {
    if (!fertig()) { requestAnimationFrame(schau); return; }
    wurzel.classList.remove('startet'); if (hint) { hint.remove(); hint = null; } kasten(null);
  })();
  setTimeout(function () {
    if (fertig() || box) return;
    hint = document.createElement('div');
    hint.setAttribute('role', 'status');
    hint.style.cssText = 'position:fixed;left:50%;top:50%;transform:translate(-50%,-50%);z-index:98;padding:9px 16px;background:#0b0e0fe6;box-shadow:inset 0 0 0 1px #59656a;color:#ece3cf;font:700 15px ' + SCHRIFT;
    hint.textContent = 'Runenfurt lädt …';
    document.body.appendChild(hint);
  }, 2000);
  // Kasten am unteren Rand mit einer Taste; kasten(null) nimmt ihn weg. Auch main.js benutzt ihn, wenn das Gerät dem Spiel die Grafik entzieht
  function kasten(satz, tat) {
    if (box) { box.remove(); box = null; }
    if (!satz) return null;
    box = document.createElement('div');
    box.setAttribute('role', 'alert');
    box.style.cssText = 'position:fixed;left:16px;right:16px;bottom:calc(40px + env(safe-area-inset-bottom));z-index:99;padding:18px 16px 16px;background:#1d2326;box-shadow:0 0 0 1px #6f7b80,0 0 0 3px #0a0c0d,0 0 0 4px #4a5559;color:#ece3cf;font:500 16px/1.4 ' + SCHRIFT;
    var text = document.createElement('span'), b = document.createElement('button'); text.textContent = satz; b.textContent = 'Neu laden';
    b.style.cssText = 'display:block;width:100%;min-height:48px;margin:14px 0 0;border:0;text-align:center;background:#cf9f57;color:#17130c;font:700 16px ' + SCHRIFT;
    b.onclick = function () { if (tat) tat(b, text); else location.reload(); };
    box.appendChild(text); box.appendChild(b); document.body.appendChild(box);
    return box;
  }
  window.__kasten = kasten;
  var spaet = setTimeout(nichtGestartet, 25000);
  function nichtGestartet() {
    if (fertig() || box) return;
    if (hint) { hint.remove(); hint = null; }
    kasten('Das Spiel ist nicht richtig gestartet. Dein Spielstand ist sicher.', repariere);
  }
  // Ein Skript fehlt oder ist kaputt: nicht erst nach 25 Sekunden sagen. Fehlende Bilder halten nichts auf; läuft das Spiel trotzdem noch an, geht der Kasten von selbst weg
  function fehler(e) {
    var z = e.target; if (fertig() || (z && z !== window && z.tagName && z.tagName !== 'SCRIPT')) return;
    clearTimeout(spaet); spaet = setTimeout(nichtGestartet, 1500);
  }
  window.addEventListener('error', fehler, true); window.addEventListener('unhandledrejection', fehler);
  function repariere(b, text) {
    var neu = function () { location.reload(); };
    b.disabled = true; b.textContent = 'Einen Augenblick …';
    // sw.js liegt nie im Speicher: Kommt sie an, ist Netz da
    Promise.race([fetch('./sw.js', { cache: 'no-store' }), new Promise(function (_, nein) { setTimeout(nein, 8000); })]).then(function (r) { if (!r.ok) throw r; reset(); }).catch(function () {
      text.textContent = 'Das Spiel ist nicht richtig gestartet, und für die Reparatur fehlt das Netz. Dein Spielstand ist sicher. Versuche es mit Verbindung noch einmal.';
      b.disabled = false; b.textContent = 'Neu laden';
    });
    // Nur was zu Runenfurt gehört: Unter derselben Adresse können andere Seiten mit eigenem Speicher liegen
    function reset() {
      var p1 = sw ? sw.getRegistration().then(function (r) { return r && r.unregister(); }) : Promise.resolve();
      var p2 = window.caches ? caches.keys().then(function (ks) { return Promise.all(ks.map(function (k) { return k.indexOf('runenfurt-') !== 0 || k === 'runenfurt-bilder' ? null : caches.delete(k); })); }) : Promise.resolve();
      Promise.all([p1, p2]).then(neu, neu);
    }
  }
})();
