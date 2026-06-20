"""Chapter 8 — The Gates (zero-velocity curves)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from manim import *
from hyperion_theme import *


class S08_Gates(HScene):
    def construct(self):
        self.chapter_card("PART 8", "Opening the Gates", "zero-velocity curves")

        mu = MU_EARTH_MOON

        # ---------------------------------------------------------------
        # 1) The idea: set speed to zero -> C_J = 2*Omega -> a wall.
        # ---------------------------------------------------------------
        idea = self.body(
            "From the Jacobi constant,\nset the spacecraft's speed\nto ZERO.",
            color=INK).scale(0.95)
        idea.to_edge(UP, buff=0.7).to_edge(RIGHT, buff=0.8)
        self.play(FadeIn(idea, shift=UP * 0.15), run_time=0.8)

        eq = MathTex(r"C_J", r"=", r"2\,\Omega(x,y)", color=YELLOW).scale(0.95)
        eq.next_to(idea, DOWN, buff=0.4).align_to(idea, RIGHT)
        eq_lbl = self.body("at  v = 0", color=MUTED).scale(0.8)
        eq_lbl.next_to(eq, DOWN, buff=0.18).align_to(eq, RIGHT)
        self.play(Write(eq), run_time=0.9)
        self.play(FadeIn(eq_lbl), run_time=0.5)
        self.wait(0.8)

        wall = self.body(
            "The curve where 2Ω = C_J is the\n"
            "ZERO-VELOCITY CURVE — a WALL\n"
            "the craft cannot cross.",
            color=PURPLE).scale(0.9)
        wall.next_to(eq_lbl, DOWN, buff=0.45).align_to(idea, RIGHT)
        self.play(FadeIn(wall, shift=UP * 0.15), run_time=0.8)
        self.wait(0.7)

        forbidden = self.body(
            "Beyond it you'd need negative\n"
            "kinetic energy — impossible.\n"
            "forbidden region = the area the\n"
            "craft literally cannot enter.",
            color=MUTED).scale(0.85)
        forbidden.next_to(wall, DOWN, buff=0.4).align_to(idea, RIGHT)
        self.play(FadeIn(forbidden, shift=UP * 0.15), run_time=0.8)
        self.wait(1.1)

        self.play(FadeOut(idea), FadeOut(eq), FadeOut(eq_lbl),
                  FadeOut(wall), FadeOut(forbidden), run_time=0.6)

        # ---------------------------------------------------------------
        # 2) The live diagram.
        # ---------------------------------------------------------------
        prims = make_primaries(mu)
        lags = make_lagrange(mu, which=("L1", "L2", "L3"))
        big_lbl = self.body("Earth", color=EARTH).scale(0.8)
        big_lbl.next_to(prims.p1, DOWN, buff=0.22)
        small_lbl = self.body("Moon", color=MOON).scale(0.8)
        small_lbl.next_to(prims.p2, UP + RIGHT, buff=0.12)
        self.play(FadeIn(prims), FadeIn(lags),
                  FadeIn(big_lbl), FadeIn(small_lbl), run_time=0.9)

        # C_J readout on the right.
        cj = ValueTracker(3.21)
        readout_lbl = MathTex(r"C_J = ", color=INK).scale(1.0)
        readout_num = DecimalNumber(cj.get_value(), num_decimal_places=3,
                                    color=YELLOW).scale(1.2)
        readout_num.add_updater(lambda m: m.set_value(cj.get_value()))
        readout = VGroup(readout_lbl, readout_num).arrange(RIGHT, buff=0.18)
        readout.to_edge(UP, buff=0.75).to_edge(RIGHT, buff=0.9)
        readout_cap = self.body("Jacobi energy", color=MUTED).scale(0.75)
        readout_cap.next_to(readout, DOWN, buff=0.18)
        self.play(FadeIn(readout), FadeIn(readout_cap), run_time=0.7)

        # Live zero-velocity curve linked to the tracker.
        wall_label = self.body("zero-velocity wall", color=PURPLE).scale(0.7)
        wall_label.next_to(readout_cap, DOWN, buff=0.35).align_to(readout_cap, RIGHT)
        curve = always_redraw(lambda: zvc(cj.get_value(), color=PURPLE))
        self.add(curve)
        self.play(FadeIn(wall_label), run_time=0.5)
        self.wait(0.8)

        # annotation slot (right panel, below the wall label)
        anno_anchor = wall_label

        def show_anno(prev, text, color):
            note = self.body(text, color=color).scale(0.82)
            note.next_to(prev, DOWN, buff=0.35).align_to(readout_cap, RIGHT)
            self.play(FadeIn(note, shift=UP * 0.12), run_time=0.7)
            return note

        # ---------------------------------------------------------------
        # 3) THE PAYOFF — sweep C_J down; necks open in order.
        # ---------------------------------------------------------------
        # Milestone: sealed (above L1).
        self.play(cj.animate.set_value(3.205), run_time=1.4, rate_func=linear)
        a0 = show_anno(anno_anchor, "Sealed: trapped near one world.", MUTED)
        self.wait(1.0)

        # GATE 1 — L1 opens (~3.20).
        self.play(cj.animate.set_value(3.198), run_time=2.2, rate_func=linear)
        self.play(Indicate(lags[0], color=YELLOW, scale_factor=1.4), run_time=0.9)
        a1 = show_anno(a0, "GATE 1 at L1: pass between\nEarth and Moon.", GREEN)
        self.wait(1.1)

        # GATE 2 — L2 opens (~3.184).
        self.play(cj.animate.set_value(3.182), run_time=2.4, rate_func=linear)
        self.play(Indicate(lags[1], color=YELLOW, scale_factor=1.4), run_time=0.9)
        a2 = show_anno(a1, "GATE 2 at L2: escape outward,\nbeyond the Moon.", GREEN)
        self.wait(1.1)

        # Clear the right panel notes so the L3 / final notes have room.
        self.play(FadeOut(a0), FadeOut(a1), FadeOut(a2), run_time=0.5)

        # GATE 3 — L3 opens (~3.024).
        self.play(cj.animate.set_value(3.022), run_time=3.0, rate_func=linear)
        self.play(Indicate(lags[2], color=YELLOW, scale_factor=1.4), run_time=0.9)
        a3 = show_anno(anno_anchor, "GATE 3 at L3: the far side opens —\n"
                       "the region connects to the\nwider solar system.", GREEN)
        self.wait(1.8)

        # Below 3.0 — forbidden region shrinks to nothing.
        self.play(cj.animate.set_value(2.99), run_time=2.6, rate_func=linear)
        a4 = show_anno(a3, "Enough energy: you can\ngo anywhere.", TEAL)
        self.wait(1.8)

        self.play(FadeOut(a3), FadeOut(a4), run_time=0.5)

        # ---------------------------------------------------------------
        # 4) Land it.
        # ---------------------------------------------------------------
        land1 = self.body("Energy decides which doors\nare open.", color=INK).scale(0.9)
        land1.next_to(anno_anchor, DOWN, buff=0.4).align_to(readout_cap, RIGHT)
        self.play(FadeIn(land1, shift=UP * 0.15), run_time=0.8)
        self.wait(0.8)

        land2 = self.body(
            "The currents we're about to find\n"
            "live exactly at these passes —\n"
            "the moment the gates crack open.",
            color=TEAL).scale(0.85)
        land2.next_to(land1, DOWN, buff=0.35).align_to(readout_cap, RIGHT)
        self.play(FadeIn(land2, shift=UP * 0.15), run_time=0.8)
        self.wait(1.4)

        # ---------------------------------------------------------------
        # END
        # ---------------------------------------------------------------
        readout_num.clear_updaters()
        self.remove(curve)
        self.play(FadeOut(prims), FadeOut(lags), FadeOut(big_lbl),
                  FadeOut(small_lbl), FadeOut(readout), FadeOut(readout_cap),
                  FadeOut(wall_label), FadeOut(land1), FadeOut(land2),
                  run_time=1.0)
        self.wait(0.3)
