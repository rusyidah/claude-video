"""Graphs (matplotlib) and the collision animation used by script.py."""
from __future__ import annotations

import math
import os

import numpy as np
from PIL import Image, ImageDraw

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from engine import C, font, rgba  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build", "graphs")
os.makedirs(OUT, exist_ok=True)

INK = "#1c202a"
RED = "#d62626"
BLUE = "#1f4fd6"
NAVY = "#0d2240"
PURPLE = "#682cd6"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 16, "axes.linewidth": 2.2,
    "axes.edgecolor": INK, "text.color": INK, "mathtext.fontset": "dejavusans",
})


def _save(fig, name):
    p = os.path.join(OUT, name + ".png")
    fig.savefig(p, dpi=100, facecolor=(250 / 255, 251 / 255, 253 / 255))
    plt.close(fig)
    return p


def _axes(fig, rect=(0.12, 0.14, 0.82, 0.8)):
    ax = fig.add_axes(rect)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_xticks([])
    ax.set_yticks([])
    # arrow heads on axes
    ax.plot(1, 0, ">", color=INK, transform=ax.transAxes, clip_on=False, ms=9)
    ax.plot(0, 1, "^", color=INK, transform=ax.transAxes, clip_on=False, ms=9)
    return ax


def conc_time():
    fig = plt.figure(figsize=(6.6, 4.6))
    ax = _axes(fig, (0.14, 0.14, 0.8, 0.78))
    t = np.linspace(0, 10, 300)
    ax.plot(t, 0.15 + 0.85 * np.exp(-0.75 * t), color=RED, lw=3.5)
    ax.plot(t, 0.85 * (1 - np.exp(-0.75 * t)), color=BLUE, lw=3.5)
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 1.08)
    ax.text(6.2, 0.9, "Products", color=BLUE, fontsize=19, weight="bold")
    ax.text(6.2, 0.21, "Reactants", color=RED, fontsize=19, weight="bold")
    ax.set_xlabel("Time", fontsize=19)
    ax.set_ylabel("Concentration", fontsize=19)
    return _save(fig, "conc_time")


def rate_vs_conc(order):
    fig = plt.figure(figsize=(3.6, 2.5))
    ax = _axes(fig, (0.18, 0.16, 0.76, 0.76))
    x = np.linspace(0, 1, 100)
    y = {0: np.full_like(x, 0.55), 1: 0.08 + 0.85 * x, 2: 0.04 + 0.9 * x ** 2.6}[order]
    ax.plot(x[2:], y[2:], color=BLUE, lw=3.2)
    ax.set_xlim(0, 1.05)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("[A]", fontsize=16, labelpad=2)
    ax.set_ylabel("Rate", fontsize=16, labelpad=2)
    return _save(fig, f"rate_vs_conc_{order}")


def conc_vs_time(order):
    fig = plt.figure(figsize=(4.6, 3.3))
    ax = _axes(fig, (0.2, 0.17, 0.75, 0.76))
    A0, k = 1.0, 1.0
    if order == 0:
        t = np.linspace(0, 1.0, 100)
        A = A0 - t
        t1, t2 = 0.5, 0.75
        note = r"$t_2=\frac{1}{2}t_1$"
    elif order == 1:
        t = np.linspace(0, 4, 200)
        A = np.exp(-t * 1.1)
        t1 = math.log(2) / 1.1
        t2 = 2 * t1
        note = r"$t_1=t_2=t_{\frac{1}{2}}$"
    else:
        t = np.linspace(0, 6.5, 200)
        A = 1 / (1 + 2.0 * t)
        t1 = 0.5
        t2 = 1.5
        note = r"$t_2=2t_1$"
    ax.plot(t, A, color=BLUE, lw=3)
    xmax = t[-1] * 1.08
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, 1.12)
    for lvl, tt in ((0.5, t1), (0.25, t2)):
        ax.plot([0, tt], [lvl, lvl], "--", color="#5a6cff", lw=1.8)
        ax.plot([tt, tt], [0, lvl], "--", color="#5a6cff", lw=1.8)
    ax.set_yticks([1, 0.5, 0.25])
    ax.set_yticklabels([r"$[A_0]$", r"$\frac{[A_0]}{2}$", r"$\frac{[A_0]}{4}$"], fontsize=15)
    ax.set_xticks([t1, t2] if order else [0.5, 0.75])
    lab1 = "$t_1$"
    lab2 = "$t_1+t_2$" if order else "$t_1+t_2$"
    ax.set_xticklabels([lab1, lab2], fontsize=14)
    ax.tick_params(length=0, pad=4)
    ax.text(xmax * 0.42, 0.78, note, fontsize=19, color=NAVY)
    ax.set_xlabel("t", fontsize=16, labelpad=0)
    ax.set_ylabel("[A]", fontsize=16, labelpad=2)
    return _save(fig, f"conc_vs_time_{order}")


