# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3", "Pillow>=11.2,<13"]
# ///
"""Compose four Space V1.2 covers from the single artwork and the finished PV."""
from io import BytesIO
import math
import os
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output/v1.2/covers"
MOVIE = OUT.parent / "JVKE - this is what space feels like (V1.2 1080p60).mp4"
FONTS = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
SIZE = W, H = (1920, 1080)
Y, X = np.ogrid[:H, :W]
X, Y = X.astype("f"), Y.astype("f")
IVORY = "#fff3ce"
GOLD = "#ffd181"
INK = "#102c2a"
SERIF = "georgia.ttf"
ITALIC = "georgiai.ttf"
CHINESE = "NotoSerifSC-VF.ttf"


def picture(pixels):
    return Image.fromarray(np.uint8(np.clip(pixels, 0, 255)))


def label(canvas, at, text, size, color=IVORY, face=SERIF, anchor="mt", weight=600):
    font = ImageFont.truetype(str(FONTS / face), size)
    if face == CHINESE:
        font.set_variation_by_axes([weight])
    ImageDraw.Draw(canvas).text(at, text, font=font, fill=color, anchor=anchor)


def bloom(canvas, mask, top, bottom, tint):
    gradient = Image.linear_gradient("L").resize(SIZE)
    lettering = ImageOps.colorize(gradient, top, bottom)
    haze = mask.filter(ImageFilter.GaussianBlur(24)).point(lambda n: int(n * .38))
    canvas.paste(tint, (0, 0, W, H), haze)
    canvas.paste(lettering, mask=mask)


def sparkle(canvas, x, y, size):
    """A small cross of light with an amber halation."""
    r = round(size)
    halo = Image.new("L", (4*r, 4*r))
    ImageDraw.Draw(halo).ellipse((r, r, 3*r, 3*r), fill=135)
    halo = halo.filter(ImageFilter.GaussianBlur(r * .7))
    canvas.paste("#ffb438", (x-2*r, y-2*r, x+2*r, y+2*r), halo)
    points = [(0, -1.3), (.09, -.1), (1, 0), (.09, .1),
              (0, 1.3), (-.09, .1), (-1, 0), (-.09, -.1)]
    ImageDraw.Draw(canvas).polygon([(x+dx*r, y+dy*r) for dx, dy in points], IVORY)


def stars(canvas, seed, count, bottom=H):
    rng = np.random.default_rng(seed)
    pen = ImageDraw.Draw(canvas, "RGBA")
    for _ in range(count):
        x = int(rng.integers(W))
        y = int(rng.integers(bottom))
        size = rng.choice([0, 1, 2], p=[.56, .41, .03])
        pen.ellipse((x-size, y-size, x+size+1, y+size+1),
                    fill=(255, 230, 168, int(rng.integers(50, 205))))


def orbit(art):
    floral = ImageOps.fit(art, SIZE, centering=(.5, .38))
    radius = np.hypot((X-960)/885, (Y-520)/544)
    shade = .055 + .97 * np.clip((radius-.62)/.46, 0, 1)**1.6
    base = np.exp(-radius**2)[..., None] * np.array([4, 29, 30], dtype="f")
    canvas = picture(np.asarray(floral) * shade[..., None] + base + 3)
    stars(canvas, 11, 570)
    # Tilt the orbit to match the title sequence, leaving the type inside it.
    angle = np.linspace(0, 2*math.pi, 1300)
    x = 960 + 792*np.cos(angle)
    y = 523 + 332*np.sin(angle) - 122*np.cos(angle)
    pen = ImageDraw.Draw(canvas, "RGBA")
    pen.line(list(zip(x, y)), (255, 208, 128, 146), width=2)
    for index, size in [(105, 32), (585, 17), (913, 10), (1144, 22)]:
        sparkle(canvas, round(x[index]), round(y[index]), size)
    label(canvas, (960, 88), "J V K E", 66, GOLD)
    label(canvas, (960, 245), "this is what", 87)
    mask = Image.new("L", SIZE)
    label(mask, (960, 370), "space", 459, 255, ITALIC)
    bloom(canvas, mask, "#ffffed", "#f9b85c", "#f9a329")
    label(canvas, (1046, 702), "feels like", 92)
    label(canvas, (960, 930), "星 夜 编 曲 谱", 54, IVORY, CHINESE)
    return canvas


