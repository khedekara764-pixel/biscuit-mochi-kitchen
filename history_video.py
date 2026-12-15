import subprocess
from pathlib import Path

IMAGE = "kotnis_poster.png"
OUTPUT = "kotnis_test.mp4"

if not Path(IMAGE).exists():
    raise FileNotFoundError(f"Missing image: {IMAGE}")

command = [
    "ffmpeg", "-y",
    "-loop", "1",
    "-i", IMAGE,
    "-vf",
    "scale=2200:-1,"
    "zoompan=z='min(zoom+0.0005,1.12)':"
    "x='iw/2-(iw/zoom/2)':"
    "y='ih/2-(ih/zoom/2)':"
    "d=360:s=1920x1080:fps=24,"
    "format=yuv420p",
    "-t", "15",
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-crf", "20",
    OUTPUT
]

subprocess.run(command, check=True)
print("Test video created:", OUTPUT)