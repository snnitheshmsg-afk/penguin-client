"""Generates the purple/galaxy GUI textures + mod icon into the mod's resources. Run once; outputs are committed."""
import json, random, os
from PIL import Image, ImageDraw

RES = "mod/src/main/resources/assets"
SPR = f"{RES}/minecraft/textures/gui/sprites/widget"
GUI = f"{RES}/minecraft/textures/gui"
os.makedirs(SPR, exist_ok=True)

def button(path, fill, border, hi):
    im = Image.new("RGBA", (200, 20), border)
    d = ImageDraw.Draw(im)
    d.rectangle([1, 1, 198, 18], fill=fill)
    d.line([(1, 1), (198, 1)], fill=hi)        # top highlight
    d.line([(1, 18), (198, 18)], fill=tuple(max(0, c - 25) for c in fill[:3]) + (255,))  # bottom shade
    im.save(path)
    with open(path + ".mcmeta", "w") as f:
        json.dump({"gui": {"scaling": {"type": "nine_slice", "width": 200, "height": 20, "border": 3}}}, f)

button(f"{SPR}/button.png",             (72, 36, 128, 255),  (24, 10, 46, 255),  (128, 84, 200, 255))
button(f"{SPR}/button_highlighted.png", (112, 60, 190, 255), (210, 160, 255, 255), (170, 120, 240, 255))
button(f"{SPR}/button_disabled.png",    (40, 28, 62, 255),   (20, 12, 34, 255),  (60, 44, 90, 255))

# Tiled menu backgrounds: deep violet with sparse stars
def starfield(path, size, base, seed):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (size, size), base)
    px = im.load()
    for _ in range(size * size // 14):
        x, y = rnd.randrange(size), rnd.randrange(size)
        v = rnd.choice([(150, 110, 230), (200, 170, 255), (110, 70, 190), (255, 255, 255)])
        px[x, y] = v + (255,)
    im.save(path)

starfield(f"{GUI}/menu_background.png", 32, (22, 10, 44, 255), 7)
starfield(f"{GUI}/inworld_menu_background.png", 32, (22, 10, 44, 200), 11)

# Header/footer separators
for name in ("header_separator", "footer_separator"):
    Image.new("RGBA", (32, 2), (150, 100, 235, 255)).save(f"{GUI}/{name}.png")

# Mod icon: simple penguin on a galaxy gradient
S = 128
icon = Image.new("RGBA", (S, S))
ip = icon.load()
for y in range(S):
    for x in range(S):
        t = (x + y) / (2 * S)
        ip[x, y] = (int(40 + 90 * t), int(10 + 20 * t), int(80 + 140 * t), 255)
rnd = random.Random(3)
d = ImageDraw.Draw(icon)
for _ in range(40):
    x, y = rnd.randrange(S), rnd.randrange(S)
    d.point((x, y), fill=(255, 255, 255, 255))
d.ellipse([34, 30, 94, 114], fill=(20, 16, 34, 255))          # body
d.ellipse([46, 52, 82, 108], fill=(240, 236, 250, 255))       # belly
d.ellipse([40, 16, 88, 60], fill=(20, 16, 34, 255))           # head
d.ellipse([52, 28, 62, 40], fill=(255, 255, 255, 255)); d.ellipse([66, 28, 76, 40], fill=(255, 255, 255, 255))
d.ellipse([56, 31, 60, 37], fill=(0, 0, 0, 255)); d.ellipse([68, 31, 72, 37], fill=(0, 0, 0, 255))
d.polygon([(58, 42), (70, 42), (64, 52)], fill=(255, 170, 40, 255))   # beak
d.ellipse([40, 106, 62, 118], fill=(255, 170, 40, 255)); d.ellipse([66, 106, 88, 118], fill=(255, 170, 40, 255))
os.makedirs(f"{RES}/penguinclient", exist_ok=True)
icon.save(f"{RES}/penguinclient/icon.png")
print("theme written")
