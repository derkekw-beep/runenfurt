"""Fertigen: python mach.py bild|karte <figur|karte> [ziel]   (bild → engine/assets/units, karte → ui/karten). Umgebung: PROBEN, FAEDEN, PX=300x390 (nur Karte)."""
import sys, os, importlib
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
from kit import bild as B, ausgabe as O, bauwerk as W
def main():
    was, n = sys.argv[1], sys.argv[2]; faeden = int(os.environ.get('FAEDEN', 0)); proben = int(os.environ.get('PROBEN', 0)); z = sys.argv[3] if len(sys.argv) > 3 else None
    if was == 'bild':
        B.neu(4); e = importlib.import_module('figuren.' + n).bau(); z = z or os.path.join(HIER, '..', 'engine/assets/units')
        if isinstance(e, W.Bauwerk): W.baubild(n, e, z, proben or 40, faeden)
        else: O.bildfolge(n, e, z, proben or 20, faeden)
    else:
        B.neu(proben or 48, faeden); import karten; z = z or os.path.join(HIER, '..', f'ui/karten/{n}.webp'); os.makedirs(os.path.dirname(z), exist_ok=True); px = os.environ.get('PX'); karten.mach(n, z, px=tuple(map(int, px.split('x'))) if px else None, proben=proben or 48)
main()
