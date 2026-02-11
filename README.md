# Realtime Audio Listener

This repository now includes a first-pass realtime microphone listener.

## What it does

- Captures audio from your default microphone input in realtime.
- Prints a live RMS/peak level meter in the terminal.
- Can optionally save captured audio to a WAV file.

## Quick start

1. Create and activate a Python virtual environment.
2. Install dependency:
   - `pip install sounddevice`
3. Run:
   - `python listener.py`

### Useful options

- `--duration 10` stop after 10 seconds.
- `--save sample.wav` save captured audio.
- `--samplerate 48000` use a different sample rate.
- `--channels 2` capture stereo.

Example:

```bash
python listener.py --duration 5 --save capture.wav
```
