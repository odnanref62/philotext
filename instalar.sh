#!/usr/bin/env bash
# instalar.sh — instalación automática de philotext (Linux / macOS).
# Uso:  bash instalar.sh
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"

echo "== 1/3 Creando entorno virtual (.venv) =="
"$PYTHON" -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate

echo "== 2/3 Instalando dependencias =="
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo "== 3/3 Descargando modelos spaCy =="
bash setup_models.sh

echo ""
echo "== Clave de DeepSeek (asistente IA) =="
if [ -z "${DEEPSEEK_API_KEY:-}" ] && [ ! -f .env ]; then
  cp .env.example .env
  echo "  Se ha creado .env: edítalo y pon tu DEEPSEEK_API_KEY."
else
  echo "  La clave ya está configurada (entorno o .env)."
fi

echo ""
echo "✔ Instalación completada. Para arrancar:"
echo "  source .venv/bin/activate"
echo "  uvicorn servidor:app --host 127.0.0.1 --port 8001"
echo "  # y abre http://127.0.0.1:8001 en el navegador"
