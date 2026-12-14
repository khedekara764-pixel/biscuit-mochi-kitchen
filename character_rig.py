
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 720, 900
SCALE = 2

def font(size):
    try:
        return ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            size
        )
    except:
        return ImageFont.load_default()

def rounded(d, box, radius, fill, outline=None, width=3):
    d.rounded_rectangle(
        box, radius=radius, fill=fill,
        outline=outline, width=width
    )

def character(name, action="idle", t=0):
    im = Image.new("RGBA", (W*SCALE, H*SCALE), (0,0,0,0))
    d = ImageDraw.Draw(im)

    def P(v):
        return int(v*SCALE)

    def ellipse(box, fill, outline=None, width=2):
        d.ellipse(tuple(P(v) for v in box),
                  fill=fill, outline=outline,
                  width=P(width))

    def line(points, fill, width):
        d.line([(P(x),P(y)) for x,y in points],
               fill=fill, width=P(width),
               joint="curve")

    def poly(points, fill):
        d.polygon([(P(x),P(y)) for x,y in points],
                  fill=fill)

    is_messi = name.lower() == "messi"

    skin = "#D99B72"
    hair = "#493124" if is_messi else "#29221D"
    shirt = "#3975D8" if is_messi else "#C92F43"
    shorts = "#263B83" if is_messi else "#B72B39"
    sock = "#F6F6F6"
    boot = "#202332"

    phase = t * 7
    swing = math.sin(phase) * 20

    if action == "run":
        leg_a = swing
        leg_b = -swing
        arm_a = -swing * 0.8
        arm_b = swing * 0.8
        bounce = abs(math.sin(phase)) * 10
    elif action == "kick":
        leg_a = -45
        leg_b = 10
        arm_a = 25
        arm_b = -20
        bounce = 0
    elif action == "celebrate":
        leg_a = 0
        leg_b = 0
        arm_a = -65
        arm_b = 65
        bounce = abs(math.sin(phase))*12
    else:
        leg_a = math.sin(phase)*3
        leg_b = -math.sin(phase)*3
        arm_a = math.sin(phase)*4
        arm_b = -math.sin(phase)*4
        bounce = abs(math.sin(phase))*2

    cx = 360
    ground = 785
    hip = 555-bounce

    # Ground shadow
    ellipse((225, 770, 495, 815), "#00000030")

    # Legs
    line([
        (330, hip),
        (320+leg_a, 660),
        (310+leg_a, 745)
    ], skin, 39)

    line([
        (390, hip),
        (400+leg_b, 660),
        (405+leg_b, 745)
    ], skin, 39)

    # Socks
    line([
        (310+leg_a, 700),
        (310+leg_a, 765)
    ], sock, 25)

    line([
        (405+leg_b, 700),
        (405+leg_b, 765)
    ], sock, 25)

    # Boots
    rounded(d, (
        P(270+leg_a), P(755),
        P(325+leg_a), P(782)
    ), P(12), boot)

    rounded(d, (
        P(390+leg_b), P(755),
        P(445+leg_b), P(782)
    ), P(12), boot)

    # Body and football shirt
    rounded(d, (
        P(275), P(370-bounce),
        P(445), P(580-bounce)
    ), P(48), shirt, "#ffffff", P(5))

    # Shirt collar
    poly([
        (333, 370-bounce),
        (360, 400-bounce),
        (387, 370-bounce)
    ], "#ffffff")

    # Shirt stripes
    if is_messi:
        for x in [300, 340, 380, 420]:
            line([
                (x, 415-bounce),
                (x, 550-bounce)
            ], "#ffffff", 8)
    else:
        line([
            (290, 420-bounce),
            (430, 420-bounce)
        ], "#F3C8A0", 7)

    # Shirt number
    d.text((P(360), P(475-bounce)),
           "10" if is_messi else "7",
           font=font(P(48)), fill="white", anchor="mm",
           stroke_width=P(2), stroke_fill="#333333")

    # Arms and hands
    shoulder_y = 415-bounce

    if action == "celebrate":
        arm1 = (245, 315-bounce)
        arm2 = (475, 315-bounce)
    else:
        arm1 = (245+arm_a, 520-bounce)
        arm2 = (475+arm_b, 520-bounce)

    line([(290, shoulder_y), arm1], skin, 35)
    line([(430, shoulder_y), arm2], skin, 35)

    ellipse((arm1[0]-16, arm1[1]-16,
             arm1[0]+16, arm1[1]+16), skin)

    ellipse((arm2[0]-16, arm2[1]-16,
             arm2[0]+16, arm2[1]+16), skin)

    # Neck
    rounded(d, (
        P(330), P(330-bounce),
        P(390), P(405-bounce)
    ), P(15), skin)

    # Face
    hy = 270-bounce
    ellipse((292, hy-90, 428, hy+90),
            skin, "#74472F", 4)

    # Ears
    ellipse((280, hy-5, 310, hy+35), skin)
    ellipse((410, hy-5, 440, hy+35), skin)

    # Hair
    if is_messi:
        ellipse((290, hy-95, 430, hy-25), hair)
        rounded(d, (
            P(295), P(hy-75),
            P(425), P(hy-25)
        ), P(25), hair)
        for x in range(305, 425, 20):
            line([
                (x, hy-78),
                (x-8, hy-48)
            ], "#67462F", 7)
    else:
        ellipse((292, hy-98, 428, hy-20), hair)
        poly([
            (295, hy-65), (310, hy-105),
            (355, hy-92), (395, hy-108),
            (425, hy-65), (410, hy-35),
            (300, hy-35)
        ], hair)

    # Eyebrows
    line([(316,hy-18),(343,hy-23)], "#493124", 6)
    line([(377,hy-23),(404,hy-18)], "#493124", 6)

    # Eyes
    ellipse((320, hy-5, 339, hy+15), "#ffffff")
    ellipse((381, hy-5, 400, hy+15), "#ffffff")
    ellipse((327, hy, 336, hy+12), "#242424")
    ellipse((388, hy, 397, hy+12), "#242424")

    # Nose
    line([(360,hy+4),(354,hy+28),(366,hy+30)],
         "#A9684F", 4)

    # Smile
    d.arc((
        P(338), P(hy+28),
        P(382), P(hy+62)
    ), 5, 175, fill="#783C36", width=P(4))

    # Beard detail for Messi
    if is_messi:
        d.arc((
            P(312), P(hy+25),
            P(408), P(hy+90)
        ), 5, 175, fill="#65452F", width=P(7))

    # Name plate
    rounded(d, (
        P(230), P(820),
        P(490), P(875)
    ), P(18), "#17243C")

    d.text((P(360), P(847)), name.upper(),
           font=font(P(28)), fill="white",
           anchor="mm")

    return im.resize((W,H), Image.Resampling.LANCZOS)

def main():
    print("Creating character artwork...")

    character("Messi").save("messi_character.png")
    character("Ronaldo").save("ronaldo_character.png")

    print("Character previews created!")

    for action in ["idle", "run", "kick", "celebrate"]:
        for name in ["Messi", "Ronaldo"]:
            image = character(name, action, 1.2)
            image.save(f"{name.lower()}_{action}.png")

    print("All character action previews created!")

if __name__ == "__main__":
    main()
