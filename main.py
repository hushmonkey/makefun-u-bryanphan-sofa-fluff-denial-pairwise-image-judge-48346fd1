#!/usr/bin/env python3
"""
Sofa Fluff Denial: Golden Retriever sitting proudly amid exploded sofa cushion fluff.
Pure Python PNG generation - no external dependencies.
"""
import os
import sys
import zlib
import struct
import math
import random

W, H = 512, 512
OUT = "/output/entry.png"

# ---- PNG Writer ----
PNG_SIG = b'\x89PNG\r\n\x1a\n'

def crc32(data):
    return zlib.crc32(data) & 0xffffffff

def write_chunk(f, chunk_type, data):
    f.write(struct.pack('>I', len(data)))
    f.write(chunk_type)
    f.write(data)
    f.write(struct.pack('>I', crc32(chunk_type + data)))

def write_png(path, width, height, pixels):
    """pixels: flat list of RGB bytes, length = width * height * 3"""
    with open(path, 'wb') as f:
        f.write(PNG_SIG)
        # IHDR
        ihdr = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)  # 8-bit, RGB, no compression/filter/interlace
        write_chunk(f, b'IHDR', ihdr)
        # IDAT
        # Build scanlines with filter byte 0 (none)
        scanlines = bytearray()
        for y in range(height):
            scanlines.append(0)  # filter type 0
            row_start = y * width * 3
            scanlines.extend(pixels[row_start:row_start + width * 3])
        compressed = zlib.compress(scanlines, level=9)
        write_chunk(f, b'IDAT', compressed)
        # IEND
        write_chunk(f, b'IEND', b'')

# ---- Drawing primitives ----
def set_pixel(pixels, x, y, r, g, b, width):
    if 0 <= x < width and 0 <= y < H:
        idx = (y * width + x) * 3
        pixels[idx] = r
        pixels[idx + 1] = g
        pixels[idx + 2] = b

def draw_ellipse(pixels, cx, cy, rx, ry, color, width, fill=True, outline=None, outline_width=1):
    """Draw filled ellipse with optional outline. color = (r,g,b)"""
    r, g, b = color
    rx2, ry2 = rx * rx, ry * ry
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        dy = y - cy
        dx_max = int(rx * math.sqrt(max(0, 1 - (dy * dy) / ry2))) if ry2 > 0 else 0
        x1 = max(0, cx - dx_max)
        x2 = min(width - 1, cx + dx_max)
        if fill:
            base = (y * width + x1) * 3
            for x in range(x1, x2 + 1):
                pixels[base] = r
                pixels[base + 1] = g
                pixels[base + 2] = b
                base += 3
    if outline:
        or_, og, ob = outline
        # Draw outline by drawing slightly larger ellipse minus inner
        for y in range(max(0, cy - ry - outline_width), min(H, cy + ry + outline_width + 1)):
            dy = y - cy
            dx_outer = int((rx + outline_width) * math.sqrt(max(0, 1 - (dy * dy) / ((ry + outline_width) ** 2)))) if (ry + outline_width) > 0 else 0
            dx_inner = int(rx * math.sqrt(max(0, 1 - (dy * dy) / ry2))) if ry2 > 0 else 0
            x1_outer = max(0, cx - dx_outer)
            x2_outer = min(width - 1, cx + dx_outer)
            x1_inner = max(0, cx - dx_inner)
            x2_inner = min(width - 1, cx + dx_inner)
            base = (y * width + x1_outer) * 3
            for x in range(x1_outer, x2_outer + 1):
                if x < x1_inner or x > x2_inner:
                    pixels[base] = or_
                    pixels[base + 1] = og
                    pixels[base + 2] = ob
                base += 3

def draw_circle(pixels, cx, cy, r, color, width, fill=True, outline=None, outline_width=1):
    draw_ellipse(pixels, cx, cy, r, r, color, width, fill, outline, outline_width)

