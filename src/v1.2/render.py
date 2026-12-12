# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["moderngl==5.12.0", "numpy>=2,<3", "Pillow>=11.2,<13"]
# ///
"""Render the Space V1.2 PV or native full-resolution look frames."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import subprocess
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
import numpy as np
from PIL import Image
import encoder
from cinema import Renderer

ROOT = Path(__file__).resolve().parents[2]
AUDIO = ROOT / "music/space.mp3"
TITLE = "JVKE - this is what space feels like (V1.2 1080p60)"
MASTER = ROOT / "output/v1.2" / (TITLE + ".mp4")
TEMP = Path("D:/temp/codex") / ROOT.name / "v1.2"
TAIL = 4.0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stills", type=float, nargs="+")
    parser.add_argument("--encoder", default="auto", choices=["auto","nvenc","x264"])
    args = parser.parse_args()
    TEMP.mkdir(parents=True,exist_ok=True)
    with np.load(ROOT/"score/arrangement.npz",allow_pickle=False) as data:
        if str(data["sound_sha"]) != sha256(AUDIO.read_bytes()).hexdigest():
            raise ValueError("Analysis and recording differ")
        if str(data["source_sha"]) != sha256((ROOT/"score/hard.json").read_bytes()).hexdigest():
            raise ValueError("Score and alignment differ")
        scene = Renderer(1920,1080,data,AUDIO)
    if args.stills:
        for t in args.stills:
            frame = Image.frombytes("RGB",(1920,1080),scene.render(t))
            frame.save(TEMP / f"space-{t:.2f}.png")
        return
    duration = scene.duration + TAIL
    with TemporaryDirectory(dir=TEMP) as work:
        temp = Path(work)
        padded = temp/"audio.wav"
        subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(AUDIO),"-map","0:a:0",
                        "-af",f"apad=pad_dur={TAIL}","-c:a","pcm_f32le",str(padded)],check=True)
        movie = temp/"space.mp4"
        encoder.encode(scene,padded,movie,temp,0.,duration,60,args.encoder,TITLE)
        streams = json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams",
                                                      "-of","json",str(movie)]))["streams"]
        video = next(s for s in streams if s["codec_type"]=="video")
        audio = next(s for s in streams if s["codec_type"]=="audio")
        if (video["width"],video["height"],video["avg_frame_rate"]) != (1920,1080,"60/1"):
            raise ValueError("Incorrect video format")
        if any(abs(float(s["duration"])-duration)>.04 for s in [video,audio]):
            raise ValueError("Duration mismatch")
        MASTER.parent.mkdir(parents=True,exist_ok=True)
        os.replace(movie, MASTER)
    if os.name == "nt":
        subprocess.Popen(f'explorer.exe /select,"{MASTER}"')
    print(MASTER)


if __name__ == "__main__":
    main()
