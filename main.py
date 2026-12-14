import os
import math
import subprocess
from PIL import Image, ImageDraw, ImageFont

# Video settings
WIDTH, HEIGHT = 720, 1280
FPS = 15
DURATION = 60
TOTAL_FRAMES = FPS * DURATION

CHARACTER_IMAGE = "file_00000000cea88211a6936a8c65871a2b.png"
OUTPUT_VIDEO = "biscuit_mochi_pancakes.mp4"

# Recipe scenes and narration
scenes = [
    ("Today, Biscuit and Mochi are making fluffy pancakes!", 
     "Welcome to Biscuit and Mochi's kitchen! Today we are making fluffy pancakes."),
    ("First, add one cup of flour.",
     "First, add one cup of all purpose flour to a mixing bowl."),
    ("Add milk, one egg, sugar and baking powder.",
     "Now add milk, one egg, two tablespoons of sugar, and one teaspoon of baking powder."),
    ("Mix everything until smooth.",
     "Biscuit and Mochi mix everything together until the batter is smooth."),
    ("Pour the batter into a warm pan.",
     "Pour the pancake batter into a warm, lightly greased pan."),
    ("Flip it when bubbles appear!",
     "When bubbles appear on the surface, carefully flip the pancake."),
    ("Stack, serve and enjoy!",
     "Stack the fluffy pancakes, add your favorite toppings, and enjoy! Subscribe for more recipes.")
]

# Load character artwork
if not os.path.exists(CHARACTER_IMAGE):
    raise FileNotFoundError(f"Character image missing: {CHARACTER_IMAGE}")

character = Image.open(CHARACTER_IMAGE).convert("RGBA")
character.thumbnail((660, 760))

# Font setup
def get_font(size):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
    ]
    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

title_font = get_font(44)
caption_font = get_font(32)

def draw_centered_text(draw, text, y, font, fill, max_width=660):
    words = text.split()
    lines = []
    line = ""

    for word in words:
        test = (line + " " + word).strip()
        if draw.textbbox((0, 0), test, font=font)[2] <= max_width:
            line = test
        else:
            if line:
                lines.append(line)
            line = word

    if line:
        lines.append(line)

    for line in lines:
        box = draw.textbbox((0, 0), line, font=font)
        x = (WIDTH - (box[2] - box[0])) // 2
        draw.text((x, y), line, font=font, fill=fill,
                  stroke_width=2, stroke_fill=(70, 40, 20))
        y += font.size + 10

def make_frame(frame_number):
    scene_index = min(frame_number // (FPS * 8), len(scenes) - 1)
    caption, narration = scenes[scene_index]

    # Warm kitchen background
    frame = Image.new("RGB", (WIDTH, HEIGHT), (255, 235, 205))
    draw = ImageDraw.Draw(frame)

    # Decorative kitchen
    draw.rectangle((0, 0, WIDTH, 180), fill=(255, 210, 150))
    draw.rectangle((0, 1040, WIDTH, HEIGHT), fill=(190, 125, 75))
    draw.rectangle((0, 1060, WIDTH, 1080), fill=(240, 190, 120))

    # Animated character bob
    bob = int(10 * math.sin(frame_number * 0.12))
    x = (WIDTH - character.width) // 2
    y = 230 + bob

    frame_rgba = frame.convert("RGBA")
    frame_rgba.alpha_composite(character, (x, y))
    frame = frame_rgba.convert("RGB")
    draw = ImageDraw.Draw(frame)

    # Channel title
    draw_centered_text(
        draw, "BISCUIT & MOCHI'S KITCHEN",
        35, title_font, (120, 55, 20)
    )

    # Recipe caption panel
    draw.rounded_rectangle(
        (25, 930, WIDTH - 25, 1040),
        radius=25, fill=(255, 250, 230),
        outline=(180, 100, 40), width=4
    )
    draw_centered_text(
        draw, caption, 950, caption_font, (90, 45, 20)
    )

    # Small animated sparkles
    for i in range(8):
        sx = 40 + ((frame_number * 7 + i * 83) % 640)
        sy = 200 + ((i * 97) % 650)
        draw.ellipse((sx, sy, sx + 8, sy + 8), fill=(255, 190, 40))

    return frame

# Generate silent video frames
os.makedirs("frames", exist_ok=True)

for frame_number in range(TOTAL_FRAMES):
    frame = make_frame(frame_number)
    frame.save(f"frames/frame_{frame_number:05d}.png")

# Generate narration with offline text-to-speech
audio_files = []

for i, (caption, narration) in enumerate(scenes):
    audio_path = f"voice_{i}.wav"
    subprocess.run([
        "espeak-ng",
        "-v", "en",
        "-s", "145",
        "-w", audio_path,
        narration
    ], check=True)
    audio_files.append(audio_path)

# Combine narration WAV files
import wave

with wave.open(audio_files[0], "rb") as first:
    params = first.getparams()

with wave.open("narration.wav", "wb") as output:
    output.setparams(params)
    for audio_path in audio_files:
        with wave.open(audio_path, "rb") as source:
            output.writeframes(source.readframes(source.getnframes()))

# Combine video and narration
subprocess.run([
    "ffmpeg", "-y",
    "-framerate", str(FPS),
    "-i", "frames/frame_%05d.png",
    "-i", "narration.wav",
    "-af", "apad",
    "-t", str(DURATION),
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "128k",
    "-shortest",
    OUTPUT_VIDEO
], check=True)

print("Biscuit and Mochi video generated successfully!")

