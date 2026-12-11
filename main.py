"""One Image: The Fridge at 3 A.M. — The Cheese Heist.

Pure-stdlib deterministic rasterizer: a giant masked cheese wedge
tiptoeing through red laser beams inside a dark fridge, lit by the
fridge bulb. No text; the joke reads at thumbnail size.
"""

import math
import os
import struct
import zlib

S = 2            # supersample factor
W = H = 1024
SW, SH = W * S, H * S
buf = bytearray(SW * SH * 3)


def blend_span(y, x0, x1, rgb, alpha=255):
    if y < 0 or y >= SH:
        return
    x0 = max(0, x0)
    x1 = min(SW - 1, x1)
    if x1 < x0:
        return
    r, g, b = rgb
    base = y * SW * 3
    if alpha >= 255:
        row = bytes((r, g, b)) * (x1 - x0 + 1)
        buf[base + x0 * 3: base + (x1 + 1) * 3] = row
    else:
        ia = 255 - alpha
        for x in range(x0, x1 + 1):
            i = base + x * 3
            buf[i] = (r * alpha + buf[i] * ia) // 255
            buf[i + 1] = (g * alpha + buf[i + 1] * ia) // 255
            buf[i + 2] = (b * alpha + buf[i + 2] * ia) // 255


def poly(points, rgb, alpha=255):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    y0, y1 = max(0, int(min(ys))), min(SH - 1, int(max(ys)))
    n = len(pts)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x1, yy1 = pts[i]
            x2, yy2 = pts[(i + 1) % n]
            if yy1 == yy2:
                continue
            if (yy1 <= y < yy2) or (yy2 <= y < yy1):
                xs.append(x1 + (y - yy1) * (x2 - x1) / (yy2 - yy1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            blend_span(y, int(xs[i]), int(xs[i + 1]), rgb, alpha)


def ellipse(cx, cy, rx, ry, rgb, alpha=255):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    y0, y1 = max(0, int(cy - ry)), min(SH - 1, int(cy + ry))
    for y in range(y0, y1 + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        blend_span(y, int(cx - dx), int(cx + dx), rgb, alpha)


def rect(x0, y0, x1, y1, rgb, alpha=255):
    poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], rgb, alpha)


def line(x1, y1, x2, y2, width, rgb, alpha=255):
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy) or 1
    nx, ny = -dy / length * width / 2, dx / length * width / 2
    poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
          (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], rgb, alpha)
    ellipse(x1, y1, width / 2, width / 2, rgb, alpha)
    ellipse(x2, y2, width / 2, width / 2, rgb, alpha)


def gradient(top, bottom):
    for y in range(SH):
        t = y / SH
        rgb = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        blend_span(y, 0, SW - 1, rgb)


def jar(x, y, w, h, rgb):
    rect(x, y, x + w, y + h, rgb)
    rect(x + w * 0.18, y - 16, x + w * 0.82, y, rgb)
    rect(x + 8, y + 14, x + 20, y + h - 18, (255, 255, 255), 28)


