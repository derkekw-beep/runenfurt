"""Vorschau: python zeig.py <figur> [posen] [ziel.png]   posen z. B. idle:0,walk:.25,windup:1,strike:.4 (Vorgabe) – große Ansicht, darunter 8 Richtungen in Spielgröße."""
import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import bild as B
def main():
    n = sys.argv[1]; posen = (sys.argv[2] if len(sys.argv) > 2 else 'idle:0,walk:.25,windup:1,strike:.42').split(','); ziel = sys.argv[3] if len(sys.argv) > 3 else os.path.join(B.TMP, f'{n}.png')
    sc = B.neu(int(os.environ.get('PROBEN', 20)), int(os.environ.get('FAEDEN', 0))); e = importlib.import_module('figuren.' + n).bau(); p = []
    from kit import bauwerk
    if isinstance(e, bauwerk.Bauwerk): return bauwerk.vorschau(n, e, ziel, int(os.environ.get('PROBEN', 20)), int(os.environ.get('FAEDEN', 0)))
    B.licht_figur(sc)
    for q in posen: a, t = q.split(':'); p.append((e.anims[a][1](float(t)), float(t)))
    B.probe(e.fig, p, ziel, px=int(os.environ.get('PX', 420)), winkel=[float(x) for x in os.environ.get('WINKEL', '-32').split(',')], breit=float(os.environ.get('BREIT', 1.0)), groesse=e.groesse)
main()
