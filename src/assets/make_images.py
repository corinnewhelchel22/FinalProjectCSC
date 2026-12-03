#################################
# CSC 102 Defuse the Bomb Project
# Generates the two conclusion images in UT colours (needs Pillow on the laptop;
# the Pi only loads the PNGs, it never needs Pillow)
# Team: Taylor, Deng, Corinne
#################################
# run:  python3 make_images.py      (from src/assets)

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 720, 200
RED, BLACK, GOLD, WHITE = (204, 0, 0), (20, 20, 20), (255, 196, 37), (255, 255, 255)


def font(size):
    for name in ("/System/Library/Fonts/Supplemental/Courier New Bold.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"):
        if (os.path.exists(name)):
            return ImageFont.truetype(name, size)
    return ImageFont.load_default()


def banner(name, text, sub, fill, stripe):
    img = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(img)
    # a Spartan-red (or gold) frame with a stripe
    d.rectangle([0, 0, W - 1, H - 1], outline=fill, width=6)
    d.rectangle([0, 0, W, 18], fill=stripe)
    d.rectangle([0, H - 18, W, H], fill=stripe)
    big = font(56)
    small = font(22)
    tw = d.textlength(text, font=big)
    d.text(((W - tw) / 2, 48), text, font=big, fill=fill)
    sw = d.textlength(sub, font=small)
    d.text(((W - sw) / 2, 128), sub, font=small, fill=WHITE)
    img.save(os.path.join(HERE, name))
    print(f"wrote {name}")


banner("recovered.png", "SERVER RECOVERED", "UT-SRV-01 back online. Spartans prevail.", GOLD, RED)
banner("wiped.png", "DATA WIPED", "UT-SRV-01 lost. The ransomware won.", RED, GOLD)