def _profile(R, P, Pr, x):
    y = np.empty_like(x)
    for i, v in enumerate(x):
        if v < 2:
            y[i] = R
        elif v < 4.5:
            s = (v - 2) / 2.5
            y[i] = R + (P - R) * (1 - math.cos(math.pi * s)) / 2
        elif v < 7:
            s = (v - 4.5) / 2.5
            y[i] = P + (Pr - P) * (1 - math.cos(math.pi * s)) / 2
        else:
            y[i] = Pr
    return y


def energy_profile(kind="exo", name="profile", show_rev=True, values=None, xlabel="Progress of Reaction",
                   size=(8.0, 4.9)):
    R, P, Pr = (4.0, 9.0, 1.5) if kind == "exo" else (2.0, 9.0, 4.5)
    fig = plt.figure(figsize=size)
    ax = _axes(fig, (0.08, 0.13, 0.9, 0.8))
    x = np.linspace(0, 9.6, 400)
    ax.plot(x, _profile(R, P, Pr, x), color=INK, lw=3)
    ax.set_xlim(0, 12.4)
    ax.set_ylim(0, 10.6)
    ax.set_xlabel(xlabel, fontsize=18)
    ax.set_ylabel("Energy", fontsize=18)
    ax.text(0.25, R + 0.3, "Reactants\nA + B", fontsize=15, ha="left")
    if kind == "exo":
        ax.text(7.15, Pr - 1.25, "Products\nC + D", fontsize=15, ha="left")
    else:
        ax.text(6.9, Pr + 0.3, "Products\nC + D", fontsize=15, ha="left")
    ax.text(4.5, P + 0.55, "Transition state", fontsize=15, ha="center",
            bbox=dict(boxstyle="round,pad=0.2", fc="#fff35c", ec="none"))
    # dashed reference lines
    ax.plot([2, 10.2], [R, R], "--", color="#6b7280", lw=1.4)
    ax.plot([4.5, 10.2], [P, P], ":", color="#9ca3af", lw=1.4)
    ax.plot([7, 10.2], [Pr, Pr], "--", color="#6b7280", lw=1.4)
    arrow = dict(arrowstyle="<|-|>", color=RED, lw=2.4, mutation_scale=16)
    vf = values.get("Eaf") if values else None
    xf = 8.9
    ax.annotate("", xy=(xf, P), xytext=(xf, R), arrowprops=arrow)
    yf = (P + R) / 2 + (1.3 if kind == "endo" else 0.2)
    ax.text(xf - 0.15, yf, r"$E_{a(forward)}$" + (f"\n= {vf}" if vf else ""), color=RED, fontsize=16,
            ha="right", va="center")
    if show_rev:
        xr = 10.0
        ax.annotate("", xy=(xr, P), xytext=(xr, Pr), arrowprops=arrow)
        vr = values.get("Ear") if values else None
        ax.text(xr + 0.12, (P + Pr) / 2, r"$E_{a(reverse)}$" + (f"\n= {vr}" if vr else ""), color=RED,
                fontsize=16, ha="left", va="center")
    xh = 7.6
    ax.annotate("", xy=(xh, Pr), xytext=(xh, R),
                arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=2.0, mutation_scale=14))
    vh = values.get("dH") if values else None
    ax.text(xh - 0.15, (R + Pr) / 2, r"$\Delta H$" + (f" = {vh}" if vh else ""), fontsize=16,
            color=PURPLE if vh else INK, ha="right", va="center")
    return _save(fig, name)


