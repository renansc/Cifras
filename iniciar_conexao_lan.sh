#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
export CIFRAS_LAN_PORT="${CIFRAS_LAN_PORT:-8766}"
export CIFRAS_LAN_ADVERTISE_IP="${CIFRAS_LAN_ADVERTISE_IP:-192.168.200.10}"
python3 app/servico_sinalizacao_lan.py "$@"
