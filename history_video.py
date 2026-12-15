
import glob
import math
import os
import subprocess
import wave

STORY_FILE = "kotnis_story.txt"
MODEL = "hi_IN-rohan-medium.onnx"
OUTPUT_AUDIO = "narration.wav"
OUTPUT_VIDEO = "kotnis_test.mp4"

with open(STORY_FILE, "r", encoding="utf-8") as f:
    story = f.read().strip()

subprocess.run(
    ["piper", "--model", MODEL, "--output_file", OUTPUT_AUDIO],
    input=story,
    text=True,
    check=True
)

with wave.open(OUTPUT_AUDIO, "rb") as audio:
    duration = audio.getnframes() / audio.getframerate()

images = sorted(
    glob.glob("assets/*.jpg") +
    glob.glob("assets/*.jpeg") +
    glob.glob("assets/*.png") +
    glob.glob("assets/*.webp")
)

if not images:
    raise RuntimeError("No images found in assets folder.")

print("Images found:", len(images))

# Create a separate video segment for every image
segments = []

for i, image in enumerate(images):
    segment = f"segment_{i:03d}.mp4"
    segments.append(segment)

    segment_duration = duration / len(images)
    frames = math.ceil(segment_duration * 30)

    zoom = (
        "scale=1920:1080:force_original_aspect_ratio=increase,"
        "crop=1920:1080,"
        f"zoompan=z='min(zoom+0.0007,1.08)':"
        "x='iw/2-(iw/zoom/2)':"
        "y='ih/2-(ih/zoom/2)':"
        f"d={frames}:s=1920x1080:fps=30,"
        "format=yuv420p"
    )

    subprocess.run([
        "ffmpeg", "-y",
        "-loop", "1",
        "-i", image,
        "-t", str(segment_duration),
        "-vf", zoom,
        "-an",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-pix_fmt", "yuv420p",
        segment
    ], check=True)

    print("Created segment:", i + 1, "of", len(images))

# Join all segments
with open("segments.txt", "w") as f:
    for segment in segments:
        f.write(f"file '{segment}'\n")

subprocess.run([
    "ffmpeg", "-y",
    "-f", "concat",
    "-safe", "0",
    "-i", "segments.txt",
    "-i", OUTPUT_AUDIO,
    "-map", "0:v:0",
    "-map", "1:a:0",
    "-c:v", "libx264",
    "-preset", "veryfast",
    "-crf", "21",
    "-c:a", "aac",
    "-b:a", "192k",
    "-shortest",
    "-pix_fmt", "yuv420p",
    "-movflags", "+faststart",
    OUTPUT_VIDEO
], check=True)

print("Finished video:", OUTPUT_VIDEO)
