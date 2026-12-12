"""Stream native RGB frames and the original audio mix to ffmpeg."""
import math
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

def encoder_options(choice):
    if choice == "auto":
        probe = subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                "color=size=640x360:rate=1",
                "-frames:v",
                "1",
                "-c:v",
                "h264_nvenc",
                "-f",
                "null",
                "-",
            ],
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        choice = "nvenc" if probe.returncode == 0 else "x264"
    if choice == "nvenc":
        return [
            "-c:v",
            "h264_nvenc",
            "-preset",
            "p6",
            "-tune",
            "hq",
            "-rc",
            "vbr",
            "-cq",
            "17",
            "-b:v",
            "0",
            "-maxrate",
            "46M",
            "-bufsize",
            "64M",
            "-spatial-aq",
            "1",
            "-aq-strength",
            "8",
        ]
    return ["-c:v", "libx264", "-preset", "fast", "-crf", "16"]


def encode(renderer, audio_path, output, scratch, start, end, fps, choice, title):
    output.parent.mkdir(parents=True, exist_ok=True)
    scratch.mkdir(parents=True, exist_ok=True)
    duration = end - start
    count = math.ceil(duration * fps - 1e-7)
    options = encoder_options(choice)
    with tempfile.TemporaryDirectory(prefix="encode-", dir=scratch) as work:
        encoded = Path(work) / "space.mp4"
        cmd = [
            "ffmpeg",
            "-nostdin",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pixel_format",
            "rgb24",
            "-video_size",
            f"{renderer.width}x{renderer.height}",
            "-framerate",
            str(fps),
            "-i",
            "pipe:0",
            "-ss",
            f"{start:.6f}",
            "-i",
            str(audio_path),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-t",
            f"{duration:.6f}",
            "-vf",
            "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p",
            *options,
            "-profile:v",
            "high",
            "-g",
            str(fps * 2),
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_range",
            "tv",
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-metadata",
            f"title={title}",
            "-metadata",
            "artist=JVKE",
            "-movflags",
            "+faststart",
            str(encoded),
        ]
        print(f"Encoding {count} frames with {options[1]} -> {output}", flush=True)
        process = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        before = last = time.monotonic()
        try:
            for i in range(count):
                process.stdin.write(renderer.render(start + i / fps))
                now = time.monotonic()
                if now - last > 12 or i + 1 == count:
                    speed = (i + 1) / (now - before)
                    print(
                        f"{i + 1}/{count}  {100 * (i + 1) / count:5.1f}%  {speed:.1f} fps  ETA {(count - i - 1) / speed:.0f}s",
                        flush=True,
                    )
                    last = now
            process.stdin.close()
            if process.wait() != 0:
                raise RuntimeError("FFmpeg failed during encoding")
        except BaseException:
            if process.poll() is None:
                process.kill()
            process.wait()
            raise
        if os.stat(encoded).st_dev == os.stat(output.parent).st_dev:
            os.replace(encoded, output)
        else:
            shutil.move(str(encoded), str(output))