def draw():
    gradient((6, 18, 38), (13, 44, 62))
    # fridge cavity walls (perspective)
    poly([(0, 0), (120, 90), (120, 934), (0, 1024)], (16, 52, 74))
    poly([(1024, 0), (904, 90), (904, 934), (1024, 1024)], (12, 42, 62))
    poly([(0, 0), (1024, 0), (904, 90), (120, 90)], (20, 62, 86))
    rect(120, 90, 904, 934, (9, 30, 52))
    # back-wall glow behind hero
    for r, a in [(430, 26), (350, 30), (270, 34)]:
        ellipse(512, 540, r, r * 0.82, (70, 150, 190), a)
    # top shelf + silhouettes (squat jars, eggs, milk carton: food, not skyline)
    jar(166, 222, 88, 78, (28, 88, 106))
    ellipse(210, 262, 30, 26, (52, 128, 138), 160)
    jar(276, 210, 72, 90, (34, 102, 114))
    ellipse(312, 256, 24, 30, (66, 148, 150), 150)
    for ex in (420, 478, 536):                        # eggs in a row
        ellipse(ex, 262, 26, 36, (196, 214, 220))
        ellipse(ex - 8, 248, 9, 14, (255, 255, 255), 170)
    rect(408, 288, 550, 300, (70, 110, 128))
    rect(676, 186, 756, 300, (222, 232, 238))         # milk carton
    poly([(676, 186), (716, 146), (756, 186)], (240, 246, 250))
    rect(676, 226, 756, 262, (66, 140, 190))
    ellipse(716, 244, 17, 13, (240, 248, 252))
    jar(786, 224, 82, 76, (26, 82, 100))
    ellipse(827, 262, 27, 24, (96, 170, 120), 170)    # pickles in jar
    rect(120, 300, 904, 322, (46, 110, 138))
    rect(120, 322, 904, 334, (18, 54, 78))
    # side silhouettes mid-height
    jar(148, 470, 58, 150, (18, 60, 82))
    jar(826, 452, 62, 168, (16, 54, 76))
    # floor shelf the cheese tiptoes on
    rect(120, 826, 904, 852, (52, 122, 150))
    rect(120, 852, 904, 934, (14, 44, 68))
    ellipse(540, 838, 330, 30, (0, 0, 0), 110)      # shadow

    # bulb top-left + light cone
    poly([(196, 150), (880, 700), (300, 880)], (255, 214, 130), 34)
    for r, a in [(120, 40), (82, 60), (52, 90)]:
        ellipse(196, 150, r, r, (255, 220, 150), a)
    ellipse(196, 150, 34, 34, (255, 240, 190))
    ellipse(196, 150, 20, 20, (255, 255, 240))
    rect(178, 96, 214, 122, (90, 110, 125))

    # loot sack slung over the cheese's back shoulder (drawn first)
    ellipse(838, 486, 88, 102, (176, 132, 84))
    ellipse(806, 448, 40, 52, (200, 156, 104))
    poly([(786, 404), (836, 362), (866, 418), (816, 442)], (150, 108, 64))
    line(778, 428, 868, 414, 15, (104, 70, 38))
    ellipse(862, 540, 34, 42, (196, 150, 98), 170)
    rect(800, 512, 848, 556, (150, 108, 64), 200)     # patch
    line(800, 512, 848, 512, 5, (104, 70, 38))
    line(800, 556, 848, 556, 5, (104, 70, 38))

    # legs (tiptoe) behind wedge bottom
    line(470, 742, 438, 824, 17, (38, 30, 34))
    line(640, 752, 692, 818, 17, (38, 30, 34))
    ellipse(424, 830, 34, 13, (24, 20, 26))
    ellipse(708, 824, 34, 13, (24, 20, 26))

    # cheese wedge: top face, front face, rind
    poly([(196, 676), (470, 392), (812, 392), (560, 676)], (255, 205, 74))
    poly([(196, 676), (560, 676), (812, 392), (812, 752), (300, 780)],
         (250, 178, 44))
    poly([(196, 676), (300, 780), (812, 752), (812, 700), (330, 724),
          (238, 660)], (232, 132, 30))
    # holes
    for cx, cy, rx, ry in [(430, 640, 52, 38), (640, 560, 64, 46),
                           (560, 700, 40, 28), (730, 670, 44, 32),
                           (350, 560, 34, 26), (700, 470, 36, 26)]:
        ellipse(cx, cy, rx, ry, (214, 128, 26))
        ellipse(cx - rx * 0.25, cy - ry * 0.3, rx * 0.62, ry * 0.55,
                (238, 158, 40))
    ellipse(520, 470, 44, 20, (255, 226, 130), 170)  # top-face hole sheen

    # arm reaching forward, holding nothing but confidence
    line(300, 690, 196, 756, 20, (240, 164, 40))
    ellipse(188, 762, 22, 22, (250, 188, 60))
    line(760, 620, 856, 560, 20, (240, 164, 40))
    ellipse(862, 554, 22, 22, (250, 188, 60))

    # burglar mask across the wedge
    poly([(252, 560), (700, 408), (742, 492), (300, 650)], (26, 24, 34))
    poly([(252, 560), (300, 650), (238, 668), (214, 596)], (26, 24, 34))
    # eyes glancing right, toward the lasers
    ellipse(452, 528, 52, 34, (255, 252, 244))
    ellipse(612, 472, 52, 34, (255, 252, 244))
    ellipse(478, 528, 17, 20, (20, 18, 24))
    ellipse(638, 472, 17, 20, (20, 18, 24))
    ellipse(484, 520, 6, 7, (255, 255, 255))
    ellipse(644, 464, 6, 7, (255, 255, 255))
    # sly grin (continuous arc)
    pts = []
    for i in range(17):
        t = i / 16
        pts.append((398 + 156 * t,
                    712 + 30 * math.sin(t * math.pi) - 12 * t))
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        line(x1, y1, x2, y2, 11, (120, 62, 18))

    # three laser beams in front, routed clear of the eyes
    for (x1, y1, x2, y2) in [(120, 386, 904, 596), (120, 736, 904, 344),
                             (300, 334, 856, 826)]:
        line(x1, y1, x2, y2, 22, (255, 40, 60), 70)
        line(x1, y1, x2, y2, 9, (255, 60, 80))
        line(x1, y1, x2, y2, 3, (255, 190, 200))
        ellipse(x1, y1, 13, 13, (255, 80, 100))
        ellipse(x2, y2, 13, 13, (255, 80, 100))

    # sparkles
    for cx, cy, r in [(300, 250, 16), (880, 250, 13), (180, 760, 12),
                      (700, 210, 11)]:
        poly([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
              (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
              (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
              (cx - r * 0.28, cy - r * 0.28)], (255, 236, 180), 200)


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = (y * W + x) * 3
            for c in range(3):
                total = 0
                for dy in range(S):
                    row = ((y * S + dy) * SW + x * S) * 3 + c
                    for dx in range(S):
                        total += buf[row + dx * 3]
                out[i + c] = total // (S * S)
    return bytes(out)


def write_png(path, rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3]
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    draw()
    os.makedirs("/output", exist_ok=True)
    size = write_png("/output/entry.png", downsample())
    assert size <= 1024 * 1024, size
    print(f"entry.png {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
