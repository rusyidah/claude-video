"""Slide-video engine: layout, progressive reveal animation, neural voice-over,
word-timed subtitles (burned in + .srt), and ffmpeg muxing.

Content lives in script.py; this file only knows how to draw and time it.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import math
import os
import re
import subprocess
import wave
from dataclasses import dataclass, field

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["mathtext.fontset"] = "dejavusans"
from matplotlib.font_manager import FontProperties  # noqa: E402
from matplotlib.mathtext import MathTextParser  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 1080
FPS = 25

# ---------------------------------------------------------------- palette
C = dict(
    navy=(13, 34, 64), teal=(24, 140, 178), blue=(16, 104, 184), sky=(70, 190, 226),
    gold=(205, 182, 86), red=(214, 38, 38), purple=(104, 44, 214), green=(18, 160, 84),
    ink=(28, 32, 42), gray=(105, 112, 124), line=(196, 204, 214), light=(234, 242, 248),
    paper=(250, 251, 253), white=(255, 255, 255), orange=(236, 150, 30), tip=(255, 246, 214),
    card=(243, 247, 251),
)

# ---------------------------------------------------------------- fonts
DEJAVU = "/usr/share/fonts/truetype/dejavu/"
FONT_FILES = {
    "body": DEJAVU + "DejaVuSans.ttf",
    "bodyb": DEJAVU + "DejaVuSans-Bold.ttf",
    "bodyi": "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
    "head": os.path.join(HERE, "fonts", "poppins-latin-700-normal.woff"),
    "semi": os.path.join(HERE, "fonts", "poppins-latin-600-normal.woff"),
    "med": os.path.join(HERE, "fonts", "poppins-latin-500-normal.woff"),
}
_font_cache: dict = {}


def font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    key = (kind, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(FONT_FILES[kind], size)
    return _font_cache[key]


def rgba(c, a=255):
    if isinstance(c, str):
        c = C[c]
    return (c[0], c[1], c[2], a) if len(c) == 3 else c


# ---------------------------------------------------------------- rich text
TAG_COLORS = {"r": "red", "p": "purple", "g": "green", "bl": "blue", "o": "orange",
              "t": "teal", "n": "navy", "gr": "gray"}
TAG_RE = re.compile(r"(\[/?(?:b|i|r|p|g|bl|o|t|n|gr)\])")


def parse_markup(s, base_color, base_bold=False):
    runs, bold, ital, colors = [], base_bold, False, [base_color]
    for tok in TAG_RE.split(s):
        if not tok:
            continue
        m = re.fullmatch(r"\[(/?)(\w+)\]", tok)
        if m and (m.group(2) in TAG_COLORS or m.group(2) in ("b", "i")):
            close, name = m.group(1) == "/", m.group(2)
            if name == "b":
                bold = not close
            elif name == "i":
                ital = not close
            elif close:
                if len(colors) > 1:
                    colors.pop()
            else:
                colors.append(TAG_COLORS[name])
            continue
        runs.append((tok, bold, ital, colors[-1]))
    return runs


def strip_markup(s):
    return TAG_RE.sub("", s)


# ---------------------------------------------------------------- elements
class El:
    """A drawable block. render() returns an RGBA image."""
    anim = False

    def __init__(self, col=None, gap=None, dx=0, y=None, align=None, pos=None, reveal=None):
        self.col, self.gap, self.dx, self.y, self.align, self.pos = col, gap, dx, y, align, pos
        self.reveal = reveal
        self._img = None

    def image(self):
        if self._img is None:
            self._img = self.render()
        return self._img

    def render(self):  # pragma: no cover
        raise NotImplementedError


class Text(El):
    def __init__(self, s, size=36, color="ink", bold=False, width=None, center=False,
                 bullet=None, lh=1.42, kind="body", **kw):
        super().__init__(**kw)
        self.s, self.size, self.color, self.bold, self.width = s, size, color, bold, width
        self.center, self.bullet, self.lh, self.kind = center, bullet, lh, kind

    def _font(self, bold, ital):
        if self.kind != "body":
            return font(self.kind, self.size)
        return font("bodyb" if bold else ("bodyi" if ital else "body"), self.size)

    def render(self):
        maxw = self.width or 1700
        indent = 0
        bullet_img = None
        if self.bullet:
            bf = font("bodyb", self.size)
            indent = int(bf.getlength(self.bullet + " ")) + 6
            if self.bullet == "•":
                indent = int(self.size * 1.1)
        runs = parse_markup(self.s, self.color, self.bold)
        # break into words, keeping explicit newlines
        pieces = []
        for text, b, it, col in runs:
            for part in re.split(r"(\n)", text):
                if part == "\n":
                    pieces.append(("\n", None, None))
                    continue
                for w in re.findall(r"\S+|\s+", part):
                    pieces.append((w, self._font(b, it), col))
        lines, cur, curw = [], [], 0
        avail = maxw - indent
        for w, f, col in pieces:
            if w == "\n":
                lines.append(cur)
                cur, curw = [], 0
                continue
            wl = f.getlength(w)
            if w.isspace():
                if cur:
                    cur.append((w, f, col, wl))
                    curw += wl
                continue
            if curw + wl > avail and cur:
                while cur and cur[-1][0].isspace():
                    curw -= cur.pop()[3]
                lines.append(cur)
                cur, curw = [], 0
            cur.append((w, f, col, wl))
            curw += wl
        lines.append(cur)
        for ln in lines:
            while ln and ln[-1][0].isspace():
                ln.pop()
        lh = int(self.size * self.lh)
        widths = [sum(p[3] for p in ln) for ln in lines]
        content_w = int(max(widths + [1])) + indent
        img_w = maxw if (self.center and self.width) else content_w
        img = Image.new("RGBA", (img_w + 4, lh * len(lines) + int(self.size * 0.3)), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        asc = int(self.size * 1.0)
        for i, ln in enumerate(lines):
            x = indent + ((img_w - indent - widths[i]) / 2 if self.center else 0)
            y = i * lh + int((lh - self.size) * 0.35)
            if i == 0 and self.bullet:
                if self.bullet == "•":
                    r = self.size * 0.17
                    cy = y + asc * 0.58
                    cx = indent * 0.35
                    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba("teal"))
                else:
                    d.text((0, y), self.bullet, font=font("bodyb", self.size), fill=rgba("teal"))
            for w, f, col, wl in ln:
                d.text((x, y), w, font=f, fill=rgba(col))
                x += wl
        return img


class Bullets(El):
    """Vertical list of bullet Texts."""

    def __init__(self, items, size=34, width=1600, bullet="•", spacing=10, color="ink", **kw):
        super().__init__(**kw)
        self.items, self.size, self.width, self.bullet = items, size, width, bullet
        self.spacing, self.color = spacing, color

    def render(self):
        imgs = []
        for i, it in enumerate(self.items):
            b = self.bullet if self.bullet != "num" else f"{i + 1}."
            if self.bullet == "roman":
                b = ["i)", "ii)", "iii)", "iv)", "v)", "vi)"][i]
            if self.bullet == "alpha":
                b = f"({'abcdefgh'[i]})"
            imgs.append(Text(it, size=self.size, width=self.width, bullet=b, color=self.color).image())
        return stack(imgs, self.spacing)


def stack(imgs, gap=10, align="left"):
    w = max(i.width for i in imgs)
    h = sum(i.height for i in imgs) + gap * (len(imgs) - 1)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    y = 0
    for i in imgs:
        x = (w - i.width) // 2 if align == "center" else 0
        out.alpha_composite(i, (x, y))
        y += i.height + gap
    return out


_mparser = MathTextParser("agg")


def _math_part(tex, size):
    r = _mparser.parse(f"${tex}$", dpi=72, prop=FontProperties(size=size))
    a = np.asarray(r.image)
    return a, int(round(r.height - r.depth)), a.shape[0] - int(round(r.height - r.depth))


class Math(El):
    """Math via matplotlib mathtext. `tex` may be a string or list of (tex, color)."""

    def __init__(self, tex, size=46, color="ink", **kw):
        super().__init__(**kw)
        self.parts = [(tex, color)] if isinstance(tex, str) else tex
        self.size = size

    def render(self):
        rendered = [(_math_part(t, self.size), col) for t, col in self.parts]
        asc = max(r[0][1] for r in rendered)
        desc = max(r[0][2] for r in rendered)
        gap = int(self.size * 0.12)
        w = sum(r[0][0].shape[1] for r in rendered) + gap * (len(rendered) - 1)
        img = Image.new("RGBA", (w + 8, asc + desc + 8), (0, 0, 0, 0))
        x = 4
        for (a, up, _dn), col in rendered:
            c = rgba(col)
            layer = np.zeros((a.shape[0], a.shape[1], 4), np.uint8)
            layer[..., 0], layer[..., 1], layer[..., 2] = c[0], c[1], c[2]
            layer[..., 3] = a
            img.alpha_composite(Image.fromarray(layer, "RGBA"), (x, 4 + asc - up))
            x += a.shape[1] + gap
        return img


class Pic(El):
    def __init__(self, src, width=None, height=None, **kw):
        super().__init__(**kw)
        self.src, self.w, self.h = src, width, height

    def render(self):
        im = self.src if isinstance(self.src, Image.Image) else Image.open(self.src)
        im = im.convert("RGBA")
        if self.w and not self.h:
            im = im.resize((self.w, int(im.height * self.w / im.width)), Image.LANCZOS)
        elif self.h and not self.w:
            im = im.resize((int(im.width * self.h / im.height), self.h), Image.LANCZOS)
        elif self.w and self.h:
            im = im.resize((self.w, self.h), Image.LANCZOS)
        return im


def as_img(x, size=32, width=None, center=False):
    if isinstance(x, El):
        return x.image()
    if isinstance(x, Image.Image):
        return x
    return Text(x, size=size, width=width, center=center).image()


class Row(El):
    def __init__(self, items, gap_x=30, valign="center", **kw):
        super().__init__(**kw)
        self.items, self.gap_x, self.valign = items, gap_x, valign

    def render(self):
        imgs = [as_img(i) for i in self.items]
        h = max(i.height for i in imgs)
        w = sum(i.width for i in imgs) + self.gap_x * (len(imgs) - 1)
        out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        x = 0
        for i in imgs:
            y = (h - i.height) // 2 if self.valign == "center" else 0
            out.alpha_composite(i, (x, y))
            x += i.width + self.gap_x
        return out


class Stack(El):
    def __init__(self, items, spacing=12, center=False, **kw):
        super().__init__(**kw)
        self.items, self.spacing, self.center = items, spacing, center

    def render(self):
        return stack([as_img(i) for i in self.items], self.spacing,
                     "center" if self.center else "left")


class Card(El):
    """Rounded panel with optional pill label."""

    def __init__(self, items, width=None, fill="card", outline="line", pad=28, label=None,
                 label_fill="gold", label_color="navy", spacing=12, radius=26, center=False,
                 min_h=None, **kw):
        super().__init__(**kw)
        self.items, self.width, self.fill, self.outline, self.pad = items, width, fill, outline, pad
        self.label, self.label_fill, self.label_color = label, label_fill, label_color
        self.spacing, self.radius, self.center, self.min_h = spacing, radius, center, min_h

    def render(self):
        if self.width:
            for it in self.items:
                if isinstance(it, Text) and it.width is None:
                    it.width = self.width - 2 * self.pad - 10
        inner = stack([as_img(i) for i in self.items], self.spacing,
                      "center" if self.center else "left")
        top = self.pad + (26 if self.label else 0)
        w = self.width or inner.width + 2 * self.pad
        h = max(inner.height + top + self.pad, self.min_h or 0)
        lab_h = 22 if self.label else 0
        img = Image.new("RGBA", (w + 8, h + lab_h + 8), (0, 0, 0, 0))
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([4, lab_h + 6, w + 2, lab_h + h + 4], self.radius,
                                             fill=(20, 40, 70, 40))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([2, lab_h + 2, w, lab_h + h], self.radius, fill=rgba(self.fill),
                            outline=rgba(self.outline), width=3)
        x = (w - inner.width) // 2 if self.center else self.pad
        img.alpha_composite(inner, (x, lab_h + top))
        if self.label:
            f = font("semi", 28)
            tw = int(f.getlength(self.label))
            d.rounded_rectangle([self.pad - 6, 2, self.pad + tw + 30, lab_h + 34], 22,
                                fill=rgba(self.label_fill))
            d.text((self.pad + 12, 4), self.label, font=f, fill=rgba(self.label_color))
        return img


class Table(El):
    def __init__(self, rows, colw, size=30, header=1, pad=16, head_fill=(214, 228, 238),
                 first_col_fill=None, row_min=0, highlight=(), **kw):
        super().__init__(**kw)
        self.highlight = highlight
        self.rows, self.colw, self.size, self.header, self.pad = rows, colw, size, header, pad
        self.head_fill, self.first_col_fill, self.row_min = head_fill, first_col_fill, row_min

    def render(self):
        cells = []
        for ri, row in enumerate(self.rows):
            rc = []
            for ci, cell in enumerate(row):
                w = self.colw[ci] - 2 * self.pad
                if isinstance(cell, str):
                    bold = ri < self.header
                    s = f"[b]{cell}[/b]" if bold else cell
                    rc.append(Text(s, size=self.size, width=w, center=True).image())
                elif cell is None:
                    rc.append(Image.new("RGBA", (1, 1), (0, 0, 0, 0)))
                else:
                    rc.append(as_img(cell))
            cells.append(rc)
        heights = [max(max(c.height for c in rc) + 2 * self.pad, self.row_min) for rc in cells]
        tw, th = sum(self.colw), sum(heights)
        img = Image.new("RGBA", (tw + 6, th + 6), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rectangle([2, 2, tw + 2, th + 2], fill=rgba("white"))
        y = 2
        for ri, rc in enumerate(cells):
            x = 2
            for ci, c in enumerate(rc):
                fill = None
                if ri < self.header:
                    fill = self.head_fill
                elif ci == 0 and self.first_col_fill:
                    fill = self.first_col_fill
                if fill:
                    d.rectangle([x, y, x + self.colw[ci], y + heights[ri]], fill=rgba(fill))
                cx = x + (self.colw[ci] - c.width) // 2
                img.alpha_composite(c, (int(cx), int(y + (heights[ri] - c.height) // 2)))
                x += self.colw[ci]
            y += heights[ri]
        # grid
        y = 2
        for hh in [0] + heights:
            y += hh
            d.line([2, y, tw + 2, y], fill=rgba((60, 70, 85)), width=2)
        x = 2
        for cw in [0] + self.colw:
            x += cw
            d.line([x, 2, x, th + 2], fill=rgba((60, 70, 85)), width=2)
        for ri in self.highlight:
            y0 = 2 + sum(heights[:ri])
            d.rectangle([3, y0 + 1, tw + 1, y0 + heights[ri] - 1], outline=rgba("orange"), width=5)
        return img


class Box(El):
    """Plain rectangle (e.g. highlight frame)."""

    def __init__(self, w, h, fill=None, outline="red", width=4, radius=12, **kw):
        super().__init__(**kw)
        self.w, self.h, self.fill, self.outline, self.width, self.radius = w, h, fill, outline, width, radius

    def render(self):
        img = Image.new("RGBA", (self.w + 8, self.h + 8), (0, 0, 0, 0))
        ImageDraw.Draw(img).rounded_rectangle(
            [4, 4, self.w + 4, self.h + 4], self.radius,
            fill=rgba(self.fill) if self.fill else None,
            outline=rgba(self.outline) if self.outline else None, width=self.width)
        return img


class Anim(El):
    """Element redrawn every frame: frame(t) -> RGBA image of fixed size."""
    anim = True

    def __init__(self, size, fn, **kw):
        super().__init__(**kw)
        self.size, self.fn = size, fn

    def render(self):
        return Image.new("RGBA", self.size, (0, 0, 0, 0))

    def frame(self, t):
        return self.fn(t)


# ---------------------------------------------------------------- slides
@dataclass
class Step:
    narration: str
    elements: list
    pause: float = 0.0
    tts: list = field(default_factory=list)  # filled later


class Slide:
    def __init__(self, kind="content", section=None, title=None, label=None, cols=None,
                 top=None):
        self.kind, self.section, self.title, self.label = kind, section, title, label
        self.cols = cols or {"F": (100, 1820)}
        self.top = top if top is not None else (232 if title else 175)
        if kind in ("example", "practice"):
            self.top = top if top is not None else 250
        self.steps: list[Step] = []

    def step(self, narration, *elements, pause=0.0):
        self.steps.append(Step(narration, list(elements), pause))
        return self


# ---------------------------------------------------------------- background art
def _dots(img, x0, y0, x1, y1, color, step=26, alpha_fn=None):
    d = ImageDraw.Draw(img)
    for y in range(y0, y1, step):
        for x in range(x0 + (step // 2 if (y // step) % 2 else 0), x1, step):
            a = alpha_fn(x, y) if alpha_fn else 90
            if a <= 0:
                continue
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=rgba(color, int(a)))


def draw_background(slide: Slide):
    img = Image.new("RGBA", (W, H), rgba("paper"))
    d = ImageDraw.Draw(img)
    # soft dotted texture bottom-right (echoes the PDF's page art)
    _dots(img, 1500, 600, W, 900, (236, 205, 120),
          alpha_fn=lambda x, y: 75 * max(0, (x - 1500) / 420) * max(0, (y - 600) / 300))
    if slide.kind in ("title", "section", "end"):
        return img
    # top-right chapter tag
    f = font("semi", 22)
    d.polygon([(1500, 28), (1880, 28), (1862, 74), (1482, 74)], fill=rgba("navy"))
    d.polygon([(1470, 28), (1494, 28), (1476, 74), (1452, 74)], fill=rgba("teal"))
    t = "CHEMISTRY 2  ·  CHAPTER 1"
    d.text((1681 - f.getlength(t) / 2, 37), t, font=f, fill=rgba("white"))
    if slide.section:
        num, name = slide.section
        # banner
        bx, by, bh = 96, 30, 66
        f2 = font("semi", 30)
        tw = int(f2.getlength(name))
        d.polygon([(bx + 40, by), (bx + 110 + tw, by), (bx + 150 + tw, by + bh / 2),
                   (bx + 110 + tw, by + bh), (bx + 40, by + bh)], fill=rgba("blue"))
        d.ellipse([bx - 12, by - 12, bx + 78, by + bh + 12], fill=rgba("teal"))
        d.ellipse([bx - 4, by - 4, bx + 70, by + bh + 4], outline=rgba("gold"), width=4,
                  fill=rgba((20, 95, 150)))
        f3 = font("med", 28)
        d.text((bx + 33 - f3.getlength(num) / 2, by + 14), num, font=f3, fill=rgba("white"))
        d.text((bx + 96, by + 13), name, font=f2, fill=rgba("white"))
    if slide.title and slide.kind == "content":
        f4 = font("head", 44)
        d.text((102, 136), slide.title, font=f4, fill=rgba((190, 200, 212)))
        d.text((100, 133), slide.title, font=f4, fill=rgba("navy"))
        tw = f4.getlength(slide.title)
        d.rounded_rectangle([100, 196, 100 + min(tw, 260), 203], 3, fill=rgba("gold"))
    if slide.kind == "example":
        d.rounded_rectangle([70, 150, 1850, 880], 34, outline=rgba((120, 132, 150)), width=3,
                            fill=rgba("paper"))
        f5 = font("head", 36)
        lab = slide.label
        tw = f5.getlength(lab)
        d.rounded_rectangle([90, 122, 140 + tw, 186], 24, fill=rgba((206, 224, 236)))
        d.text((115, 127), lab, font=f5, fill=rgba("navy"))
        if slide.title:
            f6 = font("med", 28)
            tw6 = f6.getlength(slide.title)
            d.rectangle([166 + tw, 140, 194 + tw + tw6, 162], fill=rgba("paper"))
            d.text((180 + tw, 132), slide.title, font=f6, fill=rgba("gray"))
    if slide.kind == "practice":
        d.rectangle([80, 130, 1840, 880], outline=rgba((60, 64, 72)), width=3, fill=rgba("paper"))
        for i in range(70):
            g = int(240 - 70 * abs(i - 35) / 35)
            d.line([120, 150 + i, 1800, 150 + i], fill=rgba((g, g + 3, g + 8)))
        f5 = font("head", 36)
        tw = f5.getlength(slide.label)
        d.text((960 - tw / 2, 160), slide.label, font=f5, fill=rgba("navy"))
    return img


def draw_title_card(slide, sub):
    img = draw_background(slide)
    d = ImageDraw.Draw(img)
    d.polygon([(0, 0), (820, 0), (1060, 640), (0, 640)], fill=rgba("teal"))
    d.polygon([(0, 0), (640, 0), (900, 640), (0, 640)], fill=rgba((20, 120, 160)))
    d.polygon([(1040, 560), (W, 560), (W, 760), (980, 760)], fill=rgba("gold"))
    d.polygon([(1000, 760), (W, 760), (W, 778), (994, 778)], fill=rgba((170, 150, 60)))
    d.text((120, 150), "CHAPTER", font=font("head", 110), fill=rgba("navy"))
    d.text((150, 260), "1", font=font("head", 300), fill=rgba("navy"))
    t = "REACTION KINETICS"
    f = font("head", 74)
    d.text((1840 - f.getlength(t), 612), t, font=f, fill=rgba("navy"))
    f2 = font("med", 36)
    for i, line in enumerate(sub):
        d.text((120, 830 + i * 52), line, font=f2, fill=rgba("navy" if i == 0 else "gray"))
    # flask icon (simple)
    fx, fy = 1400, 150
    d.rounded_rectangle([fx + 70, fy, fx + 130, fy + 150], 10, outline=rgba("navy"), width=8)
    d.polygon([(fx + 70, fy + 150), (fx + 130, fy + 150), (fx + 240, fy + 360), (fx - 40, fy + 360)],
              outline=rgba("navy"), fill=rgba((255, 255, 255)))
    d.line([(fx + 70, fy + 150), (fx - 40, fy + 360), (fx + 240, fy + 360), (fx + 130, fy + 150)],
           fill=rgba("navy"), width=8)
    d.polygon([(fx + 30, fy + 270), (fx + 170, fy + 270), (fx + 228, fy + 352), (fx - 28, fy + 352)],
              fill=rgba((230, 60, 160)))
    for (cx, cy, r) in [(fx + 60, fy + 310, 12), (fx + 110, fy + 290, 8), (fx + 150, fy + 320, 10),
                        (fx + 100, fy + 220, 9), (fx + 120, fy + 120, 7), (fx + 90, fy + 60, 11)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=rgba("teal"), width=4)
    return img


def draw_section_card(slide):
    img = draw_background(slide)
    d = ImageDraw.Draw(img)
    num, name = slide.section
    d.polygon([(0, 330), (1250, 330), (1400, 540), (1250, 750), (0, 750)], fill=rgba("blue"))
    d.polygon([(0, 750), (1250, 750), (1236, 770), (0, 770)], fill=rgba("gold"))
    d.ellipse([140, 360, 500, 720], fill=rgba("teal"))
    d.ellipse([162, 382, 478, 698], outline=rgba("gold"), width=10, fill=rgba((20, 95, 150)))
    f = font("head", 120)
    d.text((320 - f.getlength(num) / 2, 455), num, font=f, fill=rgba("white"))
    d.text((560, 400), "SUBTOPIC", font=font("semi", 40), fill=rgba((180, 225, 245)))
    words = name.split()
    for size in (70, 58, 48):
        f2 = font("head", size)
        lines, cur = [], ""
        for w in words:
            if f2.getlength((cur + " " + w).strip()) > 720:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        lines.append(cur)
        if len(lines) <= 2 or (size < 70 and len(lines) <= 3):
            break
    lh = int(size * 1.2)
    y0 = 460 if len(lines) <= 2 else 452
    for i, ln in enumerate(lines):
        d.text((560, y0 + i * lh), ln, font=f2, fill=rgba("white"))
    d.text((120, 130), "CHAPTER 1  ·  REACTION KINETICS", font=font("semi", 36), fill=rgba("navy"))
    return img


# ---------------------------------------------------------------- layout
def layout(slide: Slide):
    """Assign absolute (x, y) to every element, flowing per column."""
    cursors = {k: slide.top for k in slide.cols}
    placed = []
    for si, st in enumerate(slide.steps):
        for el in st.elements:
            img = el.image()
            if el.pos:
                x, y = el.pos
                if el.align == "center":
                    x -= img.width // 2
            else:
                col = el.col or next(iter(slide.cols))
                x0, x1 = slide.cols[col]
                if el.y is not None:
                    cursors[col] = el.y
                elif el.gap is not None:
                    cursors[col] += el.gap
                y = cursors[col]
                if el.align == "center":
                    x = x0 + (x1 - x0 - img.width) // 2 + el.dx
                elif el.align == "right":
                    x = x1 - img.width + el.dx
                else:
                    x = x0 + el.dx
                cursors[col] = y + img.height + 14
            placed.append((si, el, int(x), int(y)))
            if not el.anim and y + img.height > 895 and slide.kind not in ("title", "section"):
                print(f"  ! overflow: {slide.title or slide.label} step {si} bottom={y + img.height}")
    return placed


# ---------------------------------------------------------------- narration / TTS
SPOKEN_RE = re.compile(r"\{([^{}|]*)\|([^{}]*)\}")


def split_sentences(text):
    text = " ".join(text.split())
    if not text:
        return []
    # split on sentence end outside of {...}
    out, depth, cur = [], 0, ""
    i = 0
    while i < len(text):
        ch = text[i]
        cur += ch
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        elif ch in ".?!" and depth == 0 and (i + 1 == len(text) or text[i + 1] == " "):
            # avoid splitting decimals like 0.5 (no space follows) - handled by space check
            out.append(cur.strip())
            cur = ""
        i += 1
    if cur.strip():
        out.append(cur.strip())
    return out


def tokens(sentence):
    """-> list of (display, spoken) word-ish tokens."""
    toks, pos = [], 0
    for m in SPOKEN_RE.finditer(sentence):
        for w in sentence[pos:m.start()].split():
            toks.append((w, w))
        toks.append((m.group(1), m.group(2)))
        pos = m.end()
    for w in sentence[pos:].split():
        toks.append((w, w))
    # glue punctuation-only displays onto previous token
    out = []
    for dsp, spk in toks:
        if out and dsp and re.fullmatch(r"[,.;:!?)]+", dsp):
            out[-1] = (out[-1][0] + dsp, out[-1][1] + " " + spk)
        else:
            out.append((dsp, spk))
    return out


def spoken_text(sentence):
    return " ".join(s for _, s in tokens(sentence) if s.strip())


def display_text(sentence):
    s = " ".join(d for d, _ in tokens(sentence) if d)
    s = re.sub(r"\s+([,.;:!?)])", r"\1", s)
    s = re.sub(r"\(\s+", "(", s)
    return s


def _nwords(s):
    return len([w for w in re.findall(r"[\w'’]+", s)])


VOICE = "en-US-AvaNeural"
RATE = "-6%"
SR = 24000


async def _tts_one(text, path_mp3, path_json, sem):
    import certifi
    certifi.where = lambda: "/root/.ccr/ca-bundle.crt"
    import edge_tts
    async with sem:
        for attempt in range(5):
            try:
                comm = edge_tts.Communicate(text, VOICE, rate=RATE, boundary="WordBoundary")
                words = []
                with open(path_mp3 + ".part", "wb") as f:
                    async for ch in comm.stream():
                        if ch["type"] == "audio":
                            f.write(ch["data"])
                        elif ch["type"] == "WordBoundary":
                            words.append([ch["offset"] / 1e7, ch["duration"] / 1e7, ch["text"]])
                os.replace(path_mp3 + ".part", path_mp3)
                with open(path_json, "w") as f:
                    json.dump(words, f)
                return
            except Exception as e:  # network hiccup
                print("  tts retry", attempt, e)
                await asyncio.sleep(2 + attempt * 2)
        raise RuntimeError("TTS failed for: " + text)


def synth_all(slides, cache_dir):
    os.makedirs(cache_dir, exist_ok=True)
    jobs = []
    for sl in slides:
        for st in sl.steps:
            st.tts = []
            for sent in split_sentences(st.narration):
                spk = spoken_text(sent)
                key = hashlib.sha1(f"{VOICE}|{RATE}|{spk}".encode()).hexdigest()[:16]
                mp3 = os.path.join(cache_dir, key + ".mp3")
                js = os.path.join(cache_dir, key + ".json")
                st.tts.append(dict(sentence=sent, spoken=spk, mp3=mp3, json=js))
                if not (os.path.exists(mp3) and os.path.exists(js)):
                    jobs.append((spk, mp3, js))

    async def run():
        sem = asyncio.Semaphore(4)
        await asyncio.gather(*[_tts_one(t, m, j, sem) for t, m, j in jobs])

    if jobs:
        print(f"synthesising {len(jobs)} sentences...")
        asyncio.run(run())
    # decode
    for sl in slides:
        for st in sl.steps:
            for t in st.tts:
                wav = t["mp3"][:-4] + ".wav"
                if not os.path.exists(wav):
                    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", t["mp3"], "-ac", "1",
                                    "-ar", str(SR), wav], check=True)
                with wave.open(wav) as w:
                    pcm = np.frombuffer(w.readframes(w.getnframes()), np.int16)
                # trim leading/trailing near-silence
                thr = 300
                nz = np.nonzero(np.abs(pcm) > thr)[0]
                lead = 0
                if len(nz):
                    lead = max(0, nz[0] - int(0.03 * SR))
                    pcm = pcm[lead:min(len(pcm), nz[-1] + int(0.08 * SR))]
                t["pcm"] = pcm
                t["dur"] = len(pcm) / SR
                with open(t["json"]) as f:
                    t["words"] = [[o - lead / SR, d, x] for o, d, x in json.load(f)]


# ---------------------------------------------------------------- subtitles
MAX_CUE = 78


def chunk_sentence(sentence):
    """Split a sentence's tokens into subtitle chunks by display length."""
    toks = tokens(sentence)
    disp_len = lambda ts: len(strip_markup(" ".join(d for d, _ in ts)))  # noqa: E731
    if disp_len(toks) <= MAX_CUE:
        return [toks]
    n = math.ceil(disp_len(toks) / MAX_CUE)
    target = disp_len(toks) / n
    chunks, cur = [], []
    for i, tk in enumerate(toks):
        cur.append(tk)
        L = disp_len(cur)
        rest = toks[i + 1:]
        if not rest:
            break
        punct = tk[0].endswith((",", ";", ":"))
        if (L >= target * 0.8 and punct) or L >= target * 1.12 or disp_len(cur + [rest[0]]) > MAX_CUE:
            if disp_len(rest) < 14:  # don't leave a tiny orphan
                continue
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return chunks


