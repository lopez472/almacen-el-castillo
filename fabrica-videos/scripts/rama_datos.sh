#!/usr/bin/env bash
# Maneja la rama de datos de la fábrica (guiones, descripciones, estados, miniaturas).
#   rama_datos.sh preparar <carpeta>        → deja la rama en <carpeta> (la crea si no existe)
#   rama_datos.sh guardar  <carpeta> "<mensaje>"
set -euo pipefail
RAMA="${FABRICA_RAMA_DATOS:-fabrica-datos}"
ACCION="$1"; DIR="$2"

preparar() {
  rm -rf "$DIR"; git worktree prune
  if git ls-remote --exit-code --heads origin "$RAMA" >/dev/null 2>&1; then
    git fetch --depth=1 origin "$RAMA"
    git worktree add --force -B "$RAMA" "$DIR" FETCH_HEAD
  else
    echo "La rama $RAMA no existe todavía: se crea vacía."
    git worktree add --force --orphan -b "$RAMA" "$DIR"
    printf 'videos.json\n' > "$DIR/.gitignore"
    printf '# Datos de la Fábrica de videos IA\n\nGuiones, descripciones, estados y miniaturas.\nLos MP4 están en las Releases del repositorio (videos-AAAA-MM-DD).\n' > "$DIR/README.md"
  fi
}

guardar() {
  local mensaje="$3"
  cd "$DIR"
  git add -A
  if git diff --cached --quiet; then echo "Sin cambios en los datos."; return 0; fi
  git -c user.name="fabrica-videos[bot]" \
      -c user.email="41898282+github-actions[bot]@users.noreply.github.com" \
      commit -q -m "$mensaje"
  for intento in 1 2 3 4 5; do
    if git push -q origin "HEAD:$RAMA"; then echo "Datos guardados en la rama $RAMA."; return 0; fi
    echo "La rama cambió mientras trabajábamos; se integran los cambios (intento $intento)…"
    sleep $((intento * 3))
    git fetch -q --depth=50 origin "$RAMA"
    if ! git rebase -q FETCH_HEAD; then
      git rebase --abort || true
      echo "Conflicto al integrar los datos; revisa la rama $RAMA." >&2
      return 1
    fi
  done
  echo "No se pudieron guardar los datos en la rama $RAMA." >&2
  return 1
}

case "$ACCION" in
  preparar) preparar ;;
  guardar) guardar "$@" ;;
  *) echo "Uso: $0 preparar|guardar <carpeta> [mensaje]"; exit 2 ;;
esac
