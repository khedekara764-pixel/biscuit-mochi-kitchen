
import subprocess
from pathlib import Path
import wave

IMAGE = "kotnis_poster.png"
STORY = "kotnis_story.txt"
MODEL = "hi_IN-rohan-medium.onnx"
AUDIO = "kotnis_voice.wav"
OUTPUT = "kotnis_test.mp4"

for file in [IMAGE, STORY, MODEL, MODEL + ".json"]:
    if not Path(file).exists():
        raise FileNotFoundError(f"Missing file: {file}")

narration = Path(STORY).read_text(encoding="utf-8").strip()

if not narration:
    raise ValueError("Narration file is empty")

# Generate Hindi neural narration
subprocess.run(
    ["piper", "--model", MODEL, "--output_file", AUDIO],
    input=narration.encode("utf-8"),
    check=True
)

# Detect exact narration duration
with wave.open(AUDIO, "rb") as audio:
    duration = audio.getnframes() / audio.getframerate()

# Create video with matching duration
fps = 24
frames = int(duration * fps) + 1

video_filter = (
    "scale=2200:-1,"
    f"zoompan=z='min(zoom+0.00015,1.12)':"
    "x='iw/2-(iw/zoom/2)':"
    "y='ih/2-(ih/zoom/2)':"
    f"d={frames}:s=1920x1080:fps={fps},"
    "format=yuv420p"
)

subprocess.run([
    "ffmpeg", "-y",
    "-loop", "1",
    "-i", IMAGE,
    "-i", AUDIO,
    "-vf", video_filter,
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-crf", "20",
    "-c:a", "aac",
    "-b:a", "160k",
    "-t", str(duration),
    "-shortest",
    OUTPUT
], check=True)

print(f"Video created successfully: {duration:.1f} seconds")
