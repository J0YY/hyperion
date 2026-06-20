"""Chapter 4 — The Energy Terrain (the effective potential)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from manim import *
from hyperion_theme import *


class S04_Potential(HScene):
    def construct(self):
        self.chapter_card("PART 4", "The Energy Terrain", "the effective potential")

        mu = MU_EARTH_MOON

        # ---------------------------------------------------------------
        # 1) The equation, dissected term by term.
        # ---------------------------------------------------------------
        intro = self.body(
            "Think of space as a landscape —\na terrain a ball would roll on.",
            color=INK).scale(1.0)
        intro.move_to(UP * 2.6)
        self.play(FadeIn(intro, shift=UP * 0.15), run_time=0.9)
        self.wait(1.2)

        eq = MathTex(
            r"\Omega(x,y)",                         # 0
            r"=",                                   # 1
            r"\tfrac12\left(x^2+y^2\right)",        # 2  centrifugal
            r"+",                                   # 3
            r"\frac{1-\mu}{r_1}",                   # 4  big well
            r"+",                                   # 5
            r"\frac{\mu}{r_2}",                     # 6  small well
            r"+",                                   # 7
            r"\tfrac12\mu(1-\mu)",                  # 8  constant
            color=INK,
        ).scale(0.74)
        eq.move_to(UP * 1.2)
        if eq.width > 12.6:
            eq.set(width=12.6)
        self.play(Write(eq), run_time=1.6)
        self.wait(0.4)

        omega_lbl = self.body("the effective potential —\nheight of the terrain",
                              color=YELLOW).scale(0.85)
        omega_lbl.next_to(eq[0], DOWN, buff=0.6)
        a_omega = Arrow(omega_lbl.get_top(), eq[0].get_bottom(), buff=0.08,
                        color=YELLOW, stroke_width=2.5,
                        max_tip_length_to_length_ratio=0.3)
        self.play(FadeIn(omega_lbl), GrowArrow(a_omega), run_time=0.7)
        self.wait(1.4)
        self.play(FadeOut(omega_lbl), FadeOut(a_omega), run_time=0.5)

        # -- the two gravity wells --
        eq[4].set_color(BLUE)
        eq[6].set_color(MOON)
        wells_box = SurroundingRectangle(VGroup(eq[4], eq[6]), color=BLUE,
                                         buff=0.12, stroke_width=2)
        wells_lbl = self.body("gravity wells — funnels that\npull you toward each primary",
                              color=BLUE).scale(0.85)
        wells_lbl.next_to(eq, DOWN, buff=0.55)
        self.play(Create(wells_box),
                  eq[4].animate.set_color(BLUE),
                  eq[6].animate.set_color(MOON), run_time=0.6)
        self.play(FadeIn(wells_lbl, shift=UP * 0.12), run_time=0.7)
        self.wait(1.4)

        # define r1, r2
        rdefs = VGroup(
            MathTex(r"r_1=\sqrt{(x+\mu)^2+y^2}", color=BLUE).scale(0.62),
            MathTex(r"r_2=\sqrt{(x-1+\mu)^2+y^2}", color=MOON).scale(0.62),
        ).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        rdefs.next_to(wells_lbl, DOWN, buff=0.45)
        r1_meaning = self.body("distance to large primary", color=BLUE).scale(0.62)
        r2_meaning = self.body("distance to small primary", color=MOON).scale(0.62)
        r1_meaning.next_to(rdefs[0], RIGHT, buff=0.5)
        r2_meaning.next_to(rdefs[1], RIGHT, buff=0.5)
        self.play(FadeIn(rdefs[0]), FadeIn(r1_meaning), run_time=0.6)
        self.play(FadeIn(rdefs[1]), FadeIn(r2_meaning), run_time=0.6)
        self.wait(1.8)
        self.play(FadeOut(rdefs), FadeOut(r1_meaning), FadeOut(r2_meaning),
                  FadeOut(wells_box), FadeOut(wells_lbl), run_time=0.6)

        # -- the centrifugal hill --
        eq[2].set_color(PURPLE)
        cen_box = SurroundingRectangle(eq[2], color=PURPLE, buff=0.1, stroke_width=2)
        cen_lbl = self.body(
            "the centrifugal hill — the outward push\n"
            "you feel in a spinning frame (like being\n"
            "flung out on a merry-go-round).\n"
            "It rises with distance from the center.",
            color=PURPLE).scale(0.78)
        cen_lbl.next_to(eq, DOWN, buff=0.55)
        self.play(Create(cen_box), eq[2].animate.set_color(PURPLE), run_time=0.6)
        self.play(FadeIn(cen_lbl, shift=UP * 0.12), run_time=0.8)
        self.wait(2.0)
        self.play(FadeOut(cen_box), FadeOut(cen_lbl), FadeOut(intro), run_time=0.6)

        # shrink the equation up and to the right; reset accent colors to ink
        eq_small = eq.copy()
        for part in (eq_small[2], eq_small[4], eq_small[6]):
            part.set_color(INK)
        eq_small[4].set_color(BLUE)
        eq_small[6].set_color(MOON)
        eq_small[2].set_color(PURPLE)
        self.play(eq.animate.scale(0.62).to_corner(UR, buff=0.45), run_time=1.0)

        # ---------------------------------------------------------------
        # 2) VISUALIZE — the contour map of the terrain.
        # ---------------------------------------------------------------
        prims = make_primaries(mu)
        lp_markers = make_lagrange(mu, which=("L1", "L2", "L3"))
        self.play(FadeIn(prims), run_time=0.7)

        # nested contours: high CJ hugs the primaries (funnels),
        # lower CJ opens into the outer centrifugal rim.
        levels = [
            (3.55, PURPLE, 0.55),
            (3.35, PURPLE, 0.7),
            (3.20, PURPLE, 0.9),   # ~ L1 gateway
            (3.16, PURPLE, 0.9),   # ~ L2 gateway
            (3.07, PURPLE, 0.7),
            (3.01, PURPLE, 0.55),  # outer rim near L4/L5/L3
        ]
        contours = VGroup(*[zvc(cj, mu, color=c, stroke=2.4, opacity=op)
                            for cj, c, op in levels])
        self.play(LaggedStartMap(Create, contours, lag_ratio=0.25, run_time=3.2))
        self.play(FadeIn(lp_markers), run_time=0.7)
        self.wait(0.6)

        ring_lbl = self.body("each ring = one energy level\nof the terrain",
                             color=PURPLE).scale(0.62)
        ring_lbl.to_corner(DL, buff=0.5)
        self.play(FadeIn(ring_lbl, shift=UP * 0.12), run_time=0.7)
        self.wait(1.0)

        # point out the two funnels and the rim
        funnel1 = self.body("funnel", color=BLUE).scale(0.5)
        funnel1.next_to(prims.p1, UP, buff=0.55)
        funnel2 = self.body("funnel", color=MOON).scale(0.5)
        funnel2.next_to(prims.p2, DOWN, buff=0.45)
        rim = self.body("outer\ncentrifugal rim", color=PURPLE).scale(0.5)
        rim.move_to(cr(0.5, -1.15))
        self.play(FadeIn(funnel1), FadeIn(funnel2), run_time=0.6)
        self.play(FadeIn(rim), run_time=0.6)
        self.wait(1.8)

        self.play(FadeOut(funnel1), FadeOut(funnel2), FadeOut(rim),
                  FadeOut(ring_lbl), run_time=0.6)

        # ---------------------------------------------------------------
        # 3) Land it.
        # ---------------------------------------------------------------
        land = VGroup(
            self.body("This terrain is the same for", color=INK).scale(0.8),
            self.body("every spacecraft — it's the shape", color=INK).scale(0.8),
            self.body("of the gravity field itself.", color=INK).scale(0.8),
        ).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
        land.to_corner(DL, buff=0.55)
        for ln in land:
            self.play(FadeIn(ln, shift=RIGHT * 0.12), run_time=0.55)
        self.wait(0.8)

        q = self.ttl("Everything else is just:", color=MUTED).scale(0.6)
        q2 = self.ttl("how do you move across it?", color=TEAL).scale(0.62)
        qblock = VGroup(q, q2).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        qblock.next_to(land, UP, buff=0.5, aligned_edge=LEFT)
        self.play(FadeIn(q, shift=UP * 0.12), run_time=0.6)
        self.play(FadeIn(q2, shift=UP * 0.12), run_time=0.7)
        self.wait(2.2)

        self.play(FadeOut(VGroup(eq, prims, lp_markers, contours,
                                 land, qblock)), run_time=1.1)
        self.wait(0.3)
