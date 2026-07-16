#!/bin/zsh
set -e
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "No se encontró python3. Instálalo desde python.org o con Homebrew."
  read "?Pulsa Intro para cerrar..."
  exit 1
fi

if [ ! -d .venv ]; then
  python3 -m venv .venv
fi
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
python -m playwright install chromium
python -m contextcrate --version

echo ""
echo "Instalación terminada."
echo "Para usarlo:"
echo "  cd "$(pwd)""
echo "  source .venv/bin/activate"
echo "  contextcrate"
read "?Pulsa Intro para cerrar..."
