#!/usr/bin/env python3
"""Generuje ikonę BananClicker: szybko klikany kursor + banan obok.

Rysuje programowo w PIL w wysokiej rozdzielczości (1024x1024) i zapisuje:
- bananclicker.png (1024x1024)
- bananclicker.ico (rozmiary 16, 24, 32, 48, 64, 128, 256)
"""
import math
import os

from PIL import Image, ImageDraw

S = 1024
HERE = os.path.dirname(os.path.abspath(__file__))


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def rounded_gradient(size, top, bottom, radius):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    for y in range(size):
        c = lerp(top, bottom, y / max(1, size - 1))
        for x in range(size):
            px[x, y] = c + (255,)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [6, 6, size - 7, size - 7], radius=radius, fill=255)
    img.putalpha(mask)
    return img


def banana_points(cx, cy, scale, angle_deg):
    """Punkty banana: zewnętrzny łuk + wewnętrzny łuk (sierp)."""
    pts = []
    # zewnętrzna krawędź: od czubka u góry do czubka u dołu
    for i in range(41):
        t = i / 40
        a = math.radians(-88 + 176 * t)
        r = 360 * scale
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    # wewnętrzna krawędź z powrotem
    for i in range(40, -1, -1):
        t = i / 40
        a = math.radians(-88 + 176 * t)
        r = (360 - 215 * math.sin(math.pi * t) ** 0.65) * scale
        pts.append((cx + 55 * scale + r * math.cos(a), cy + r * math.sin(a)))
    # obrót
    a = math.radians(angle_deg)
    out = []
    for x, y in pts:
        dx, dy = x - cx, y - cy
        out.append((cx + dx * math.cos(a) - dy * math.sin(a),
                    cy + dx * math.sin(a) + dy * math.cos(a)))
    return out