def draw_rounded_rect(pixels, x1, y1, x2, y2, radius, color, width, fill=True, outline=None, outline_width=1):
    r, g, b = color
    # Simple approach: fill rect with rounded corners via ellipse corners
    if fill:
        for y in range(max(0, y1), min(H, y2 + 1)):
            row_start = max(0, x1)
            row_end = min(width - 1, x2)
            base = (y * width + row_start) * 3
            for x in range(row_start, row_end + 1):
                pixels[base] = r
                pixels[base + 1] = g
                pixels[base + 2] = b
                base += 3
    # Note: skipping rounded corners and outline for simplicity/speed

def draw_polygon(pixels, points, color, width):
    # Simple triangle fill for bubble tail
    if len(points) != 3:
        return
    (x1, y1), (x2, y2), (x3, y3) = points
    min_y = max(0, min(y1, y2, y3))
    max_y = min(H - 1, max(y1, y2, y3))
    r, g, b = color
    for y in range(min_y, max_y + 1):
        intersections = []
        for (xa, ya), (xb, yb) in [((x1, y1), (x2, y2)), ((x2, y2), (x3, y3)), ((x3, y3), (x1, y1))]:
            if ya == yb:
                continue
            if (y >= ya and y <= yb) or (y >= yb and y <= ya):
                x = xa + (xb - xa) * (y - ya) / (yb - ya)
                intersections.append(x)
        if len(intersections) == 2:
            x_start = max(0, int(min(intersections)))
            x_end = min(width - 1, int(max(intersections)))
            base = (y * width + x_start) * 3
            for x in range(x_start, x_end + 1):
                pixels[base] = r
                pixels[base + 1] = g
                pixels[base + 2] = b
                base += 3

