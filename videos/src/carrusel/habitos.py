"""Carrusel "hábitos que transforman tu cuerpo sin darte cuenta" (10 slides, 1080x1350).

Slide 1: foto de portada con título blanco de letra apretada.
Slides 2-9: papel texturado + tarjeta estilo Notas del iPhone (encabezado dorado, texto resaltado).
Slide 10: checklist con los 8 hábitos y llamado a comentar.

Uso: python3 habitos.py <foto_portada> <carpeta_salida>
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

PHOTO, OUT = sys.argv[1], sys.argv[2]
W, H = 1080, 1350
INTER = "/usr/share/fonts/opentype/inter/"
F_TITLE = INTER + "Inter-Bold.otf"
F_HEAD = INTER + "Inter-Bold.otf"
F_BODY = INTER + "Inter-Regular.otf"
F_MED = INTER + "Inter-Medium.otf"

GOLD = (214, 174, 82)
HIGHLIGHT = (237, 218, 172)
CARD = (250, 249, 245)
INK = (24, 24, 24)
PAPER = (229, 228, 224)

HABITS = [
    ("El que más olvidás", "Tomar 2 litros de agua por día."),
    ("El más subestimado", "Caminar 8.000 a 10.000 pasos por día."),
    ("El que no se negocia", "Entrenar fuerza 3 veces por semana."),
    ("El que te sostiene", "Sumar proteína en cada comida."),
    ("El que todos postergan", "Dormir de 7 a 9 horas."),
    ("El que te hace progresar", "Anotar tus cargas en cada entreno."),
    ("El más fácil", "Comer frutas y verduras todos los días."),
    ("El que te salva la semana", "Planificar tus comidas y entrenamientos."),
]


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- paper background
def paper():
    rng = np.random.default_rng(12)
    base = np.ones((H, W, 3)) * np.array(PAPER, float)
    grain = rng.normal(0, 7, (H // 2, W // 2, 1))
    grain = np.asarray(Image.fromarray(np.clip(grain[:, :, 0] + 128, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), float)[:, :, None] - 128
    fine = rng.normal(0, 3.5, (H, W, 1))
    im = Image.fromarray(np.clip(base + grain + fine, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im, "RGBA")
    # tiny fibres and speckles like recycled paper
    tints = [(120, 110, 100), (150, 140, 120), (110, 130, 150), (170, 120, 110), (120, 150, 120)]
    for _ in range(900):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        c = tints[rng.integers(len(tints))]
        if rng.random() < 0.6:
            r = rng.uniform(0.6, 1.6)
            d.ellipse([x - r, y - r, x + r, y + r], fill=c + (int(rng.uniform(40, 110)),))
        else:
            a, ln = rng.uniform(0, math.pi), rng.uniform(4, 14)
            d.line([(x, y), (x + ln * math.cos(a), y + ln * math.sin(a))], fill=c + (int(rng.uniform(30, 80)),), width=1)
    return im


# ---------------------------------------------------------------- notes card
def share_icon(d, x, y, s, color):
    w = 3
    d.line([(x + s * 0.5, y), (x + s * 0.5, y + s * 0.62)], fill=color, width=w)
    d.line([(x + s * 0.3, y + s * 0.2), (x + s * 0.5, y), (x + s * 0.7, y + s * 0.2)], fill=color, width=w, joint="curve")
    d.line([(x + s * 0.36, y + s * 0.34), (x + s * 0.12, y + s * 0.34), (x + s * 0.12, y + s * 1.0),
            (x + s * 0.88, y + s * 1.0), (x + s * 0.88, y + s * 0.34), (x + s * 0.64, y + s * 0.34)],
           fill=color, width=w, joint="curve")


def more_icon(d, cx, cy, r, color):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=3)
    for k in (-1, 0, 1):
        x = cx + k * r * 0.42
        d.ellipse([x - 4, cy - 4, x + 4, cy + 4], fill=color)


def note_card(header, lines, checklist=False, footer=None):
    """Returns an RGBA card that mimics an iPhone Notes screen."""
    cw = 950
    fh, fb = font(F_HEAD, 40), font(F_BODY, 40)
    line_h = 70
    body_h = len(lines) * line_h
    ch = 130 + body_h + (90 if footer else 60)
    im = Image.new("RGBA", (cw + 60, ch + 60), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([30, 36, 30 + cw, 36 + ch], fill=(0, 0, 0, 40))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    x0, y0 = 30, 30
    d.rectangle([x0, y0, x0 + cw, y0 + ch], fill=CARD)
    # header: chevron, title, share and more icons
    d.line([(x0 + 62, y0 + 42), (x0 + 44, y0 + 62), (x0 + 62, y0 + 82)], fill=GOLD, width=4, joint="curve")
    d.text((x0 + 92, y0 + 62), header, font=fh, fill=GOLD, anchor="lm")
    share_icon(d, x0 + cw - 175, y0 + 38, 46, GOLD)
    more_icon(d, x0 + cw - 70, y0 + 64, 30, GOLD)
    y = y0 + 130
    for ln in lines:
        if checklist:
            d.ellipse([x0 + 92, y + 16, x0 + 130, y + 54], outline=GOLD, width=3)
            d.text((x0 + 150, y + 35), ln, font=font(F_BODY, 36), fill=INK, anchor="lm")
        else:
            tw = fb.getlength(ln)
            d.rectangle([x0 + 92, y + 6, x0 + 92 + max(tw + 24, 470), y + 64], fill=HIGHLIGHT)
            d.text((x0 + 104, y + 35), ln, font=fb, fill=INK, anchor="lm")
        y += line_h
    if footer:
        d.text((x0 + 92, y + 40), footer, font=font(F_MED, 34), fill=(120, 116, 108), anchor="lm")
    return im


def wrap(text, fnt, maxw):
    words, out, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if fnt.getlength(t) <= maxw:
            cur = t
        else:
            out.append(cur); cur = w_
    out.append(cur)
    return out


def habit_slide(i, nick, habit):
    bg = paper().convert("RGBA")
    lines = wrap(habit, font(F_BODY, 40), 820)
    card = note_card(f"#{i} “{nick}”", lines)
    bg.alpha_composite(card, ((W - card.width) // 2, int(H * 0.5 - card.height / 2)))
    return bg.convert("RGB")


def final_slide():
    bg = paper().convert("RGBA")
    card = note_card("Tu checklist", [h for _, h in HABITS], checklist=True,
                     footer="¿Cuál te cuesta más? Contame en comentarios")
    bg.alpha_composite(card, ((W - card.width) // 2, int(H * 0.5 - card.height / 2)))
    d = ImageDraw.Draw(bg)
    d.text((W / 2, H - 70), "@camicali.coach", font=font(F_MED, 32), fill=(120, 116, 108), anchor="mm")
    return bg.convert("RGB")


# ---------------------------------------------------------------- cover
def tight_text(d, x, y, text, fnt, fill, tracking):
    """Draw text with negative letter spacing (tight display look). x is the left edge."""
    for ch in text:
        d.text((x, y), ch, font=fnt, fill=fill, anchor="ls")
        x += fnt.getlength(ch) + tracking
    return x


def tight_width(text, fnt, tracking):
    return sum(fnt.getlength(c) for c in text) + tracking * (len(text) - 1)


def cover():
    im = ImageOps.exif_transpose(Image.open(PHOTO)).convert("RGB")
    s = W / im.width
    im = im.resize((W, int(im.height * s)), Image.LANCZOS)
    im = im.crop((0, 0, W, H))  # keep the top: ceiling becomes the title area
    # moody grade: a touch darker and less saturated, darker at the top for the title
    arr = np.asarray(im).astype(float)
    gray = arr.mean(2, keepdims=True)
    arr = gray + (arr - gray) * 0.85
    yy = np.linspace(0, 1, H)[:, None, None]
    shade = 0.58 + 0.42 * np.clip((yy - 0.05) / 0.5, 0, 1)
    arr = arr * (0.9 * shade + 0.1)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rows = [("hábitos", 118), ("que transforman", 104), ("tu cuerpo", 118), ("sin darte cuenta", 84)]
    y = 175
    for text, size in rows:
        f = font(F_TITLE, size)
        tr = -size * 0.065
        x = (W - tight_width(text, f, tr)) / 2
        tight_text(d, x, y, text, f, (255, 255, 255), tr)
        y += size * 0.92
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow.putalpha(layer.getchannel("A").point(lambda a: int(a * 0.45)))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)), (0, 4))
    im.alpha_composite(layer)
    return im.convert("RGB")


def main():
    os.makedirs(OUT, exist_ok=True)
    slides = [cover()] + [habit_slide(i + 1, n, h) for i, (n, h) in enumerate(HABITS)] + [final_slide()]
    for i, s in enumerate(slides, 1):
        s.save(os.path.join(OUT, f"{i:02d}.png"))
    print(len(slides), "slides ->", OUT)


if __name__ == "__main__":
    main()
