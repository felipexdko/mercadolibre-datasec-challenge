#!/usr/bin/env bash
# Ejecuta solution_minesweeper.py desde la carpeta del repo (útil si la ruta tiene espacios o Bash no encuentra el módulo).
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR" || exit 1
python solution_minesweeper.py "$@"
