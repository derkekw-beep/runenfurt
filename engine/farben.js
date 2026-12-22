// Farben und Maße, die Zeichner, Oberfläche und Werkstatt gemeinsam benutzen.
// Seiten: 0 = ihr (Blau), 1 = Gegner (Rot). main/dark färben die neutral grau gerenderten Teamflächen der Figuren,
// light die Effekte, bar die Lebensbalken und Marken der Oberfläche.
export const TEAM = [
  { main: '#2c5cb0', dark: '#152a52', light: '#9dbcf0', bar: '#4f87dc' },
  { main: '#b0282a', dark: '#4e1012', light: '#f2a48c', bar: '#d6453c' },
];
export const RUNE = '#a77bdc', RUNE_TIEF = '#5a2c9c', GOLD = '#d8ae5a';
// Flughöhe je Figur (Felder über dem Boden)
export const FLY = { kraehe: 1.5, rochen: 1.7, donnerkaefer: 1.9, nachtfalter: 1.3, panzerhornisse: 1.6, laternenfisch: 1.7,
  flugsamen: 1.9, jungrochen: 1.6, segelwicht: 1.8, gewitterrochen: 1.8, aschenschwinge: 2.0, aschenfunke: 1.4, glutfalke: 1.7 };
export const flyH = model => FLY[model] || 1.5;
