# INMP441 I2S setup

I2S overlay names and capture-driver support vary by Raspberry Pi OS kernel. Inspect your Pi first:

```bash
uname -a
arecord -l
arecord -L
grep -nE 'dtparam=i2s|dtoverlay' /boot/firmware/config.txt
dtoverlay -h
ls /boot/overlays | grep -i -E 'i2s|audio'
```

On Bookworm, the boot configuration is normally `/boot/firmware/config.txt`. Enable an INMP441/I2S capture overlay supported by your exact installed kernel, then reboot and check `arecord -l`. Do not copy an overlay name from an unrelated old tutorial.

The assistant expects ALSA to provide raw PCM. Match `AUDIO_DEVICE`, `AUDIO_FORMAT`, and `AUDIO_CHANNELS` in `.env` to the detected device. If the driver exposes a format other than the defaults, adjust the settings and verify the recording before running the assistant.
