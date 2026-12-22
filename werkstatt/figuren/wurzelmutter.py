"""Hexe: alte, gebeugte Frau, Spitzhut, zerschlissene Robe, Wurzelstab mit grünem Licht."""
from kit import *
from figuren.teile_e import bodenhaftung, fallenlassen
def bau():
    fig = Mensch('frau', hoehe=1.66, haut=S.haut('#a89478', '#8a6a55', '#54402f', .6, .7, falten=.6), formen=altegesicht(), masse={'kopf': 1.22, 'hand': (1.45, 1.2), 'oarm': (1., .85), 'uarm': (1., .8), 'brust': (.95, .98), 'fuss': 1.1})
    fig.teil('augen', fig.augen, S.auge('#8fd84a', '#b8b088', 2.)); dunkel = S.tuch('#2e2a2c', '#141214', boden=.25)
    hemd(fig, dunkel, .020, 1.3, .5, .02); fig.teil('robe', fig.rock(.66, .015, weite=.24, falten=11, tiefe=.030, ab=.024, zipfel=.05, nv=22, nu=96), dunkel, schwung=wehen(.035)); fig.teil('ueber', fig.rock(.64, .20, weite=.20, falten=9, ab=.040, bogen=(-150, 150), zipfel=.12, nv=18, nu=70), S.tuch(team='haupt'), schwung=wehen(.04)); fig.teil('gurt', fig.guertel(.63, .05, ab=.045), S.leder())
    # weite, zerfetzte Ärmel
    for q, g in (('L', 1), ('R', -1)):
        a, b = fig.G['uarm.' + q]; ax = _r(a, b); n = drehteil([(.055, -.06), (.062, .08), (.085, .17), (.120, .275)], 26, deckel=False).verdickt(.006); n.v[:, 2] += (n.v[:, 2] > .2) * .03 * np.sin(np.arctan2(n.v[:, 1], n.v[:, 0]) * 9); fig.starr('aermel' + q, n.matrix(ausrichten((0, 0, 1), ax), a), 'uarm.' + q, dunkel)
    fig.teil('kragen', fig.umhang(.83, .50, .40, .56, .05, 7, .02, zipfel=.10), S.tuch('#3a3230', '#1a1514'), schwung=wehen(.03)); hexenhut(fig, krempe=2.15, hoch=2.5, knick=.6); haare(fig, S.haar('#8a857a', '#c0b8a6'), .34, .005, 520, bereich='kranz', krause=.3)
    # Beutel und Schädel am Gürtel
    d = np.load(HIER + '/basis/schaedel.npz'); sch = Netz(d['v'].astype(float), [tuple(int(i) for i in t if i >= 0) for t in d['f']]); trage(fig, 'huefte', [('schaedel', sch, S.knochen())], (.155, -.10, .575 * fig.h), .52, rot('z', 35)); trage(fig, 'huefte', [('beutel', kugel((.045, .04, .055), 14, 10).genarbt(.006, 20), S.leder())], (-.15, -.09, .57 * fig.h))
    n0 = len(fig.teile); gib(fig, 'R', R.stab(1.75, .95, 'astgabel'), 1.12); fallenlassen(fig, fig.teile[n0:], 'R', (.35, .95), (-.16, 0))
    ruhe = Haltung().rumpf(18, dreh=6).kopf(-22).bein('L', vor=12, knie=14).bein('R', vor=-4, knie=14).greif('R', (.18, -.72, -.05), (.05, -.06, 1)).arm('L', vor=42, seit=26, beuge=62, hand=(-20, 0, 0)).faust('R').faust('L', .3, .3)
    bodenhaftung(fig, schlaff=('robe', 'ueber'), dick=.24)
    return Einheit(fig, 2.25, satz(ruhe, A.gehen(ruhe, 20, 26, vorlage=6), A.zaubern(ruhe), A.fallen(ruhe)), schritt=.45)
def _r(a, b): return norm(np.asarray(b) - np.asarray(a))
