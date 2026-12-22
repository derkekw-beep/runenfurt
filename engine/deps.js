// Einzige Stelle, an der die Engine auf das übrige Spiel zugreift: three.js, Feldmaße, Karten, Farben.
export * as THREE from '../vendor/three.module.min.js';
export { W, H, RIVER_TOP, RIVER_BOT, BRIDGES, BRIDGE_HALF, OUTER_Y, MAIN_Y, POCKET, clampDeploy, outerTower, flyPart, deployPlan, deployTiles, cardCost } from '../sim.js';
export { CARDS, UNITS, RUNES } from '../cards.js';
export { TEAM, RUNE, RUNE_TIEF, GOLD, FLY, flyH } from './farben.js';

export const ASSETS = new URL('./assets/', import.meta.url).href;
