"""Figuren-Werkstatt von Runenfurt. from kit import * holt alles, was eine Figur braucht."""
import numpy as np
from .netz import *
from .figur import *
from . import stoff as S, ruestung as R, bewegung as A
from .ruestung import gib, trage, helm, hexenhut, kapuze, haare, hemd, hose, stiefel, handschuh, schulterplatte, brustplatte, schienen, fetzen, kopfmass
from .gesicht import *
class Einheit:
    """Alles, was eine Figur im Spiel ausmacht. groesse: Höhe im Spiel (Felder vor SCALE; Mensch 2.0). anims: Name → (Bilder, fn).
    halt: Haltung zwischen zwei Schlägen ('idle' oder 'windup'). schritt: Weg je Schrittfolge in Körperhöhen. karte: Angaben fürs Kartenbild (siehe ausgabe.karte)."""
    def __init__(s, fig, groesse, anims, halt='idle', schritt=.55, karte=None, flug=None, ppu=64): s.fig, s.groesse, s.anims, s.halt, s.schritt, s.karte, s.flug, s.ppu = fig, groesse, anims, halt, schritt, karte or {}, flug, ppu
def satz(ruhe, gang, schlag, tod=None, n=(4, 8, 4, 6, 6), lauf=None, atmen=1.5):
    """Üblicher Satz Bewegungen: Ruhe, Gang, (windup, strike), Tod."""
    a = {'idle': (n[0], A.stehen(ruhe, atmen)), 'walk': (n[1], gang), 'windup': (n[2], schlag[0]), 'strike': (n[3], schlag[1])}
    if lauf: a['run'] = (8, lauf)
    a['die'] = (n[4], tod or A.fallen(ruhe)); return a
from .wesen import Wesen, Verbund, Gemeinsam, zusammen, fluegelknochen, hautfluegel, federfluegel, flattern, traben, umkippen, absturz
