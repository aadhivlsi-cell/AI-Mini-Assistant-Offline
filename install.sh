#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sudo apt-get update
sudo apt-get install -y python3 python3-venv python3-pip alsa-utils espeak-ng unzip curl
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
mkdir -p models
MODEL_DIR="models/vosk-model-small-en-us-0.15"
if [ ! -d "$MODEL_DIR" ]; then
  TMP="$(mktemp)"
  curl -L --fail --retry 3 "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip" -o "$TMP"
  unzip -q "$TMP" -d models
  rm -f "$TMP"
fi
[ -f .env ] || cp .env.example .env
RUN_USER="${SUDO_USER:-$USER}"
sudo sed "s|__PROJECT_DIR__|$PWD|g; s|__RUN_USER__|$RUN_USER|g" systemd/ai-mini-assistant.service > /tmp/ai-mini-assistant.service
sudo install -m 644 /tmp/ai-mini-assistant.service /etc/systemd/system/ai-mini-assistant.service
sudo systemctl daemon-reload
read -r -p "Enable and start assistant at boot? [y/N] " answer
if [[ "$answer" =~ ^[Yy]$ ]]; then
  sudo systemctl enable --now ai-mini-assistant.service
else
  echo "Installed. Run: source .venv/bin/activate && python -m assistant.main"
fi
