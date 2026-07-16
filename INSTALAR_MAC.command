#!/bin/zsh
set -e
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "No se encontró python3. Instálalo desde python.org o con Homebrew."
  exit 1
fi

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e .
python -m playwright install chromium

echo ""
echo "Instalación terminada."
echo "Para usarlo:"
echo "  cd \"$(pwd)\""
echo "  source .venv/bin/activate"
echo "  aichatarchive"
read "?Pulsa Intro para cerrar..."
