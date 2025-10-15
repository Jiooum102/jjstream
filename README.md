# JJStream

Stream your webcam and microphone to an RTMP endpoint (YouTube, Twitch, etc.) using Python, OpenCV, and FFmpeg.

## Prerequisites
- FFmpeg installed and available in PATH (Dockerfile already installs it).
- Python dependencies from `requirements.txt` (includes numpy, opencv-python). For microphone capture, the `sounddevice` Python package is required at runtime plus the `libportaudio2` system library (Linux). The app lazily imports `sounddevice` when starting audio; if it's unavailable or the mic cannot be opened, the stream falls back to silence.

## Usage
- Run the streaming CLI at `src/main.py`.
- Required: `--url` is the RTMP base URL (e.g., `rtmp://a.rtmp.youtube.com/live2` or `rtmp://live.twitch.tv/app`).
- Optional: `--key` is your stream key to append to the URL.
- Other useful flags: `--width`, `--height`, `--fps`, `--audio-rate`, `--video-device` (OpenCV camera index), `--audio-device` (sounddevice input id or name), `--video-bitrate` (e.g., `2500k`), `--synthetic` for generated inputs, `--duration` for auto-stop.

Example URL formats:
- YouTube: base URL `rtmp://a.rtmp.youtube.com/live2`, stream key `abc-xxxx-xxxx-xxxx`
- Twitch: base URL `rtmp://live.twitch.tv/app`, stream key `<your_key>`

Audio/Video Sync:
- The app uses a per-frame sample scheduler to distribute audio samples across frames (base or base+1) so that the long-term average equals `audio_rate` with zero drift.
- For camera/mic, audio chunks are accumulated and sliced to the exact per-frame sample count; if short, silence is padded; if long, the surplus is buffered for the next frame.

## Troubleshooting
- "Failed to open video device": try a different `--video-device` index, or ensure your webcam is connected/accessible.
- To use a microphone: install the Python `sounddevice` package and the `libportaudio2` system library (Linux). If audio can't start, you'll get silent audio.
- RTMP connection issues: verify the URL and key, check firewall, and ensure the RTMP service is expecting a stream.
- Performance: reduce `--width`/`--height`/`--fps` or set a reasonable `--video-bitrate`.
