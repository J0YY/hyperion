"""Hyperion — shared 3blue1brown-style theme + real CR3BP math.

Every scene imports from here so colors, fonts, the camera background, and the
physics are identical across the whole film. The math (omega, Lagrange points,
zero-velocity curves) is the genuine Circular Restricted Three-Body Problem so
the geometry on screen is physically correct, not hand-drawn.
"""

from __future__ import annotations

import numpy as np
from manim import *
from scipy.optimize import brentq

# ---------------------------------------------------------------------------
# Palette  (deep-space void, glowing ink, 3b1b accents)
# ---------------------------------------------------------------------------
BG      = "#0c0e12"   # near-black background
INK     = "#ECECEC"   # primary text
MUTED   = "#9099A2"   # secondary text
FAINT   = "#5A626C"   # grid / de-emphasis

BLUE    = "#5C9DED"   # 3b1b blue
SKY     = "#7FC8F8"
TEAL    = "#36C5B0"   # stable manifold
GREEN   = "#5BD17B"
ORANGE  = "#EE9B3A"   # unstable manifold
RED     = "#E25A4F"
YELLOW  = "#F2C14E"   # emphasis / Lagrange
PURPLE  = "#A98BF5"
PINK    = "#E07AC0"

SUN     = "#F6C453"
EARTH   = "#5C9DED"
MOON    = "#C6CBD2"

# ---------------------------------------------------------------------------
# Physics — Circular Restricted Three-Body Problem (nondimensional)
# ---------------------------------------------------------------------------
MU_EARTH_MOON = 0.01215058560962404
MU_SUN_EARTH  = 3.0034805965e-06


def omega(x, y, mu=MU_EARTH_MOON):
    """Effective potential Omega(x,y) in the rotating frame (z = 0 slice)."""
    r1 = np.sqrt((x + mu) ** 2 + y * y)
    r2 = np.sqrt((x - 1 + mu) ** 2 + y * y)
    return 0.5 * (x * x + y * y) + (1 - mu) / r1 + mu / r2 + 0.5 * mu * (1 - mu)


def domega_dx(x, mu=MU_EARTH_MOON):
    r1 = abs(x + mu)
    r2 = abs(x - 1 + mu)
    return x - (1 - mu) * (x + mu) / r1 ** 3 - mu * (x - 1 + mu) / r2 ** 3


def lagrange_points(mu=MU_EARTH_MOON):
    """Five Lagrange points as (x, y) tuples. Collinear by root-find, triangular closed-form."""
    eps = 1e-6
    L1 = brentq(domega_dx, -mu + eps, 1 - mu - eps, args=(mu,), xtol=1e-14)
    L2 = brentq(domega_dx, 1 - mu + eps, 2.0, args=(mu,), xtol=1e-14)
    L3 = brentq(domega_dx, -2.0, -mu - eps, args=(mu,), xtol=1e-14)
    return {
        "L1": (L1, 0.0),
        "L2": (L2, 0.0),
        "L3": (L3, 0.0),
        "L4": (0.5 - mu, np.sqrt(3) / 2),
        "L5": (0.5 - mu, -np.sqrt(3) / 2),
    }


def jacobi_at(x, y, mu=MU_EARTH_MOON):
    """Jacobi constant of a body sitting still at (x, y):  C_J = 2 Omega."""
    return 2 * omega(x, y, mu)


# ---------------------------------------------------------------------------
# Reusable mobjects
# ---------------------------------------------------------------------------
def starfield(n=140, width=14.2, height=8.0, seed=7):
    """A faint scatter of stars for deep-space backgrounds."""
    rng = np.random.default_rng(seed)
    stars = VGroup()
    for _ in range(n):
        x = rng.uniform(-width / 2, width / 2)
        y = rng.uniform(-height / 2, height / 2)
        r = rng.uniform(0.006, 0.022)
        b = rng.uniform(0.15, 0.9)
        col = interpolate_color(ManimColor(FAINT), WHITE, rng.uniform(0, 1))
        s = Dot(point=[x, y, 0], radius=r, color=col).set_opacity(b)
        stars.add(s)
    return stars


def glow_dot(point, color, radius=0.12, glow=0.42):
    """A luminous dot: a bright core plus a soft halo (bloom on the cheap)."""
    core = Dot(point=point, radius=radius, color=color).set_z_index(5)
    halo = Dot(point=point, radius=radius, color=color).set_z_index(4)
    halo.set_fill(color, opacity=0.0)
    g = VGroup()
    for i in range(6):
        ring = Dot(point=point, radius=radius * (1 + 0.9 * i), color=color)
        ring.set_fill(color, opacity=glow * (1 - i / 6) ** 2)
        ring.set_stroke(width=0)
        g.add(ring)
    g.add(core)
    return g


