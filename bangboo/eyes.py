"""Bangboo eyes — aset mata: semua 11 ekspresi.

PENTING: geometri di modul ini adalah aset. Jangan diubah tanpa sengaja.
Referensi visual identik: assets/eyes.svg

Ekspresi: default, senang, ceria, memelas, jahil, excited,
          datar, wink, sedih, marah, mati
"""
import math

from .config import (GREEN, EYE_RADIUS, EYE_HALF_GAP, EYE_CY_RATIO,
                     STROKE, MIN_SCALE, BASE_W, BASE_H)


class Geom:
    """Geometri mata untuk ukuran window tertentu (auto-scale)."""
    __slots__ = ("w", "h", "s", "L", "R", "cy", "rad", "sw")

    def __init__(self, w, h):
        self.w, self.h = w, h
        s = max(MIN_SCALE, min(w / BASE_W, h / BASE_H))
        self.s = s
        self.rad = EYE_RADIUS * s
        self.sw = max(4, int(STROKE * s))
        cx = w / 2
        self.cy = h * EYE_CY_RATIO
        self.L = cx - EYE_HALF_GAP * s
        self.R = cx + EYE_HALF_GAP * s


def compute_geom(w, h):
    return Geom(w, h)


def _rot(px, py, cx, cy, deg):
    a = math.radians(deg)
    dx, dy = px - cx, py - cy
    return (cx + dx * math.cos(a) - dy * math.sin(a),
            cy + dx * math.sin(a) + dy * math.cos(a))


def _arc_pts(cx, cy, r, bulge="up", tilt=0, n=26):
    pts = []
    for i in range(n + 1):
        t = math.pi * i / n
        x = cx + r * math.cos(t)
        y = cy - r * math.sin(t) if bulge == "up" else cy + r * math.sin(t)
        if tilt:
            x, y = _rot(x, y, cx, cy, tilt)
        pts.append((x, y))
    return pts


def draw(canvas, name, g, color=GREEN):
    """Gambar sepasang mata `name` ke `canvas` memakai geometri `g`."""
    cy, r, sw, s = g.cy, g.rad, g.sw, g.s

    def circle(cx):
        canvas.create_oval(cx - r, cy - r, cx + r, cy + r, outline=color, width=sw)

    def curve(pts):
        flat = [c for p in pts for c in p]
        canvas.create_line(*flat, fill=color, width=sw,
                           capstyle="round", joinstyle="round", smooth=True)

    def chevron(cx, direction):
        if direction == "r":
            p = [(cx - 16 * s, cy - 24 * s), (cx + 18 * s, cy), (cx - 16 * s, cy + 24 * s)]
        else:
            p = [(cx + 16 * s, cy - 24 * s), (cx - 18 * s, cy), (cx + 16 * s, cy + 24 * s)]
        flat = [c for pt in p for c in pt]
        canvas.create_line(*flat, fill=color, width=sw,
                           capstyle="round", joinstyle="round")

    def dash(cx):
        canvas.create_line(cx - 26 * s, cy, cx + 26 * s, cy, fill=color,
                           width=sw, capstyle="round")

    def slash(cx, down_inner):
        if down_inner:
            x1, y1, x2, y2 = cx - 22 * s, cy - 14 * s, cx + 22 * s, cy + 14 * s
        else:
            x1, y1, x2, y2 = cx - 22 * s, cy + 14 * s, cx + 22 * s, cy - 14 * s
        canvas.create_line(x1, y1, x2, y2, fill=color, width=sw, capstyle="round")

    def cross(cx):
        canvas.create_line(cx - 16 * s, cy - 16 * s, cx + 16 * s, cy + 16 * s,
                           fill=color, width=sw, capstyle="round")
        canvas.create_line(cx - 16 * s, cy + 16 * s, cx + 16 * s, cy - 16 * s,
                           fill=color, width=sw, capstyle="round")

    L, R = g.L, g.R
    if name == "default":
        circle(L); circle(R)
    elif name == "senang":
        curve(_arc_pts(L, cy, r, "up")); curve(_arc_pts(R, cy, r, "up"))
    elif name == "ceria":
        curve(_arc_pts(L, cy, r, "down")); curve(_arc_pts(R, cy, r, "down"))
    elif name == "memelas":
        curve(_arc_pts(L, cy, r, "down", tilt=-30))
        curve(_arc_pts(R, cy, r, "down", tilt=30))
    elif name == "jahil":
        curve(_arc_pts(L, cy, r, "down", tilt=30))
        curve(_arc_pts(R, cy, r, "down", tilt=-30))
    elif name == "excited":
        chevron(L, "r"); chevron(R, "l")
    elif name == "datar":
        dash(L); dash(R)
    elif name == "wink":
        circle(L); chevron(R, "l")
    elif name == "marah":
        slash(L, True); slash(R, False)
    elif name == "sedih":
        slash(L, False); slash(R, True)
    elif name == "mati":
        cross(L); cross(R)
