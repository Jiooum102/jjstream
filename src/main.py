import argparse
import sys
from dataclasses import dataclass
from typing import Optional

import numpy as np
import cv2

from src.core.rtmp import RTMPStreaming



@dataclass
class StreamConfig:
    url: str
    key: str = ""
    width: int = 1280
    height: int = 720
    fps: int = 30
    audio_rate: int = 16000
    video_device: int = 0
    audio_device: Optional[str] = None
    video_bitrate: Optional[str] = None
    data_dir: str = "tmp"
    synthetic: bool = False
    duration: float = 0.0




def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Stream webcam + mic to RTMP using FFmpeg")
    p.add_argument("--url", required=True, help="RTMP base URL, e.g. rtmp://live.twitch.tv/app or rtmp://a.rtmp.youtube.com/live2")
    p.add_argument("--key", default="", help="Stream key appended to URL (optional)")
    p.add_argument("--width", type=int, default=None)
    p.add_argument("--height", type=int, default=None)
    p.add_argument("--fps", type=int, default=None)
    p.add_argument("--audio-rate", type=int, default=16000, help="Audio sample rate")
    p.add_argument("--video-device", type=int, default=0, help="OpenCV camera index")
    p.add_argument("--audio-device", default=None, help="sounddevice input device id or name")
    p.add_argument("--video-bitrate", default=None, help="Optional video bitrate (e.g., 2500k)")
    p.add_argument("--data-dir", default="tmp", help="Directory to create FIFO pipes in")
    p.add_argument("--synthetic", action="store_true", help="Use synthetic video/audio instead of hardware inputs")
    p.add_argument("--duration", type=float, default=0.0, help="Optional duration in seconds (0 for infinite)")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    cfg = StreamConfig(
        url=args.url,
        key=args.key,
        width=args.width,
        height=args.height,
        fps=args.fps,
        audio_rate=args.audio_rate,
        video_device=args.video_device,
        audio_device=args.audio_device,
        video_bitrate=args.video_bitrate,
        data_dir=args.data_dir,
        synthetic=args.synthetic,
        duration=args.duration,
    )

    capture = cv2.VideoCapture(cfg.video_device)
    if not capture.isOpened():
        print(f"Error: Unable to open video device {cfg.video_device}")
        return 1

    if cfg.width is not None:
        capture.set(cv2.CAP_PROP_FRAME_WIDTH, cfg.width)
    else:
        cfg.width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))

    if cfg.height is not None:
        capture.set(cv2.CAP_PROP_FRAME_HEIGHT, cfg.height)
    else:
        cfg.height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))

    if cfg.fps is not None:
        capture.set(cv2.CAP_PROP_FPS, cfg.fps)
    else:
        cfg.fps = int(capture.get(cv2.CAP_PROP_FPS))

    rtmp_streamer = RTMPStreaming(
        url=cfg.url,
        stream_key=cfg.key,
        width=cfg.width,
        height=cfg.height,
        fps=cfg.fps,
        video_bitrate=cfg.video_bitrate,
        data_dir=cfg.data_dir,
        audio_sample_rate=cfg.audio_rate,
    )

    rtmp_streamer.start()

    while True:
        try:
            ret, frame = capture.read()
            if not ret:
                print("Error: Unable to read from video device")
                break
            audio = np.zeros((cfg.audio_rate // cfg.fps,), dtype=np.int16)  # Silent audio
            frame = cv2.resize(frame, (cfg.width, cfg.height))
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            rtmp_streamer.push(frame, audio)
        except KeyboardInterrupt:
            print("Streaming stopped by user")
            break

    rtmp_streamer.stop()
    capture.release()
    return 0


if __name__ == "__main__":
    # Allow running as a script
    sys.exit(main())
