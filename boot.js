// Läuft vor allem anderen, deshalb nur einfaches JavaScript.
// Lädt das Spiel länger als zweieinhalb Sekunden (erster Besuch, große Bilddateien), zeigt ein kleiner Hinweis, dass es lädt.
// Notbremse: Startet das Spiel gar nicht (z. B. Datei fehlt nach einem Update), nach 25 Sekunden einen Hinweis
// mit „Neu laden“ zeigen. Der Knopf setzt nur den Spiel-Code (Service Worker + Cache) zurück, und nur mit Netz: ohne wäre
// danach gar nichts mehr da. Bilder und der Spielstand im localStorage bleiben unangetastet.
(function () {
  // Übernimmt eine neue Fassung, während das Spiel noch lädt, gleich neu laden – sonst mischen sich alte und neue Dateien.
  // Sobald es läuft, entscheidet main.js (nie mitten im Kampf).
  var sw = navigator.serviceWorker;
  if (sw && sw.controller) sw.addEventListener('controllerchange', function () { if (!window.__runenfurt) location.reload(); });
  var hint = null;
  setTimeout(function () {
    if (window.__runenfurt) return;
    hint = document.createElement('div');
    hint.setAttribute('role', 'status');
    hint.style.cssText = 'position:fixed;left:50%;transform:translateX(-50%);bottom:calc(96px + env(safe-area-inset-bottom));z-index:98;padding:9px 16px;background:#0b0e0fe6;box-shadow:inset 0 0 0 1px #59656a;color:#ece3cf;font:700 15px "Runenfurt Text",-apple-system,system-ui,sans-serif';
    hint.textContent = 'Runenfurt lädt …';
    document.body.appendChild(hint);
    var t = setInterval(function () { if (window.__runenfurt) { clearInterval(t); if (hint) { hint.remove(); hint = null; } } }, 300);
  }, 2500);
  setTimeout(function () {
    if (window.__runenfurt) return;
    if (hint) { hint.remove(); hint = null; }
    var box = document.createElement('div');
    box.setAttribute('role', 'alert');
    box.style.cssText = 'position:fixed;left:16px;right:16px;bottom:calc(40px + env(safe-area-inset-bottom));z-index:99;padding:18px 16px 16px;background:#1d2326;box-shadow:0 0 0 1px #6f7b80,0 0 0 3px #0a0c0d,0 0 0 4px #4a5559;color:#ece3cf;font:500 16px/1.4 "Runenfurt Text",-apple-system,system-ui,sans-serif';
    var text = document.createTextNode('Das Spiel ist nicht richtig gestartet. Dein Spielstand ist sicher. '); box.appendChild(text);
    var b = document.createElement('button');
    b.textContent = 'Neu laden';
    b.style.cssText = 'display:block;width:100%;min-height:48px;margin:14px 0 0;border:0;background:#cf9f57;color:#17130c;font:700 16px "Runenfurt Text",-apple-system,system-ui,sans-serif';
    b.onclick = function () {
      var done = function () { location.reload(); };
      b.disabled = true; b.textContent = 'Einen Augenblick …';
      // sw.js liegt nie im Speicher: Kommt sie an, ist Netz da
      Promise.race([fetch('./sw.js', { cache: 'no-store' }), new Promise(function (_, nein) { setTimeout(nein, 8000); })]).then(function (r) { if (!r.ok) throw r; reset(); }).catch(function () {
        text.nodeValue = 'Das Spiel ist nicht richtig gestartet, und für die Reparatur fehlt das Netz. Dein Spielstand ist sicher. Versuche es mit Verbindung noch einmal. ';
        b.disabled = false; b.textContent = 'Neu laden'; b.onclick = done;
      });
      function reset() {
        var p1 = navigator.serviceWorker ? navigator.serviceWorker.getRegistrations().then(function (rs) { return Promise.all(rs.map(function (r) { return r.unregister(); })); }) : Promise.resolve();
        var p2 = window.caches ? caches.keys().then(function (ks) { return Promise.all(ks.map(function (k) { return k === 'runenfurt-bilder' ? null : caches.delete(k); })); }) : Promise.resolve();
        Promise.all([p1, p2]).then(done, done);
      }
    };
    box.appendChild(b);
    document.body.appendChild(box);
  }, 25000);
})();
