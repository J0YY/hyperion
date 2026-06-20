"""Chapter 2 — Why it's hard: two bodies, then chaos."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from manim import *
from hyperion_theme import *


class S02_Chaos(HScene):
    def construct(self):
        self.chapter_card("PART 2", "Two Bodies, Then Chaos")

        stars = starfield(120)
        self.add(stars)

        # ===============================================================
        # 1) Two bodies = SOLVED
        # ===============================================================
        center = np.array([-2.4, 0.2, 0])
        sun = glow_dot(center, SUN, radius=0.16, glow=0.5)

        a, b = 2.3, 1.45          # ellipse semi-axes (screen units)
        c = np.sqrt(a * a - b * b)
        ell_center = center + np.array([c, 0, 0])  # focus at the sun
        ellipse = Ellipse(width=2 * a, height=2 * b, color=BLUE).move_to(ell_center)
        ellipse.set_stroke(width=2.5, opacity=0.8)

        self.play(FadeIn(sun), run_time=0.6)

        head = self.ttl("Two bodies under gravity:  solved.", scale=0.5, color=INK)
        head.to_edge(UP, buff=0.7)
        self.play(FadeIn(head, shift=DOWN * 0.15), run_time=0.7)

        planet = glow_dot(ell_center + np.array([a, 0, 0]), EARTH, radius=0.09, glow=0.45)
        trace = TracedPath(lambda: planet.get_center(), stroke_color=BLUE,
                           stroke_width=3, stroke_opacity=0.9)
        self.add(trace, planet)

        self.play(MoveAlongPath(planet, ellipse), run_time=3.2, rate_func=linear)
        self.play(Create(ellipse.set_stroke(opacity=0.35)), run_time=0.4)

        cap1 = self.body(
            "Predictable forever — closed-form ellipses.",
            scale=0.38, color=MUTED,
        )
        cap2 = self.body("Kepler / Newton, 1687.", scale=0.34, color=FAINT)
        caps = VGroup(cap1, cap2).arrange(DOWN, buff=0.12).to_edge(DOWN, buff=0.8)
        self.play(FadeIn(caps, shift=UP * 0.1), run_time=0.7)
        self.wait(1.3)

        self.play(
            FadeOut(head), FadeOut(caps), FadeOut(planet), FadeOut(trace),
            FadeOut(ellipse), FadeOut(sun),
            run_time=0.8,
        )

        # ===============================================================
        # 2) Add a third body -> the three-body problem
        # ===============================================================
        head2 = self.ttl("Add a third body.", scale=0.55, color=INK).to_edge(UP, buff=0.7)
        self.play(FadeIn(head2, shift=DOWN * 0.15), run_time=0.7)

        b1 = glow_dot([-2.6, 0.6, 0], SUN, radius=0.13, glow=0.5)
        b2 = glow_dot([2.4, 0.9, 0], EARTH, radius=0.11, glow=0.5)
        b3 = glow_dot([0.2, -1.4, 0], RED, radius=0.10, glow=0.5)
        bodies = VGroup(b1, b2, b3)
        self.play(LaggedStartMap(FadeIn, bodies, lag_ratio=0.2, run_time=1.0))

        name3 = self.body('the famous "three-body problem"', scale=0.42, color=YELLOW)
        name3.next_to(head2, DOWN, buff=0.3)
        nogen = self.body("no general closed-form solution — the motion is chaotic",
                          scale=0.36, color=MUTED)
        nogen.next_to(name3, DOWN, buff=0.22)
        self.play(FadeIn(name3, shift=UP * 0.1), run_time=0.7)
        self.wait(0.4)
        self.play(FadeIn(nogen, shift=UP * 0.1), run_time=0.7)
        self.wait(0.8)

        # define chaos plainly
        self.play(FadeOut(bodies), FadeOut(head2),
                  FadeOut(name3), FadeOut(nogen), run_time=0.7)

        chaos_t = self.ttl("Chaos", scale=0.6, color=YELLOW).to_edge(UP, buff=0.8)
        chaos_def = VGroup(
            self.body("sensitive dependence on initial conditions:", scale=0.4, color=INK),
            self.body("a tiny change in where you start", scale=0.4, color=MUTED),
            self.body("explodes into a completely different destination.", scale=0.4, color=MUTED),
        ).arrange(DOWN, buff=0.18).next_to(chaos_t, DOWN, buff=0.45)
        self.play(Write(chaos_t), run_time=0.8)
        self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.1) for m in chaos_def],
                              lag_ratio=0.35, run_time=1.6))
        self.wait(1.4)
        self.play(FadeOut(chaos_def), run_time=0.6)
        self.play(chaos_t.animate.scale(0.6).to_corner(UL, buff=0.5), run_time=0.7)

        # ===============================================================
        # 3) Demonstrate sensitive dependence — two near-identical launches
        # ===============================================================
        start = np.array([-5.4, -0.2, 0])

        # two chaotic-looking trajectories that start together then fan apart.
        # `s` is +1 / -1: the paths share an identical lead-in, then a divergence
        # term (zero at t=0, exploding with t) drives them to opposite fates.
        def traj(s):
            def f(t):
                x = -5.4 + 5.6 * t
                # shared base wiggle (identical for both craft)
                base = 1.05 * np.sin(2.1 * t) + 0.35 * np.sin(4.4 * t)
                # divergence: ~0 early, grows super-linearly, opposite signs
                grow = (t / 2.0) ** 2.4
                kick = s * grow * (2.7 * np.sin(5.0 * t + 0.6 * s)
                                   + 1.6 * np.sin(9.0 * t))
                y = -0.2 + base + kick
                return np.array([x, np.clip(y * 0.6, -3.3, 3.3), 0])
            return f

        c1 = ParametricFunction(traj(+1.0), t_range=[0, 2.0, 0.01], color=SKY)
        c2 = ParametricFunction(traj(-1.0), t_range=[0, 2.0, 0.01], color=ORANGE)
        for c in (c1, c2):
            c.set_stroke(width=3)

        d1 = glow_dot(c1.get_start(), SKY, radius=0.07, glow=0.5)
        d2 = glow_dot(c2.get_start(), ORANGE, radius=0.07, glow=0.5)

        startlab = self.body("two spacecraft, launched 0.001 apart",
                             scale=0.36, color=INK).to_edge(UP, buff=0.7)
        self.play(FadeIn(startlab, shift=DOWN * 0.1), run_time=0.7)
        self.play(FadeIn(d1), FadeIn(d2), run_time=0.5)

        t1 = TracedPath(lambda: d1.get_center(), stroke_color=SKY,
                        stroke_width=3, stroke_opacity=0.9)
        t2 = TracedPath(lambda: d2.get_center(), stroke_color=ORANGE,
                        stroke_width=3, stroke_opacity=0.9)
        self.add(t1, t2)
        self.play(
            MoveAlongPath(d1, c1), MoveAlongPath(d2, c2),
            run_time=3.4, rate_func=linear,
        )

        diverge = self.ttl("started 0.001 apart  →  ended worlds apart",
                           scale=0.44, color=YELLOW).to_edge(DOWN, buff=0.7)
        self.play(FadeIn(diverge, shift=UP * 0.1), run_time=0.8)
        self.wait(1.4)

        self.play(
            FadeOut(startlab), FadeOut(diverge), FadeOut(d1), FadeOut(d2),
            FadeOut(t1), FadeOut(t2), FadeOut(chaos_t), FadeOut(stars),
            run_time=0.9,
        )

        # ===============================================================
        # 4) Punchline — the currents live inside the chaos
        # ===============================================================
        l1 = self.body("The gravity currents live", scale=0.5, color=INK)
        l2 = self.ttl("inside this chaos.", scale=0.6, color=TEAL)
        top = VGroup(l1, l2).arrange(DOWN, buff=0.25).move_to(UP * 1.6)
        self.play(FadeIn(l1, shift=UP * 0.1), run_time=0.7)
        self.play(Write(l2), run_time=0.9)
        self.wait(0.6)

        mid = VGroup(
            self.body("To find the threads that ride them, you must search", scale=0.4, color=MUTED),
            self.body("the chaotic field at brutal resolution —", scale=0.4, color=MUTED),
            self.body("more compute than anyone can spend.", scale=0.4, color=ORANGE),
        ).arrange(DOWN, buff=0.16).move_to(DOWN * 0.2)
        self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.1) for m in mid],
                              lag_ratio=0.3, run_time=1.6))
        self.wait(1.2)

        punch1 = self.ttl("The physics is known.", scale=0.5, color=INK)
        punch2 = self.ttl("The bottleneck is purely the cost of the search.",
                          scale=0.5, color=YELLOW)
        punch = VGroup(punch1, punch2).arrange(DOWN, buff=0.28).move_to(DOWN * 2.4)
        self.play(Write(punch1), run_time=0.9)
        self.play(FadeIn(punch2, shift=UP * 0.12), run_time=0.9)
        self.wait(1.8)

        self.play(FadeOut(VGroup(top, mid, punch)), run_time=1.1)
        self.wait(0.3)
