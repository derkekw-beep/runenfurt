"""Barbarenlager: das große Fellzelt mit den Tierkopfbalken, davor am Feuer zwei Barbaren; der vordere wartet mit gezogenem Schwert."""
from karten import *
from figuren import raeuberlager as L
from figuren.raeuber import breitschwert
from figuren.teile_e import feuerstelle
from figuren.teile_geraet import versetzt
from figuren.teile_i import neu_gegriffen
M = 1.62      # Meter je Feld: das Lager im Maß der Figuren


def szene():
    e = fig('raeuber')
    a = e.anims
    neu_gegriffen(e.fig, 'R', breitschwert(), 1.30, 80)
    h = Haltung(a['idle'][1](.2)).rumpf(8, dreh=-6).kopf(-4, dreh=24, neig=-3)
    h.bein('L', vor=16, knie=14, seit=12, ein=-10).bein('R', vor=-10, knie=12, seit=12, ein=-24)
    h.greif('R', (.10, -.50, -.50), (-.30, -.10, .95), pol=(1, .5, -.4)).arm('L', vor=10, seit=22, beuge=30, ein=16)
    hinten = Haltung(a['idle'][1](.6)).greif('R', (.30, -.30, -.50), (.45, -.30, .84), pol=(1, .5, -.4))
    lager = versetzt(L.koerper('heil'), (-.10, 4.3, -.05), 6, M)
    x, y, _ = rot('z', 6) @ v3(*L.FEUER) * M
    feuer = feuerstelle(11, .62, .11, .13, 5)
    return dict(gruppe=[(e.fig, h, (.62, 0), -16, .92), (e.fig, hinten, (-1.22, 3.35), 30, .92), (feuer, Haltung(), (-.10 + x, 4.3 + y, .08), 0)],
                stimmung='nacht', el=5, hoehe=2.75, mitte=1.42, extra=lager, fuell=1.5, saat=8)
