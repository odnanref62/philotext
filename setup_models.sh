#!/usr/bin/env bash
# setup_models.sh — descarga e instala TODOS los modelos del procesador filológico.
#
# Uso (desde philotext/, con el entorno activo):
#   source .venv/bin/activate
#   bash setup_models.sh
set -euo pipefail

# 1) Modelos oficiales de spaCy (uno a uno: ver nota en README).
python -m spacy download es_core_news_sm
python -m spacy download it_core_news_sm
python -m spacy download en_core_web_sm
python -m spacy download fr_core_news_sm
python -m spacy download de_core_news_sm
python -m spacy download pt_core_news_sm
python -m spacy download pl_core_news_sm
python -m spacy download ru_core_news_sm

# 2) Latín — LatinCy (modelo comunitario en HuggingFace, compatible con spaCy 3.8).
pip install "https://huggingface.co/latincy/la_core_web_lg/resolve/main/la_core_web_lg-3.9.8-py3-none-any.whl"

# 3) Griego antiguo — OdyCy. El wheel en HF tiene nombre sin versión, así que
#    se descarga, se renombra y se instala con --no-deps (pide spaCy <3.8;
#    cargamos en 3.8 sin problema, con un aviso W095 inofensivo).
GRC_SRC="https://huggingface.co/chcaa/grc_odycy_joint_sm/resolve/main/grc_odycy_joint_sm-any-py3-none-any.whl"
GRC_WHEEL="/tmp/grc_odycy_joint_sm-0.7.0-py3-none-any.whl"
curl -sL -o "$GRC_WHEEL" "$GRC_SRC"
pip install --no-deps "$GRC_WHEEL"

echo
echo "Modelos instalados:"
python -c "import spacy; print(sorted(spacy.util.get_installed_models()))"
