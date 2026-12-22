"""Rechnet alle Bilder, die fehlen oder älter sind als ihr Quelltext: Figuren und Gebäude, Karten, Arenen (Boden und Gemälde), Feldherren.
Aufruf: python alles.py [figuren] [karten] [boden] [bild] [feldherren] [nur=id,id] [neu]     neu: auch, was schon fertig ist     Umgebung: ZUGLEICH (Vorgabe 2), FAEDEN (2)
Läuft mit dem Python, in dem bpy steckt. Danach: python auslieferung.py"""
import os, sys, re, glob, subprocess, time
from concurrent.futures import ThreadPoolExecutor
W = os.path.dirname(os.path.abspath(__file__)); os.chdir(W)
def quellen(p, seen=None):
    """Quelltext und alles, was er aus figuren/ oder karten/ benutzt."""
    seen = seen if seen is not None else set()
    if p in seen or not os.path.exists(p): return seen
    seen.add(p); t = open(p).read()
    for n in re.findall(r"figuren\.(\w+)", t) + re.findall(r"fig\(['\"](\w+)", t): quellen(f'figuren/{n}.py', seen)
    for n in re.findall(r"from figuren import ([\w, ]+)", t): [quellen(f'figuren/{q.strip()}.py', seen) for q in n.split(',')]
    for n in re.findall(r"from \.(\w+) import|import_module\(['\"]figuren\.(\w+)", t): [quellen(f'figuren/{q}.py', seen) for q in n if q]
    return seen
def offen(ziel, quelle): return 'neu' in sys.argv or not os.path.exists(ziel) or os.path.getmtime(ziel) < max(map(os.path.getmtime, quellen(quelle)))
name = lambda p: os.path.basename(p)[:-3]
def figur(p): return bool(re.search(r"^def bau\(|^bau *=", open(p).read(), re.M))
LISTE = {
    'figuren': lambda: [(['mach.py', 'bild', name(p)], f'../engine/assets/units/{name(p)}.json', p) for p in sorted(glob.glob('figuren/*.py')) if not name(p).startswith(('_', 'teile')) and figur(p)],
    'karten': lambda: [(['mach.py', 'karte', name(p)], f'../ui/karten/{name(p)}.webp', p) for p in sorted(glob.glob('karten/*.py')) if not name(p).startswith(('_', 'teile'))],
    'boden': lambda: [(['arena.py', 'boden', name(p)], f'../engine/assets/arena/{name(p)[1:3]}.webp', p) for p in sorted(glob.glob('arenen/a*.py'))],
    'bild': lambda: [(['arena.py', 'bild', name(p)], f'../ui/orte/{name(p)[1:3]}.webp', p) for p in sorted(glob.glob('arenen/a*.py'))],
    'feldherren': lambda: [(['feldherren.py', name(p)], f'../ui/feldherren/{name(p)}.webp', p) for p in sorted(glob.glob('feldherren/*.py')) if not name(p).startswith('_')],
}
def mach(a):
    t = time.time(); r = subprocess.run([sys.executable] + a[0], capture_output=True, text=True, env={**os.environ, 'FAEDEN': os.environ.get('FAEDEN', '2')}); ok = r.returncode == 0 and os.path.exists(a[1])
    print(f"{'fertig' if ok else 'FEHLER'} {' '.join(a[0][1:])} {time.time() - t:.0f} s" + ('' if ok else '\n   ' + '\n   '.join((r.stderr or r.stdout).strip().splitlines()[-3:])), flush=True); return ok
if __name__ == '__main__':
    nur = next((a[4:].split(',') for a in sys.argv if a.startswith('nur=')), None); teile = [k for k in LISTE if k in sys.argv] or list(LISTE)
    L = [a for k in teile for a in LISTE[k]() if (nur is None or a[0][-1] in nur) and offen(a[1], a[2])]; print(len(L), 'zu rechnen', flush=True)
    with ThreadPoolExecutor(int(os.environ.get('ZUGLEICH', 2))) as p: e = list(p.map(mach, L))
    print(sum(e), 'von', len(e), 'fertig')
