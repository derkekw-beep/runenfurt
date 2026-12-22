"""Zeichnet die Symbole der Oberfläche und schreibt stil/zeichen.css.
Jedes Symbol ist ein einfarbiges SVG (48 × 48), das im Stil als Maske liegt: Farbe und Verlauf kommen aus CSS (.ico).
Aufruf: python zeichen.py            schreibt ../../stil/zeichen.css
        python zeichen.py tafel.svg  schreibt zusätzlich eine Übersicht zum Ansehen
"""
import sys, os, math, urllib.parse
P = lambda d, **k: '<path d="%s"%s/>' % (d, ''.join(' %s="%s"' % (a.replace('_', '-'), b) for a, b in k.items()))
S = lambda d, w=4, **k: P(d, fill='none', stroke='#000', stroke_width=w, stroke_linecap=k.pop('cap', 'butt'), stroke_linejoin=k.pop('join', 'miter'), **k)
C = lambda x, y, r: '<circle cx="%s" cy="%s" r="%s"/>' % (x, y, r)
R = lambda s, a, x=24, y=24: '<g transform="rotate(%s %s %s)">%s</g>' % (a, x, y, s)
E = 'evenodd'
SCHWERT = P('M24 3l4 5v22h-8V8zM13 30h22v4H13zM21.5 34h5v7h-5zM24 40a3.4 3.4 0 1 1 0 6.8a3.4 3.4 0 0 1 0-6.8z')
AXT = P('M22 4h4v41h-4z') + P('M26 8c6-4 12-5 16-4c1 7 0 15-3 21c-4-4-8-6-13-6zM22 10l-9 2v5l9 3z')
SPEER = P('M22.5 14h3v32h-3zM24 1l5.5 9L24 19l-5.5-9z') + P('M17 19h14v3H17z')
HAMMER = P('M22 20h4.5v25H22z') + P('M8 6h26l6 4v6l-6 4H8l-3-4V10z')
FLAMME = P('M25 2c2 8 13 13 13 26c0 10-7 17-14 17S10 39 10 29c0-7 4-10 6-15c2 3 3 5 3 8c5-4 7-11 6-20zM24 27c-3 4-6 6-6 10c0 3.500 2.700 5.500 6 5.500s6-2 6-5.500c0-4-3-6-6-10z', fill_rule=E)
SCHAEDEL = P('M24 4c10.500 0 17 6.500 17 16c0 6-2.500 9.500-6 12v5l-3 2v5h-4v-4h-2.200v4h-3.600v-4H20v4h-4v-5l-3-2v-5c-3.500-2.500-6-6-6-12c0-9.500 6.500-16 17-16zM16.500 18a4.800 4.800 0 1 0 0 9.600a4.800 4.800 0 0 0 0-9.600zM31.500 18a4.800 4.800 0 1 0 0 9.600a4.800 4.800 0 0 0 0-9.600zM24 27l-3 6h6z', fill_rule=E)
TURM = P('M10 4h6v5h5V4h6v5h5V4h6v13l-4 4v17h4v6H10v-6h4V21l-4-4zM21 27v11h6V27a3 3 0 0 0-6 0z', fill_rule=E)
SCHILD = 'M24 3l17 6v13c0 11-7 19-17 23C14 41 7 33 7 22V9z'
RUNE = 'M20 9h4v30h-4zM24 11l9 7v4l-9-7zM24 20l9 7v4l-9-7z'
Z = {
 'coin': P('M24 3a21 21 0 1 0 0 42a21 21 0 0 0 0-42zM24 8.500a15.500 15.500 0 1 1 0 31a15.500 15.500 0 0 1 0-31z', fill_rule=E) + P('M20.500 14h4v20h-4zM24.500 15l6 5v4l-6-5zM24.500 22l6 5v4l-6-5z'),
 'gem': P('M27 2c5 6 15 13 15 26 0 11-8 18-18 18S6 39 6 28C6 19 13 15 18 10c3-3 6-4 9-8zM24 17l-2.500 5.500-7.500-3 4.500 6.500-6 4.500 7.500-.5 2 11h4l2-11 7.500 .5-6-4.500 4.500-6.500-7.500 3z', fill_rule=E),   # Bernstein: ein Tropfen Harz mit einer Fliege darin
 'crown': P('M4 12l9 9L24 6l11 15 9-9-4 24H8zM8 39h32v5H8z'),
 'trophy': P('M10 3h28v24l-14 7-14-7zM15 8v16l9 4.500L33 24V8z', fill_rule=E) + P('M22 2h4v44h-4z') + P('M6 2h36v4H6z'),
 'qico': P('M12 4h27c-3 2-3 5-3 7v26c0 4-2 7-6 7H9c3-2 4-4 4-7V11c0-3-1-5-1-7zM18 13h13v3H18zM18 20h13v3H18zM18 27h9v3h-9z', fill_rule=E),
 'pfad': P('M15 46l-3-30c0-8 5-13 12-13s12 5 12 13l-3 30zM22 11h3.500v24H22zM25.500 13l6 4.500v3.500l-6-4.500zM25.500 20l6 4.500V28l-6-4.500z', fill_rule=E) + P('M6 42h36v4H6z'),
 'joker': P('M10 3h28v42H10zM14 7v34h20V7zM24 13l3 8h7l-6 5 2 8-6-5-6 5 2-8-6-5h7z', fill_rule=E),
 'ncards': R(P('M12 8h19v30H12z'), -14, 20, 24) + R(P('M17 7h22v34H17zM21 11v26h14V11zM28 16l5 8-5 8-5-8z', fill_rule=E), 9, 28, 24),
 'nfight': R(SCHWERT, 45) + R(SCHWERT, -45),
 'nshop': P('M17 4h14l-3 7c8 4 14 12 14 21c0 8-5 13-18 13S6 40 6 32c0-9 6-17 14-21zM17 11h14v3H17zM21 21v17h3.500V32l5 4v-4l-5-4v-3l5 4v-4l-5-4z', fill_rule=E),
 'nroad': P('M22 2h4v44h-4z') + P('M8 6h27l6 5.500L35 17H8zM40 21H15l-6 5.500 6 5.500h25z'),
 'nmore': P('M24 3c11 0 16 8 16 18v14l-7 9H29V29l5-6H26v21h-4V23h-8l5 6v15h-4l-7-9V21C8 11 13 3 24 3z'),
 'star': P('M24 3l6 14 15 1-11.500 10L37 43l-13-8-13 8 3.500-15L3 18l15-1z'),
 'pause': P('M12 7h9v34h-9zM27 7h9v34h-9z'),
 'play': P('M12 5l28 19-28 19z'),
 'lock': P('M14 21v-6a10 10 0 0 1 20 0v6h4v23H10V21zM19 21h10v-6a5 5 0 0 0-10 0zM22 29v9h4v-9z', fill_rule=E),
 'feldzug': P('M4 9l12-5 16 5 12-5v35l-12 5-16-5-12 5zM16 9v26M32 14v25', fill='none', stroke='#000', stroke_width=4) + S('M10 33l5-6M19 25l6 2M29 24l3-7', 3.5),
 'turm': TURM,
 'leben': P('M24 3c9 12 14 19 14 27c0 9-6 15-14 15s-14-6-14-15c0-8 5-15 14-27zM17 30c0 5 3 8 7 8.500v-3.500c-2-.5-3.500-2.500-3.500-5z', fill_rule=E),
 'schild': P(SCHILD),
 'schaden': R(SCHWERT, 40), 'klinge': R(SCHWERT, 40), 'stich': R(SPEER, 40), 'wucht': R(HAMMER, 30), 'magie': FLAMME,
 'takt': P('M9 3h30v5H9zM9 40h30v5H9zM13 8h22c0 8-4 12-8 16c4 4 8 8 8 16H13c0-8 4-12 8-16c-4-4-8-8-8-16zM18 12c1 4 3 6 6 9c3-3 5-5 6-9zM24 28c-4 3-6 6-6.500 9h13c-.5-3-2.500-6-6.500-9z', fill_rule=E),
 'weite': S('M14 4c16 6 24 12 24 20S30 38 14 44', 5) + S('M14 4v40', 2.2) + P('M3 22.500h32v3H3zM33 18l12 6-12 6z'),
 'ziel': P('M24 5a19 19 0 1 0 0 38a19 19 0 0 0 0-38zM24 10a14 14 0 1 1 0 28a14 14 0 0 1 0-28zM24 17a7 7 0 1 0 0 14a7 7 0 0 0 0-14z', fill_rule=E) + P('M22 1h4v9h-4zM22 38h4v9h-4zM1 22h9v4H1zM38 22h9v4h-9z'),
 'lauf': P('M15 3h14v20c4 4 14 5 15 12v5H12V27c2-4 3-8 3-12zM10 42h35v4H10z'),
 'leicht': P('M14 4l6 3c1 4 2 6 4 6s3-2 4-6l6-3 7 8-5 6v9l3 18H9l3-18v-9l-5-6zM24 16.500l-2.500 2.700 2.500 2.700 2.500-2.700zM24 24l-2.500 2.700 2.500 2.700 2.500-2.700zM24 31.500l-2.500 2.700 2.500 2.700 2.500-2.700zM16 23h2.300l-1.300 18h-2.300zM32 23h-2.300l1.300 18h2.300z', fill_rule=E),
 'schwer': P('M12 4l7 5h10l7-5 6 11-5 5 1 14-14 11-14-11 1-14-5-5zM22.500 13v26h3V13zM15 27l6 3v3l-6-3zM33 27l-6 3v3l6-3z', fill_rule=E),
 'knochen': SCHAEDEL,
 'stein': P('M4 7h18v11H4zM25 7h19v11H25zM4 21h11v11H4zM18 21h17v11H18zM38 21h6v11h-6zM4 35h18v9H4zM25 35h19v9H25z'),
 'geist': P('M24 1c7 4 10.500 9 11 15.500 6 3 9 9 10 18l-4-1.500 1 10-5.500-5-2 8.500-4-6L27 47l-3-6.500-3 6.500-3.500-6.500-4 6-2-8.500-5.500 5 1-10-4 1.500c1-9 4-15 10-18C13.500 10 17 5 24 1zM24 8.500c-4.500 2.500-6.500 6.500-6.500 11 0 4.500 2.500 7.500 6.500 9.500 4-2 6.500-5 6.500-9.500 0-4.500-2-8.500-6.500-11z', fill_rule=E),
 'truppe': P('M24 4c9 0 13 6 13 14v9h-9V17h-8v10h-9v-9C11 10 15 4 24 4zM5 32h38v12H5z'),
 'zauber': P('M24 2l5 14 14-5-9 13 9 13-14-5-5 14-5-14-14 5 9-13-9-13 14 5z'),
 'gebaeude': P('M4 22L24 5l20 17v5h-4v17H28V31h-8v13H8V27H4z'),
 'befehl': P('M27 8l16-4c4 17-3 34-19 38C15 44 7 41 2 34l4-3.500c4 4 9 5 14 3C29 30 31 19 27 8zM30 12l12.500-3 .4 3L31 15zM10.500 34.700l3.500.8-1.500 5-3.300-1.200z', fill_rule=E),
 'konrad': P('M27 8l16-4c4 17-3 34-19 38C15 44 7 41 2 34l4-3.500c4 4 9 5 14 3C29 30 31 19 27 8zM30 12l12.500-3 .4 3L31 15zM10.500 34.700l3.500.8-1.500 5-3.300-1.200z', fill_rule=E),
 'borin': P(SCHILD + 'M15 13h4v4h3v-4h4v4h3v-4h4v8l-2 2v11H17V23l-2-2z', fill_rule=E),
 'ysolde': P('M17 45V30c-4-4-6-9-7-15h4l4 10-1-19h4l2 18 1-20h4l0 20 4-17h4l-3 20 5-8 4 2-6 14-5 5v15z'),
 'grimma': R(AXT, 24),
 'malachar': FLAMME,
 'fuchs': P('M4 4l12 9c5-2 11-2 16 0L44 4l-3 20-6 5-11 16-11-16-6-5zM15 21l7 5-1 3-7-3zM33 21l-7 5 1 3 7-3z', fill_rule=E),
 'furtstein': P('M13 45l-2-24 5-15 9-4 9 6 3 16-2 21zM20 13h4v24h-4zM24 14l7 5v4l-7-5zM24 22l7 5v4l-7-5z', fill_rule=E),
 'rang': S('M8 16l16-9 16 9', 6) + S('M8 28l16-9 16 9', 6) + S('M8 40l16-9 16 9', 6),
 'sanduhr': '', 'wuerfel': P('M24 3l19 10v22L24 45 5 35V13zM24 9l-9 5 9 5 9-5zM11 20v11l9 5V25zM37 20l-9 5v11l9-5z', fill_rule=E),
 'pfeilL': P('M31 5L12 24l19 19V33l-9-9 9-9z'), 'pfeilR': P('M17 5l19 19-19 19V33l9-9-9-9z'),
 'haken': S('M7 25l12 12L41 11', 7), 'zu': S('M10 10l28 28M38 10L10 38', 6),
 'truhe': P('M5 21V15c0-6 5-10 11-10h16c6 0 11 4 11 10v6zM5 24h14v7h10v-7h14v19H5zM22 21h4v7h-4z'),
 'trank': P('M18 3h12v5h-2v9c7 3 11 8 11 15c0 8-6 13-15 13S9 40 9 32c0-7 4-12 11-15V8h-2zM15 31c0 5 3 8 9 8s9-3 9-8z', fill_rule=E),
 'scherbe': P('M24 2l12 17-7 27-17-14z') , 'zahnrad': P('M20 3h8l1 6 5 2 5-3 5 6-4 5 1 5 6 2-1 8-6 1-3 5 2 6-7 3-4-4h-6l-4 4-7-3 2-6-3-5-6-1-1-8 6-2 1-5-4-5 5-6 5 3 5-2zM24 17a7.500 7.500 0 1 0 0 15a7.500 7.500 0 0 0 0-15z', fill_rule=E),
 'buch': P('M6 6c7-2 13-1 18 3c5-4 11-5 18-3v32c-7-2-13-1-18 3c-5-4-11-5-18-3zM22 13v21h4V13z', fill_rule=E),
 'auge': P('M2 24C9 14 16 9 24 9s15 5 22 15c-7 10-14 15-22 15S9 34 2 24zM24 14a10 10 0 1 0 0 20a10 10 0 0 0 0-20zM24 20a4 4 0 1 1 0 8a4 4 0 0 1 0-8z', fill_rule=E),
 'shard': P('M26 2l11 15-3 9 3 6-12 14-12-12 3-8-4-7z M25 9l-7 11 3 6-3 7 6 6 V25l7-6z', fill_rule=E),
 'wild': P('M24 8l8 11-3 7 2 5-8 10-8-9 2-6-3-5z') + P('M39 4l4 6-4 6-4-6zM8 5l3 4-3 5-3-5zM40 32l3 5-3 6-4-6zM8 33l4 5-4 5-3-5z'),
 'heldm': P('M24 2a22 22 0 1 0 0 44a22 22 0 0 0 0-44zM24 6.500a17.500 17.500 0 1 1 0 35a17.500 17.500 0 0 1 0-35z', fill_rule=E) + P('M11 17l7 6 6-10 6 10 7-6-2.500 13h-21zM13.500 32h21v3.500h-21z'),
 'riss': P('M24 1l6 12-3 7 6 7-5 8 2 6-6 6-6-6 2-6-5-8 6-7-3-7zM24 13l-1 8-4 6 4 8 1 6 1-6 4-8-4-6z', fill_rule=E) + P('M10 11l4 6-4 5-4-5zM39 27l3 5-3 5-4-5z'),
 'spiegel': P('M21 4v40C11 41 5 33 5 22V9z') + S('M29 7l12 4v11c0 8-4 14-12 18z', 4),
 'marke': P('M13 3h22l10 10v22L35 45H13L3 35V13zM15 8l-7 7v18l7 7h18l7-7V15l-7-7z', fill_rule=E) + S('M11 20c4-4 8-4 13 0s9 4 13 0M11 30c4-4 8-4 13 0s9 4 13 0', 4),
 'sichern': P('M3 15l12-11v7h27v8H15v7zM45 33L33 22v7H6v8h27v7z'),
 'rucksack': P('M17 9c0-4 3-6 7-6s7 2 7 6c6 2 9 8 9 15v18c0 2-1 3-3 3H11c-2 0-3-1-3-3V24c0-7 3-13 9-15zM21 8.500h6c0-1.500-1-2.500-3-2.500s-3 1-3 2.500zM14 27v13h20V27h-7v4h-6v-4z', fill_rule=E),
 'schluessel': P('M15 4a11 11 0 1 0 0 22c2 0 4-.5 5.500-1.400L41 45l4-4-3-3 3-4-4-4-4 3-10-10c.7-1.500 1-3 1-5A11 11 0 0 0 15 4zM15 10a5 5 0 1 1 0 10a5 5 0 0 1 0-10z', fill_rule=E),
 'feder': P('M43 3C27 5 14 15 11 32l-6 12h4l5-9c13-1 20-7 23-15l-7 0 9-4c2-4 3-8 4-13zM17 30C21 21 27 15 35 10C28 18 23 24 17 30z', fill_rule=E),
 'rune': P('M14 3h5v42h-5zM19 5l15 10v5.500L19 11zM19 18l15 10v5.500L19 24z'),
 'held': P('M4 14l10 8L24 6l10 16 10-8-4 22H8zM9 40h30v4H9z'),
 # Belagerung
 'vorrat': P('M13 3h22c4 6 6 13 6 21s-2 15-6 21H13c-4-6-6-13-6-21S9 9 13 3zM10.500 13v3.500h27V13zM10.500 31.500V35h27v-3.500zM18 5.500l-1 6h2.500l.5-6zM30.500 5.500l1 6H29l-.5-6zM16.500 18v12H19V18zM29 18v12h2.500V18zM17 36.500l1 6h2l-.5-6zM31 36.500l-1 6h-2l.5-6z', fill_rule=E),
 'karren': P('M3 13h34l-3 16H8zM12 17l1.500 8H17l-1-8zM21 17v8h3.500v-8zM29 17l-1 8h3l1.500-8z', fill_rule=E) + P('M35 14l11-5 1.500 3.500L36 18z') + P('M20 27a9.500 9.500 0 1 0 0 19a9.500 9.500 0 0 0 0-19zM20 31a5.500 5.500 0 1 1 0 11a5.500 5.500 0 0 1 0-11zM18.500 35h3v3.200h-3z', fill_rule=E),
 'mond': P('M31 4C19 5 10 14 10 25s9 19 20 19c5 0 9-1.500 12-4.500C29 40 20 33 20 22c0-8 4-14 11-18z'),
 'palisade': P('M5 14l5-9 5 9v31H5zM19 11l5-9 5 9v34H19zM33 14l5-9 5 9v31H33z') + P('M2 20h44v5H2zM2 34h44v5H2z'),
 'fallgrube': P('M2 14h12v29h20V14h12v5h-7v29H9V19H2z') + P('M16 41l3-15 3 15zM22.500 41l3-19 3 19zM29 41l2-13 2 13z') + P('M15 14l5-4 4 3 5-4 4 5-4 1-5 3-4-3z'),
 'ballista': S('M7 25C9 11 17 6 24 6s15 5 17 19', 5) + S('M7 24L24 31 41 24', 2.600) + P('M22 12h4v33h-4zM24 0l5 11H19zM12 44h24v3.500H12z'),
 'feuerbecken': P('M24 1c1 6 9 9 9 17c0 5-4 8-9 8s-9-3-9-8c0-4 2-6 3-9c2 1 2 3 2 5c3-3 5-7 4-13z') + P('M6 24h7c2 4 6 6 11 6s9-2 11-6h7c-1 8-6 13-11 14l4 9h-5l-3.500-8h-5L18 47h-5l4-9C12 37 7 32 6 24z'),
 'lazarett': P('M18 5h12v13h13v12H30v13H18V30H5V18h13z'),
 'glocke': P('M21 2h6v5c7 2 10 8 10 16 0 7 2 10 6 13v3H5v-3c4-3 6-6 6-13 0-8 3-14 10-16z') + P('M18 41h12c0 3-2.500 5.500-6 5.500S18 44 18 41z'),
 'zelt': P('M22 4h4l19 38H29L24 27l-5 15H3z') + P('M26 1h11l-3 3.500L37 8H26z'),
 'frost': ''.join(R(P('M22.300 2h3.400v44h-3.400zM24 10l6-6 2.300 2.400L24 15l-8.300-8.600L18 4zM24 38l6 6 2.300-2.400L24 33l-8.300 8.600L18 44z'), a) for a in (0, 60, 120)),
 'nebel': S('M3 13c6-5 11-5 17 0s11 5 17 0c3-2.500 5-3.500 8-3.500', 4.600) + S('M3 25c6-5 11-5 17 0s11 5 17 0c3-2.500 5-3.500 8-3.500', 4.600) + S('M3 37c6-5 11-5 17 0s11 5 17 0c3-2.500 5-3.500 8-3.500', 4.600),
 'regen': S('M15 3L8 20M28 3l-7 17M41 3l-7 17M12 27L5 44M25 27l-7 17M38 27l-7 17', 4),
 'blutmond': P('M24 2a17 17 0 0 1 7 32.500V41a3.500 3.500 0 0 1-7 0v-4h-3v2.500a2.500 2.500 0 0 1-5 0V34A17 17 0 0 1 24 2zM28 7a14 14 0 0 1-13.500 21.500A13 13 0 1 0 28 7z', fill_rule=E),
 'sturm': P('M29 1L9 27h12l-6 20 24-28H26z'),
 'grab': P('M10 40V18C10 9 16 3 24 3s14 6 14 15v22zM22 11v6h-6v4h6v12h4V21h6v-4h-6v-6z', fill_rule=E) + P('M4 41h40v5H4z'),
 'relikt': S('M10 3c1 12 6 19 14 19S37 15 38 3', 3.600) + P('M24 17l11 13-11 17-11-17zM24 24l-5.500 6.500L24 39l5.500-8.500z', fill_rule=E),
}
Z.pop('sanduhr')
if __name__ == '__main__':
    hier = os.path.dirname(os.path.abspath(__file__)); ziel = os.path.join(hier, '..', '..', 'stil', 'zeichen.css')
    out = ['/* Erzeugt von werkstatt/oberflaeche/zeichen.py – nicht von Hand ändern. */', '.ico { display: inline-block; width: 1em; height: 1em; flex: none; vertical-align: -.13em; background: currentColor; -webkit-mask: var(--z) center / contain no-repeat; mask: var(--z) center / contain no-repeat; }']
    for n, d in Z.items():
        svg = "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 48 48'>%s</svg>" % d.replace('"', "'")
        out.append('.ico.%s { --z: url("data:image/svg+xml,%s"); }' % (n, urllib.parse.quote(svg, safe="/ ='<>:.,()-").replace('<', '%3C').replace('>', '%3E')))
    open(ziel, 'w').write('\n'.join(out) + '\n'); print(len(Z), 'Zeichen', os.path.getsize(ziel), 'Byte')
    if len(sys.argv) > 1:
        n = 10; t = ''.join('<g transform="translate(%d %d)">%s<text x="24" y="60" font-size="9" text-anchor="middle" font-family="sans-serif">%s</text></g>' % (16 + i % n * 76, 16 + i // n * 76, d, k) for i, (k, d) in enumerate(Z.items()))
        open(sys.argv[1], 'w').write('<svg xmlns="http://www.w3.org/2000/svg" width="776" height="%d" style="background:#ddd">%s</svg>' % (24 + 76 * math.ceil(len(Z) / n), t))
