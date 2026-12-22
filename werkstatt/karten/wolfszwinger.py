"""Werwolfkäfig: Nahsicht auf die Gitterstäbe – der Werwolf wirft sich dagegen, eine Pranke greift hindurch ins Freie."""
from karten import *
from figuren import wolfszwinger as K
from figuren.teile_lager import an, haengetuch, TEAM
M = 1.42      # Meter je Feld: der Käfig im Maß der Figuren


def szene():
    e = fig('zwingerwolf')
    h = Haltung(e.anims['idle'][1](0)).rumpf(12, dreh=-16).kopf(-2, dreh=54).setz('kiefer').dreh('kiefer', 'x', 34)
    h.bein('L', vor=58, knie=70, seit=22, ein=-10).bein('R', vor=16, knie=56, seit=20, ein=-10)
    h.greif('L', (.42, -.40, .52), (0, 0, 1), pol=(1, .3, -.6)).faust('L', .8, .6)
    h.greif('R', (.02, -.99, -.10), (.5, -.3, .8), 'welt', (1, .1, .3)).faust('R', .18, .05)
    kaefig = K.schlitten(False) + K.gitter_(False) + K.verhang(False)[:1] + K.ketten(False)[:1]
    vorhang = [(haengetuch((-.70, -.60, 1.62), (-.40, -.60, 1.62), .95, 3, .3, .03, (-.02, -.03, 0)), TEAM())]
    return dict(gruppe=[(e.fig, h, (.0, -.26, K.U0 * M), 2)], extra=an(kaefig + vorhang, dreh=7, k=M), stimmung='nacht', el=4, hoehe=1.96,
            mitte=1.58, fuell=1.5, glanz=1.1, saat=6)
