# Offline Raspberry Pi 4 voice assistant with Vosk

**Python · Vosk · eSpeak NG**

Run English voice commands locally on a Raspberry Pi 4 using Python, an INMP441 microphone, Vosk and eSpeak NG.

[Project guide](https://aadhivlsi-cell.github.io/projects/raspberry-pi-voice-assistant.html) · [Source code](assistant/main.py) · [Local questions and answers](assistant/knowledge.json)

Try “assistant, hello” and “assistant, help” first. **Known issue** — the time shortcut can intercept multiplication requests containing “times”.

## Hardware assumed
- Raspberry Pi 4 Model B, Raspberry Pi OS 64-bit
- INMP441 I2S microphone
- PAM8403 amplifier and passive speaker

The PAM8403 is an amplifier, not a USB sound card. Feed its audio input from the Pi's 3.5 mm analogue output (or a compatible USB DAC). Power the amplifier from a regulated 5 V supply. Connect speaker wires only to the amplifier output terminals; neither speaker terminal goes to Pi GND.

## INMP441 wiring

| INMP441 | Pi 4 physical pin |
|---|---|
| VDD | 3.3 V, pin 1 |
| GND | GND, pin 6 |
| SCK/BCLK | GPIO18, pin 12 |
| WS/LRCL | GPIO19, pin 35 |
| SD/DOUT | GPIO20, pin 38 |
| L/R | GND |

Use 3.3 V for the microphone. Keep I2S wires short.

## Install
Run on the Pi from this folder:

```bash
chmod +x install.sh
./install.sh
```

Internet is needed once to download the Vosk small English model and Python packages. Speech recognition and speech output then run locally. The default TTS engine is eSpeak NG.

## Audio setup
I2S capture overlay/driver availability varies by Raspberry Pi OS kernel. Read `config/README-I2S.md`, enable a supported INMP441 capture overlay for your installed kernel, reboot, then run:

```bash
arecord -l
arecord -L
```

Set `AUDIO_DEVICE`, `AUDIO_FORMAT`, and `AUDIO_CHANNELS` in `.env` to match the ALSA capture device. The defaults are `default`, `S32_LE`, and 2 channels. Confirm the mic records cleanly before starting the assistant.

## Run
```bash
source .venv/bin/activate
python -m assistant.main
```

Say “assistant, hello”, “assistant, what time is it?”, “assistant, system status”, or “assistant, help”. Say “assistant, goodbye” to stop. Set `WAKE_WORD_REQUIRED=false` in `.env` for continuous listening.

Edit `assistant/knowledge.json` to add offline question/answer entries.

## Auto-start
The installer offers to enable the systemd service. Manage it with:
```bash
sudo systemctl status ai-mini-assistant
sudo systemctl restart ai-mini-assistant
sudo journalctl -u ai-mini-assistant -f
```

## Scope
This complete starter handles voice commands, simple arithmetic, date/time, system status, and local knowledge entries. It is not a full offline conversational LLM. Open-ended reasoning would require adding a local language model, with additional storage and memory requirements.

## How does it work offline?

The installer downloads the speech model and dependencies once. Vosk turns microphone audio into text. A Python command handler checks for supported commands or looks up an answer in a local JSON file. eSpeak NG reads the response aloud.

## Try your own version

Add a new question and answer in `knowledge.json`, then test two different ways of asking it. Fork the repository to experiment and open an issue with your findings. If this guide helped you build the project, a star helps others find it.
