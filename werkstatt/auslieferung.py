"""Macht den Stand auslieferbar: Verzeichnis der Bildfolgen, Kürzel je Bild und die Dateilisten im Offline-Speicher (sw.js).
Aufruf nach jeder Änderung:  python werkstatt/auslieferung.py        (gleiche Versionsnummer)
                             python werkstatt/auslieferung.py neu    (Versionsnummer +1, vor jeder Veröffentlichung)
Immer der letzte Schritt: sw.js prüft jede Datei gegen ihr Kürzel. Wer danach noch eine ändert, muss es neu aufrufen, sonst bleibt die App bei der alten Fassung.
Meldet außerdem Karten ohne Bild, Einheiten ohne Bildfolge und Arenen ohne Boden oder Gemälde."""
import os, re, sys, json, hashlib, subprocess
W = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); os.chdir(W)
kurz = lambda *p: hashlib.sha1(b''.join(open(q, 'rb').read() for q in p)).hexdigest()[:8]
liste = lambda ordner, end: sorted(os.path.join(d, f) for d, _, fs in os.walk(ordner) for f in fs if f.endswith(end))
# Bildfolgen
U = 'engine/assets/units'; namen = sorted(f[:-5] for f in os.listdir(U) if f.endswith('.json') and f not in ('index.json', 'stand.json'))
ganz = [n for n in namen if all(os.path.exists(f'{U}/{n}{e}') for e in ('.webp', '_m.webp'))]
json.dump(ganz, open(f'{U}/index.json', 'w'), separators=(',', ':')); json.dump({n: kurz(f'{U}/{n}.webp', f'{U}/{n}_m.webp', f'{U}/{n}.json') for n in ganz}, open(f'{U}/stand.json', 'w'), separators=(',', ':'))
# Kern: alles, was zum Starten nötig ist. Bilder: kommen in einen eigenen Speicher, der Versionen überdauert
gross = ['ui/karten', 'ui/orte', 'ui/feldherren', 'engine/assets/arena', U]
bilder = [p for o in gross if os.path.isdir(o) for p in liste(o, ('.webp', '.json')) if not p.endswith(('index.json', 'stand.json'))]
wurzel = sorted(f for f in os.listdir('.') if f.endswith(('.js', '.html', '.webmanifest')) and f != 'sw.js' and not f.startswith('_'))
kern = ['./'] + wurzel + [p for o in ('engine', 'stil', 'ui', 'ton', 'icons', 'vendor') for p in liste(o, ('.js', '.css', '.woff2', '.webp', '.png', '.json', '.mp3', '.m4a', '.ogg', '.wav')) if p not in set(bilder)]
mb = lambda L: sum(os.path.getsize(p) for p in L if p != './') / 1e6; setz = lambda s, n, t: re.sub(r'(/\*' + n + r'\*/).*?(/\*Ende\*/)', lambda m: m.group(1) + t + m.group(2), s, flags=re.S)
o = open('offline.js').read(); open('offline.js', 'w').write(setz(o, 'MB', json.dumps({g: round(mb(L) / len(L), 3) for g in gross for L in [[p for p in bilder if p.startswith(g + '/')]] if L}, separators=(',', ':'))))   # zuerst: offline.js gehört selbst zum Kern
# Jede Datei steht mit ihrem Kürzel da: sw.js legt nur ab, was dazu passt
s = open('sw.js').read(); s = setz(s, 'KERN', json.dumps({p: kurz('index.html' if p == './' else p) for p in kern}, separators=(',', ':'))); s = setz(s, 'BILDER', json.dumps({p: kurz(p) for p in bilder}, separators=(',', ':')))
if 'neu' in sys.argv: s = re.sub(r"runenfurt-v(\d+)", lambda m: f'runenfurt-v{int(m.group(1)) + 1}', s, count=1)
open('sw.js', 'w').write(s)
print(re.search(r'runenfurt-v\d+', s).group(0), f'Kern {len(kern)} Dateien, {mb(kern):.1f} MB; Bilder {len(bilder)}, {mb(bilder):.1f} MB; Bildfolgen {len(ganz)}')
# Vollständigkeit
pr = subprocess.run(['node', '--input-type=module', '-e', "const {CARDS,UNITS,CARD_IDS,TOWER_IDS}=await import(process.cwd()+'/cards.js');const {ARENAS}=await import(process.cwd()+'/progress.js');console.log(JSON.stringify({k:[...CARD_IDS,...TOWER_IDS],u:[...new Set(Object.keys(UNITS).map(u=>UNITS[u].model||u))],a:ARENAS.length}))"], capture_output=True, text=True)
if pr.returncode: print(pr.stderr); sys.exit(1)
d = json.loads(pr.stdout); alt = [n for n in ganz if n in d['u'] and (lambda j: 'die' not in j.get('anims', {}) and 'bau' not in j)(json.load(open(f'{U}/{n}.json')))]
print('Karten ohne Bild:', [k for k in d['k'] if not os.path.exists(f'ui/karten/{k}.webp')]); print('Einheiten ohne Bildfolge:', [u for u in d['u'] if u not in ganz]); print('noch altes Format:', alt); print('ungenutzte Bildfolgen:', [n for n in ganz if n not in d['u'] and n != 'furtstein'])
print('Arenen ohne Boden:', [i for i in range(1, d['a'] + 1) if not os.path.exists(f'engine/assets/arena/{i:02d}.webp')], 'ohne Gemälde:', [i for i in range(1, d['a'] + 1) if not os.path.exists(f'ui/orte/{i:02d}.webp')])
