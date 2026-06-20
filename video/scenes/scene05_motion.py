"""Chapter 5 — The equations of motion + the Coriolis 'ghost force'."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from manim import *
from hyperion_theme import *


class S05_Motion(HScene):
    def construct(self):
        self.chapter_card("PART 5", "The Equations of Motion", "and a ghost force")

        stars = starfield(120)
        self.add(stars)
        self.play(LaggedStartMap(FadeIn, stars, lag_ratio=0.004, run_time=1.0))

        # ---------------------------------------------------------------
        # 1) Newton recalled: acceleration follows the gravity terrain
        # ---------------------------------------------------------------
        newton = self.body(
            "Newton, in one line: acceleration follows the force.",
            scale=0.42, color=INK,
        ).to_edge(UP, buff=0.6)
        self.play(FadeIn(newton, shift=DOWN * 0.12), run_time=0.8)
        self.wait(0.5)

        downhill = self.body(
            "In our frozen rotating frame, the craft is pushed \"downhill\" along the terrain.",
            scale=0.38, color=MUTED,
        ).next_to(newton, DOWN, buff=0.25)
        self.play(FadeIn(downhill, shift=DOWN * 0.1), run_time=0.8)
        self.wait(0.8)

        self.play(FadeOut(newton), FadeOut(downhill), run_time=0.6)

        # ---------------------------------------------------------------
        # 2) The three equations of motion
        # ---------------------------------------------------------------
        eqs = MathTex(
            r"\ddot{x}", r"- 2\dot{y}", r"&= \frac{\partial \Omega}{\partial x} \\[4pt]",
            r"\ddot{y}", r"+ 2\dot{x}", r"&= \frac{\partial \Omega}{\partial y} \\[4pt]",
            r"\ddot{z}", r"\phantom{+ 2\dot{x}}", r"&= \frac{\partial \Omega}{\partial z}",
            color=INK,
        ).scale(1.0).move_to(UP * 0.6)
        self.play(Write(eqs), run_time=2.0)
        self.wait(0.6)

        # gentle notation lesson: dot = rate of change over time
        notation = VGroup(
            self.body("dot = rate of change over time", scale=0.4, color=YELLOW),
            self.body("x-dot = velocity        x-double-dot = acceleration",
                      scale=0.36, color=MUTED),
            self.body("∂Ω/∂x = downhill slope of the gravity terrain",
                      scale=0.36, color=TEAL),
        ).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
        notation.next_to(eqs, DOWN, buff=0.7)
        for m in notation:
            self.play(FadeIn(m, shift=RIGHT * 0.12), run_time=0.6)
            self.wait(0.25)
        self.wait(0.9)

        self.play(FadeOut(notation), run_time=0.6)

        # ---------------------------------------------------------------
        # 3) Focus on the strange terms — the Coriolis force
        # ---------------------------------------------------------------
        # shift the equations to the right panel, diagram goes left
        self.play(eqs.animate.scale(0.8).move_to([3.6, 1.7, 0]), run_time=1.0)

        # box the -2 y-dot and +2 x-dot terms (their own MathTex substrings)
        term1 = eqs[1]   # "- 2\dot{y}"
        term2 = eqs[4]   # "+ 2\dot{x}"
        self.play(term1.animate.set_color(YELLOW),
                  term2.animate.set_color(YELLOW), run_time=0.6)
        box1 = SurroundingRectangle(term1, color=YELLOW, buff=0.06).set_stroke(width=2)
        box2 = SurroundingRectangle(term2, color=YELLOW, buff=0.06).set_stroke(width=2)
        self.play(Create(box1), Create(box2), run_time=0.8)

        cor_title = self.ttl("the Coriolis force", scale=0.46, color=YELLOW)
        cor_def = VGroup(
            self.body("a 'ghost' sideways force that", scale=0.32, color=INK),
            self.body("appears only because we ride", scale=0.32, color=INK),
            self.body("a spinning frame: anything that", scale=0.31, color=MUTED),
            self.body("moves gets pushed sideways —", scale=0.31, color=MUTED),
            self.body("the same effect that curls", scale=0.31, color=MUTED),
            self.body("hurricanes and bends a ball", scale=0.31, color=MUTED),
            self.body("tossed on a merry-go-round.", scale=0.31, color=MUTED),
        ).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        cor_block = VGroup(cor_title, cor_def).arrange(DOWN, buff=0.26,
                                                       aligned_edge=LEFT)
        cor_block.next_to(eqs, DOWN, buff=0.5)
        cor_block.set_x(3.6)
        # keep inside the right edge
        if cor_block.get_right()[0] > 6.85:
            cor_block.shift(LEFT * (cor_block.get_right()[0] - 6.85))
        self.play(FadeIn(cor_title, shift=UP * 0.1), run_time=0.6)
        for m in cor_def:
            self.play(FadeIn(m, shift=RIGHT * 0.1), run_time=0.35)
        self.wait(0.6)

        # ---------------------------------------------------------------
        # 3b) Demo: a dot moving "straight" gets deflected into a curve
        # ---------------------------------------------------------------
        demo_center = np.array([-3.7, -0.4, 0])
        platform = Circle(radius=1.9, color=FAINT, stroke_width=2).move_to(demo_center)
        spin_arrow = Arc(radius=2.15, start_angle=PI / 2, angle=-PI / 2,
                         color=FAINT, stroke_width=2).move_to(
                            demo_center).add_tip(tip_length=0.18)
        spin_arrow.shift(demo_center - spin_arrow.get_arc_center())
        spin_lbl = self.body("rotating frame", scale=0.32, color=FAINT)
        spin_lbl.next_to(platform, UP, buff=0.12)

        self.play(Create(platform), Create(spin_arrow),
                  FadeIn(spin_lbl), run_time=1.0)

        # straight intended path (what you aim for)
        start = demo_center + LEFT * 1.6 + DOWN * 0.0
        intended = DashedLine(start, demo_center + RIGHT * 1.6,
                              color=MUTED, stroke_width=2, dash_length=0.1)
        intended_lbl = self.body("aimed straight", scale=0.3, color=MUTED)
        intended_lbl.next_to(intended, DOWN, buff=0.15)
        self.play(Create(intended), FadeIn(intended_lbl), run_time=0.7)

        # actual deflected path — a curve bending off the straight line
        def curved(t):
            x = -1.6 + 3.2 * t
            y = -1.3 * np.sin(PI * t * 0.85) * t   # deflects downward & curls
            return demo_center + np.array([x, y, 0])
        deflected = ParametricFunction(curved, t_range=[0, 1],
                                       color=YELLOW).set_stroke(width=4)
        mover = glow_dot(start, YELLOW, radius=0.07, glow=0.5)
        self.add(mover)
        self.play(Create(deflected), MoveAlongPath(mover, deflected),
                  run_time=2.2, rate_func=linear)
        deflect_lbl = self.body("actual path: curls sideways", scale=0.32, color=YELLOW)
        deflect_lbl.next_to(platform, DOWN, buff=0.2)
        self.play(FadeIn(deflect_lbl, shift=UP * 0.1), run_time=0.6)
        self.wait(1.0)

        # ---------------------------------------------------------------
        # 4) Punchline
        # ---------------------------------------------------------------
        self.play(
            FadeOut(eqs), FadeOut(box1), FadeOut(box2),
            FadeOut(cor_title), FadeOut(cor_def),
            FadeOut(platform), FadeOut(spin_arrow), FadeOut(spin_lbl),
            FadeOut(intended), FadeOut(intended_lbl),
            FadeOut(deflected), FadeOut(mover), FadeOut(deflect_lbl),
            run_time=0.9,
        )

        p1 = self.ttl("Coriolis is what makes the dynamics interesting.",
                      scale=0.52, color=INK)
        p2 = self.ttl("It is why the free currents can exist at all.",
                      scale=0.52, color=TEAL)
        p3 = self.body("Without the spin, there are no currents.",
                       scale=0.44, color=YELLOW)
        punch = VGroup(p1, p2, p3).arrange(DOWN, buff=0.32).move_to(ORIGIN)
        self.play(Write(p1), run_time=1.0)
        self.play(FadeIn(p2, shift=UP * 0.12), run_time=0.8)
        self.play(FadeIn(p3, shift=UP * 0.12), run_time=0.8)
        self.wait(1.6)

        self.play(FadeOut(punch), FadeOut(stars), run_time=1.0)
        self.wait(0.3)