@dataclass
class Cue:
    start: float
    end: float
    text: str


def sentence_cues(t, t0):
    chunks = chunk_sentence(t["sentence"])
    words = t["words"]
    nwords = [_nwords(" ".join(s for _, s in ch)) for ch in chunks]
    total_w = sum(nwords)
    cues, acc = [], 0
    starts = []
    for k, ch in enumerate(chunks):
        if words and total_w:
            idx = min(len(words) - 1, int(round(acc * len(words) / total_w)))
            starts.append(t0 + max(0.0, words[idx][0]) if k else t0)
        else:
            starts.append(t0 + t["dur"] * acc / max(1, total_w))
        acc += nwords[k]
    for k, ch in enumerate(chunks):
        end = starts[k + 1] if k + 1 < len(chunks) else t0 + t["dur"] + 0.25
        txt = " ".join(d for d, _ in ch)
        txt = re.sub(r"\s+([,.;:!?)])", r"\1", txt)
        cues.append(Cue(starts[k], end, txt))
    return cues


def wrap_cue(text, f, maxw=1640):
    words = text.split()
    if f.getlength(text) <= maxw:
        # balance into 2 lines if long
        if f.getlength(text) > maxw * 0.62 and len(words) > 4:
            best, bi = 1e9, 1
            for i in range(1, len(words)):
                a, b = " ".join(words[:i]), " ".join(words[i:])
                diff = abs(f.getlength(a) - f.getlength(b))
                if diff < best:
                    best, bi = diff, i
            return [" ".join(words[:bi]), " ".join(words[bi:])]
        return [text]
    lines, cur = [], ""
    for w in words:
        if f.getlength((cur + " " + w).strip()) > maxw:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return lines


