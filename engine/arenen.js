// Stimmung je Arena (Bodenbilder: engine/assets/arena/NN.webp, gebaut in werkstatt/arenen/).
//   figuren   Färbung der Figuren, damit sie im Licht der Arena stehen · schatten: Farbe der Schatten auf dem Boden
//   rand      Farbe hinter dem Bildrand · hell: Helligkeit des Bodens · schaum/zug: Farbe und Tempo des Wassers · glut: Stärke des Atmens leuchtender Stellen
//   staub     Schwebeteilchen: art schnee|asche|glut|irrlicht|staub|regen · sturm: Wetterleuchten
const st = (art, n, farbe, groesse, deckt, hdr = 1) => ({ art, n, farbe, groesse, deckt, hdr });
// Wetter im Überlebensmodus (g.wetter): legt sich über die Stimmung der Arena. ton: Färbung von Boden und Figuren · eis: der Fluss friert zu · dunst: Dichte der Schwaden
export const WETTER = {
  frost: { ton: [0.94, 1.0, 1.10], eis: 1, zug: 0, schatten: [0.52, 0.60, 0.72], staub: st('schnee', 130, '#ffffff', 0.07, 0.85) },
  nebel: { ton: [0.86, 0.92, 0.94], dunst: 0.72, schatten: [0.56, 0.60, 0.64], staub: st('irrlicht', 20, '#b8c8c0', 0.12, 0.22) },
  regen: { ton: [0.70, 0.76, 0.84], zug: 1.0, dunst: 0.12, staub: st('regen', 150, '#b4c4d6', 0.05, 0.42) },
  blutmond: { finster: true, ton: [1.02, 0.60, 0.56], schatten: [0.46, 0.26, 0.28], staub: st('glut', 34, '#c8301c', 0.06, 0.6, 1.6) },
  sturm: { finster: true, ton: [0.60, 0.67, 0.80], zug: 1.2, dunst: 0.16, sturm: true, schatten: [0.36, 0.40, 0.50], staub: st('regen', 210, '#b4c4da', 0.05, 0.5) },
};
// Die Nächte der Belagerung: der Boden wird dunkler als die Figuren, damit man sie auch ohne Tageslicht gut sieht. halb: für Wetter, das schon finster ist
export const NACHT = { boden: [0.46, 0.55, 0.78], figuren: [0.80, 0.87, 1.02], halb: [0.70, 0.78, 0.92], halbF: [0.92, 0.95, 1.0] };
export const ARENEN = [
  { figuren: '#f4f2e6', rand: '#0b0d08', staub: st('staub', 26, '#d8d2a0', 0.05, 0.35) },                                             // Moosgrund
  { figuren: '#f4f1ea', rand: '#0e0e0c', schaum: '#b8c0b8', staub: st('asche', 26, '#8a8478', 0.06, 0.4) },                             // Graufurt
  { figuren: '#e6ecec', rand: '#0c1010', zug: 0.25, schatten: [0.52, 0.56, 0.60], staub: st('irrlicht', 18, '#a9c4b8', 0.10, 0.25) },   // Nebelhain
  { figuren: '#f4eee6', rand: '#0c0a08', staub: st('staub', 30, '#b8a890', 0.05, 0.35) },                                              // Eisenklamm
  { figuren: '#e4eaf0', rand: '#0a0d10', zug: 0.8, staub: st('regen', 90, '#aebccc', 0.05, 0.35) },                                    // Sturmhöhe
  { figuren: '#fff0e2', rand: '#0c0503', zug: 0.12, glut: 0.7, staub: st('glut', 46, '#ff7a2a', 0.07, 0.8, 2) },                       // Glutkessel
  { figuren: '#dfe6f6', rand: '#06080e', schatten: [0.36, 0.40, 0.52], staub: st('staub', 24, '#a9b8e0', 0.05, 0.4) },                  // Alte Sternwarte
  { figuren: '#f4efe4', rand: '#0c0b09', staub: st('staub', 24, '#d0c4a4', 0.05, 0.35) },                                              // Runenthron
  { figuren: '#eef4fb', rand: '#10161c', zug: 0.15, schatten: [0.52, 0.60, 0.72], staub: st('schnee', 90, '#ffffff', 0.07, 0.8) },      // Frostzinnen
  { figuren: '#e6ecdc', rand: '#070a06', zug: 0.12, staub: st('irrlicht', 22, '#9fd08a', 0.09, 0.45, 1.4) },                            // Schattenmoor
  { figuren: '#dde5f2', rand: '#06080c', zug: 0.9, schatten: [0.36, 0.40, 0.50], sturm: true, staub: st('regen', 110, '#a8bcd8', 0.05, 0.4) },   // Donnerschlucht
  { figuren: '#f6ecd8', rand: '#080604', zug: 0.1, staub: st('staub', 30, '#c8b48a', 0.05, 0.4) },                                     // Gebeinhallen
  { figuren: '#f2ebe2', rand: '#0a0807', zug: 0.3, glut: 0.5, staub: st('asche', 60, '#a49a90', 0.07, 0.6) },                           // Aschenfeld
  { figuren: '#eef2f8', rand: '#0c1016', staub: st('schnee', 30, '#e8eef6', 0.05, 0.5) },                                              // Hohe Feste
];
