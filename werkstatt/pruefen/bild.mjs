// Bildschirmfoto des Spiels in Handygröße; meldet Fehler der Seite. Braucht einen Webserver im Hauptordner (python3 -m http.server 8123).
//   NODE_PATH=$(npm root -g) node werkstatt/pruefen/bild.mjs ziel.png "js;;js" [Breite=390] [Höhe=844] [spielstand.json|-] [Adresszusatz]
// Beispiele: "__runenfurt.show('cards')"   oder   "__runenfurt.start(false)" 390 844 - "auto=schwer&speed=4&seed=5"
// Umgebung: WARTE (ms bis zum ersten Schritt), PAUSE (ms nach jedem Schritt), DSF (Bildpunkte je Punkt)
import { createRequire } from 'module';
import { readFileSync } from 'fs';
const { chromium } = createRequire(`${process.env.NODE_PATH}/`)('playwright');
const [ziel, schritte = '', breite = '390', hoehe = '844', stand = '-', zusatz = ''] = process.argv.slice(2), { WARTE = 1800, PAUSE = 500, DSF = 1 } = process.env;
const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] });
const p = await (await b.newContext({ viewport: { width: +breite, height: +hoehe }, deviceScaleFactor: +DSF, hasTouch: true, isMobile: true, serviceWorkers: 'block' })).newPage(), fehler = new Set();
p.on('pageerror', e => fehler.add(String(e).slice(0, 300))); p.on('response', r => { if (r.status() >= 400) fehler.add(`${r.status()} ${r.url()}`); });
await p.addInitScript(s => localStorage.setItem('runenfurt-v1', s), stand !== '-' ? readFileSync(stand, 'utf8') : JSON.stringify({ seenHelp: true, trophies: 2100, best: 2100, gold: 12400, gems: 240, wins: 60, losses: 30, eco: 2, name: 'Probe' }));
await p.goto(`http://localhost:8123/index.html?${zusatz}`); await p.waitForTimeout(+WARTE);
for (const js of schritte.split(';;').filter(Boolean)) { const r = await p.evaluate(s => { try { return String((0, eval)(s) ?? ''); } catch (e) { return `Fehler: ${e}`; } }, js); if (r) console.log(r.slice(0, 1500)); await p.waitForTimeout(+PAUSE); }
await p.screenshot({ path: ziel }); console.log([...fehler].join('\n') || 'keine Fehler'); await b.close();
