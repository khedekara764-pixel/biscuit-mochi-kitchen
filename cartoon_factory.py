
import os
import math
import random
import wave
import struct
import subprocess
from PIL import Image, ImageDraw, ImageFont

# MESSI VS RONALDO - CARTOON FACTORY
W, H = 720, 1280
FPS = 12
DURATION = 60
TOTAL = FPS * DURATION
OUT = "messi_vs_ronaldo.mp4"
FRAMES = "cartoon_frames"

os.makedirs(FRAMES, exist_ok=True)
random.seed(12)

def font(size):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
    ]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def text_center(d, xy, txt, f, fill, stroke=0):
    d.text(xy, txt, font=f, fill=fill, anchor="mm",
           stroke_width=stroke, stroke_fill="#17213b")

def rounded(d, xy, r, fill, outline=None, width=2):
    d.rounded_rectangle(xy, radius=r, fill=fill,
                        outline=outline, width=width)

def background(t):
    im = Image.new("RGB", (W, H), "#16264b")
    d = ImageDraw.Draw(im)

    # Stadium sky
    for y in range(0, 680):
        c = int(35 + 30*y/680)
        d.line((0, y, W, y), fill=(c//2, c//2, c+35))

    # Stadium lights
    for x in [70, 220, 500, 650]:
        d.ellipse((x-24, 100, x+24, 148), fill="#fff6bf")
        d.ellipse((x-45, 80, x+45, 170),
                  outline="#f9e9a0", width=3)

    # Spectators
    colors = ["#ffcc55", "#ef6575", "#65c8df",
              "#ffffff", "#8bd18b"]
    for i in range(100):
        x = (i*83) % W
        y = 240 + (i*47) % 330
        r = 5 + i % 5
        d.ellipse((x-r, y-r, x+r, y+r),
                  fill=colors[i % len(colors)])

    # Field
    d.rectangle((0, 610, W, H), fill="#248c48")
    for y in range(650, H, 120):
        if (y//120) % 2:
            d.rectangle((0, y, W, y+120), fill="#207e42")

    d.line((0, 900, W, 900), fill="#b5e5b6", width=4)
    d.ellipse((235, 810, 485, 1060),
              outline="#b5e5b6", width=4)

    # Goal
    d.rectangle((245, 570, 475, 730),
                outline="white", width=7)
    for x in range(255, 475, 25):
        d.line((x, 575, x, 725), fill="#cbd8df", width=2)
    return im

def draw_ball(d, x, y, scale=1):
    r = int(26*scale)
    d.ellipse((x-r, y-r, x+r, y+r),
              fill="white", outline="#222222", width=3)
    d.polygon([(x, y-r//2), (x+r//2, y),
               (x, y+r//2), (x-r//2, y)],
              fill="#222222")

def player(im, x, ground, name, jersey, shorts,
           t, kick=False, celebrate=False):
    d = ImageDraw.Draw(im)
    phase = t*7
    swing = math.sin(phase)*22
    bounce = abs(math.sin(phase))*12

    if celebrate:
        swing = math.sin(phase)*35

    # Shadow
    d.ellipse((x-65, ground-12, x+65, ground+7),
              fill="#155331")

    # Legs
    hip_y = ground-145-bounce
    leg1 = swing
    leg2 = -swing

    if kick:
        leg1 = -48 + math.sin(phase)*12
        leg2 = 10

    d.line((x-15, hip_y, x-25+leg1, ground-15),
           fill="#f0b38c", width=19)
    d.line((x+15, hip_y, x+30+leg2, ground-15),
           fill="#f0b38c", width=19)

    # Football socks and boots
    d.line((x-25+leg1, ground-43,
            x-25+leg1, ground-13), fill="white", width=13)
    d.line((x+30+leg2, ground-43,
            x+30+leg2, ground-13), fill="white", width=13)

    d.ellipse((x-45+leg1, ground-22,
               x-10+leg1, ground-5), fill="#222333")
    d.ellipse((x+15+leg2, ground-22,
               x+50+leg2, ground-5), fill="#222333")

    # Body
    body_top = hip_y-125
    rounded(d, (x-49, body_top, x+49, hip_y),
            22, jersey, "#ffffff", 3)

    # Shirt details
    rounded(d, (x-8, body_top+10, x+8, hip_y-8),
            5, "#ffffff")
    text_center(d, (x, body_top+58),
                "10" if name == "MESSI" else "7",
                font(28), "#ffffff")

    # Arms
    arm = math.sin(phase+1)*20
    if celebrate:
        d.line((x-40, body_top+30,
                x-85, body_top-40), fill="#f0b38c", width=16)
        d.line((x+40, body_top+30,
                x+85, body_top-40), fill="#f0b38c", width=16)
    else:
        d.line((x-40, body_top+30,
                x-65, body_top+75+arm), fill="#f0b38c", width=16)
        d.line((x+40, body_top+30,
                x+65, body_top+75-arm), fill="#f0b38c", width=16)

    # Neck and head
    d.rectangle((x-13, body_top-25,
                 x+13, body_top+12), fill="#e6a67e")
    head_y = body_top-60-bounce
    d.ellipse((x-43, head_y-48, x+43, head_y+48),
              fill="#f2b78f", outline="#7a4231", width=3)

    # Hair
    if name == "MESSI":
        d.pieslice((x-45, head_y-55, x+45, head_y+5),
                   180, 360, fill="#65432c")
        d.arc((x-35, head_y-10, x+35, head_y+45),
              5, 175, fill="#67412c", width=5)
    else:
        d.pieslice((x-44, head_y-60, x+44, head_y+10),
                   180, 360, fill="#392b23")
        d.line((x-34, head_y-35, x+25, head_y-48),
               fill="#392b23", width=8)

    # Face
    d.ellipse((x-22, head_y-4, x-12, head_y+6),
              fill="#242424")
    d.ellipse((x+12, head_y-4, x+22, head_y+6),
              fill="#242424")
    d.arc((x-14, head_y+5, x+14, head_y+25),
          0, 180, fill="#7a302b", width=3)

    # Name label
    rounded(d, (x-62, ground+12, x+62, ground+48),
            12, "#ffffff")
    text_center(d, (x, ground+30), name,
                font(18), "#17213b")

def speech(im, x, y, message):
    d = ImageDraw.Draw(im)
    rounded(d, (x-155, y-45, x+155, y+35),
            18, "#ffffff", "#26334c", 3)
    text_center(d, (x, y-5), message,
                font(19), "#17213b")

def make_frame(i):
    t = i/FPS
    im = background(t)
    d = ImageDraw.Draw(im)

    # Intro and scene timing
    scene = int(t//10)

    if scene == 0:
        title = "THE FOOTBALL SHOWDOWN!"
        text_center(d, (W//2, 60), title,
                    font(30), "#ffdf58", 2)
        player(im, 220, 1080, "MESSI", "#2768d8",
               "#17449b", t)
        player(im, 500, 1080, "RONALDO", "#ed333e",
               "#b41d2c", t)
        speech(im, 360, 390, "WHO IS THE BEST?")

    elif scene == 1:
        player(im, 200, 1080, "MESSI", "#2768d8",
               "#17449b", t, kick=True)
        player(im, 510, 1080, "RONALDO", "#ed333e",
               "#b41d2c", t)
        bx = 350 + 130*math.sin(t*2)
        by = 950 - 100*abs(math.sin(t*2))
        draw_ball(d, int(bx), int(by))
        speech(im, 200, 360, "WATCH THIS!")

    elif scene == 2:
        player(im, 220, 1080, "MESSI", "#2768d8",
               "#17449b", t)
        player(im, 500, 1080, "RONALDO", "#ed333e",
               "#b41d2c", t, kick=True)
        bx = 360 + 100*math.sin(t*3)
        draw_ball(d, int(bx), 960)
        speech(im, 500, 360, "MY TURN!")

    elif scene == 3:
        player(im, 220, 1080, "MESSI", "#2768d8",
               "#17449b", t, celebrate=True)
        player(im, 500, 1080, "RONALDO", "#ed333e",
               "#b41d2c", t)
        speech(im, 220, 360, "GOOOAL!")

    elif scene == 4:
        player(im, 220, 1080, "MESSI", "#2768d8",
               "#17449b", t)
        player(im, 500, 1080, "RONALDO", "#ed333e",
               "#b41d2c", t, celebrate=True)
        speech(im, 500, 360, "INCREDIBLE!")

    else:
        player(im, 220, 1080, "MESSI", "#2768d8",
               "#17449b", t, celebrate=True)
        player(im, 500, 1080, "RONALDO", "#ed333e",
               "#b41d2c", t, celebrate=True)
        speech(im, 360, 360, "BOTH ARE LEGENDS!")

    # Scene captions
    captions = [
        "THE ULTIMATE CHALLENGE",
        "MESSI TAKES THE SHOT",
        "RONALDO STRIKES BACK",
        "MESSI SCORES!",
        "RONALDO CELEBRATES!",
        "FOOTBALL HAS TWO LEGENDS"
    ]
    rounded(d, (35, 1150, 685, 1220), 20, "#111d35")
    text_center(d, (360, 1185), captions[scene],
                font(23), "#ffffff")

    return im

def make_audio():
    # Free synthetic stadium ambience and action effects.
    rate = 22050
    samples = int(rate*DURATION)
    random.seed(7)
    with wave.open("cartoon_audio.wav", "wb") as f:
        f.setparams((1, 2, rate, samples, "NONE", "not compressed"))
        chunk = []
        for n in range(samples):
            t = n/rate
            crowd = random.uniform(-0.035, 0.035)
            hum = 0.025*math.sin(2*math.pi*110*t)
            whistle = 0
            for event in [10, 20, 30, 40, 50]:
                dt = t-event
                if 0 < dt < 0.6:
                    whistle += 0.16*math.sin(
                        2*math.pi*1300*dt
                    )*math.exp(-dt*5)
            kick = 0
            for event in [15, 25, 35, 45]:
                dt = t-event
                if 0 < dt < 0.15:
                    kick += 0.22*math.sin(
                        2*math.pi*90*dt
                    )*math.exp(-dt*30)
            value = max(-1, min(1, crowd+hum+whistle+kick))
            chunk.append(struct.pack("<h", int(value*18000)))
            if len(chunk) >= 4096:
                f.writeframes(b"".join(chunk))
                chunk = []
        if chunk:
            f.writeframes(b"".join(chunk))

def main():
    print("Creating cartoon animation...")
    for i in range(TOTAL):
        frame = make_frame(i)
        frame.save(f"{FRAMES}/{i:05d}.png")
        if i % 120 == 0:
            print("Rendered", i, "of", TOTAL)

    make_audio()
    print("Combining video and audio...")

    subprocess.run([
        "ffmpeg", "-y",
        "-framerate", str(FPS),
        "-i", f"{FRAMES}/%05d.png",
        "-i", "cartoon_audio.wav",
        "-vf", "fps=24,scale=720:1280",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "128k",
        "-shortest",
        OUT
    ], check=True)

    print("SUCCESS! Video created:", OUT)

if __name__ == "__main__":
    main()
