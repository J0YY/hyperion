"""Chapter 9 — Orbits Around Nothing (periodic orbits at the passes)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from manim import *
from hyperion_theme import *


# ---------------------------------------------------------------------------
# Stylized geometry helpers (positioned around the REAL L1 from lagrange_points)
# ---------------------------------------------------------------------------
def lyapunov_ellipse(center, a=0.62, b=0.34, color=YELLOW, stroke=3.0, opacity=1.0):
    """A flat planar Lyapunov-style loop in the rotating-frame plane.

    The real Lyapunov orbit is a closed loop elongated along y (the cross-track
    direction) and pinched in x; a stretched ellipse captures the look.
    """
    e = Ellipse(width=2 * a, height=2 * b, color=color)
    e.set_stroke(color, width=stroke, opacity=opacity)
    e.move_to(center)
    return e


def lyapunov_param(center, a=0.62, b=0.34):
    """Parametric point fn for moving a craft along the planar loop."""
    cx, cy, _ = center

    def f(t):
        # start at the right of the loop, travel counter-clockwise
        return np.array([cx + a * np.cos(t), cy + b * np.sin(t), 0.0])
    return f


def halo_loop(center, a=0.58, b=0.30, tilt=0.55, color=PURPLE, stroke=3.0):
    """A 3D-suggesting halo loop: an ellipse given a perspective tilt so it
    appears to bob up out of the orbital plane."""
    pts = []
    for t in np.linspace(0, TAU, 120):
        x = a * np.cos(t)
        y = b * np.sin(t)
        # fake out-of-plane bob projected into the screen: shear y by x and add lift
        yy = y * 0.55 + tilt * 0.42 * np.sin(t) + 0.18 * np.cos(t)
        pts.append([center[0] + x, center[1] + yy + b * 0.35, 0.0])
    loop = VMobject().set_points_smoothly([np.array(p) for p in pts])
    loop.set_stroke(color, width=stroke)
    return loop


class S09_Orbits(HScene):
    def construct(self):
        self.chapter_card("PART 9", "Orbits Around Nothing", "periodic orbits at the passes")

        stars = starfield(110)
        self.add(stars)
        self.play(LaggedStartMap(FadeIn, stars, lag_ratio=0.004, run_time=1.0))

        mu = MU_EARTH_MOON
        lp = lagrange_points(mu)
        L1 = cr(*lp["L1"])

        # The shared frame: faint Earth + Moon for context, L1 marker.
        prims = make_primaries(mu)
        # dim the primaries hard so the L1 loop (which sits right next to the
        # Moon) reads clearly on top of them.
        prims.big.set_opacity(0.45)
        prims.small.set_opacity(0.28)
        prims.set_z_index(0)
        e_lbl = self.body("Earth", color=EARTH).scale(0.8).next_to(prims.p1, DOWN, buff=0.18)
        m_lbl = self.body("Moon", color=MOON).scale(0.8).next_to(prims.p2, DOWN, buff=0.16)
        l1m = lagrange_marker(L1, "L1")
        self.play(FadeIn(prims), FadeIn(e_lbl), FadeIn(m_lbl), run_time=0.8)
        self.play(FadeIn(l1m), run_time=0.6)

        # ---------------------------------------------------------------
        # 1) HOOK — you can orbit a point in EMPTY space.
        # ---------------------------------------------------------------
        hook = VGroup(
            self.ttl("You can orbit", color=INK).scale(0.62),
            self.ttl("empty space.", color=YELLOW).scale(0.62),
        ).arrange(DOWN, buff=0.16, aligned_edge=LEFT)
        hook.to_corner(UL, buff=0.7)
        self.play(FadeIn(hook[0], shift=RIGHT * 0.12), run_time=0.7)
        self.play(FadeIn(hook[1], shift=RIGHT * 0.12), run_time=0.7)

        empty = self.body("No body sits at L1 — just a balance point.\nYet a craft can loop around it, forever.",
                          color=MUTED).scale(0.92)
        empty.next_to(hook, DOWN, buff=0.35, aligned_edge=LEFT)
        self.play(FadeIn(empty, shift=UP * 0.12), run_time=0.8)

        l1m.set_z_index(8)
        # draw the loop around the (empty) L1
        loop = lyapunov_ellipse(L1, color=YELLOW)
        loop.set_z_index(7)
        self.play(Indicate(l1m, color=YELLOW, scale_factor=1.3), run_time=0.7)
        self.play(Create(loop, run_time=1.6))

        # a craft retraces it
        craft = glow_dot(L1 + RIGHT * 0.62, GREEN, radius=0.06, glow=0.5)
        craft.set_z_index(10)
        pf = lyapunov_param(L1)
        path = ParametricFunction(lambda t: pf(t), t_range=[0, TAU], color=YELLOW)
        self.add(craft)
        self.play(MoveAlongPath(craft, path), run_time=2.4, rate_func=linear)
        self.wait(0.4)

        # define periodic orbit
        self.play(FadeOut(empty), run_time=0.4)
        po = VGroup(
            self.body("periodic orbit =", color=YELLOW).scale(0.95),
            self.body("a path that closes back on itself\nand repeats, loop after loop.",
                      color=INK).scale(0.92),
        ).arrange(DOWN, buff=0.14, aligned_edge=LEFT)
        po.next_to(hook, DOWN, buff=0.35, aligned_edge=LEFT)
        self.play(FadeIn(po, shift=UP * 0.12), run_time=0.8)
        # one more lap to reinforce "repeats"
        self.play(MoveAlongPath(craft, path), run_time=2.0, rate_func=linear)
        self.wait(0.6)

        self.play(FadeOut(po), FadeOut(hook), run_time=0.5)

        # ---------------------------------------------------------------
        # 2) TWO FAMILIES — planar Lyapunov + 3D Halo
        # ---------------------------------------------------------------
        fam_title = self.ttl("Two families", color=INK).scale(0.6).to_corner(UL, buff=0.7)
        self.play(FadeIn(fam_title, shift=DOWN * 0.1), run_time=0.6)

        # Lyapunov: the flat loop we have. Label it.
        lya = VGroup(
            self.body("LYAPUNOV", color=YELLOW).scale(0.95),
            self.body("planar — a flat loop\nlying in the orbital plane",
                      color=MUTED).scale(0.88),
        ).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        lya.next_to(fam_title, DOWN, buff=0.3, aligned_edge=LEFT)
        self.play(FadeIn(lya, shift=UP * 0.1), run_time=0.7)
        self.play(Indicate(loop, color=YELLOW, scale_factor=1.06), run_time=0.8)

        # Halo: a tilted loop bobbing out of plane (drawn near, slightly above L1)
        halo = halo_loop(L1, color=PURPLE)
        halo.set_z_index(7)
        halo_lbl = VGroup(
            self.body("HALO", color=PURPLE).scale(0.95),
            self.body("3D — bobs up out of\nthe plane, into the third\ndimension",
                      color=MUTED).scale(0.88),
        ).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        halo_lbl.next_to(lya, DOWN, buff=0.4, aligned_edge=LEFT)
        self.play(Create(halo, run_time=1.4), FadeIn(halo_lbl, shift=UP * 0.1))
        self.wait(0.9)

        # tuck the halo away, keep the planar loop as our working orbit
        self.play(FadeOut(halo), FadeOut(halo_lbl), FadeOut(lya),
                  FadeOut(fam_title), run_time=0.6)

        # ---------------------------------------------------------------
        # 3) UNSTABLE — like a pencil on its tip.
        # ---------------------------------------------------------------
        uns_title = self.ttl("But unstable", color=RED).scale(0.6).to_corner(UL, buff=0.7)
        uns = self.body("The loop is a real solution —\nbut like a pencil balanced on its tip,\nthe tiniest nudge sends you sliding away.",
                        color=MUTED).scale(0.92)
        uns.next_to(uns_title, DOWN, buff=0.3, aligned_edge=LEFT)
        self.play(FadeIn(uns_title, shift=DOWN * 0.1), run_time=0.6)
        self.play(FadeIn(uns, shift=UP * 0.12), run_time=0.8)

        # craft rides cleanly, then gets nudged and spirals off
        craft.move_to(pf(0.0))
        self.play(MoveAlongPath(craft, path), run_time=1.6, rate_func=linear)

        # nudge arrow
        nudge_pt = pf(0.0)
        nudge = Arrow(nudge_pt, nudge_pt + RIGHT * 0.5 + UP * 0.12,
                      color=RED, buff=0.0, stroke_width=3,
                      max_tip_length_to_length_ratio=0.4)
        nudge_lbl = self.body("nudge", color=RED).scale(0.8).next_to(nudge, UP, buff=0.08)
        self.play(GrowArrow(nudge), FadeIn(nudge_lbl), run_time=0.5)

        # spiral-away path: spirals outward growing in amplitude
        def spiral(t):
            base = pf(t * 5.5)
            grow = 1.0 + 0.85 * t
            off = (base - L1) * (grow - 1.0)
            drift = RIGHT * 1.8 * t * t
            return base + off + drift
        spath = ParametricFunction(spiral, t_range=[0, 1], color=RED).set_stroke(width=2.5, opacity=0.85)
        self.play(FadeOut(nudge), FadeOut(nudge_lbl), run_time=0.3)
        self.play(Create(spath), MoveAlongPath(craft, spath),
                  run_time=2.4, rate_func=rate_functions.ease_in_quad)
        self.wait(0.5)

        good = self.body("This instability is GOOD —\nit is exactly what builds the free on/off ramps.",
                         color=TEAL).scale(0.9)
        good.next_to(uns, DOWN, buff=0.35, aligned_edge=LEFT)
        self.play(FadeIn(good, shift=UP * 0.12), run_time=0.8)
        self.wait(1.0)

        self.play(FadeOut(uns_title), FadeOut(uns), FadeOut(good),
                  FadeOut(spath), FadeOut(craft), run_time=0.7)

        # ---------------------------------------------------------------
        # 4) HOW WE COMPUTE THEM — differential correction (shooting method)
        # ---------------------------------------------------------------
        # Clear the diagram region: shrink loop+frame to the left, build the
        # feedback loop on the right.
        diagram = VGroup(prims, e_lbl, m_lbl, l1m, loop)
        self.play(diagram.animate.scale(0.62).to_edge(LEFT, buff=0.5).shift(DOWN * 0.2),
                  run_time=1.0)

        dc_title = self.ttl("Differential correction", color=YELLOW).scale(0.6)
        dc_title.to_edge(UP, buff=0.55).to_edge(RIGHT, buff=0.7)
        dc_sub = self.body("a 'shooting method' — keep nudging the start\nuntil the orbit closes on itself.",
                           color=MUTED).scale(0.85)
        dc_sub.next_to(dc_title, DOWN, buff=0.22, aligned_edge=RIGHT)
        self.play(FadeIn(dc_title, shift=DOWN * 0.1), run_time=0.6)
        self.play(FadeIn(dc_sub, shift=UP * 0.1), run_time=0.7)

        # five steps as a vertical feedback loop on the right
        steps_txt = [
            ("i", "guess a start state from the\nlinearized motion near the pass", SKY),
            ("ii", "integrate the path forward", INK),
            ("iii", "measure how far it MISSES\nclosing at the half-orbit", RED),
            ("iv", "nudge the start to shrink the miss", ORANGE),
            ("v", "repeat until it closes to\nmachine precision", GREEN),
        ]
        steprows = VGroup()
        for num, txt, col in steps_txt:
            n = self.body(num + ".", color=col, weight=BOLD).scale(0.85)
            t = self.body(txt, color=MUTED).scale(0.78)
            row = VGroup(n, t).arrange(RIGHT, buff=0.18, aligned_edge=UP)
            steprows.add(row)
        steprows.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        steprows.next_to(dc_sub, DOWN, buff=0.4).to_edge(RIGHT, buff=0.7)

        for row in steprows:
            self.play(FadeIn(row, shift=RIGHT * 0.1), run_time=0.5)
        # feedback arrow: from step v back up to step ii (repeat)
        fb = CurvedArrow(steprows[4].get_left() + LEFT * 0.1,
                         steprows[1].get_left() + LEFT * 0.1,
                         color=GREEN, angle=TAU / 4, stroke_width=2.5)
        fb_lbl = self.body("repeat", color=GREEN).scale(0.7)
        fb_lbl.next_to(fb, LEFT, buff=0.08)
        self.play(Create(fb), FadeIn(fb_lbl), run_time=0.7)
        self.wait(0.6)

        # ---------------------------------------------------------------
        # 4b) An open curve snaps shut on the diagram (the convergence)
        # ---------------------------------------------------------------
        # work on the shrunk loop's L1: recompute its on-screen center & scale
        loop_c = loop.get_center()
        sa = loop.width / 2 * 0.999
        sb = loop.height / 2 * 0.999

        def open_loop(gap, t_range=(0.12, TAU - 0.12)):
            pts = []
            t0, t1 = t_range
            for t in np.linspace(t0, t1, 100):
                # an arc that doesn't quite close, with a transverse miss "gap"
                x = sa * np.cos(t)
                y = sb * np.sin(t) + gap * (1 - t / TAU)
                pts.append([loop_c[0] + x, loop_c[1] + y, 0.0])
            v = VMobject().set_points_smoothly([np.array(p) for p in pts])
            v.set_z_index(7)
            return v

        miss_lbl = self.body("the 'miss'", color=RED).scale(0.7)
        # iterate: gap shrinks each pass
        prev = None
        gaps = [0.34, 0.18, 0.08, 0.0]
        cols = [RED, ORANGE, YELLOW, GREEN]
        for i, (gp, cl) in enumerate(zip(gaps, cols)):
            oc = open_loop(gp).set_stroke(cl, width=3)
            if i == 0:
                # show the miss gap with a bracket
                end_a = oc.get_start()
                end_b = oc.get_end()
                gapline = DashedLine(end_a, end_b, color=RED, stroke_width=2)
                miss_lbl.next_to(gapline, RIGHT, buff=0.12)
                self.play(Create(oc), run_time=1.0)
                self.play(Create(gapline), FadeIn(miss_lbl), run_time=0.6)
                self.wait(0.4)
                self.play(FadeOut(gapline), FadeOut(miss_lbl), run_time=0.3)
                prev = oc
            else:
                self.play(ReplacementTransform(prev, oc), run_time=0.8)
                prev = oc
        # snap to a clean closed loop
        closed = lyapunov_ellipse(loop_c, a=sa, b=sb, color=GREEN, stroke=3.5)
        closed.set_z_index(7)
        self.play(ReplacementTransform(prev, closed), Flash(loop_c, color=GREEN, line_length=0.2),
                  run_time=0.8)
        closed_lbl = self.body("closed!", color=GREEN).scale(0.75).next_to(closed, UP, buff=0.15)
        self.play(FadeIn(closed_lbl, shift=UP * 0.1), run_time=0.5)
        self.wait(0.8)

        self.play(FadeOut(steprows), FadeOut(fb), FadeOut(fb_lbl),
                  FadeOut(dc_title), FadeOut(dc_sub), FadeOut(closed_lbl), run_time=0.6)

        # ---------------------------------------------------------------
        # 5) SWEEP THE FAMILY across energies — nested loops around L1
        # ---------------------------------------------------------------
        sweep_t = self.ttl("Sweep the family", color=YELLOW).scale(0.58)
        sweep_t.to_edge(UP, buff=0.6).to_edge(RIGHT, buff=0.8)
        sweep_s = self.body("solve again at each energy —\na whole family of nested loops.",
                            color=MUTED).scale(0.85)
        sweep_s.next_to(sweep_t, DOWN, buff=0.25, aligned_edge=RIGHT)
        self.play(FadeIn(sweep_t, shift=DOWN * 0.1), run_time=0.6)
        self.play(FadeIn(sweep_s, shift=UP * 0.1), run_time=0.7)

        nest = VGroup()
        scales = [0.45, 0.7, 1.0, 1.3, 1.6]
        ncols = [interpolate_color(ManimColor(SKY), ManimColor(YELLOW), s / 1.6) for s in scales]
        for s, c in zip(scales, ncols):
            e = lyapunov_ellipse(loop_c, a=sa * s, b=sb * s, color=c, stroke=2.5)
            e.set_z_index(7)
            nest.add(e)
        self.play(FadeOut(closed), run_time=0.3)
        self.play(LaggedStartMap(Create, nest, lag_ratio=0.25, run_time=2.4))
        self.wait(0.8)

        # ---------------------------------------------------------------
        # 6) Headline
        # ---------------------------------------------------------------
        head = VGroup(
            self.ttl("The on-ramps of the network.", color=INK).scale(0.55),
            self.body("interchange stations where free currents meet.",
                      color=TEAL).scale(0.92),
        ).arrange(DOWN, buff=0.2)
        head.next_to(sweep_s, DOWN, buff=0.7).to_edge(RIGHT, buff=0.7)
        self.play(FadeIn(head[0], shift=UP * 0.12), run_time=0.8)
        self.play(FadeIn(head[1], shift=UP * 0.12), run_time=0.7)
        self.wait(1.4)

        self.play(FadeOut(VGroup(diagram, nest, sweep_t, sweep_s, head,
                                 e_lbl, m_lbl, l1m)),
                  FadeOut(stars), run_time=1.0)
        self.wait(0.3)
