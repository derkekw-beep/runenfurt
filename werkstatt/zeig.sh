#!/bin/bash
# Vorschau: zeig.sh figur <name…>  oder  zeig.sh karte <id…>  → $AUS/<name>.png bzw. $AUS/k_<id>.webp
# Es laufen nie mehr als drei Vorschauen gleichzeitig (Warteschlange über Sperrdateien) – der Rechner hat nur vier Kerne.
# Umgebung: POSEN=idle:0,walk:.25,windup:1,strike:.42,die:1  PX  PROBEN  WINKEL=-32,60  BREIT=1.4  AUS=Ordner  WERKSTATT_PY=Python mit bpy
cd "$(dirname "$0")"; PY=${WERKSTATT_PY:-/tmp/claude-0/s/912902530416/scratchpad/bvenv/bin/python}; AUS=${AUS:-/tmp/claude-0/s/912902530416/scratchpad/look}; mkdir -p "$AUS" /tmp/werkstatt; was=$1; shift
eins() {
  while :; do for i in 1 2 3; do exec 9>/tmp/werkstatt/platz$i; if flock -n 9; then
    if [ "$was" = karte ]; then FAEDEN=${FAEDEN:-2} PROBEN=${PROBEN:-14} PX=${PX:-300x390} WERKSTATT_TMP=$AUS timeout 300 "$PY" mach.py karte $1 "$AUS/k_$1.webp" 2>&1
    else FAEDEN=${FAEDEN:-2} PROBEN=${PROBEN:-16} WERKSTATT_TMP=$AUS timeout 300 "$PY" zeig.py $1 $POSEN 2>&1; fi | grep -v '^Fra\|Saved\|^$\|CUEW' | tail -${ZEILEN:-9}; return; fi; done; sleep 1; done
}
for n in "$@"; do eins "$n" & done; wait
