
import subprocess
from pathlib import Path

IMAGE = "kotnis_poster.png"
OUTPUT = "kotnis_test.mp4"
AUDIO = "kotnis_voice.wav"
MODEL = "hi_IN-rohan-medium.onnx"

narration = """
सन् उन्नीस सौ अड़तीस।

दुनिया एक कठिन दौर से गुजर रही थी।
चीन और जापान के बीच युद्ध छिड़ चुका था।

इसी समय भारत के एक युवा डॉक्टर ने
मानवता की सेवा के लिए एक असाधारण निर्णय लिया।

उनका नाम था डॉक्टर द्वारकानाथ कोटणीस।

उन्होंने अपना देश छोड़ा और चीन के घायल सैनिकों
की सेवा के लिए निकल पड़े।

यह कहानी है साहस, समर्पण और मानवता की।
"""

for file in [IMAGE, MODEL, MODEL + ".json"]:
    if not Path(file).exists():
        raise FileNotFoundError(f"Missing file: {file}")

# Generate Hindi narration
subprocess.run(
    [
        "piper",
        "--model", MODEL,
        "--output_file", AUDIO
    ],
    input=narration.encode("utf-8"),
    check=True
)

# Create cinematic video with narration
subprocess.run([
    "ffmpeg", "-y",
    "-loop", "1",
    "-i", IMAGE,
    "-i", AUDIO,
    "-vf",
    "scale=2200:-1,"
    "zoompan=z='min(zoom+0.0005,1.12)':"
    "x='iw/2-(iw/zoom/2)':"
    "y='ih/2-(ih/zoom/2)':"
    "d=360:s=1920x1080:fps=24,"
    "format=yuv420p",
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-crf", "20",
    "-c:a", "aac",
    "-b:a", "160k",
    "-shortest",
    OUTPUT
], check=True)

print("Hindi narrated historical video created:", OUTPUT)
