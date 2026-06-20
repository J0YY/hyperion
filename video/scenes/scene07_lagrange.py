"""Chapter 7 — The Passes (Lagrange points)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from manim import *
from hyperion_theme import *


class S07_Lagrange(HScene):
    def construct(self):
        self.chapter_card("PART 7", "Five Places to Stand Still", "the Lagrange points")

        mu = MU_EARTH_MOON
        lp = lagrange_points(mu)

        # ---------------------------------------------------------------
        # 1) Define a Lagrange point with no jargon.
        # ---------------------------------------------------------------
        prims = make_primaries(mu)
        big_lbl = self.body("Earth", color=EARTH).scale(0.85)
        big_lbl.next_to(prims.p1, DOWN, buff=0.22)
        small_lbl = self.body("Moon", color=MOON).scale(0.85)
        small_lbl.next_to(prims.p2, UP, buff=0.18)
        self.play(FadeIn(prims), FadeIn(big_lbl), FadeIn(small_lbl), run_time=0.9)

        word = self.ttl("Lagrange point", color=YELLOW).scale(0.82)
        word.to_edge(UP, buff=0.7).to_edge(RIGHT, buff=0.8)
        defn = self.body(
            "a spot in the rotating frame\nwhere all the forces cancel:\n"
            "gravity from both bodies\nplus the centrifugal push\nsum to exactly zero.",
            color=MUTED).scale(0.95)
        defn.next_to(word, DOWN, buff=0.32, aligned_edge=RIGHT)
        self.play(Write(word), run_time=0.8)
        self.play(FadeIn(defn, shift=UP * 0.15), run_time=0.8)
        self.wait(0.8)

        park = self.body(
            "A spacecraft placed there\njust... stays.  A place to park.",
            color=TEAL).scale(0.95)
        park.next_to(defn, DOWN, buff=0.4, aligned_edge=RIGHT)
        self.play(FadeIn(park, shift=UP * 0.15), run_time=0.8)
        self.wait(0.9)

        # Mathematically: the terrain is flat, gradient of Omega = 0.
        flat = self.body("Mathematically: the terrain is flat.",
                         color=INK).scale(0.9)
        flat.next_to(park, DOWN, buff=0.45, aligned_edge=RIGHT)
        grad = MathTex(r"\nabla\,\Omega = 0", color=YELLOW).scale(0.9)
        grad.next_to(flat, DOWN, buff=0.25).align_to(flat, RIGHT)
        glbl = self.body("slope of the effective potential", color=MUTED).scale(0.75)
        glbl.next_to(grad, DOWN, buff=0.18).align_to(flat, RIGHT)
        self.play(FadeIn(flat, shift=UP * 0.12), run_time=0.7)
        self.play(Write(grad), run_time=0.8)
        self.play(FadeIn(glbl), run_time=0.5)
        self.wait(1.1)

        self.play(FadeOut(word), FadeOut(defn), FadeOut(park),
                  FadeOut(flat), FadeOut(grad), FadeOut(glbl), run_time=0.6)

        # ---------------------------------------------------------------
        # 2) Reveal all five points, one at a time.
        # ---------------------------------------------------------------
        reveal_ttl = self.ttl("Five solutions", color=YELLOW).scale(0.82)
        reveal_ttl.to_edge(UP, buff=0.7).to_edge(RIGHT, buff=0.8)
        self.play(Write(reveal_ttl), run_time=0.7)

        notes = VGroup()

        def reveal(name, desc, color=YELLOW):
            x, y = lp[name]
            mk = lagrange_marker(cr(x, y), name, color=color)
            self.play(FadeIn(mk, scale=0.5), Flash(cr(x, y), color=color,
                      line_length=0.15, num_lines=10, flash_radius=0.28),
                      run_time=0.7)
            note = self.body(desc, color=MUTED).scale(0.85)
            if not notes:
                note.next_to(reveal_ttl, DOWN, buff=0.35, aligned_edge=RIGHT)
            else:
                note.next_to(notes[-1], DOWN, buff=0.2, aligned_edge=RIGHT)
            notes.add(note)
            self.play(FadeIn(note, shift=UP * 0.1), run_time=0.55)
            self.wait(0.85)
            return mk

        mkL1 = reveal("L1", "L1 — between Earth and Moon", TEAL)
        mkL2 = reveal("L2", "L2 — beyond the Moon", TEAL)
        mkL3 = reveal("L3", "L3 — opposite side, beyond Earth")
        mkL4 = reveal("L4", "L4 — 60° ahead (equilateral)")
        mkL5 = reveal("L5", "L5 — 60° behind (equilateral)")
        self.wait(0.6)

        self.play(FadeOut(notes), FadeOut(reveal_ttl), run_time=0.6)

        # ---------------------------------------------------------------
        # How they are found: triangular closed-form, collinear by root-find.
        # ---------------------------------------------------------------
        math_ttl = self.ttl("How we find them", color=YELLOW).scale(0.78)
        math_ttl.to_edge(UP, buff=0.65).to_edge(RIGHT, buff=0.7)
        self.play(Write(math_ttl), run_time=0.7)

        tri_lbl = self.body("L4 & L5 — closed form:", color=PURPLE).scale(0.85)
        tri_lbl.next_to(math_ttl, DOWN, buff=0.3, aligned_edge=RIGHT)
        tri_eq = MathTex(r"\left(\tfrac{1}{2}-\mu,\ \pm\tfrac{\sqrt{3}}{2}\right)",
                         color=PURPLE).scale(0.75)
        tri_eq.next_to(tri_lbl, DOWN, buff=0.2).align_to(tri_lbl, RIGHT)
        self.play(FadeIn(tri_lbl), run_time=0.5)
        self.play(Write(tri_eq), run_time=0.8)
        self.play(Indicate(VGroup(mkL4, mkL5), color=PURPLE, scale_factor=1.2),
                  run_time=0.9)
        self.wait(0.7)

        col_lbl = self.body("L1, L2, L3 — solve a 1-D\nequation (Newton's method):",
                            color=TEAL).scale(0.85)
        col_lbl.next_to(tri_eq, DOWN, buff=0.4, aligned_edge=RIGHT)
        col_eq = MathTex(
            r"x - \frac{(1-\mu)(x+\mu)}{r_1^{3}} - \frac{\mu(x-1+\mu)}{r_2^{3}} = 0",
            color=TEAL).scale(0.62)
        col_eq.next_to(col_lbl, DOWN, buff=0.25).align_to(col_lbl, RIGHT)
        self.play(FadeIn(col_lbl), run_time=0.5)
        self.play(Write(col_eq), run_time=1.0)
        self.play(Indicate(VGroup(mkL1, mkL2, mkL3), color=TEAL, scale_factor=1.2),
                  run_time=0.9)
        self.wait(1.0)

        self.play(FadeOut(math_ttl), FadeOut(tri_lbl), FadeOut(tri_eq),
                  FadeOut(col_lbl), FadeOut(col_eq), run_time=0.6)

        # ---------------------------------------------------------------
        # 3) The crucial distinction: L1 / L2 are SADDLE points.
        # ---------------------------------------------------------------
        # Fade the diagram back; keep L1 & L2 highlighted, dim the rest.
        self.play(
            VGroup(mkL3, mkL4, mkL5).animate.set_opacity(0.18),
            big_lbl.animate.set_opacity(0.4), small_lbl.animate.set_opacity(0.4),
            run_time=0.6)

        saddle_ttl = self.ttl("L1 and L2 are saddles", color=YELLOW).scale(0.74)
        saddle_ttl.to_edge(UP, buff=0.65).to_edge(RIGHT, buff=0.7)
        saddle_def = self.body(
            "like a mountain pass —\nor a Pringle chip:\n"
            "downhill one way,\nuphill the other.",
            color=MUTED).scale(0.95)
        saddle_def.next_to(saddle_ttl, DOWN, buff=0.3, aligned_edge=RIGHT)
        self.play(Write(saddle_ttl), run_time=0.7)
        self.play(FadeIn(saddle_def, shift=UP * 0.15), run_time=0.8)

        # Draw a little saddle flow X centered on L1.
        cL1 = cr(*lp["L1"])
        # stable (inflow, TEAL) along one axis; unstable (outflow, ORANGE) perp.
        d = 0.55
        in1 = Arrow(cL1 + UP * d, cL1 + UP * 0.14, color=TEAL,
                    buff=0, stroke_width=3, max_tip_length_to_length_ratio=0.35)
        in2 = Arrow(cL1 + DOWN * d, cL1 + DOWN * 0.14, color=TEAL,
                    buff=0, stroke_width=3, max_tip_length_to_length_ratio=0.35)
        out1 = Arrow(cL1 + RIGHT * 0.14, cL1 + RIGHT * d, color=ORANGE,
                     buff=0, stroke_width=3, max_tip_length_to_length_ratio=0.35)
        out2 = Arrow(cL1 + LEFT * 0.14, cL1 + LEFT * d, color=ORANGE,
                     buff=0, stroke_width=3, max_tip_length_to_length_ratio=0.35)
        self.play(GrowArrow(in1), GrowArrow(in2), run_time=0.7)
        self.play(GrowArrow(out1), GrowArrow(out2), run_time=0.7)

        flow_key = VGroup(
            self.body("stable: drifts in", color=TEAL).scale(0.8),
            self.body("unstable: pushed out", color=ORANGE).scale(0.8),
        ).arrange(DOWN, buff=0.18, aligned_edge=RIGHT)
        flow_key.next_to(saddle_def, DOWN, buff=0.4, aligned_edge=RIGHT)
        self.play(FadeIn(flow_key, shift=UP * 0.12), run_time=0.7)
        self.wait(1.1)

        self.play(FadeOut(saddle_def), FadeOut(flow_key),
                  FadeOut(in1), FadeOut(in2), FadeOut(out1), FadeOut(out2),
                  run_time=0.6)

        # ---------------------------------------------------------------
        # The doorways. Every current threads through L1 / L2.
        # ---------------------------------------------------------------
        door = self.body(
            "L1 and L2 are the low passes\n"
            "between the region around Earth\n"
            "and the region around the Moon.",
            color=INK).scale(0.92)
        door.next_to(saddle_ttl, DOWN, buff=0.35, aligned_edge=RIGHT)
        self.play(FadeIn(door, shift=UP * 0.15), run_time=0.8)

        doorways = self.ttl("They are the DOORWAYS.", color=YELLOW).scale(0.6)
        doorways.next_to(door, DOWN, buff=0.4, aligned_edge=RIGHT)
        self.play(Write(doorways), run_time=0.7)
        self.play(Indicate(VGroup(mkL1, mkL2), color=YELLOW, scale_factor=1.3),
                  run_time=1.0)

        threads = self.body(
            "Every current in this film\nthreads through these passes.",
            color=TEAL).scale(0.92)
        threads.next_to(doorways, DOWN, buff=0.4, aligned_edge=RIGHT)
        self.play(FadeIn(threads, shift=UP * 0.15), run_time=0.8)
        self.wait(1.0)

        # L4/L5 noted as stable, but action is at L1/L2.
        self.play(FadeOut(door), FadeOut(doorways), FadeOut(threads),
                  VGroup(mkL3, mkL4, mkL5).animate.set_opacity(1.0), run_time=0.6)

        stable_note = self.body(
            "L4 & L5 are stable —\nthey can trap dust and asteroids.\n"
            "But the action is at L1 & L2.",
            color=MUTED).scale(0.9)
        stable_note.next_to(saddle_ttl, DOWN, buff=0.4, aligned_edge=RIGHT)
        self.play(FadeIn(stable_note, shift=UP * 0.15), run_time=0.8)
        self.play(Indicate(VGroup(mkL4, mkL5), color=GREEN, scale_factor=1.2),
                  run_time=0.9)
        self.wait(2.0)

        # ---------------------------------------------------------------
        # END
        # ---------------------------------------------------------------
        self.play(FadeOut(saddle_ttl), FadeOut(stable_note),
                  FadeOut(prims), FadeOut(big_lbl), FadeOut(small_lbl),
                  FadeOut(mkL1), FadeOut(mkL2), FadeOut(mkL3),
                  FadeOut(mkL4), FadeOut(mkL5), run_time=1.0)
        self.wait(0.3)
