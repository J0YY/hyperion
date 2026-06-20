"""Chapter 6 — The Jacobi constant: the one conserved number."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from manim import *
from hyperion_theme import *


class S06_Jacobi(HScene):
    def construct(self):
        self.chapter_card("PART 6", "The One Conserved Number", "the Jacobi constant")

        stars = starfield(120)
        self.add(stars)
        self.play(LaggedStartMap(FadeIn, stars, lag_ratio=0.004, run_time=1.0))

        # ---------------------------------------------------------------
        # 1) Motivation + the equation
        # ---------------------------------------------------------------
        motive = self.body(
            "In this system almost nothing stays constant...",
            scale=0.42, color=INK,
        ).to_edge(UP, buff=0.6)
        self.play(FadeIn(motive, shift=DOWN * 0.12), run_time=0.8)
        self.wait(0.6)

        motive2 = self.body(
            "except one combination of position and speed.",
            scale=0.42, color=YELLOW,
        ).next_to(motive, DOWN, buff=0.22)
        self.play(FadeIn(motive2, shift=DOWN * 0.1), run_time=0.8)
        self.wait(0.7)
        self.play(FadeOut(motive), FadeOut(motive2), run_time=0.5)

        eq = MathTex(
            r"C_J", r"=", r"2\,\Omega(x,y,z)", r"-",
            r"\left(\dot{x}^2+\dot{y}^2+\dot{z}^2\right)",
            color=INK,
        ).scale(0.95).move_to(UP * 1.1)
        self.play(Write(eq), run_time=2.0)
        self.wait(0.5)

        # color the two physical pieces
        eq[2].set_color(PURPLE)   # 2 Omega
        eq[4].set_color(GREEN)    # speed squared
        self.play(Indicate(eq[2], color=PURPLE, scale_factor=1.08),
                  Indicate(eq[4], color=GREEN, scale_factor=1.08), run_time=1.0)

        # term labels with connector braces
        brace_pot = Brace(eq[2], DOWN, color=PURPLE)
        lbl_pot = VGroup(
            self.body("twice the terrain height", scale=0.34, color=PURPLE),
            self.body("(potential)", scale=0.32, color=MUTED),
        ).arrange(DOWN, buff=0.06)
        lbl_pot.next_to(brace_pot, DOWN, buff=0.12)

        brace_kin = Brace(eq[4], DOWN, color=GREEN)
        lbl_kin = VGroup(
            self.body("speed squared", scale=0.34, color=GREEN),
            self.body("(kinetic)", scale=0.32, color=MUTED),
        ).arrange(DOWN, buff=0.06)
        lbl_kin.next_to(brace_kin, DOWN, buff=0.12)

        self.play(GrowFromCenter(brace_pot), FadeIn(lbl_pot, shift=DOWN * 0.1),
                  run_time=0.8)
        self.play(GrowFromCenter(brace_kin), FadeIn(lbl_kin, shift=DOWN * 0.1),
                  run_time=0.8)
        self.wait(0.6)

        tradeoff = self.body(
            "C_J trades altitude on the terrain against speed.",
            scale=0.4, color=INK,
        ).next_to(lbl_pot, DOWN, buff=0.55)
        tradeoff.move_to([tradeoff.get_x(), -1.6, 0]).set_x(eq.get_x())
        self.play(FadeIn(tradeoff, shift=UP * 0.1), run_time=0.7)
        self.wait(1.0)

        # ---------------------------------------------------------------
        # 2) Conservation demo: number stays fixed while craft moves
        # ---------------------------------------------------------------
        self.play(
            FadeOut(brace_pot), FadeOut(lbl_pot),
            FadeOut(brace_kin), FadeOut(lbl_kin),
            FadeOut(tradeoff),
            eq.animate.scale(0.62).to_edge(UP, buff=0.55),
            run_time=1.0,
        )

        coast_lbl = self.body(
            "Coasting with engines off, C_J never changes",
            scale=0.38, color=TEAL,
        ).next_to(eq, DOWN, buff=0.3)
        self.play(FadeIn(coast_lbl, shift=DOWN * 0.1), run_time=0.7)

        # a halfpipe-style terrain cross-section on the left
        hp_center = np.array([-3.4, -1.2, 0])
        def hill(x):
            return 0.95 * (x / 2.4) ** 2   # valley shape
        terrain = ParametricFunction(
            lambda t: hp_center + np.array([t, hill(t), 0]),
            t_range=[-2.6, 2.6, 0.05], color=PURPLE,
        ).set_stroke(width=4)
        ground_lbl = self.body("the gravity terrain (cross-section)",
                               scale=0.3, color=MUTED)
        ground_lbl.next_to(terrain, UP, buff=0.25)
        self.play(Create(terrain), FadeIn(ground_lbl), run_time=1.0)

        # live readout panel on the right
        readout_title = self.body("live readout", scale=0.32, color=MUTED)
        cj_val = MathTex(r"C_J = 3.15", color=TEAL).scale(0.8)
        speed_val = MathTex(r"\text{speed} = \text{low}", color=GREEN).scale(0.55)
        height_val = MathTex(r"\text{height} = \text{high}", color=PURPLE).scale(0.55)
        readout = VGroup(readout_title, cj_val, speed_val, height_val)\
            .arrange(DOWN, buff=0.22)
        readout.to_edge(RIGHT, buff=1.0).shift(DOWN * 0.4)
        box = SurroundingRectangle(readout, color=FAINT, buff=0.3,
                                   corner_radius=0.1).set_stroke(width=1.5)
        self.play(FadeIn(readout), Create(box), run_time=0.8)

        # the skateboarder: fast in valley, slow on hills
        craft = glow_dot(hp_center + LEFT * 2.4 + UP * hill(-2.4),
                         YELLOW, radius=0.07, glow=0.5)
        self.add(craft)

        # oscillate back and forth in the halfpipe a few times
        def at(x):
            return hp_center + np.array([x, hill(x), 0])

        # cj stays pinned at 3.15 the whole time; craft swings valley<->rim
        targets = [2.4, -2.4, 2.4, -2.4]
        for tx in targets:
            self.play(
                MoveAlongPath(craft, ParametricFunction(
                    lambda t, x0=craft.get_center()[0] - hp_center[0], x1=tx:
                        at(x0 + (x1 - x0) * t),
                    t_range=[0, 1])),
                run_time=1.3, rate_func=smooth,
            )
            # update the speed/height readouts, C_J stays fixed
            at_rim = abs(tx) > 0.1   # craft ends at the rim (slow, high)
            spd = "low" if at_rim else "high"
            hgt = "high" if at_rim else "low"
            ns = MathTex(rf"\text{{speed}} = \text{{{spd}}}",
                         color=GREEN).scale(0.55).move_to(speed_val)
            nh = MathTex(rf"\text{{height}} = \text{{{hgt}}}",
                         color=PURPLE).scale(0.55).move_to(height_val)
            self.play(Transform(speed_val, ns), Transform(height_val, nh),
                      Flash(cj_val, color=TEAL, line_length=0.08,
                            flash_radius=0.55, num_lines=10),
                      run_time=0.4)

        pinned = self.body("← stays pinned at 3.15", scale=0.3, color=TEAL)
        pinned.next_to(cj_val, RIGHT, buff=0.1)
        # keep it inside frame
        if pinned.get_right()[0] > 6.8:
            pinned.next_to(box, DOWN, buff=0.15)
        self.play(FadeIn(pinned, shift=LEFT * 0.1), run_time=0.6)
        self.wait(0.8)

        # ---------------------------------------------------------------
        # 2b) Contrast: firing an engine is the only way to change C_J
        # ---------------------------------------------------------------
        thrust_lbl = self.body("Fire an engine — the only way to change C_J",
                               scale=0.34, color=RED)
        thrust_lbl.next_to(coast_lbl, DOWN, buff=0.18)
        self.play(FadeOut(pinned), FadeIn(thrust_lbl, shift=DOWN * 0.08),
                  run_time=0.6)

        # thrust flash on the craft, number bumps up
        new_cj = MathTex(r"C_J = 3.31", color=RED).scale(0.8).move_to(cj_val)
        self.play(
            Flash(craft, color=RED, line_length=0.3, flash_radius=0.4,
                  num_lines=14, run_time=0.6),
        )
        self.play(Transform(cj_val, new_cj), run_time=0.5)
        bump = self.body("thrust → C_J jumps", scale=0.3, color=RED)
        bump.next_to(box, DOWN, buff=0.18)
        self.play(FadeIn(bump, shift=UP * 0.08), run_time=0.5)
        self.wait(1.0)

        # ---------------------------------------------------------------
        # 3) Why it matters + tease the zero-velocity wall
        # ---------------------------------------------------------------
        self.play(
            FadeOut(terrain), FadeOut(ground_lbl), FadeOut(craft),
            FadeOut(readout), FadeOut(box), FadeOut(bump),
            FadeOut(coast_lbl), FadeOut(thrust_lbl), FadeOut(eq),
            run_time=0.9,
        )

        why = self.body(
            "This single number labels which regions of space you can reach.",
            scale=0.42, color=INK,
        ).to_edge(UP, buff=0.7)
        self.play(FadeIn(why, shift=DOWN * 0.1), run_time=0.8)
        self.wait(0.6)

        # set speed = 0  ->  2 Omega = C_J is a wall
        wall_eq = MathTex(
            r"\text{set speed} = 0", r"\;\Rightarrow\;",
            r"2\,\Omega = C_J", r"\;\;\text{(a wall)}",
            color=INK,
        ).scale(0.7)
        wall_eq[2].set_color(PURPLE)
        wall_eq[3].set_color(PURPLE)
        wall_eq.next_to(why, DOWN, buff=0.45)
        self.play(Write(wall_eq), run_time=1.4)
        self.wait(0.6)

        # foreshadow: draw one ZVC at this energy
        primaries = make_primaries()
        self.play(FadeIn(primaries), run_time=0.6)
        wall = zvc(3.17, color=PURPLE, stroke=3.0)
        wall_label = self.body("the wall at this energy", scale=0.34, color=PURPLE)
        wall_label.to_edge(RIGHT, buff=0.6).shift(DOWN * 1.4)
        self.play(Create(wall), run_time=2.0)
        self.play(FadeIn(wall_label, shift=UP * 0.1), run_time=0.6)
        self.wait(0.8)

        tease = self.body(
            "Pick a C_J, and the terrain splits into where-you-can-go and where-you-can't. Watch.",
            scale=0.38, color=YELLOW,
        ).to_edge(DOWN, buff=0.5)
        self.play(FadeIn(tease, shift=UP * 0.1), run_time=0.8)
        self.wait(1.6)

        self.play(
            FadeOut(why), FadeOut(wall_eq), FadeOut(primaries),
            FadeOut(wall), FadeOut(wall_label), FadeOut(tease),
            FadeOut(stars),
            run_time=1.0,
        )
        self.wait(0.3)
