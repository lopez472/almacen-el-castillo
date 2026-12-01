#!/usr/bin/env bash
# Baja un clip real gratis de Mixkit (licencia libre, uso comercial) y lo deja vertical 1080x1920.
# Uso: herramientas/clip.sh "<busqueda-en-ingles-con-guiones>" <nombre-salida> [n-resultado] [segundos]
# Ej:  herramientas/clip.sh woman-phone escena1 1 6   -> public/clips/escena1.mp4
set -e
Q="$1"; OUT="$2"; N="${3:-1}"; DUR="${4:-6}"
mkdir -p public/clips
ID=$(curl -sL -A "Mozilla/5.0" "https://mixkit.co/free-stock-video/$Q/" | grep -oE '/free-stock-video/[a-z0-9-]+-[0-9]+/' | awk '!v[$0]++' | sed -n "${N}p" | grep -oE '[0-9]+/$' | tr -d /)
[ -z "$ID" ] && { echo "sin resultados para $Q"; exit 1; }
TMP=$(mktemp --suffix=.mp4)
curl -sfL "https://assets.mixkit.co/videos/$ID/$ID-1080.mp4" -o "$TMP" || curl -sfL "https://assets.mixkit.co/videos/$ID/$ID-720.mp4" -o "$TMP"
ffmpeg -v error -y -i "$TMP" -t "$DUR" -an -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30" -c:v libx264 -crf 22 -preset veryfast "public/clips/$OUT.mp4"
rm -f "$TMP"; echo "public/clips/$OUT.mp4 (mixkit $ID)"