def fig_1_2():
    """Figure 1.2: single energy profile with Ea and dH (exothermic)."""
    R, P, Pr = 4.0, 9.0, 1.5
    fig = plt.figure(figsize=(7.4, 5.0))
    ax = _axes(fig, (0.1, 0.13, 0.86, 0.78))
    x = np.linspace(0, 9.5, 400)
    ax.plot(x, _profile(R, P, Pr, x), color=INK, lw=3)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 11.3)
    ax.set_xlabel("Reaction Coordinate", fontsize=18)
    ax.set_ylabel("Energy", fontsize=18)
    ax.text(0.25, R + 0.3, "Reactants", fontsize=16)
    ax.text(7.3, Pr + 0.3, "Products", fontsize=16)
    ax.text(4.5, P + 1.45, "Activated complex", fontsize=15, ha="center")
    ax.text(4.5, P + 0.55, "Transition state", fontsize=15, ha="center",
            bbox=dict(boxstyle="round,pad=0.2", fc="#fff35c", ec="none"))
    ax.plot([2, 6], [R, R], "--", color="#6b7280", lw=1.4)
    ax.annotate("", xy=(4.5, P - 0.05), xytext=(4.5, R),
                arrowprops=dict(arrowstyle="-|>", color=RED, lw=2.8, mutation_scale=18))
    ax.text(4.68, 6.4, r"$E_a$", fontsize=20, color=RED)
    ax.annotate("", xy=(5.6, Pr), xytext=(5.6, R),
                arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=2, mutation_scale=14))
    ax.text(5.75, 2.5, r"$\Delta H$", fontsize=18)
    return _save(fig, "fig_1_2")


# ---------------------------------------------------------------- collision animation
def collision_panel(mode, w=540, h=330):
    """mode: 'effective' | 'orientation' | 'energy'. Returns fn(t)->RGBA image.

    Reaction drawn: A + B-C -> A-B + C (green A, red B, blue C).
    """
    title = {"effective": "Enough energy + right orientation",
             "orientation": "Wrong orientation",
             "energy": "Not enough energy"}[mode]
    result = {"effective": "EFFECTIVE  →  product formed",
              "orientation": "Ineffective  →  bounce off",
              "energy": "Ineffective  →  bounce off"}[mode]
    col_res = C["green"] if mode == "effective" else C["red"]
    GR, RR, BR = 34, 38, 32
    green, red, blue = (34, 170, 90), (220, 60, 60), (40, 100, 220)
    period = 4.6
    cy = 150
    bond = RR + BR - 4

    LETTER = {green: "A", red: "B", blue: "C"}

    def atom(d, x, y, r, c):
        d.ellipse([x - r + 3, y - r + 5, x + r + 3, y + r + 5], fill=(0, 0, 0, 40))
        d.ellipse([x - r, y - r, x + r, y + r], fill=c + (255,), outline=(30, 30, 40, 255), width=2)
        d.ellipse([x - r * 0.55, y - r * 0.6, x - r * 0.05, y - r * 0.15], fill=(255, 255, 255, 110))
        fl = font("bodyb", int(r * 0.95))
        L = LETTER[c]
        d.text((x - fl.getlength(L) / 2, y - r * 0.62), L, font=fl, fill=(255, 255, 255, 255))

    def frame(t):
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([0, 0, w - 1, h - 1], 22, fill=(255, 255, 255, 255),
                            outline=rgba(col_res), width=4)
        f = font("semi", 24)
        d.text(((w - f.getlength(title)) / 2, 12), title, font=f, fill=rgba("navy"))
        tt = t % period
        tc = 1.7  # collision time
        fast = mode != "energy"
        speed = 150 if fast else 70
        mol_x0 = 320  # left atom centre of the molecule
        # approach positions so G touches molecule at tc
        contact = mol_x0 - (GR + (RR if mode != "orientation" else BR)) + 2
        if tt < tc:
            gx = contact - speed * (tc - tt)
            mx = mol_x0
            joined = False
        else:
            dt = tt - tc
            if mode == "effective":
                gx = contact - 55 * dt
                mx = mol_x0 - 55 * dt
                joined = True
            else:
                gx = contact - speed * 0.9 * dt
                mx = mol_x0 + 30 * dt
                joined = False
        if mode == "orientation":
            left_c, left_r, right_c, right_r = blue, BR, red, RR
        else:
            left_c, left_r, right_c, right_r = red, RR, blue, BR
        # speed lines
        if tt < tc:
            for k in range(3 if fast else 1):
                yy = cy - 12 + k * 12
                d.line([gx - GR - 18 - (40 if fast else 18), yy, gx - GR - 10, yy],
                       fill=(120, 130, 150, 200), width=3)
        if joined:
            bx = mol_x0 + bond + 120 * (tt - tc)  # B flies off right
            # bond G-R
            d.line([gx, cy, mx, cy], fill=(90, 90, 100, 255), width=9)
            atom(d, gx, cy, GR, green)
            atom(d, mx, cy, RR, red)
            atom(d, bx, cy, BR, blue)
            if tt - tc < 0.5:
                a = int(255 * (1 - (tt - tc) / 0.5))
                cx0 = mol_x0 - RR
                for ang in range(0, 360, 30):
                    r1, r2 = 40, 70 + 30 * (tt - tc)
                    d.line([cx0 + r1 * math.cos(math.radians(ang)), cy + r1 * math.sin(math.radians(ang)),
                            cx0 + r2 * math.cos(math.radians(ang)), cy + r2 * math.sin(math.radians(ang))],
                           fill=(250, 190, 40, a), width=5)
        else:
            d.line([mx, cy, mx + bond, cy], fill=(90, 90, 100, 255), width=9)
            atom(d, mx, cy, left_r, left_c)
            atom(d, mx + bond, cy, right_r, right_c)
            atom(d, gx, cy, GR, green)
            if tc <= tt < tc + 0.35:
                cx0 = gx + GR
                d.text((cx0 - 22, cy - 80), "bump", font=font("semi", 22), fill=(120, 120, 130, 255))
        # legend + result
        f2 = font("body", 20)
        if tt > tc + 0.2:
            fr = font("bodyb", 24)
            d.text(((w - fr.getlength(result)) / 2, h - 92), result, font=fr, fill=rgba(col_res))
        leg = "A + B–C → A–B + C"
        d.text(((w - f2.getlength(leg)) / 2, h - 46), leg, font=f2, fill=rgba("gray"))
        return img

    return frame


