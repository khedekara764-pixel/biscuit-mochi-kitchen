
import glob
import math
import os
import subprocess
import wave

STORY_FILE = "kotnis_story.txt"
MODEL = "hi_IN-rohan-medium.onnx"
OUTPUT_AUDIO = "narration.wav"
OUTPUT_VIDEO = "kotnis_test.mp4"

# Read Hindi documentary narration
with open(STORY_FILE, "r", encoding="utf-8") as f:
    story = f.read().strip()

if not story:
    raise ValueError("Narration file is empty.")

# Generate natural Hindi narration with Piper
subprocess.run(
    [
        "piper",
        "--model", MODEL,
        "--output_file", OUTPUT_AUDIO
    ],
    input=story,
    text=True,
    check=True
)

# Measure narration duration
with wave.open(OUTPUT_AUDIO, "rb") as audio:
    duration = audio.getnframes() / audio.getframerate()

print("Narration duration:", round(duration, 2), "seconds")

# Find downloaded historical images
images = sorted(glob.glob("assets/*.jpg"))

if not images:
    raise FileNotFoundError("No JPG images found inside assets folder.")

print("Images found:", len(images))

# Each image gets an equal share of the narration
frames_per_image = math.ceil((duration / len(images)) * 30)

# Cinematic slideshow with slow zoom and pan
video_filter = (
    "scale=1920:1080:force_original_aspect_ratio=increase,"
    "crop=1920:1080,"
    f"zoompan=z='min(zoom+0.0005,1.08)':"
    "x='iw/2-(iw/zoom/2)':"
    "y='ih/2-(ih/zoom/2)':"
    f"d={frames_per_image}:"
    "s=1920x1080:fps=30,"
    "format=yuv420p"
)

command = [
    "ffmpeg", "-y",
    "-framerate", "1",
    "-pattern_type", "glob",
    "-i", "assets/*.jpg",
    "-i", OUTPUT_AUDIO,
    "-vf", video_filter,
    "-t", str(duration),
    "-c:v", "libx264",
    "-preset", "veryfast",
    "-crf", "21",
    "-c:a", "aac",
    "-b:a", "192k",
    "-pix_fmt", "yuv420p",
    "-movflags", "+faststart",
    OUTPUT_VIDEO
]

subprocess.run(command, check=True)

print("Video created:", OUTPUT_VIDEO)
