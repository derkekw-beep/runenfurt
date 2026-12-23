"""Kriegskeiler der Rotte: Buckel, Borstenkamm, doppelte Hauer, Stirnplatte und Decke in Teamfarbe. Ohne Reiter, darum schmaler gerüstet als der Eber des Torknackers."""
from kit import *
from figuren.teile_b import *
from figuren.torknacker import kriegseber


def bau():
    w = kriegseber()
    w.teile = [T for T in w.teile if not T.name.startswith(('schulterschirm', 'schulterrand', 'niete', 'zuegel'))]
    # Eisenhalsband mit Dornen und ein Stück gerissene Kette
    ei = S.eisen(rost=.9)
    c, d = v3(0, -.60, .90), norm(v3(0, -1, -.04))
    w.starr('band', ring(.262, .030, 44, 8, 1.2).skaliert(1., 1.05, 1.5).matrix(ausrichten((0, 0, 1), d), c), 'hals', S.tuch(team='haupt'))
    a = np.radians((-100, -65, -32, 0, 32, 65, 100))
    w.starr('dornen', sum((zylinder(c + v3(np.sin(q) * .27, 0, np.cos(q) * .285), c + v3(np.sin(q) * .38, -.02, np.cos(q) * .40), .022, .001, 8) for q in a), LEER), 'hals', ei)
    ruhe = Haltung().dreh('hals', 'x', 5).dreh('kopf', 'x', 6)

    def wittern(t):
        s = np.sin(TAU * t)
        scharrt = max(0, s)
        return Haltung(ruhe).dreh('hals', 'x', 6 * s).dreh('kopf', 'z', 9 * np.sin(TAU * t + 1.2)).dreh('kiefer', 'x', 4 + 4 * s).dreh('vl1.L', 'x', -14 * scharrt).dreh('vl2.L', 'x', 34 * scharrt)

    senkt = Haltung(ruhe).dreh('hals', 'x', 22).dreh('kopf', 'x', 14).dreh('huefte', 'x', 5).wurzel(0, .10, 0)
    wirft = Haltung(ruhe).dreh('hals', 'x', -28).dreh('kopf', 'x', -24).dreh('kiefer', 'x', 20).dreh('huefte', 'x', -6).wurzel(0, -.26, 0)
    for q, k in (('L', 1), ('R', .6)):
        senkt.dreh('vl1.' + q, 'x', -12).dreh('vl2.' + q, 'x', 22).dreh('hl1.' + q, 'x', -8).dreh('hl2.' + q, 'x', 12)
        wirft.dreh('vl1.' + q, 'x', -24 * k).dreh('vl3.' + q, 'x', 16).dreh('hl1.' + q, 'x', 20 * k).dreh('hl3.' + q, 'x', 8)
    lauf = gang(w, Haltung(ruhe).dreh('hals', 'x', 6), 'galopp', (48, 38), (40, 44), (80, 60), 8, ruecken=11, hub=.10, wind=.14, zusatz=lambda k, t: k.dreh('kiefer', 'x', 7))
    F = A.folge
    return Einheit(w, 1.2, {'idle': (4, wittern), 'walk': (8, lauf), 'windup': (4, F((0, ruhe), (1, senkt))), 'strike': (5, F((0, senkt), (.32, wirft), (.55, wirft), (1, ruhe))), 'die': (6, sturz(w, ruhe, 1, 'hals'))}, schritt=1.1)
