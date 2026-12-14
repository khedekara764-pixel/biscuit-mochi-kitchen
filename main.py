
import os
import math
import subprocess
from PIL import Image, ImageDraw, ImageFont

W, H = 720, 1280
FPS = 15
DURATION = 45

OUT = "biscuit_mochi_pancakes.mp4"
os.makedirs("frames", exist_ok=True)

def font(size):
    try:
        return ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            size
        )
    except:
        return ImageFont.load_default()

def centered(draw, text, y, f, fill):
    box = draw.textbbox((0, 0), text, font=f)
    x = (W - (box[2] - box[0])) // 2
    draw.text((x, y), text, font=f, fill=fill)

def cat(draw, x, y, color, name, hat=True):
    # Body
    draw.ellipse((x-85, y+70, x+85, y+260), fill=color)
    # Head
    draw.ellipse((x-105, y-70, x+105, y+140), fill=color)
    # Ears
    draw.polygon([(x-85,y-35),(x-95,y-130),(x-25,y-65)], fill=color)
    draw.polygon([(x+85,y-35),(x+95,y-130),(x+25,y-65)], fill=color)
    # Eyes
    draw.ellipse((x-58,y-5,x-25,y+32), fill="black")
    draw.ellipse((x+25,y-5,x+58,y+32), fill="black")
    # Nose and smile
    draw.ellipse((x-10,y+40,x+10,y+55), fill="#E8899A")
    draw.arc((x-25,y+40,x+25,y+90), 0, 180, fill="black", width=4)
    # Chef hat
    if hat:
        draw.rectangle((x-65,y-145,x+65,y-105), fill="white")
        draw.ellipse((x-60,y-180,x+60,y-100), fill="white")
    centered(draw, name, y+275, font(24), "white")

scenes = [
    ("TODAY'S RECIPE", "FLUFFY PANCAKES", "Biscuit and Mochi are hungry!"),
    ("STEP 1", "MIX THE BATTER", "Mix flour, milk, egg and sugar."),
    ("STEP 2", "HEAT THE PAN", "Add a little butter to the pan."),
    ("STEP 3", "POUR THE BATTER", "Cook until bubbles appear."),
    ("STEP 4", "FLIP THE PANCAKE", "Flip carefully and cook the other side."),
    ("READY!", "TIME TO EAT", "Add honey and enjoy your pancakes!")
]

def make_frame(index):
    t = index / FPS
    scene_index = min(int(t / (DURATION / len(scenes))), len(scenes)-1)
    title, subtitle, instruction = scenes[scene_index]

    img = Image.new("RGB", (W,H), "#F7DDBB")
    d = ImageDraw.Draw(img)

    # Kitchen background
    d.rectangle((0,0,W,800), fill="#F5D5B5")
    d.rectangle((0,800,W,H), fill="#A96E49")
    d.rectangle((70,150,650,520), fill="#FFF0D7")
    d.rectangle((90,170,630,500), fill="#A9D7D8")

    # Characters with small movement
    bounce = int(8 * math.sin(t * 4))
    cat(d, 230, 650+bounce, "#D98742", "BISCUIT")
    cat(d, 500, 650-bounce, "#FFF8EC", "MOCHI")

    # Cooking counter and pancake
    d.rectangle((70,920,650,1020), fill="#D49A65")
    d.ellipse((270,850,450,900), fill="#D5D5D5")
    d.ellipse((290,845,430,895), fill="#E7B65B")

    # Text panel
    d.rounded_rectangle((35,35,685,130), radius=25, fill="#493126")
    centered(d, title, 58, font(36), "white")

    centered(d, subtitle, 1060, font(35), "#493126")

    d.rounded_rectangle((35,1120,685,1240), radius=25, fill="white")
    centered(d, instruction, 1158, font(23), "#493126")

    return img

print("Creating Biscuit and Mochi's cooking video...")

for i in range(FPS * DURATION):
    frame = make_frame(i)
    frame.save(f"frames/frame_{i:05d}.jpg", quality=85)

subprocess.run([
    "ffmpeg", "-y",
    "-framerate", str(FPS),
    "-i", "frames/frame_%05d.jpg",
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-movflags", "+faststart",
    OUT
], check=True)

print("VIDEO CREATED:", OUT)
