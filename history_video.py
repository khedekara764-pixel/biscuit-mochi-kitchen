
import subprocess
from pathlib import Path

IMAGE = "kotnis_poster.png"
OUTPUT = "kotnis_test.mp4"
AUDIO = "kotnis_voice.wav"

# Hindi documentary narration
narration = """
सन् उन्नीस सौ अड़तीस।
दुनिया एक कठिन दौर से गुजर रही थी।
भारत के एक युवा डॉक्टर ने मानवता की सेवा के लिए
अपना देश छोड़ने का निर्णय लिया।
उनका नाम था डॉक्टर द्वारकानाथ कोटणीस।
चीन में युद्ध के दौरान उन्होंने घायल सैनिकों का इलाज किया।
उनका जीवन चिकित्सा सेवा और मानवता की एक प्रेरणादायक कहानी है।
"""

if not Path(IMAGE).exists():
    raise FileNotFoundError(f"Missing image: {IMAGE}")

subprocess.run([
    "espeak-ng",
    "-v", "hi",
    "-s", "135",
    "-w", AUDIO,
    narration
], check=True)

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
    "-b:a", "128k",
    "-shortest",
    OUTPUT
], check=True)

print("Hindi narrated video created:", OUTPUT)
