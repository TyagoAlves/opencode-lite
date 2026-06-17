#!/usr/bin/env bash
# OpenCode Lite - Assistente de programação com IA
# Uso: ./run.sh [comando]

DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

if command -v python3 &> /dev/null; then
    PYTHON=python3
elif command -v python &> /dev/null; then
    PYTHON=python
else
    echo "Python não encontrado!"
    exit 1
fi

if [ $# -eq 0 ]; then
    $PYTHON main.py
else
    echo "$*" | $PYTHON main.py
fi
