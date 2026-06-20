"""Chapter 0 — Title / hook."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from manim import *
from hyperion_theme import *


class S00Title(HScene):
    def construct(self):
        stars = starfield(170)
        self.add(stars)
        self.play(LaggedStartMap(FadeIn, stars, lag_ratio=0.004, run_time=1.6))

        title = Text("HYPERION", font="Helvetica Neue", weight=BOLD, color=INK).scale(1.7)
        title.set_stroke(BLUE, width=0.5, opacity=0.4)
        sub = Text("The Current-Chart of the Solar System",
                   font="Helvetica Neue", color=BLUE).scale(0.5)
        sub.next_to(title, DOWN, buff=0.35)
        rule = Line(LEFT, RIGHT, color=YELLOW, stroke_width=2).set_width(0).move_to(
            (title.get_bottom() + sub.get_top()) / 2)

        self.play(Write(title, run_time=1.8))
        self.play(GrowFromCenter(rule.set_width(title.width * 0.7)),
                  FadeIn(sub, shift=UP * 0.15), run_time=1.0)
        self.wait(0.8)
        self.play(VGroup(title, sub, rule).animate.scale(0.62).to_edge(UP, buff=0.7),
                  run_time=1.1)

        lines = [
            ("The cheapest roads through space already exist.", INK),
            ("Gravity built them.", BLUE),
            ("We just couldn't afford to find them —", MUTED),
            ("until now.", YELLOW),
        ]
        tl = VGroup(*[Text(t, font="Helvetica Neue", color=c).scale(0.6) for t, c in lines])
        tl.arrange(DOWN, buff=0.34, aligned_edge=LEFT).move_to(DOWN * 0.4)
        for m in tl:
            self.play(FadeIn(m, shift=RIGHT * 0.2), run_time=0.8)
            self.wait(0.35)
        self.wait(1.4)
        self.play(FadeOut(VGroup(title, sub, rule, tl)), FadeOut(stars), run_time=1.2)
        self.wait(0.3)
