#!/usr/bin/env python3
"""Podgląd okna BananClicker (wierny układowi aplikacji) -> podglad-aplikacji.png."""
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BG = (30, 30, 46)          # #1e1e2e jak w aplikacji
FG = (255, 255, 255)
MUTED = (166, 173, 200)    # #a6adc8
PINK = (243, 139, 168)     # #f38ba8 status WYŁĄCZONY
BLUE = (137, 180, 250)     # #89b4fa przycisk USTAW BIND
YELLOW = (249, 226, 175)   # #f9e2af interwał
GREEN = (166, 227, 161)    # #a6e3a1 przycisk Ustaw

FONT_DIRS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def font(size, bold=False):
    return ImageFont.truetype(FONT_DIRS[1 if bold else 0], size)


def center(draw, cx, y, text, fnt, fill):
    draw.text((cx, y), text, font=fnt, fill=fill, anchor="ma")
    return y + fnt.size


def main():
    W, H = 1280, 1120
    img = Image.new("RGB", (W, H), (18, 18, 32))
    d = ImageDraw.Draw(img, "RGBA")
    # tło z delikatnym gradientem i kołami
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)],
               fill=(int(24 + 22 * t), int(24 + 18 * t), int(48 + 30 * t)))
    for cx, cy, r in ((1120, 90, 260), (90, 1040, 300), (1180, 1000, 180)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(120, 150, 255, 26))

    # okno aplikacji 420x420 przeskalowane x2 + pasek tytułu
    ww, wh = 840, 920
    x0, y0 = (W - ww) // 2, (H - wh) // 2
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        [x0 + 10, y0 + 22, x0 + ww + 10, y0 + wh + 22], radius=26,
        fill=(0, 0, 0, 170))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    shadow.filter(ImageFilter.GaussianBlur(24))
                                    ).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([x0, y0, x0 + ww, y0 + wh], radius=26, fill=BG,
                        outline=(90, 90, 130), width=3)
    # pasek tytułu z nową ikoną
    d.rounded_rectangle([x0, y0, x0 + ww, y0 + 80], radius=26, fill=(24, 24, 38))
    d.rectangle([x0, y0 + 54, x0 + ww, y0 + 80], fill=(24, 24, 38))
    icon = Image.open(os.path.join(HERE, "bananclicker.png")).convert("RGBA")
    icon_small = icon.resize((52, 52), Image.LANCZOS)
    img.paste(icon_small, (x0 + 22, y0 + 14), icon_small)
    d = ImageDraw.Draw(img, "RGBA")
    d.text((x0 + 90, y0 + 22), "BananClicker", font=font(34), fill=FG)
    for i, sym in enumerate(("—", "▢", "✕")):
        d.text((x0 + ww - 190 + i * 62, y0 + 20), sym, font=font(32),
               fill=MUTED, anchor="ma")

    cx = W // 2
    y = y0 + 116
    y = center(d, cx, y, "BananClicker", font(64, bold=True), FG) + 6
    y = center(d, cx, y, "Auto clicker z globalnym bindem", font(28), MUTED) + 30
    y = center(d, cx, y, "WYŁĄCZONY", font(54, bold=True), PINK) + 26
    y = center(d, cx, y, "Bind: F8", font(36), FG) + 24

    # przycisk USTAW BIND
    bw, bh = 330, 76
    d.rounded_rectangle([cx - bw // 2, y, cx + bw // 2, y + bh], radius=12,
                        fill=BLUE)
    d.text((cx, y + 16), "USTAW BIND", font=font(38, bold=True), fill=BG,
           anchor="ma")
    y += bh + 34

    y = center(d, cx, y, "Co ile ma klikać:", font(30), FG) + 4
    y = center(d, cx, y, "0,1 s", font(46, bold=True), YELLOW) + 20

    # pole czasu + sekund + przycisk Ustaw
    ew, eh = 220, 68
    ex = cx - 300
    d.rounded_rectangle([ex, y, ex + ew, y + eh], radius=8, fill=(255, 255, 255))
    d.text((ex + ew // 2, y + 12), "0,1", font=font(40), fill=(20, 20, 30),
           anchor="ma")
    d.text((ex + ew + 18, y + 16), "sekund", font=font(32), fill=MUTED)
    bx = ex + ew + 190
    d.rounded_rectangle([bx, y, bx + 170, y + eh], radius=10, fill=GREEN)
    d.text((bx + 85, y + 14), "Ustaw", font=font(36), fill=BG, anchor="ma")
    y += eh + 22

    y = center(d, cx, y, "Wpisz dokładnie co ile chcesz, np. 0,01, 2 albo 60",
               font(25), MUTED) + 30
    y = center(d, cx, y, "Kliknięć: 0", font(28), MUTED) + 18
    for line in ("Bind działa też po zminimalizowaniu",
                 "i w innym oknie. Naciśnij bind, żeby",
                 "włączyć / wyłączyć klikanie."):
        y = center(d, cx, y, line, font(25), MUTED) + 6

    out = os.path.join(HERE, "podglad-aplikacji.png")
    img.save(out)
    print(f"Zapisano {out} ({W}x{H})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
