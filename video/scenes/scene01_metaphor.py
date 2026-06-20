"""Chapter 1 — The core metaphor: rowing vs. sailing."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from manim import *
from hyperion_theme import *


def water_lines(y0, n_lines=5, amp=0.10, freq=1.6, phase=0.0, color=BLUE, opacity=0.55):
    """A stack of gentle sine-wave lines that read as 'ocean'."""
    grp = VGroup()
    for i in range(n_lines):
        yy = y0 - i * 0.42
        op = opacity * (1 - i / (n_lines + 1))
        line = FunctionGraph(
            lambda x, yy=yy, ph=phase + i * 0.5: yy + amp * np.sin(freq * x + ph),
            x_range=[-7, 7, 0.08], color=color,
        ).set_stroke(width=2, opacity=op)
        grp.add(line)
    return grp


def little_boat(color=INK, scale=1.0):
    """A tiny stylized sailboat / hull."""
    hull = Polygon(
        [-0.35, 0.0, 0], [0.35, 0.0, 0], [0.24, -0.16, 0], [-0.24, -0.16, 0],
        color=color, fill_opacity=1.0, stroke_width=0,
    )
    mast = Line([0, 0.0, 0], [0, 0.34, 0], color=color, stroke_width=3)
    boat = VGroup(hull, mast).scale(scale)
    return boat


class S01_Metaphor(HScene):
    def construct(self):
        self.chapter_card("PART 1", "Rowing vs. Sailing")

        # ---------------------------------------------------------------
        # 1) The ocean + the rowing crossing
        # ---------------------------------------------------------------
        ocean = water_lines(-1.4, n_lines=6, color=BLUE)
        self.play(LaggedStartMap(Create, ocean, lag_ratio=0.12, run_time=1.4))

        intro = self.body(
            "Before we charted the ocean, crossing it meant rowing the whole way.",
            scale=0.42, color=INK,
        ).to_edge(UP, buff=0.7)
        self.play(FadeIn(intro, shift=DOWN * 0.15), run_time=0.8)
        self.wait(0.7)

        boat = little_boat(INK, scale=1.0).move_to([-5.5, -1.25, 0])
        self.play(FadeIn(boat, scale=0.6), run_time=0.6)

        # effort marks: little red "oar strokes" that pulse as the boat drags across
        path = Line([-5.5, -1.25, 0], [5.5, -1.25, 0])
        straight = DashedLine([-5.5, -1.25, 0], [5.5, -1.25, 0],
                              color=RED, stroke_width=3, dash_length=0.14)
        straight.set_opacity(0.0)

        rowing_label = VGroup(
            self.ttl("ROWING", scale=0.5, color=RED),
            self.body("fighting the water — brute force", scale=0.34, color=MUTED),
        ).arrange(DOWN, buff=0.12).next_to([0, -1.25, 0], DOWN, buff=0.75)

        self.play(FadeIn(rowing_label, shift=UP * 0.1), run_time=0.6)

        # drag the boat across with effortful oar bursts
        n = 9
        bursts = VGroup()
        self.add(straight.set_opacity(0.85))
        for i in range(1, n + 1):
            t = i / n
            target = path.point_from_proportion(t)
            burst = VGroup(
                Line([-0.18, 0.12, 0], [0.18, -0.12, 0], color=ORANGE, stroke_width=4),
                Line([-0.18, -0.12, 0], [0.18, 0.12, 0], color=ORANGE, stroke_width=4),
            ).scale(0.7).move_to(target + UP * 0.32)
            bursts.add(burst)
            self.play(
                boat.animate.move_to(target),
                FadeIn(burst, scale=0.5),
                run_time=0.32, rate_func=rush_into,
            )
            self.play(burst.animate.set_opacity(0.0), run_time=0.12)

        fuel_row = self.ttl("fuel: enormous", scale=0.46, color=RED)
        fuel_row.next_to(rowing_label, DOWN, buff=0.3)
        self.play(Write(fuel_row), run_time=0.7)
        self.wait(1.0)

        # clear the rowing artifacts, keep the ocean + boat
        self.play(
            FadeOut(rowing_label), FadeOut(fuel_row),
            FadeOut(straight), FadeOut(intro), FadeOut(bursts),
            run_time=0.7,
        )

        # ---------------------------------------------------------------
        # 2) Map the currents -> sailing for free
        # ---------------------------------------------------------------
        turn = self.body(
            "Then sailors mapped the currents. The same crossing cost almost nothing.",
            scale=0.42, color=INK,
        ).to_edge(UP, buff=0.7)
        self.play(FadeIn(turn, shift=DOWN * 0.15), run_time=0.8)

        # reset boat to the left
        self.play(boat.animate.move_to([-5.5, -1.05, 0]), run_time=0.6)

        # flowing current arrows (TEAL) — a gentle conveyor across the ocean band
        currents = VGroup()
        for k in range(7):
            x0 = -5.6 + k * 1.75
            y0 = -1.05 + 0.22 * np.sin(0.9 * k)
            arr = Arrow(
                [x0, y0, 0], [x0 + 1.0, y0 + 0.18 * np.cos(0.9 * k), 0],
                color=TEAL, buff=0, stroke_width=4,
                max_tip_length_to_length_ratio=0.32,
            )
            currents.add(arr)
        self.play(LaggedStart(*[GrowArrow(a) for a in currents],
                              lag_ratio=0.12, run_time=1.2))

        sailing_label = VGroup(
            self.ttl("SAILING", scale=0.5, color=TEAL),
            self.body("let the ocean carry you", scale=0.34, color=MUTED),
        ).arrange(DOWN, buff=0.12).next_to([0, -1.05, 0], DOWN, buff=0.95)
        self.play(FadeIn(sailing_label, shift=UP * 0.1), run_time=0.6)

        # boat rides the current effortlessly — a smooth curved glide
        glide = ParametricFunction(
            lambda t: np.array([-5.5 + 11 * t, -1.05 + 0.28 * np.sin(2.2 * PI * t), 0]),
            t_range=[0, 1], color=TEAL,
        )
        self.play(MoveAlongPath(boat, glide), run_time=2.2, rate_func=linear)

        fuel_sail = self.ttl("fuel: ~0", scale=0.46, color=TEAL)
        fuel_sail.next_to(sailing_label, DOWN, buff=0.3)
        self.play(Write(fuel_sail), run_time=0.7)
        self.wait(1.2)

        # ---------------------------------------------------------------
        # 3) Transition: ocean -> space, boat -> spacecraft, currents -> gravity tubes
        # ---------------------------------------------------------------
        bridge = self.body(
            "Space has currents too.",
            scale=0.5, color=YELLOW,
        ).to_edge(UP, buff=0.7)

        stars = starfield(150)
        self.play(
            FadeOut(turn), FadeOut(sailing_label), FadeOut(fuel_sail),
            FadeOut(ocean), FadeOut(currents), FadeOut(boat),
            run_time=0.9,
        )
        self.add(stars)
        self.play(
            LaggedStartMap(FadeIn, stars, lag_ratio=0.004, run_time=1.2),
            FadeIn(bridge, shift=DOWN * 0.15),
        )

        # two planet dots
        pA = np.array([-4.2, -0.4, 0])
        pB = np.array([4.2, -0.4, 0])
        planetA = glow_dot(pA, EARTH, radius=0.18, glow=0.5)
        planetB = glow_dot(pB, ORANGE, radius=0.15, glow=0.5)
        labA = self.body("world A", scale=0.32, color=MUTED).next_to(pA, DOWN, buff=0.3)
        labB = self.body("world B", scale=0.32, color=MUTED).next_to(pB, DOWN, buff=0.3)
        self.play(FadeIn(planetA), FadeIn(planetB),
                  FadeIn(labA), FadeIn(labB), run_time=0.8)

        # glowing gravity tube between the worlds — a bundle of teal strands
        tubes = VGroup()
        for off in (-0.22, -0.07, 0.07, 0.22):
            strand = ParametricFunction(
                lambda t, off=off: np.array([
                    -4.2 + 8.4 * t,
                    -0.4 + off * 4 * np.sin(PI * t) + 0.9 * np.sin(PI * t),
                    0,
                ]),
                t_range=[0, 1], color=TEAL,
            ).set_stroke(width=3, opacity=0.55)
            tubes.add(strand)
        spine = ParametricFunction(
            lambda t: np.array([-4.2 + 8.4 * t, -0.4 + 0.9 * np.sin(PI * t), 0]),
            t_range=[0, 1], color=TEAL,
        ).set_stroke(width=5, opacity=0.95)

        tube_label = self.body(
            "invisible tubes of gravity — they carry a spacecraft for almost zero fuel",
            scale=0.36, color=TEAL,
        ).next_to([0, -2.0, 0], DOWN, buff=0.1).shift(UP * 0.3)

        self.play(Create(tubes), run_time=1.4)
        self.play(Create(spine), run_time=1.0)
        self.play(FadeIn(tube_label, shift=UP * 0.1), run_time=0.7)

        # a spacecraft riding the spine
        craft = glow_dot(pA, YELLOW, radius=0.07, glow=0.5)
        self.add(craft)
        self.play(MoveAlongPath(craft, spine), run_time=2.4, rate_func=smooth)
        self.wait(0.6)

        # ---------------------------------------------------------------
        # 4) These are real — three mission tags
        # ---------------------------------------------------------------
        self.play(
            FadeOut(tube_label), FadeOut(labA), FadeOut(labB),
            run_time=0.6,
        )
        real = self.body("These are real. A handful have already been used:",
                         scale=0.38, color=INK).next_to([0, -1.7, 0], DOWN, buff=0.1)
        self.play(FadeIn(real, shift=UP * 0.1), run_time=0.7)

        names = ["Genesis", "ARTEMIS", "Hiten rescue"]
        tags = VGroup()
        for nm in names:
            t = Text(nm, font="Helvetica Neue", color=TEAL, weight=MEDIUM).scale(0.36)
            box = SurroundingRectangle(t, color=TEAL, buff=0.14,
                                       corner_radius=0.08).set_stroke(width=1.6)
            tags.add(VGroup(box, t))
        tags.arrange(RIGHT, buff=0.5).next_to(real, DOWN, buff=0.35)
        self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.12) for m in tags],
                              lag_ratio=0.25, run_time=1.2))
        self.wait(1.0)

        # ---------------------------------------------------------------
        # 5) Closing line
        # ---------------------------------------------------------------
        self.play(
            FadeOut(bridge), FadeOut(real), FadeOut(tags),
            FadeOut(tubes), FadeOut(spine), FadeOut(craft),
            FadeOut(planetA), FadeOut(planetB),
            run_time=0.9,
        )
        close1 = self.ttl("These roads are already there.", scale=0.6, color=INK)
        close2 = self.ttl("We just couldn't afford the map.", scale=0.6, color=YELLOW)
        closing = VGroup(close1, close2).arrange(DOWN, buff=0.35).move_to(ORIGIN)
        self.play(Write(close1), run_time=1.1)
        self.play(FadeIn(close2, shift=UP * 0.15), run_time=0.9)
        self.wait(1.6)

        self.play(FadeOut(closing), FadeOut(stars), run_time=1.1)
        self.wait(0.3)
