"""Kartenbilder: je Karte eine Datei karten/<kartenid>.py mit szene() → dict(gruppe=[(fig, haltung, (x, y), drehung, maßstab)], stimmung=…, el=…, hoehe=…, mitte=…, extra=…) für ausgabe.karte."""
import importlib
from kit import *
from kit.bauwerk import *
from kit import ausgabe as O
def fig(n): return importlib.import_module('figuren.' + n).bau()
def mach(id, ziel, px=None, proben=48): d = importlib.import_module('karten.' + id).szene(); g = d.pop('gruppe'); O.karte(id, g, ziel, px=px, proben=proben, **d)