# ---- Scene Generation ----
def generate_scene():
    # Initialize pixel buffer (RGB)
    pixels = bytearray(W * H * 3)
    
    # Background: warm cream
    bg_r, bg_g, bg_b = 245, 240, 230
    for i in range(0, len(pixels), 3):
        pixels[i] = bg_r
        pixels[i + 1] = bg_g
        pixels[i + 2] = bg_b
    
    # Colors
    SOFA = (100, 70, 45)
    SOFA_OUT = (70, 50, 30)
    FLUFF = (255, 255, 250)
    FLUFF_OUT = (220, 215, 200)
    DOG = (220, 175, 85)
    DOG_OUT = (180, 140, 60)
    DOG_DARK = (190, 150, 70)
    SNOUT = (240, 200, 120)
    NOSE = (30, 30, 30)
    NOSE_HL = (80, 80, 80)
    EYE_WHITE = (255, 255, 255)
    PUPIL = (40, 30, 20)
    BROW = (160, 120, 50)
    SMILE = (100, 60, 30)
    BUBBLE = (255, 255, 255)
    BUBBLE_OUT = (180, 140, 60)
    TEXT = (80, 50, 20)
    CAPTION = (120, 90, 50)
    FOREHEAD_HL = (255, 230, 180)
    
    # Scale coordinates from 1024 to 512
    s = 0.5
    def sc(v): return int(v * s)
    
    # === SOFA BASE ===
    sofa_y = sc(720)
    draw_rounded_rect(pixels, sc(80), sofa_y, sc(944), sc(980), sc(30), SOFA, W, fill=True, outline=SOFA_OUT, outline_width=2)
    
    # === EXPLODED FLUFF PARTICLES ===
    fluff_clouds = [
        (sc(200), sc(580), sc(180)), (sc(400), sc(520), sc(200)), (sc(600), sc(540), sc(170)), (sc(800), sc(560), sc(160)),
        (sc(300), sc(700), sc(120)), (sc(500), sc(680), sc(140)), (sc(700), sc(720), sc(110)),
        (sc(150), sc(450), sc(80)), (sc(880), sc(480), sc(90)),
    ]
    for cx, cy, r in fluff_clouds:
        for i in range(12):
            ang = math.radians(i * 30)
            ox = cx + int(r * 0.7 * math.cos(ang))
            oy = cy + int(r * 0.7 * math.sin(ang))
            draw_circle(pixels, ox, oy, sc(25), FLUFF, W, fill=True, outline=FLUFF_OUT, outline_width=1)
    
    # Floating fluff bits
    for i in range(55):
        x = sc(100) + (i * sc(19)) % sc(850)
        y = sc(300) + (i * sc(31)) % sc(400)
        sz = sc(6) + (i % 5) * sc(7)
        draw_circle(pixels, x, y, sz, FLUFF, W, fill=True, outline=FLUFF_OUT, outline_width=1)
    
    # === GOLDEN RETRIEVER ===
    dog_cx, dog_cy = sc(512), sc(680)
    body_w, body_h = sc(280), sc(220)
    head_r = sc(110)
    
    # Body
    draw_ellipse(pixels, dog_cx, dog_cy, body_w//2, body_h//2, DOG, W, fill=True, outline=DOG_OUT, outline_width=sc(3))
    
    # Head
    head_cy = dog_cy - body_h//2 - head_r + sc(20)
    draw_circle(pixels, dog_cx, head_cy, head_r, DOG, W, fill=True, outline=DOG_OUT, outline_width=sc(3))
    
    # Ears (floppy)
    ear_y = head_cy - head_r
    draw_ellipse(pixels, dog_cx - head_r - sc(30), ear_y - sc(10), sc(40), sc(40), DOG_DARK, W, fill=True, outline=DOG_OUT, outline_width=sc(2))
    draw_ellipse(pixels, dog_cx + head_r + sc(30), ear_y - sc(10), sc(40), sc(40), DOG_DARK, W, fill=True, outline=DOG_OUT, outline_width=sc(2))
    
    # Snout
    snout_y = ear_y + sc(90)
    draw_ellipse(pixels, dog_cx, snout_y + sc(35), sc(50), sc(35), SNOUT, W, fill=True, outline=DOG_OUT, outline_width=sc(2))
    
    # Nose
    nose_cy = snout_y + sc(35)
    draw_ellipse(pixels, dog_cx, nose_cy + sc(15), sc(18), sc(15), NOSE, W, fill=True)
    draw_ellipse(pixels, dog_cx - sc(7), nose_cy + sc(9), sc(6), sc(4), NOSE_HL, W, fill=True)
    
    # Forehead highlight
    draw_ellipse(pixels, dog_cx, head_cy - head_r + sc(20), sc(15), sc(15), FOREHEAD_HL, W, fill=True)
    
    # Eyes - INNOCENT PROUD LOOK
    eye_y = head_cy - head_r + sc(40)
    # Left eye
    draw_ellipse(pixels, dog_cx - sc(45), eye_y, sc(20), sc(20), EYE_WHITE, W, fill=True)
    draw_ellipse(pixels, dog_cx - sc(45), eye_y + sc(5), sc(10), sc(10), PUPIL, W, fill=True)
    draw_circle(pixels, dog_cx - sc(48), eye_y - sc(1), sc(2), EYE_WHITE, W, fill=True)
    # Right eye
    draw_ellipse(pixels, dog_cx + sc(45), eye_y, sc(20), sc(20), EYE_WHITE, W, fill=True)
    draw_ellipse(pixels, dog_cx + sc(45), eye_y + sc(5), sc(10), sc(10), PUPIL, W, fill=True)
    draw_circle(pixels, dog_cx + sc(42), eye_y - sc(1), sc(2), EYE_WHITE, W, fill=True)
    
    # Eyebrows - raised innocently
    for ex in [dog_cx - sc(45), dog_cx + sc(45)]:
        for i in range(sc(4)):
            y = eye_y - sc(35) + i
            base = (y * W + max(0, ex - sc(25))) * 3
            for x in range(max(0, ex - sc(25)), min(W, ex + sc(25))):
                if base + 2 < len(pixels):
                    pixels[base] = BROW[0]
                    pixels[base + 1] = BROW[1]
                    pixels[base + 2] = BROW[2]
                base += 3
    
    # Proud smirk
    for i in range(sc(3)):
        y = snout_y + sc(55) + i
        for x in range(dog_cx - sc(30), dog_cx + sc(30)):
            dx = x - dog_cx
            if dx * dx < sc(30) * sc(30):
                base = (y * W + x) * 3
                if base + 2 < len(pixels):
                    pixels[base] = SMILE[0]
                    pixels[base + 1] = SMILE[1]
                    pixels[base + 2] = SMILE[2]
    
    # Front paws
    draw_ellipse(pixels, dog_cx - sc(70), dog_cy + sc(90), sc(30), sc(30), DOG, W, fill=True, outline=DOG_OUT, outline_width=sc(2))
    draw_ellipse(pixels, dog_cx + sc(70), dog_cy + sc(90), sc(30), sc(30), DOG, W, fill=True, outline=DOG_OUT, outline_width=sc(2))
    
    # Tail (wagging)
    for i in range(5):
        x = dog_cx + body_w//2 + sc(10) + i * sc(12)
        y = dog_cy - sc(20) + int(sc(15) * math.sin(i * 0.8))
        draw_circle(pixels, x, y, sc(15), DOG, W, fill=True, outline=DOG_OUT, outline_width=sc(2))
    
    # Fluff on dog
    for (fx, fy, fs) in [(dog_cx - sc(40), dog_cy - sc(40), sc(9)), (dog_cx + sc(35), dog_cy - sc(45), sc(7)), (dog_cx - sc(10), dog_cy - sc(60), sc(6)), (dog_cx + sc(60), dog_cy - sc(20), sc(7))]:
        draw_circle(pixels, fx, fy, fs, FLUFF, W, fill=True, outline=FLUFF_OUT, outline_width=1)
    
    # === SPEECH BUBBLE (denial) ===
    bx, by = dog_cx - sc(220), head_cy - head_r - sc(160)
    bw, bh = sc(440), sc(100)
    draw_rounded_rect(pixels, bx, by, bx + bw, by + bh, sc(25), BUBBLE, W, fill=True, outline=BUBBLE_OUT, outline_width=sc(3))
    
    # Bubble tail (triangle)
    draw_polygon(pixels, [(dog_cx - sc(20), by + bh), (dog_cx - sc(5), by + bh + sc(20)), (dog_cx + sc(10), by + bh)], BUBBLE, W)
    draw_polygon(pixels, [(dog_cx - sc(20), by + bh), (dog_cx - sc(5), by + bh + sc(20)), (dog_cx + sc(10), by + bh)], BUBBLE_OUT, W)  # outline
    
    # Text "I DIDN'T DO IT" - simple pixel font rendering
    # Draw block letters manually
    def draw_char(pixels, ch, x, y, color, scale=1):
        # Simple 5x7 font for caps
        font = {
            'I': [0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b11111],
            'D': [0b11110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b11110],
            'N': [0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001, 0b10001],
            'T': [0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100],
            'O': [0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110],
            'A': [0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001],
            'E': [0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111],
            "'": [0b00100, 0b00100, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000],
            ' ': [0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000],
        }
        pattern = font.get(ch, font[' '])
        r, g, b = color
        char_w = 5 * scale
        char_h = 7 * scale
        for row_idx, row_bits in enumerate(pattern):
            for col in range(5):
                if row_bits & (1 << (4 - col)):
                    for sy in range(scale):
                        for sx in range(scale):
                            px = x + col * scale + sx
                            py = y + row_idx * scale + sy
                            if 0 <= px < W and 0 <= py < H:
                                idx = (py * W + px) * 3
                                pixels[idx] = r
                                pixels[idx + 1] = g
                                pixels[idx + 2] = b
        return char_w
    
    text = "I DIDN'T DO IT"
    tx = bx + (bw - len(text) * sc(5) * 2) // 2
    ty = by + (bh - sc(7) * 2) // 2
    for ch in text:
        tx += draw_char(pixels, ch, tx, ty, TEXT, scale=2) + sc(2)
    
    # Caption at bottom
    cap = "Sofa? What sofa? "
    tx = W // 2 - len(cap) * sc(5) // 2
    ty = sc(990)
    for ch in cap:
        tx += draw_char(pixels, ch, tx, ty, CAPTION, scale=1) + 1
    # Paw print emoji approximation
    for (px, py) in [(tx + 2, ty), (tx + 6, ty), (tx + 10, ty), (tx + 14, ty), (tx + 4, ty - 4)]:
        draw_circle(pixels, px, py, 2, CAPTION, W, fill=True)
    
    return pixels

def main():
    pixels = generate_scene()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    write_png(OUT, W, H, pixels)
    print(f"Saved {OUT} ({os.path.getsize(OUT)} bytes)")

if __name__ == "__main__":
    main()