def lagrange_marker(point, label, color=YELLOW, scale=1.0):
    cross = VGroup(
        Line(LEFT * 0.09, RIGHT * 0.09, color=color, stroke_width=2.5),
        Line(DOWN * 0.09, UP * 0.09, color=color, stroke_width=2.5),
    ).move_to(point)
    ring = Circle(radius=0.12, color=color, stroke_width=2).move_to(point)
    tag = Text(label, font="Helvetica Neue", color=color, weight=BOLD).scale(0.32 * scale)
    tag.next_to(point, UP + RIGHT, buff=0.06)
    return VGroup(ring, cross, tag)


# ---------------------------------------------------------------------------
# CR3BP scene frame — one shared mapping from physics units to screen units so
# the primaries, Lagrange points, ZVC, orbits and tubes all line up everywhere.
# ---------------------------------------------------------------------------
CR3BP_SCALE = 3.0
CR3BP_SHIFT = np.array([-1.35, 0.0, 0.0])   # nudge barycenter left of center


def cr(x, y, z=0.0):
    """Map CR3BP (x, y) to a scene point."""
    return np.array([CR3BP_SCALE * x, CR3BP_SCALE * y, 0.0]) + CR3BP_SHIFT


def make_primaries(mu=MU_EARTH_MOON, big=EARTH, small=MOON,
                   big_label="Earth", small_label="Moon"):
    """Two glowing primaries at their true rotating-frame positions."""
    p1 = cr(-mu, 0)            # large primary
    p2 = cr(1 - mu, 0)         # small primary
    g1 = glow_dot(p1, big, radius=0.20, glow=0.5)
    g2 = glow_dot(p2, small, radius=0.10, glow=0.45)
    grp = VGroup(g1, g2)
    grp.big, grp.small = g1, g2
    grp.p1, grp.p2 = p1, p2
    return grp


def make_lagrange(mu=MU_EARTH_MOON, which=("L1", "L2", "L3", "L4", "L5")):
    lp = lagrange_points(mu)
    g = VGroup()
    for name in which:
        x, y = lp[name]
        g.add(lagrange_marker(cr(x, y), name))
    return g


def zvc(CJ, mu=MU_EARTH_MOON, color=PURPLE, stroke=3.0, opacity=1.0):
    """Zero-velocity curve 2*Omega = C_J, drawn in scene coordinates."""
    cx, cy = CR3BP_SHIFT[0], CR3BP_SHIFT[1]

    def f(X, Y):
        x = (X - cx) / CR3BP_SCALE
        y = (Y - cy) / CR3BP_SCALE
        return 2 * omega(x, y, mu) - CJ

    curve = ImplicitFunction(
        f, x_range=[-5.2, 5.2], y_range=[-3.9, 3.9],
        color=color, stroke_width=stroke, min_depth=6, max_quads=2200,
    )
    curve.set_stroke(opacity=opacity)
    return curve


class HScene(Scene):
    """Base scene: deep-space background + a few text helpers used everywhere."""

    def setup(self):
        self.camera.background_color = BG

    # -- text helpers -------------------------------------------------------
    def ttl(self, s, scale=0.62, color=INK, weight=MEDIUM):
        return Text(s, font="Helvetica Neue", color=color, weight=weight).scale(scale)

    def body(self, s, scale=0.4, color=MUTED, weight=NORMAL):
        return Text(s, font="Helvetica Neue", color=color, weight=weight).scale(scale)

    def chapter_card(self, number, title, subtitle=None):
        """A 3b1b-style centered chapter intro. Returns the VGroup (already animated out)."""
        num = Text(number, font="Helvetica Neue", color=MUTED, weight=BOLD).scale(0.5)
        ttl = Text(title, font="Helvetica Neue", color=INK, weight=MEDIUM).scale(0.95)
        grp = VGroup(num, ttl).arrange(DOWN, buff=0.35)
        if subtitle:
            sub = Text(subtitle, font="Helvetica Neue", color=MUTED).scale(0.42)
            grp.add(sub)
            sub.next_to(ttl, DOWN, buff=0.3)
        grp.move_to(ORIGIN)
        line = Line(LEFT, RIGHT, color=YELLOW, stroke_width=2).set_width(0.0)
        line.next_to(num, UP, buff=0.3)
        self.play(FadeIn(num, shift=UP * 0.2), run_time=0.6)
        self.play(Write(ttl), GrowFromCenter(line.set_width(ttl.width * 0.5)), run_time=1.1)
        if subtitle:
            self.play(FadeIn(grp[-1], shift=UP * 0.15), run_time=0.6)
        self.wait(1.1)
        self.play(FadeOut(grp), FadeOut(line), run_time=0.7)

    def footer(self, s):
        f = Text(s, font="Helvetica Neue", color=FAINT).scale(0.3)
        f.to_corner(DR, buff=0.3)
        return f
