"""Chapter 3 — The Three-Body Model (CR3BP)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from manim import *
from hyperion_theme import *


class S03_Setup(HScene):
    def construct(self):
        self.chapter_card("PART 3", "The Three-Body Model", "CR3BP")

        mu = MU_EARTH_MOON

        # ---------------------------------------------------------------
        # 1) "RESTRICTED" — two heavy primaries + a massless craft.
        # ---------------------------------------------------------------
        prims = make_primaries(mu)
        big_lbl = self.body("Earth", color=EARTH).scale(0.85)
        big_lbl.next_to(prims.p1, DOWN, buff=0.22)
        small_lbl = self.body("Moon", color=MOON).scale(0.85)
        small_lbl.next_to(prims.p2, UP, buff=0.18)

        word = self.ttl("“Restricted”", color=YELLOW).scale(0.95)
        word.to_edge(UP, buff=0.7).to_edge(RIGHT, buff=0.9)
        defn = self.body(
            "the spacecraft is so light it\ndoesn't tug back on the\ntwo big bodies",
            color=MUTED).scale(0.95)
        defn.next_to(word, DOWN, buff=0.35, aligned_edge=RIGHT)

        self.play(FadeIn(prims), run_time=0.9)
        self.play(FadeIn(big_lbl), FadeIn(small_lbl), run_time=0.6)
        self.play(Write(word), run_time=0.8)
        self.play(FadeIn(defn, shift=UP * 0.15), run_time=0.8)
        self.wait(0.6)

        # massless craft dot
        craft_pt = cr(0.35, 0.55)
        craft = Dot(craft_pt, radius=0.05, color=TEAL).set_z_index(6)
        craft_lbl = self.body("spacecraft\n(massless)", color=TEAL).scale(0.8)
        craft_lbl.next_to(craft, RIGHT, buff=0.15)
        self.play(FadeIn(craft, scale=0.4), FadeIn(craft_lbl), run_time=0.7)

        prim_def = self.body(
            "primary  =  one of the two\nmassive bodies (Earth & Moon,\nor Sun & Earth)",
            color=INK).scale(0.9)
        prim_def.next_to(defn, DOWN, buff=0.45, aligned_edge=RIGHT)
        self.play(FadeIn(prim_def, shift=UP * 0.15), run_time=0.8)
        self.wait(1.1)

        self.play(FadeOut(word), FadeOut(defn), FadeOut(prim_def),
                  FadeOut(craft_lbl), FadeOut(craft), run_time=0.6)

        # ---------------------------------------------------------------
        # 2) "CIRCULAR" — primaries orbit the barycenter in circles.
        # ---------------------------------------------------------------
        word2 = self.ttl("“Circular”", color=YELLOW).scale(0.95)
        word2.to_edge(UP, buff=0.7).to_edge(RIGHT, buff=0.9)
        defn2 = self.body(
            "the two primaries circle\ntheir shared center of mass\nin perfect circles",
            color=MUTED).scale(0.95)
        defn2.next_to(word2, DOWN, buff=0.35, aligned_edge=RIGHT)
        self.play(Write(word2), run_time=0.8)
        self.play(FadeIn(defn2, shift=UP * 0.15), run_time=0.8)

        # barycenter marker
        bary_pt = cr(0, 0)
        bary = VGroup(
            Line(LEFT * 0.08, RIGHT * 0.08, color=ORANGE, stroke_width=2.5),
            Line(DOWN * 0.08, UP * 0.08, color=ORANGE, stroke_width=2.5),
        ).move_to(bary_pt)
        bary_lbl = self.body("barycenter", color=ORANGE).scale(0.85)
        bary_lbl.next_to(bary_pt, DOWN, buff=0.18)
        bary_def = self.body(
            "barycenter  =  the shared\ncenter of mass they orbit",
            color=INK).scale(0.9)
        bary_def.next_to(defn2, DOWN, buff=0.45, aligned_edge=RIGHT)
        # avoid clash with the Earth label sitting at the barycenter region
        self.play(FadeOut(big_lbl), FadeOut(small_lbl), run_time=0.4)
        self.play(FadeIn(bary), FadeIn(bary_lbl), run_time=0.6)
        self.play(FadeIn(bary_def, shift=UP * 0.15), run_time=0.8)

        # orbit circles (radii from barycenter to each primary)
        r1 = np.linalg.norm(prims.p1 - bary_pt)
        r2 = np.linalg.norm(prims.p2 - bary_pt)
        orb1 = Circle(radius=r1, color=EARTH, stroke_width=1.5).move_to(bary_pt).set_stroke(opacity=0.5)
        orb2 = Circle(radius=r2, color=MOON, stroke_width=1.5).move_to(bary_pt).set_stroke(opacity=0.5)
        self.play(Create(orb1), Create(orb2), run_time=0.7)

        # revolve the primaries about the barycenter
        self.play(Rotate(prims, angle=TAU * 0.85, about_point=bary_pt,
                         rate_func=linear), run_time=2.0)

        messy = self.body("messy in a fixed frame —\neverything keeps moving.",
                          color=RED).scale(0.9)
        messy.next_to(bary_def, DOWN, buff=0.45, aligned_edge=RIGHT)
        self.play(FadeIn(messy, shift=UP * 0.15), run_time=0.8)
        self.wait(1.0)

        self.play(FadeOut(word2), FadeOut(defn2), FadeOut(bary_def),
                  FadeOut(messy), FadeOut(orb1), FadeOut(orb2),
                  FadeOut(bary_lbl), run_time=0.6)

        # ---------------------------------------------------------------
        # 3) THE TRICK — the rotating frame. Spin with them; they freeze.
        # ---------------------------------------------------------------
        trick = self.ttl("The rotating frame", color=YELLOW).scale(0.9)
        trick.to_edge(UP, buff=0.7).to_edge(RIGHT, buff=0.9)
        trick_def = self.body(
            "spin the camera along with\nthe primaries — now they sit\nperfectly STILL.",
            color=MUTED).scale(0.95)
        trick_def.next_to(trick, DOWN, buff=0.35, aligned_edge=RIGHT)
        self.play(Write(trick), run_time=0.8)
        self.play(FadeIn(trick_def, shift=UP * 0.15), run_time=0.8)

        # rotate primaries back to their canonical rest positions (the "snap")
        cur_ang = np.angle(complex(*(prims.p1 - bary_pt)[:2]))
        rest_ang = np.angle(complex(*(make_primaries(mu).p1 - bary_pt)[:2]))
        self.play(Rotate(prims, angle=(rest_ang - cur_ang),
                         about_point=bary_pt), run_time=1.4)
        # rebuild fresh primaries exactly at rest to be safe for later geometry
        fresh = make_primaries(mu)
        self.play(FadeTransform(prims, fresh), run_time=0.5)
        prims = fresh

        froze = self.body(
            "and the math becomes\ntime-independent.",
            color=TEAL).scale(0.95)
        froze.next_to(trick_def, DOWN, buff=0.4, aligned_edge=RIGHT)
        self.play(FadeIn(froze, shift=UP * 0.15), run_time=0.8)

        # emphasise: a pulse on each primary
        self.play(Indicate(prims, color=YELLOW, scale_factor=1.12), run_time=1.0)
        self.wait(1.6)

        self.play(FadeOut(trick), FadeOut(trick_def), FadeOut(froze),
                  FadeOut(bary), run_time=0.6)

        # ---------------------------------------------------------------
        # 4) NONDIMENSIONALIZE — one number, the mass ratio mu.
        # ---------------------------------------------------------------
        nd_title = self.ttl("One number runs it all", color=YELLOW).scale(0.78)
        nd_title.to_edge(UP, buff=0.6).to_edge(RIGHT, buff=0.7)
        rules = self.body(
            "total mass = 1\nseparation = 1\nspin rate = 1",
            color=MUTED).scale(0.9)
        rules.next_to(nd_title, DOWN, buff=0.3, aligned_edge=RIGHT)
        self.play(Write(nd_title), run_time=0.7)
        self.play(FadeIn(rules, shift=UP * 0.15), run_time=0.7)

        eq = MathTex(r"\mu", r"=", r"\frac{m_2}{m_1+m_2}",
                     color=INK).scale(1.0)
        eq.next_to(rules, DOWN, buff=0.45).align_to(rules, RIGHT)
        self.play(Write(eq), run_time=1.0)

        # term labels
        lbl_mu = self.body("mass ratio", color=YELLOW).scale(0.8)
        lbl_mu.next_to(eq[0], DOWN, buff=0.5)
        arr_mu = Arrow(lbl_mu.get_top(), eq[0].get_bottom(),
                       buff=0.08, color=YELLOW, stroke_width=2.5,
                       max_tip_length_to_length_ratio=0.25)
        lbl_m2 = self.body("smaller mass", color=MOON).scale(0.75)
        lbl_m1 = self.body("larger mass", color=EARTH).scale(0.75)
        # m2 is the numerator, m1 part of denominator
        lbl_m2.next_to(eq[2], UP, buff=0.35).shift(LEFT * 0.25)
        lbl_m1.next_to(eq[2], DOWN, buff=0.35).shift(LEFT * 0.15)
        self.play(FadeIn(lbl_mu), GrowArrow(arr_mu), run_time=0.6)
        self.play(FadeIn(lbl_m2, shift=DOWN * 0.1), run_time=0.5)
        self.play(FadeIn(lbl_m1, shift=UP * 0.1), run_time=0.5)
        self.wait(0.9)

        self.play(FadeOut(lbl_m1), FadeOut(lbl_m2),
                  FadeOut(lbl_mu), FadeOut(arr_mu), run_time=0.5)

        # the two real values
        vals = VGroup(
            MathTex(r"\text{Sun--Earth:}\ \ \mu \approx 3.0\times10^{-6}",
                    color=SUN).scale(0.6),
            MathTex(r"\text{Earth--Moon:}\ \ \mu \approx 0.0123",
                    color=MOON).scale(0.6),
        ).arrange(DOWN, buff=0.28, aligned_edge=RIGHT)
        vals.next_to(eq, DOWN, buff=0.7).align_to(rules, RIGHT)
        self.play(FadeIn(vals, shift=UP * 0.15), run_time=0.8)
        self.wait(0.8)

        # annotate the primary positions on the diagram
        pos1 = MathTex(r"(-\mu,\,0)", color=EARTH).scale(0.5)
        pos1.next_to(prims.p1, DOWN, buff=0.25)
        mass1 = MathTex(r"\text{mass } 1-\mu", color=EARTH).scale(0.45)
        mass1.next_to(pos1, DOWN, buff=0.12)
        pos2 = MathTex(r"(1-\mu,\,0)", color=MOON).scale(0.5)
        pos2.next_to(prims.p2, UP, buff=0.25)
        mass2 = MathTex(r"\text{mass } \mu", color=MOON).scale(0.45)
        mass2.next_to(pos2, UP, buff=0.12)
        self.play(FadeIn(pos1), FadeIn(mass1), run_time=0.6)
        self.play(FadeIn(pos2), FadeIn(mass2), run_time=0.6)
        self.wait(1.8)

        self.play(FadeOut(vals), FadeOut(eq), FadeOut(rules),
                  FadeOut(nd_title), run_time=0.6)

        # ---------------------------------------------------------------
        # END
        # ---------------------------------------------------------------
        closing = VGroup(
            self.ttl("Two frozen anchors,", color=INK).scale(0.85),
            self.ttl("one number ", color=INK).scale(0.85),
        )
        mu_in = MathTex(r"\mu", color=YELLOW).scale(0.95)
        line2 = VGroup(closing[1], mu_in).arrange(RIGHT, buff=0.12)
        closing2 = self.ttl("Now we can map the terrain.", color=TEAL).scale(0.7)
        block = VGroup(closing[0], line2, closing2).arrange(DOWN, buff=0.3)
        block.to_edge(RIGHT, buff=0.7)
        self.play(FadeIn(closing[0], shift=UP * 0.12), run_time=0.7)
        self.play(FadeIn(line2, shift=UP * 0.12), run_time=0.7)
        self.play(FadeIn(closing2, shift=UP * 0.12), run_time=0.7)
        self.wait(2.0)

        self.play(FadeOut(prims), FadeOut(pos1), FadeOut(pos2),
                  FadeOut(mass1), FadeOut(mass2), FadeOut(block), run_time=1.0)
        self.wait(0.3)
