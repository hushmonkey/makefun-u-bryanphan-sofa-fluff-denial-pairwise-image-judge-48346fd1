#!/usr/bin/env python3
"""
Sofa Fluff Denial: Golden Retriever sitting proudly amid exploded sofa cushion fluff.
Procedural cartoon generation with PIL - clear comedic scene, expressive charm.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw, ImageFont
import math

W, H = 1024, 1024
OUT = "/output/entry.png"

def main():
    img = Image.new("RGBA", (W, H), (245, 240, 230, 255))  # warm cream background
    d = ImageDraw.Draw(img)

    # === SOFA BASE (dark brown) ===
    sofa_y = 720
    d.rounded_rectangle([80, sofa_y, 944, 980], radius=30, fill=(100, 70, 45, 255))

    # === EXPLODED FLUFF PARTICLES ===
    # Large fluff clouds behind dog
    fluff_clouds = [
        (200, 580, 180), (400, 520, 200), (600, 540, 170), (800, 560, 160),
        (300, 700, 120), (500, 680, 140), (700, 720, 110),
        (150, 450, 80), (880, 480, 90),
    ]
    for cx, cy, r in fluff_clouds:
        for _ in range(12):
            ang = math.radians(_ * 30)
            ox = cx + int(r * 0.7 * math.cos(ang))
            oy = cy + int(r * 0.7 * math.sin(ang))
            d.ellipse([ox-25, oy-25, ox+25, oy+25], fill=(255, 255, 250, 230), outline=(220, 215, 200, 180))

    # Floating fluff bits (enhanced: more particles, varied sizes)
    for i in range(55):
        x = 100 + (i * 19) % 850
        y = 300 + (i * 31) % 400
        sz = 6 + (i % 5) * 7
        alpha = 180 + (i % 3) * 25
        d.ellipse([x-sz, y-sz, x+sz, y+sz], fill=(255, 255, 250, alpha), outline=(220, 215, 200, 100))

    # === GOLDEN RETRIEVER ===
    dog_cx, dog_cy = 512, 680
    body_w, body_h = 280, 220
    head_r = 110

    # Body (golden fur color)
    d.ellipse([dog_cx - body_w//2, dog_cy - body_h//2, dog_cx + body_w//2, dog_cy + body_h//2],
              fill=(220, 175, 85, 255), outline=(180, 140, 60, 255), width=3)

    # Head
    d.ellipse([dog_cx - head_r, dog_cy - body_h//2 - head_r + 20, dog_cx + head_r, dog_cy - body_h//2 + head_r + 20],
              fill=(220, 175, 85, 255), outline=(180, 140, 60, 255), width=3)

    # Ears (floppy)
    d.ellipse([dog_cx - head_r - 30, dog_cy - body_h//2 - head_r - 10, dog_cx - head_r + 40, dog_cy - body_h//2 - head_r + 70],
              fill=(190, 150, 70, 255), outline=(180, 140, 60, 255), width=2)
    d.ellipse([dog_cx + head_r - 40, dog_cy - body_h//2 - head_r - 10, dog_cx + head_r + 30, dog_cy - body_h//2 - head_r + 70],
              fill=(190, 150, 70, 255), outline=(180, 140, 60, 255), width=2)

    # Snout
    snout_y = dog_cy - body_h//2 - head_r + 90
    d.ellipse([dog_cx - 50, snout_y, dog_cx + 50, snout_y + 70],
              fill=(240, 200, 120, 255), outline=(180, 140, 60, 255), width=2)

    # Nose (black, shiny)
    d.ellipse([dog_cx - 18, snout_y + 20, dog_cx + 18, snout_y + 50], fill=(30, 30, 30, 255))
    d.ellipse([dog_cx - 10, snout_y + 25, dog_cx - 4, snout_y + 33], fill=(80, 80, 80, 255))  # highlight
    # Forehead highlight (proud gleam)
    d.ellipse([dog_cx - 15, dog_cy - body_h//2 - head_r + 5, dog_cx + 15, dog_cy - body_h//2 - head_r + 35],
              fill=(255, 230, 180, 120))

    # Eyes - INNOCENT PROUD LOOK (large, slightly upturned)
    eye_y = dog_cy - body_h//2 - head_r + 40
    # Left eye
    d.ellipse([dog_cx - 65, eye_y - 15, dog_cx - 25, eye_y + 25], fill=(255, 255, 255, 255))
    d.ellipse([dog_cx - 55, eye_y - 5, dog_cx - 35, eye_y + 15], fill=(40, 30, 20, 255))  # pupil
    d.ellipse([dog_cx - 50, eye_y - 2, dog_cx - 46, eye_y + 2], fill=(255, 255, 255, 255))  # catchlight
    # Right eye
    d.ellipse([dog_cx + 25, eye_y - 15, dog_cx + 65, eye_y + 25], fill=(255, 255, 255, 255))
    d.ellipse([dog_cx + 35, eye_y - 5, dog_cx + 55, eye_y + 15], fill=(40, 30, 20, 255))
    d.ellipse([dog_cx + 40, eye_y - 2, dog_cx + 44, eye_y + 2], fill=(255, 255, 255, 255))

    # Eyebrows - raised innocently
    d.arc([dog_cx - 70, eye_y - 35, dog_cx - 20, eye_y + 5], 0, 180, fill=(160, 120, 50, 255), width=4)
    d.arc([dog_cx + 20, eye_y - 35, dog_cx + 70, eye_y + 5], 0, 180, fill=(160, 120, 50, 255), width=4)

    # Proud smirk (slight smile)
    d.arc([dog_cx - 30, snout_y + 55, dog_cx + 30, snout_y + 85], 0, 180, fill=(100, 60, 30, 255), width=3)

    # Front paws (resting proudly on fluff)
    d.ellipse([dog_cx - 100, dog_cy + 60, dog_cx - 40, dog_cy + 120], fill=(220, 175, 85, 255), outline=(180, 140, 60, 255), width=2)
    d.ellipse([dog_cx + 40, dog_cy + 60, dog_cx + 100, dog_cy + 120], fill=(220, 175, 85, 255), outline=(180, 140, 60, 255), width=2)

    # Tail (wagging slightly, proud)
    for i in range(5):
        x = dog_cx + body_w//2 + 10 + i * 12
        y = dog_cy - 20 + int(15 * math.sin(i * 0.8))
        d.ellipse([x-15, y-15, x+15, y+15], fill=(220, 175, 85, 255), outline=(180, 140, 60, 255), width=2)

    # === FLUFF ON DOG (some stuck to fur) ===
    for (fx, fy, fs) in [(dog_cx - 80, dog_cy - 80, 18), (dog_cx + 70, dog_cy - 90, 15), (dog_cx - 20, dog_cy - 120, 12), (dog_cx + 120, dog_cy - 40, 14)]:
        d.ellipse([fx-fs, fy-fs, fx+fs, fy+fs], fill=(255, 255, 250, 230), outline=(220, 215, 200, 180))

    # === SPEECH BUBBLE (denial) ===
    bx, by = dog_cx - 220, dog_cy - body_h//2 - head_r - 160
    bw, bh = 440, 100
    d.rounded_rectangle([bx, by, bx+bw, by+bh], radius=25, fill=(255, 255, 255, 255), outline=(180, 140, 60, 255), width=3)
    # Bubble tail
    d.polygon([(dog_cx - 20, by+bh), (dog_cx - 5, by+bh+20), (dog_cx + 10, by+bh)], fill=(255, 255, 255, 255), outline=(180, 140, 60, 255))
    # Text
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
    except:
        font = ImageFont.load_default()
    text = "I DIDN'T DO IT"
    tb = d.textbbox((0, 0), text, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    d.text((bx + (bw - tw)//2, by + (bh - th)//2 - 2), text, font=font, fill=(80, 50, 20, 255))

    # === TITLE/CAPTION at bottom ===
    try:
        font2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
    except:
        font2 = ImageFont.load_default()
    cap = "Sofa? What sofa? 🐾"
    cb = d.textbbox((0, 0), cap, font=font2)
    cw, ch = cb[2] - cb[0], cb[3] - cb[1]
    d.text((W//2 - cw//2, 990), cap, font=font2, fill=(120, 90, 50, 255))

    # Save
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.convert("RGB").save(OUT, "PNG", optimize=True)
    print(f"Saved {OUT} ({os.path.getsize(OUT)} bytes)")

if __name__ == "__main__":
    main()
