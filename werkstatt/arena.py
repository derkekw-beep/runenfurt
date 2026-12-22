"""Arena rendern: python arena.py <datei ohne .py> [ziel]   Umgebung: FAKTOR=.25 (Vorschau), PROBEN, FAEDEN"""
import sys, os, importlib, re
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
from kit import bild as B, arena as A
def main():
    n = sys.argv[1]; ziel = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HIER, '..', 'engine/assets/arena'); sc = B.neu(8, int(os.environ.get('FAEDEN', 0))); m = importlib.import_module('arenen.' + n); m.bau(sc); A.arenabild(sc, ziel, re.match(r'a(\d+)', n).group(1), int(os.environ.get('PROBEN', 32)), float(os.environ.get('FAKTOR', 1)), getattr(m, 'BELICHTUNG', 1.))
main()