def draw_banana(img, cx, cy, scale=1.0, angle=18):
    pts = banana_points(cx, cy, scale, angle)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    # cień
    shadow = [(x + 14, y + 18) for x, y in pts]
    draw.polygon(shadow, fill=(0, 0, 0, 90))
    # ogonek u góry (pod korpusem, start wewnątrz banana)
    top = pts[0]
    draw.line([(top[0] + 18 * scale, top[1] + 42 * scale),
               (top[0] + 58 * scale, top[1] - 62 * scale)],
              fill=(96, 140, 40, 255), width=max(8, int(36 * scale)))
    draw.ellipse([top[0] + 32 * scale, top[1] - 100 * scale,
                  top[0] + 88 * scale, top[1] - 48 * scale],
                 fill=(116, 168, 52, 255), outline=(70, 105, 28, 255),
                 width=max(4, int(8 * scale)))
    # korpus banana na osobnej warstwie, dekoracje przycięte do kształtu
    body = Image.new("RGBA", img.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(body)
    bd.polygon(pts, fill=(255, 204, 42, 255))

    def arc(radius, offset, a0, a1):
        out = []
        for i in range(31):
            t = i / 30
            a = math.radians(a0 + (a1 - a0) * t)
            r = radius(t) * scale
            x = cx + offset * scale + r * math.cos(a)
            y = cy + r * math.sin(a)
            aa = math.radians(angle)
            dx, dy = x - cx, y - cy
            out.append((cx + dx * math.cos(aa) - dy * math.sin(aa),
                        cy + dx * math.sin(aa) + dy * math.cos(aa)))
        return out

    # ciemniejsza krawędź wewnętrzna
    edge = arc(lambda t: 360 - 190 * math.sin(math.pi * t) ** 0.65,
               48, -80, 80)
    bd.line(edge, fill=(232, 158, 24, 255),
            width=max(5, int(30 * scale)), joint="curve")
    # jasna smuga wzdłuż banana
    stripe = arc(lambda t: 292, 30, -74, 74)
    bd.line(stripe, fill=(255, 244, 170, 255),
            width=max(5, int(22 * scale)), joint="curve")
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    body.putalpha(mask)
    layer.alpha_composite(body)
    # kontur
    draw.line(pts + [pts[0]], fill=(122, 72, 8, 255),
              width=max(6, int(14 * scale)), joint="curve")
    img.alpha_composite(layer)


def cursor_points(x, y, scale=1.0):
    """Klasyczny kształt strzałki kursora, czubek w (x, y)."""
    shape = [(0, 0), (0, 345), (94, 262), (150, 392), (212, 366),
             (156, 238), (268, 238)]
    return [(x + px * scale, y + py * scale) for px, py in shape]


def draw_cursor(img, x, y, scale=1.0, alpha=255, fill=(255, 255, 255)):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    pts = cursor_points(x, y, scale)
    shadow = [(px + 12, py + 16) for px, py in pts]
    d.polygon(shadow, fill=(0, 0, 0, int(alpha * 0.35)))
    d.polygon(pts, fill=fill + (alpha,))
    d.line(pts + [pts[0]], fill=(18, 18, 32, alpha),
           width=max(6, int(24 * scale)), joint="curve")
    # połysk na strzałce
    gloss = [(x + 26 * scale, y + 60 * scale), (x + 26 * scale, y + 250 * scale),
             (x + 88 * scale, y + 190 * scale)]
    d.polygon(gloss, fill=(190, 225, 255, int(alpha * 0.55)))
    img.alpha_composite(layer)


def draw_click_burst(draw, x, y):
    """Błysk i promienie kliknięcia wokół czubka kursora."""
    for ang in (-150, -105, -60, -15, 30, 160, 205):
        a = math.radians(ang)
        x1, y1 = x + 95 * math.cos(a), y + 95 * math.sin(a)
        x2, y2 = x + 185 * math.cos(a), y + 185 * math.sin(a)
        draw.line([(x1, y1), (x2, y2)], fill=(255, 214, 64, 255), width=34)
        draw.line([(x1, y1), (x2, y2)], fill=(255, 240, 160, 255), width=14)
    # pierścienie fali kliknięcia
    for r, w, alpha in ((120, 16, 200), (175, 10, 130)):
        draw.arc([x - r, y - r, x + r, y + r], start=115, end=345,
                 fill=(120, 210, 255, alpha), width=w)
    # gwiazdki
    for sx, sy, sr in ((x - 190, y - 150, 26), (x + 150, y - 190, 20),
                       (x - 230, y + 40, 16)):
        draw.polygon([(sx, sy - sr), (sx + sr * 0.32, sy - sr * 0.32),
                      (sx + sr, sy), (sx + sr * 0.32, sy + sr * 0.32),
                      (sx, sy + sr), (sx - sr * 0.32, sy + sr * 0.32),
                      (sx - sr, sy), (sx - sr * 0.32, sy - sr * 0.32)],
                     fill=(255, 236, 150, 255))


def make_icon():
    img = rounded_gradient(S, (43, 46, 92), (24, 24, 48), radius=190)
    # delikatne koła w tle (osobna warstwa, żeby alpha działała)
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for cx, cy, r, alpha in ((880, 120, 230, 42), (90, 930, 290, 34),
                             (920, 900, 160, 38)):
        od.ellipse([cx - r, cy - r, cx + r, cy + r],
                   fill=(120, 150, 255, alpha))
    # przytnij koła do zaokrąglonego tła
    overlay.putalpha(Image.composite(overlay.getchannel("A"),
                                     Image.new("L", img.size, 0),
                                     img.getchannel("A")))
    img.alpha_composite(overlay)
    d = ImageDraw.Draw(img, "RGBA")
    # obramowanie
    d.rounded_rectangle([10, 10, S - 11, S - 11], radius=186,
                        outline=(255, 205, 45, 160), width=10)

    # banan po prawej stronie, lekko za kursorem
    draw_banana(img, cx=468, cy=532, scale=1.04, angle=20)

    # linie ruchu (szybkie klikanie) za kursorem
    for i, (ox, oy) in enumerate(((235, 120), (185, 82), (140, 48))):
        for k in range(2):
            y = 395 + k * 105 + oy
            d.line([(ox - 105, y), (ox + 35, y - 24)],
                   fill=(140, 200, 255, 150 + i * 40), width=17 - i * 3)

    # duchy kursora (poprzednie pozycje przy szybkim klikaniu)
    draw_cursor(img, 190, 320, scale=0.84, alpha=42, fill=(170, 205, 255))
    draw_cursor(img, 252, 272, scale=0.92, alpha=82, fill=(205, 230, 255))

    # główny kursor
    tip_x, tip_y = 322, 218
    d = ImageDraw.Draw(img, "RGBA")
    draw_click_burst(d, tip_x, tip_y)
    draw_cursor(img, tip_x, tip_y, scale=1.0)

    return img


def main():
    img = make_icon()
    png_path = os.path.join(HERE, "bananclicker.png")
    ico_path = os.path.join(HERE, "bananclicker.ico")
    img.save(png_path)
    sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64),
             (128, 128), (256, 256)]
    img.save(ico_path, format="ICO", sizes=sizes)
    print(f"Zapisano {png_path} ({img.size[0]}x{img.size[1]})")
    print(f"Zapisano {ico_path} (rozmiary: {', '.join(str(s[0]) for s in sizes)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