def gas_box(w=680, h=520, n=14, seed=3):
    """Particles in random motion; a yellow flash marks each collision."""
    rng = np.random.default_rng(seed)
    r = 17
    lo_x, hi_x, lo_y, hi_y = 20 + r, w - 20 - r, 20 + r, h - 70 - r
    P = rng.uniform([lo_x, lo_y], [hi_x, hi_y], size=(n, 2))
    ang = rng.uniform(0, 2 * np.pi, n)
    spd = rng.uniform(60, 140, n)
    V = np.stack([np.cos(ang) * spd, np.sin(ang) * spd], 1)
    cols = [(220, 60, 60) if i % 2 else (40, 100, 220) for i in range(n)]

    def refl(x0, v, t, lo, hi):
        L = hi - lo
        p = (x0 - lo + v * t) % (2 * L)
        return lo + (2 * L - p if p > L else p)

    def frame(t):
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([0, 0, w - 1, h - 1], 24, fill=(255, 255, 255, 255), outline=rgba("teal"), width=4)
        pos = np.array([[refl(P[i, 0], V[i, 0], t, lo_x, hi_x), refl(P[i, 1], V[i, 1], t, lo_y, hi_y)]
                        for i in range(n)])
        for i in range(n):
            for j in range(i + 1, n):
                dd = np.hypot(*(pos[i] - pos[j]))
                if dd < 2 * r + 6:
                    cx, cy = (pos[i] + pos[j]) / 2
                    for a in range(0, 360, 45):
                        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
                        d.line([cx + 14 * ca, cy + 14 * sa, cx + 34 * ca, cy + 34 * sa], fill=(250, 190, 40, 255),
                               width=4)
        for i in range(n):
            x, y = pos[i]
            d.ellipse([x - r + 2, y - r + 4, x + r + 2, y + r + 4], fill=(0, 0, 0, 35))
            d.ellipse([x - r, y - r, x + r, y + r], fill=cols[i] + (255,), outline=(30, 30, 40, 255), width=2)
            d.ellipse([x - r * 0.5, y - r * 0.55, x - r * 0.05, y - r * 0.15], fill=(255, 255, 255, 120))
        f = font("semi", 24)
        lab = "Particles move randomly and collide"
        d.text(((w - f.getlength(lab)) / 2, h - 52), lab, font=f, fill=rgba("navy"))
        return img

    return frame