_cue_cache: dict = {}


def cue_image(text):
    if text in _cue_cache:
        return _cue_cache[text]
    f = font("body", 38)
    lines = wrap_cue(text, f)
    lh = 52
    w = int(max(f.getlength(l) for l in lines)) + 56
    h = lh * len(lines) + 26
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 14, fill=(10, 18, 32, 205))
    for i, l in enumerate(lines):
        x = (w - f.getlength(l)) / 2
        d.text((x, 12 + i * lh), l, font=f, fill=(255, 255, 255, 255))
    _cue_cache[text] = img
    return img


def srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


# ---------------------------------------------------------------- timeline
LEAD = 0.45      # after a step starts, before speech
SENT_GAP = 0.32  # between sentences
TAIL = 0.55      # after last sentence of a step
XFADE = 0.6      # slide crossfade
FADE = 0.55      # element reveal
WIPE = 1.4       # wipe reveal for graphs


def build_timeline(slides):
    t = 0.0
    cues, clips = [], []
    for sl in slides:
        sl.t0 = t
        t += XFADE * 0.5
        for st in sl.steps:
            st.t0 = t
            cur = t + LEAD
            for k, s in enumerate(st.tts):
                clips.append((cur, s["pcm"]))
                cues.extend(sentence_cues(s, cur))
                cur += s["dur"] + (SENT_GAP if k + 1 < len(st.tts) else 0)
            end = cur + TAIL + st.pause
            if not st.tts:
                end = t + max(1.2, st.pause)
            st.t1 = end
            t = end
        sl.t1 = t
    # tidy cues: no overlaps, min duration
    cues.sort(key=lambda c: c.start)
    for i in range(len(cues) - 1):
        cues[i].end = min(cues[i].end, cues[i + 1].start - 0.02)
    return t, cues, clips


