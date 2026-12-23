"""Arena rendern: python arena.py boden|bild <datei ohne .py> [ziel]
boden: Bodenbild fürs Spielfeld → engine/assets/arena/NN.webp und NN_m.webp     bild: Gemälde fürs Heerlager → ui/orte/NN.webp (Angaben: GEMAELDE in der Arenendatei)
Umgebung: FAKTOR=.25 (Vorschau), PROBEN, FAEDEN"""
import sys, os, importlib, re
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
from kit import bild as B, arena as A
def main():
    was, n = sys.argv[1:3]; ziel = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HIER, '..', 'engine/assets/arena' if was == 'boden' else 'ui/orte'); e = os.environ.get; sc = B.neu(8, int(e('FAEDEN', 0))); m = importlib.import_module('arenen.' + n); nr = re.match(r'a(\d+)', n).group(1); m.bau(sc)
    if was == 'boden': A.arenabild(sc, ziel, nr, int(e('PROBEN', 18)), float(e('FAKTOR', 1)), getattr(m, 'BELICHTUNG', 1.)); return
    G = dict(getattr(m, 'GEMAELDE', {})); A.burgen(sc, **G.pop('burgen', {})); getattr(m, 'buehne', lambda s: None)(sc); A.gemaelde(sc, ziel, nr, proben=int(e('PROBEN', 40)), faktor=float(e('FAKTOR', 1)), **{'saat': int(nr), **G})
main()