def frame(seconds):
    raw = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-ss", str(seconds), "-i", str(MOVIE),
        "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-",
    ])
    return Image.open(BytesIO(raw)).convert("RGB")


def score(art):
    """Enlarge the ringing D minor chord and the three-colour spectrum."""
    sheet = frame(76.4)
    floral = np.asarray(ImageOps.fit(art, SIZE, centering=(.62, .09)))
    shade = np.clip((X-899)/621, 0, 1) * np.clip((775-Y)/365, 0, 1)
    pixels = np.array([5, 22, 23], dtype="f") + floral * shade[..., None]
    piano = sheet.crop((280, 528, 1250, 678)).resize((W, 296), Image.Resampling.LANCZOS)
    fade = np.clip(np.minimum(Y-542, 839-Y)/55, 0, 1)
    pixels[542:838] += np.asarray(piano) * fade[542:838, :, None] * 1.15
    bars = sheet.crop((272, 804, 1824, 982)).resize((W, 240), Image.Resampling.LANCZOS)
    pixels[840:] += np.maximum(np.asarray(bars, dtype="f")-19, 0) * 1.23
    canvas = picture(pixels)
    stars(canvas, 42, 220, 545)
    label(canvas, (104, 85), "J V K E", 70, GOLD, anchor="lt")
    label(canvas, (90, 209), "星夜编曲谱", 203, IVORY, CHINESE, "lt", 780)
    label(canvas, (103, 461), "this is what space feels like", 75, GOLD, ITALIC, "lt")
    sparkle(canvas, 838, 692, 26)
    return canvas


