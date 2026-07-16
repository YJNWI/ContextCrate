#!/bin/zsh
set -e
cd "$(dirname "$0")"

if [ ! -d ".venv" ]; then
  echo "Primero ejecuta INSTALAR_MAC.command"
  read "?Pulsa Intro para cerrar..."
  exit 1
fi

source .venv/bin/activate
aichatarchive
read "?Pulsa Intro para cerrar..."
