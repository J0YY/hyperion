"""Chapter 11 — The Junctions: heteroclinic connections."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from manim import *
from hyperion_theme import *


class S11_Connections(HScene):
    def construct(self):
        self.chapter_card("PART 11", "Where Currents Meet", "heteroclinic connections")

        stars = starfield(110)
        self.add(stars)
        self.play(LaggedStartMap(FadeIn, stars, lag_ratio=0.004, run_time=0.9))

        # ===============================================================
        # 1) RECALL — each pass-orbit has an unstable tube + a stable tube.
        # ===============================================================
        recall = self.body(
            "Recall: every loop at a pass has two tubes.",
            color=INK).scale(1.0).to_edge(UP, buff=0.55)
        self.play(FadeIn(recall, shift=DOWN * 0.12), run_time=0.7)

        # Two little pass-loops on the left half of the screen.
        L1_pt = np.array([-4.3, -0.2, 0.0])
        L2_pt = np.array([0.2, 1.4, 0.0])

        loop1 = Ellipse(width=0.85, height=0.55, color=YELLOW,
                        stroke_width=2.5).move_to(L1_pt)
        loop2 = Ellipse(width=0.85, height=0.55, color=YELLOW,
                        stroke_width=2.5).move_to(L2_pt)
        l1_tag = self.body("loop at L1", color=YELLOW).scale(0.8).next_to(loop1, DOWN, buff=0.14)
        l2_tag = self.body("loop at L2", color=YELLOW).scale(0.8).next_to(loop2, UP, buff=0.14)
        self.play(Create(loop1), Create(loop2),
                  FadeIn(l1_tag), FadeIn(l2_tag), run_time=0.9)
        self.wait(1.0)

        # Unstable tube (ORANGE) flung off loop1; stable tube (TEAL) falling onto loop2.
        unstable = ParametricFunction(
            lambda t: loop1.get_right() + np.array([
                2.7 * t,
                0.9 * np.sin(2.1 * t) + 0.55 * t,
                0.0]),
            t_range=[0, 1.0], color=ORANGE, stroke_width=4)
        stable = ParametricFunction(
            lambda t: loop2.get_left() + np.array([
                -2.6 * t,
                -0.7 * np.sin(2.0 * t) + 0.15 * t,
                0.0]),
            t_range=[0, 1.0], color=TEAL, stroke_width=4)

        u_lbl = self.body("UNSTABLE tube\n— flung off L1", color=ORANGE).scale(0.72)
        u_lbl.move_to([-2.0, -1.9, 0.0])
        s_lbl = self.body("STABLE tube\n— falls onto L2", color=TEAL).scale(0.72)
        s_lbl.move_to([-1.7, 2.7, 0.0])

        self.play(Create(unstable), FadeIn(u_lbl, shift=UP * 0.1), run_time=1.1)
        self.wait(0.8)
        self.play(Create(stable), FadeIn(s_lbl, shift=DOWN * 0.1), run_time=1.1)
        self.wait(1.3)

        # ===============================================================
        # KEY INSIGHT — where the two tubes overlap, a free handoff.
        # ===============================================================
        self.play(FadeOut(recall), FadeOut(u_lbl), FadeOut(s_lbl), run_time=0.5)

        key = self.ttl("Where they overlap...", color=YELLOW).scale(0.7)
        key.to_edge(UP, buff=0.55).to_edge(RIGHT, buff=0.7)
        body1 = self.body(
            "the unstable tube of one loop\n"
            "shares the same point — same\n"
            "position AND velocity — as the\n"
            "stable tube of another.",
            color=MUTED).scale(0.92)
        body1.next_to(key, DOWN, buff=0.3, aligned_edge=RIGHT)
        self.play(Write(key), run_time=0.7)
        self.play(FadeIn(body1, shift=UP * 0.12), run_time=0.8)
        self.wait(1.4)

        # Junction marker where the two tubes meet.
        junction = unstable.get_end()
        jdot = glow_dot(junction, YELLOW, radius=0.09, glow=0.5)
        ring = Circle(radius=0.28, color=YELLOW, stroke_width=3).move_to(junction)
        self.play(FadeIn(jdot), Create(ring),
                  Flash(junction, color=YELLOW, line_length=0.2,
                        num_lines=12, flash_radius=0.4), run_time=0.9)
        self.wait(0.6)

        coast = self.body(
            "A craft can COAST off the first\n"
            "and onto the second — for\n"
            "nearly nothing.",
            color=TEAL).scale(0.92)
        coast.next_to(body1, DOWN, buff=0.35, aligned_edge=RIGHT)
        self.play(FadeIn(coast, shift=UP * 0.12), run_time=0.8)
        self.wait(1.0)

        # Craft hands off orange -> green at the junction.
        craft = RegularPolygon(3, color=INK, fill_opacity=1,
                               stroke_width=0).set_fill(INK).scale(0.1)
        craft.move_to(loop1.get_right())
        self.add(craft)
        self.play(MoveAlongPath(craft, unstable), run_time=1.4, rate_func=linear)
        self.play(Indicate(ring, color=YELLOW, scale_factor=1.25), run_time=0.6)
        # arrives on the green tube going backward (stable tube falls INTO loop2)
        stable_fwd = ParametricFunction(
            lambda t: loop2.get_left() + np.array([
                -2.6 * (1 - t),
                -0.7 * np.sin(2.0 * (1 - t)) + 0.15 * (1 - t),
                0.0]),
            t_range=[0, 1.0], color=TEAL, stroke_width=4)
        self.play(MoveAlongPath(craft, stable_fwd), run_time=1.4, rate_func=linear)
        self.wait(0.5)

        # Name it.
        name = self.ttl("Heteroclinic connection", color=YELLOW).scale(0.58)
        name.next_to(coast, DOWN, buff=0.4, aligned_edge=RIGHT)
        defn = self.body(
            "a path that leaves one orbit\n"
            "and arrives at a different one,\n"
            "for free.",
            color=INK).scale(0.88)
        defn.next_to(name, DOWN, buff=0.22, aligned_edge=RIGHT)
        self.play(Write(name), run_time=0.8)
        self.play(FadeIn(defn, shift=UP * 0.12), run_time=0.8)
        self.wait(3.4)

        # Clear for the Poincare section.
        self.play(
            FadeOut(VGroup(key, body1, coast, name, defn, craft,
                           loop1, loop2, l1_tag, l2_tag, unstable, stable,
                           jdot, ring)),
            run_time=0.8)

        # ===============================================================
        # 2) HOW we detect it — the Poincare section.
        # ===============================================================
        ps_ttl = self.ttl("How do we find these?", color=INK).scale(0.7)
        ps_ttl.to_edge(UP, buff=0.55)
        self.play(Write(ps_ttl), run_time=0.7)
        self.wait(0.3)

        ps_name = self.ttl("The Poincaré section", color=YELLOW).scale(0.62)
        ps_name.next_to(ps_ttl, DOWN, buff=0.35)
        ps_def = self.body(
            "Instead of watching the whole tangled motion, we put a flat\n"
            "screen across the flow and mark a dot every time a trajectory\n"
            "pierces it — like a doctor taking a cross-section.",
            color=MUTED).scale(0.82)
        ps_def.next_to(ps_name, DOWN, buff=0.28)
        self.play(Write(ps_name), run_time=0.8)
        self.play(FadeIn(ps_def, shift=UP * 0.12), run_time=0.8)
        self.wait(2.2)
        self.play(FadeOut(ps_ttl), FadeOut(ps_name), FadeOut(ps_def), run_time=0.6)

        # --- LEFT: the cutting plane + tubes crossing it. ---------------
        # A vertical cutting line on the left.
        cut_x = -4.2
        cut = DashedLine([cut_x, 2.6, 0.0], [cut_x, -2.6, 0.0],
                         color=PURPLE, stroke_width=3)
        cut_lbl = self.body("cutting plane", color=PURPLE).scale(0.72)
        cut_lbl.next_to(cut, UP, buff=0.12)
        self.play(Create(cut), FadeIn(cut_lbl), run_time=0.8)

        # Orange and green tubes weaving through the plane.
        o_tube = ParametricFunction(
            lambda t: np.array([
                cut_x - 1.4 + 2.8 * t,
                1.3 * np.sin(3.0 * t + 0.4) + 0.6,
                0.0]),
            t_range=[0, 1.0], color=ORANGE, stroke_width=4)
        g_tube = ParametricFunction(
            lambda t: np.array([
                cut_x - 1.4 + 2.8 * t,
                1.1 * np.sin(2.6 * t - 0.2) - 0.7,
                0.0]),
            t_range=[0, 1.0], color=TEAL, stroke_width=4)
        self.play(Create(o_tube), Create(g_tube), run_time=1.0)

        # Where each tube crosses cut_x, leave a dot.
        def y_at(func, target_x):
            ts = np.linspace(0, 1, 400)
            best_t, best_d = 0, 1e9
            for t in ts:
                p = func.function(t)
                d = abs(p[0] - target_x)
                if d < best_d:
                    best_d, best_t = d, t
            return func.function(best_t)[1]

        o_cross = np.array([cut_x, y_at(o_tube, cut_x), 0.0])
        g_cross = np.array([cut_x, y_at(g_tube, cut_x), 0.0])
        o_pierce = Dot(o_cross, radius=0.07, color=ORANGE).set_z_index(6)
        g_pierce = Dot(g_cross, radius=0.07, color=TEAL).set_z_index(6)
        self.play(FadeIn(o_pierce, scale=0.4),
                  Flash(o_cross, color=ORANGE, line_length=0.12,
                        num_lines=8, flash_radius=0.2), run_time=0.6)
        self.play(FadeIn(g_pierce, scale=0.4),
                  Flash(g_cross, color=TEAL, line_length=0.12,
                        num_lines=8, flash_radius=0.2), run_time=0.6)

        pierce_lbl = self.body("a dot at every piercing", color=INK).scale(0.72)
        pierce_lbl.next_to(cut, DOWN, buff=0.12)
        self.play(FadeIn(pierce_lbl), run_time=0.5)
        self.wait(1.6)

        # --- RIGHT: the 2D section panel (position vs velocity). --------
        axes = Axes(
            x_range=[0, 6, 1], y_range=[0, 6, 1],
            x_length=3.6, y_length=3.4,
            tips=False,
            axis_config={"color": FAINT, "stroke_width": 2,
                         "include_ticks": False},
        ).move_to([2.2, -0.3, 0.0])
        x_axis_lbl = self.body("position", color=MUTED).scale(0.66)
        x_axis_lbl.next_to(axes, DOWN, buff=0.14)
        y_axis_lbl = self.body("velocity", color=MUTED).scale(0.66).rotate(PI / 2)
        y_axis_lbl.next_to(axes, LEFT, buff=0.14)
        panel_ttl = self.body("the 'section' panel", color=INK).scale(0.74)
        panel_ttl.next_to(axes, UP, buff=0.2)
        self.play(Create(axes), FadeIn(x_axis_lbl), FadeIn(y_axis_lbl),
                  FadeIn(panel_ttl), run_time=0.9)

        # Orange dots scatter (the unstable tube's piercings).
        rng = np.random.default_rng(11)
        o_pts = [(2.4, 3.1), (3.0, 3.6), (3.6, 4.0), (2.0, 2.7),
                 (4.1, 4.3), (3.3, 3.9)]
        g_pts = [(1.3, 1.6), (1.9, 2.2), (2.5, 2.6), (3.6, 4.0),
                 (4.4, 4.0), (3.0, 3.1)]   # one matches orange (3.6, 4.0)
        o_dots = VGroup(*[Dot(axes.c2p(x, y), radius=0.055, color=ORANGE)
                          for x, y in o_pts])
        g_dots = VGroup(*[Dot(axes.c2p(x, y), radius=0.055, color=TEAL)
                          for x, y in g_pts])

        o_panel_lbl = self.body("orange tube's dots", color=ORANGE).scale(0.6)
        o_panel_lbl.move_to([5.4, 1.5, 0.0])
        g_panel_lbl = self.body("green tube's dots", color=TEAL).scale(0.6)
        g_panel_lbl.next_to(o_panel_lbl, DOWN, buff=0.16, aligned_edge=LEFT)

        self.play(LaggedStartMap(lambda m: FadeIn(m, scale=0.5), o_dots,
                                 lag_ratio=0.15), FadeIn(o_panel_lbl),
                  run_time=1.0)
        self.play(LaggedStartMap(lambda m: FadeIn(m, scale=0.5), g_dots,
                                 lag_ratio=0.15), FadeIn(g_panel_lbl),
                  run_time=1.0)
        self.wait(1.6)

        # --- THE MATCH: orange dot on top of green dot. -----------------
        match_pt = axes.c2p(3.6, 4.0)
        match_ring = Circle(radius=0.18, color=YELLOW, stroke_width=3.5).move_to(match_pt)
        self.play(Create(match_ring),
                  Flash(match_pt, color=YELLOW, line_length=0.15,
                        num_lines=12, flash_radius=0.3), run_time=0.9)

        match_txt = self.ttl("Match found", color=YELLOW).scale(0.5)
        match_txt.move_to([5.3, 0.4, 0.0])
        match_sub = self.body(
            "same position\nAND velocity\n= a free transfer.",
            color=INK).scale(0.62)
        match_sub.next_to(match_txt, DOWN, buff=0.16, aligned_edge=LEFT)
        self.play(Write(match_txt), run_time=0.7)
        self.play(FadeIn(match_sub, shift=UP * 0.1), run_time=0.7)
        self.wait(1.8)

        # Tiny delta-v note if they don't match exactly.
        dv = self.body(
            "If close but not exact:\n"
            "one small engine nudge\n"
            "(a tiny Δv) bridges it.",
            color=ORANGE).scale(0.6)
        dv.next_to(match_sub, DOWN, buff=0.26, aligned_edge=LEFT)
        self.play(FadeIn(dv, shift=UP * 0.1), run_time=0.8)
        self.wait(3.0)

        # ===============================================================
        # END
        # ===============================================================
        self.play(FadeOut(VGroup(
            cut, cut_lbl, o_tube, g_tube, o_pierce, g_pierce, pierce_lbl,
            axes, x_axis_lbl, y_axis_lbl, panel_ttl, o_dots, g_dots,
            o_panel_lbl, g_panel_lbl, match_ring, match_txt, match_sub, dv)),
            FadeOut(stars), run_time=1.0)
        self.wait(0.3)