# ---------------------------------------------------------------- rendering
def ease(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


class Renderer:
    def __init__(self, slides):
        self.slides = slides

    def slide_assets(self, sl):
        if sl.kind == "title":
            bg = draw_title_card(sl, sl.sub)
        elif sl.kind == "section":
            bg = draw_section_card(sl)
        else:
            bg = draw_background(sl)
        placed = layout(sl)
        layers, anims = [], []
        for si in range(len(sl.steps)):
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            box = None
            wipe = False
            for (s, el, x, y) in placed:
                if s != si:
                    continue
                if el.anim:
                    anims.append((si, el, x, y))
                    continue
                img = el.image()
                layer.alpha_composite(img, (x, y))
                b = (x, y, x + img.width, y + img.height)
                box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]),
                                             max(box[2], b[2]), max(box[3], b[3]))
                wipe = wipe or el.reveal == "wipe"
            layers.append((layer, box, wipe))
        states = [bg]
        for layer, _, _ in layers:
            s = states[-1].copy()
            s.alpha_composite(layer)
            states.append(s)
        return states, layers, anims

    def preview(self, out_dir, only=None):
        os.makedirs(out_dir, exist_ok=True)
        for i, sl in enumerate(self.slides):
            if only is not None and i not in only:
                continue
            states, layers, anims = self.slide_assets(sl)
            fr = states[-1].copy()
            for si, el, x, y in anims:
                fr.alpha_composite(el.frame(1.7), (x, y))
            fr.convert("RGB").save(os.path.join(out_dir, f"slide_{i:02d}.png"))

    def render(self, total, cues, out_path):
        nframes = int(math.ceil(total * FPS))
        cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
               "-tune", "stillimage", "-crf", "21", "-pix_fmt", "yuv420p", "-g", str(FPS * 4),
               out_path]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        ci = 0
        prev_last = None
        frame_no = 0
        for idx, sl in enumerate(self.slides):
            states, layers, anims = self.slide_assets(sl)
            f_end = int(round(sl.t1 * FPS)) if idx + 1 < len(self.slides) else nframes
            cache_key, cache_bytes = None, None
            last_clean = None
            print(f"  render slide {idx + 1}/{len(self.slides)}  t={sl.t0:7.1f}s")
            while frame_no < f_end:
                t = frame_no / FPS
                k = 0
                for j, st in enumerate(sl.steps):
                    if t >= st.t0 - 1e-9:
                        k = j
                local = t - sl.steps[k].t0
                layer, box, wipe = layers[k]
                dyn = False
                rev_t = WIPE if wipe else FADE
                if local < rev_t and box is not None:
                    dyn = True
                    fr = states[k].copy()
                    a = ease(local / rev_t)
                    if wipe:
                        xcut = int(box[0] + (box[2] - box[0]) * a)
                        part = layer.crop((0, 0, max(1, xcut), H))
                        fr.alpha_composite(part, (0, 0))
                    else:
                        lay = layer
                        if a < 1:
                            arr = np.asarray(layer).copy()
                            arr[..., 3] = (arr[..., 3].astype(np.float32) * a).astype(np.uint8)
                            lay = Image.fromarray(arr, "RGBA")
                        off = int((1 - a) * 18)
                        fr.alpha_composite(lay.crop((0, 0, W, H - off)), (0, off))
                    base_key = None
                else:
                    fr = states[k + 1]
                    base_key = k
                live = [(si, el, x, y) for (si, el, x, y) in anims if si <= k]
                if live:
                    dyn = True
                    fr = fr.copy()
                    for si, el, x, y in live:
                        fr.alpha_composite(el.frame(t - sl.steps[si].t0), (x, y))
                # slide crossfade
                if prev_last is not None and t - sl.t0 < XFADE:
                    a = ease((t - sl.t0) / XFADE)
                    fr = Image.blend(prev_last, fr if fr.mode == "RGBA" else fr.convert("RGBA"), a)
                    dyn = True
                last_clean = fr
                # subtitles
                while ci < len(cues) and cues[ci].end <= t:
                    ci += 1
                cue = cues[ci] if ci < len(cues) and cues[ci].start <= t < cues[ci].end else None
                key = (idx, base_key, cue.text if cue else None)
                if not dyn and key == cache_key:
                    proc.stdin.write(cache_bytes)
                else:
                    out = fr.copy() if cue else fr
                    if cue:
                        ci_img = cue_image(cue.text)
                        out.alpha_composite(ci_img, ((W - ci_img.width) // 2, 1040 - ci_img.height))
                    b = out.convert("RGB").tobytes()
                    proc.stdin.write(b)
                    if not dyn:
                        cache_key, cache_bytes = key, b
                    else:
                        cache_key = None
                frame_no += 1
            prev_last = last_clean.convert("RGBA")
        proc.stdin.close()
        proc.wait()


def write_audio(total, clips, path):
    buf = np.zeros(int(math.ceil(total * SR)) + SR, np.float32)
    for t0, pcm in clips:
        s = int(round(t0 * SR))
        buf[s:s + len(pcm)] += pcm.astype(np.float32)
    peak = np.max(np.abs(buf)) or 1
    buf = buf * min(1.0, 0.92 * 32767 / peak)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(buf.astype(np.int16).tobytes())


def write_srt(cues, path):
    with open(path, "w", encoding="utf-8") as f:
        for i, c in enumerate(cues, 1):
            f.write(f"{i}\n{srt_time(c.start)} --> {srt_time(c.end)}\n{c.text}\n\n")