def vinyl(art):
    """Use the cover as the centre label of a grooved, side-lit vinyl pressing."""
    cx, cy, r = 1535, 540, 701
    dx, dy = X-cx, Y-cy
    radius = np.hypot(dx, dy)
    angle = np.arctan2(dy, dx)
    shadow = np.clip((r + 60 - np.hypot(dx+22, dy-22))/95, 0, 1)
    paper = np.array([244, 232, 204], dtype="f")
    pixels = paper * (1 - .43*shadow[..., None])
    shine = np.abs(np.cos(angle+.82))**17 + .36*np.abs(np.cos(angle-1.18))**12
    groove = np.sin(radius*1.74) + .45*np.cos(radius*3.28)
    reflection = (11 + groove*3.7 + (74 + groove*18) * shine)
    for seam in (337, 429, 558, 628, 688):
        reflection[np.abs(radius-seam) < 3] *= .37
    vinyl_rgb = np.array([4, 10, 11], dtype="f") + reflection[..., None]*np.array([.72, .96, .90], dtype="f")
    disc = np.clip(r+.5-radius, 0, 1)[..., None]
    pixels += (vinyl_rgb-pixels)*disc
    ring = np.clip(1.5 - np.abs(radius-308), 0, 1)
    pixels += (np.array([183, 165, 109], dtype="f")-pixels)*ring[..., None]
    canvas = picture(pixels)
    label_size = 602
    edge = np.clip(label_size/2+.5-radius, 0, 1)
    label_mask = picture(edge*255).crop((cx-301, cy-301, cx+301, cy+301))
    canvas.paste(art.resize(label_mask.size, Image.Resampling.LANCZOS),
                 (cx-label_size//2, cy-label_size//2), label_mask)
    pen = ImageDraw.Draw(canvas)
    pen.ellipse((cx-18, cy-18, cx+18, cy+18), fill="#f2e5c6", outline=INK, width=5)
    pen.line((100, 180, 815, 180), INK, 3)
    label(canvas, (99, 78), "J V K E", 68, INK, anchor="lt")
    label(canvas, (814, 108), "146 BPM    /    4/4", 34, INK, anchor="rt")
    label(canvas, (98, 267), "this is what", 117, INK, anchor="lt")
    label(canvas, (80, 404), "space", 282, "#9e3d2a", ITALIC, "lt")
    label(canvas, (99, 653), "feels like", 137, INK, anchor="lt")
    pen.line((100, 850, 815, 850), INK, 3)
    label(canvas, (99, 905), "星夜编曲谱", 70, INK, CHINESE, "lt")
    return canvas


def eclipse(art):
    """A floral planet above a rippled reflection of the title."""
    radius = np.hypot(X-960, Y-586)
    rim = np.abs(radius-488)
    light = np.exp(-rim/67) + .6*np.exp(-rim/8)
    sky = np.zeros((H, W, 3), dtype="f")
    sky += [6, 16, 26]
    sky += np.exp(-((Y-840)/315)**2)[..., None]*np.array([30, 66, 73])
    sky += light[..., None]*np.array([24, 58, 62])
    globe = np.asarray(art.resize((976, 976), Image.Resampling.LANCZOS))
    inside = radius[98:1074, 472:1448] <= 488
    shade = .13 + .79*np.clip((np.abs(Y[98:1074]-545)-102)/295, 0, 1)
    paint = [3, 9, 16] + globe*shade[..., None]
    sky[98:1074, 472:1448][inside] = paint[inside]
    sky += (np.exp(-rim/2) + .17*np.exp(-rim/14))[..., None]*[255, 214, 142]
    sky += np.exp(-np.hypot(X-1326, Y-263)/58)[..., None]*[199, 116, 35]
    canvas = picture(sky)
    stars(canvas, 7, 660, 810)
    sparkle(canvas, 1326, 263, 39)
    label(canvas, (960, 302), "J  V  K  E", 66, GOLD)
    mask = Image.new("L", SIZE)
    for i, letter in enumerate("SPACE"):
        label(mask, (960 + 341*(i-2), 417), letter, 334, 255, "times.ttf")
    bloom(canvas, mask, "#fffffc", "#ffdfa7", "#cca86d")
    label(canvas, (960, 731), "星 夜 编 曲 谱", 51, IVORY, CHINESE)
    # Horizontal ripples widen in the foreground.
    surface = np.asarray(canvas).copy()
    waterline = 821
    height = H - waterline
    rng = np.random.default_rng(875)
    depth = np.linspace(0, 1, height)[:, None]
    jitter = rng.normal(size=(height, 1))
    source_y = waterline-1 - np.abs(depth*400 + jitter*(1+depth*17))
    shake = rng.normal(size=(height, 1)) + .6*np.sin(X*.027+jitter*8)
    source_x = np.clip(X + shake*(2+depth*32), 0, W-1)
    reflected = surface[source_y.astype(int), source_x.astype(int)].astype("f")
    water = reflected*(.65-.48*depth[..., None]) + [3, 13, 20]
    # Catch the highlights along the crests of the waves.
    crest = np.exp(-depth*3.6) * np.clip(.45+jitter, 0, 1)
    water += crest[..., None]*[12, 26, 29]
    surface[waterline:] = np.clip(water, 0, 255)
    return picture(surface)


def main():
    previews = ROOT / "docs/covers"
    for folder in (OUT, previews):
        folder.mkdir(parents=True, exist_ok=True)
    art = Image.open(ROOT / "cover/space.jpg").convert("RGB")
    designs = [("01-orbit", orbit), ("02-score", score),
               ("03-vinyl", vinyl), ("04-eclipse", eclipse)]
    for name, render in designs:
        canvas = render(art)
        noise = np.random.default_rng(146).normal(0, 2.4, (H, W, 1))
        cover = picture(np.asarray(canvas) + noise)
        cover.save(OUT / f"{name}.jpg", quality=95, subsampling=0, optimize=True)
        cover.resize((720, 405), Image.Resampling.LANCZOS).save(
            previews / f"{name}.jpg", quality=89, optimize=True)
        print(f"Saved {name}.jpg")


if __name__ == "__main__":
    main()
