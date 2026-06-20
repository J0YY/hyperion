"""Chapter 10 — The Currents (invariant manifolds, the free gravity highways)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from manim import *
from hyperion_theme import *


# ---------------------------------------------------------------------------
# Stylized manifold geometry, positioned around the real L1 from the theme.
# ---------------------------------------------------------------------------
def lyap_loop(center, a=0.42, b=0.30, color=YELLOW, stroke=3.0):
    e = Ellipse(width=2 * a, height=2 * b, color=color)
    e.set_stroke(color, width=stroke)
    e.move_to(center)
    return e


def loop_point(center, a, b, t):
    return np.array([center[0] + a * np.cos(t), center[1] + b * np.sin(t), 0.0])


def stable_tube(center, a, b, n=12, reach=4.6, color=TEAL, side=+1, seed=3):
    """A bundle of smooth curves that CONVERGE from afar onto the loop.

    side=+1 -> tube approaches from the right (toward L2 / deep space).
    Each curve starts spread out far away and funnels into a point on the loop,
    so the bundle reads as a tube/funnel.
    """
    rng = np.random.default_rng(seed)
    curves = VGroup()
    paths = []
    for i in range(n):
        frac = i / (n - 1)
        # stable bundle anchors on the loop's UPPER-right face and funnels up-right
        ang = (-0.42 + frac * 0.46) * PI          # upper-right arc of the loop
        p_loop = loop_point(center, a, b, ang)
        spread = frac                             # 0 .. 1, fans upward
        far = center + np.array([side * reach, 0.6 + spread * 2.2, 0.0])
        mid = center + np.array([side * reach * 0.5, 0.35 + spread * 1.2, 0.0])
        # near sits just outside the loop, lined up with its anchor -> clean funnel
        near = p_loop + np.array([side * 0.42, 0.12, 0.0])
        wob = rng.uniform(-0.07, 0.07)
        midw = mid + np.array([0, wob, 0])
        pts = [far, midw, near, p_loop]
        c = VMobject().set_points_smoothly(pts)
        c.set_stroke(color, width=2.2)
        curves.add(c)
        paths.append(c)
    curves.set_z_index(4)
    curves.paths = paths
    return curves


def unstable_tube(center, a, b, n=12, reach=4.6, color=ORANGE, side=+1, seed=11):
    """A bundle that FANS OFF the loop outward toward the next region."""
    rng = np.random.default_rng(seed)
    curves = VGroup()
    paths = []
    for i in range(n):
        frac = i / (n - 1)
        # unstable bundle leaves the loop's LOWER-right face and fans down-right
        ang = (-0.04 - frac * 0.46) * PI          # lower-right arc of the loop
        p_loop = loop_point(center, a, b, ang)
        spread = frac                             # 0 .. 1, fans downward
        near = p_loop + np.array([side * 0.42, -0.12, 0.0])
        mid = center + np.array([side * reach * 0.5, -0.35 - spread * 1.2, 0.0])
        far = center + np.array([side * reach, -0.6 - spread * 2.2, 0.0])
        wob = rng.uniform(-0.07, 0.07)
        midw = mid + np.array([0, wob, 0])
        pts = [p_loop, near, midw, far]
        c = VMobject().set_points_smoothly(pts)
        c.set_stroke(color, width=2.2)
        curves.add(c)
        paths.append(c)
    curves.set_z_index(4)
    curves.paths = paths
    return curves


class S10_Manifolds(HScene):
    def construct(self):
        self.chapter_card("PART 10", "The Currents", "invariant manifolds — the highways")

        stars = starfield(110)
        self.add(stars)
        self.play(LaggedStartMap(FadeIn, stars, lag_ratio=0.004, run_time=1.0))

        mu = MU_EARTH_MOON
        lp = lagrange_points(mu)
        L1 = cr(*lp["L1"])

        # Context: dim primaries + L1 marker + the unstable loop.
        prims = make_primaries(mu)
        prims.big.set_opacity(0.42)
        prims.small.set_opacity(0.24)
        prims.set_z_index(0)
        l1m = lagrange_marker(L1, "L1").set_z_index(9)
        a, b = 0.42, 0.30
        loop = lyap_loop(L1, a, b, color=YELLOW).set_z_index(8)

        self.play(FadeIn(prims), run_time=0.7)
        self.play(FadeIn(l1m), Create(loop), run_time=1.0)

        setup = self.body(
            "Take one unstable orbit at a pass.\nBecause it is unstable, special paths —\nengines off — spiral onto it, or get flung off it.",
            color=MUTED).scale(0.9)
        setup.to_corner(UL, buff=0.6)
        self.play(FadeIn(setup, shift=DOWN * 0.1), run_time=0.9)
        self.wait(1.1)
        self.play(FadeOut(setup), run_time=0.5)

        # ---------------------------------------------------------------
        # 1) STABLE manifold (TEAL/GREEN) — tube of paths flowing ONTO the loop
        # ---------------------------------------------------------------
        st_title = self.ttl("Stable manifold", color=TEAL).scale(0.56).to_corner(UL, buff=0.6)
        st_def = self.body(
            "a tube of free paths that flow\nONTO the orbit. Drift into it and\nyou are funneled in — no fuel.",
            color=MUTED).scale(0.86)
        st_def.next_to(st_title, DOWN, buff=0.25, aligned_edge=LEFT)
        self.play(FadeIn(st_title, shift=DOWN * 0.1), run_time=0.6)

        stube = stable_tube(L1, a, b, n=12, side=+1, color=TEAL)
        # draw curves converging in
        self.play(LaggedStartMap(lambda m: Create(m), stube,
                                 lag_ratio=0.06, run_time=2.0))
        self.play(FadeIn(st_def, shift=UP * 0.1), run_time=0.7)

        # flowing particles riding INTO the loop along the stable curves
        st_particles = VGroup()
        for i, path in enumerate(stube.paths):
            d = Dot(radius=0.045, color=GREEN).set_z_index(6)
            d.move_to(path.point_from_proportion(0.0))
            st_particles.add(d)
        self.add(st_particles)

        st_tracker = ValueTracker(0.0)

        def make_flow(particles, paths, tracker, loopstart=False):
            def updater(grp):
                ph = tracker.get_value()
                for j, dd in enumerate(grp):
                    frac = (ph + j / len(grp)) % 1.0
                    dd.move_to(paths[j].point_from_proportion(frac))
                    # fade in as it nears the loop (end of stable path)
                    dd.set_opacity(min(1.0, 0.3 + frac))
            return updater

        st_particles.add_updater(make_flow(st_particles, stube.paths, st_tracker))
        self.play(st_tracker.animate.set_value(1.0), run_time=2.6, rate_func=linear)
        self.wait(0.3)
        st_particles.clear_updaters()

        self.play(FadeOut(st_def), FadeOut(st_particles), run_time=0.5)

        # ---------------------------------------------------------------
        # 2) UNSTABLE manifold (ORANGE/RED) — tube flung OFF the loop
        # ---------------------------------------------------------------
        un_title = self.ttl("Unstable manifold", color=ORANGE).scale(0.56)
        un_title.to_corner(UL, buff=0.6)
        un_def = self.body(
            "a tube of free paths flung OFF\nthe orbit, fanning outward toward\nthe next region.",
            color=MUTED).scale(0.86)
        un_def.next_to(un_title, DOWN, buff=0.25, aligned_edge=LEFT)
        # keep the stable tube faint in the background
        self.play(stube.animate.set_stroke(opacity=0.28),
                  ReplacementTransform(st_title, un_title), run_time=0.7)

        utube = unstable_tube(L1, a, b, n=12, side=+1, color=ORANGE)
        self.play(LaggedStartMap(lambda m: Create(m), utube,
                                 lag_ratio=0.06, run_time=2.0))
        self.play(FadeIn(un_def, shift=UP * 0.1), run_time=0.7)

        un_particles = VGroup()
        for path in utube.paths:
            d = Dot(radius=0.045, color=RED).set_z_index(6)
            d.move_to(path.point_from_proportion(0.0))
            un_particles.add(d)
        self.add(un_particles)
        un_tracker = ValueTracker(0.0)

        def un_updater(grp):
            ph = un_tracker.get_value()
            for j, dd in enumerate(grp):
                frac = (ph + j / len(grp)) % 1.0
                dd.move_to(utube.paths[j].point_from_proportion(frac))
                dd.set_opacity(min(1.0, 1.3 - frac))
        un_particles.add_updater(un_updater)
        self.play(un_tracker.animate.set_value(1.0), run_time=2.6, rate_func=linear)
        un_particles.clear_updaters()
        self.wait(0.3)

        # define "manifold"
        man_def = self.body(
            "manifold = the whole surface swept\nout by this family of free paths.",
            color=YELLOW).scale(0.86)
        man_def.next_to(un_def, DOWN, buff=0.35, aligned_edge=LEFT)
        self.play(FadeIn(man_def, shift=UP * 0.1), run_time=0.8)
        self.wait(1.0)

        self.play(FadeOut(un_title), FadeOut(un_def), FadeOut(man_def),
                  FadeOut(un_particles),
                  utube.animate.set_stroke(opacity=0.25),
                  run_time=0.7)

        # ---------------------------------------------------------------
        # 3) HOW we get them — the monodromy matrix + eigenvalues
        # ---------------------------------------------------------------
        # move the whole picture left; math goes on the right.
        picture = VGroup(prims, l1m, loop, stube, utube)
        self.play(picture.animate.scale(0.66).to_edge(LEFT, buff=0.4).shift(DOWN * 0.1),
                  run_time=1.0)

        how_t = self.ttl("How we find the tubes", color=INK).scale(0.52)
        how_t.to_edge(UP, buff=0.5).to_edge(RIGHT, buff=0.6)
        mono = self.body(
            "Carry the orbit's monodromy matrix M —\nthe map of how a tiny nudge grows\nover one full loop.",
            color=MUTED).scale(0.82)
        mono.next_to(how_t, DOWN, buff=0.25, aligned_edge=RIGHT)
        self.play(FadeIn(how_t, shift=DOWN * 0.1), run_time=0.6)
        self.play(FadeIn(mono, shift=UP * 0.1), run_time=0.8)

        eq = MathTex(r"M", r"\,\vec{v}", r"=", r"\lambda", r"\,\vec{v}", color=INK).scale(1.05)
        eq.next_to(mono, DOWN, buff=0.45).to_edge(RIGHT, buff=1.3)
        self.play(Write(eq), run_time=1.0)

        # term labels
        lbl_M = self.body("monodromy matrix", color=SKY).scale(0.7)
        lbl_M.next_to(eq[0], DOWN, buff=0.55)
        arr_M = Arrow(lbl_M.get_top(), eq[0].get_bottom(), buff=0.06,
                      color=SKY, stroke_width=2.5, max_tip_length_to_length_ratio=0.3)
        lbl_lam = self.body("growth factor", color=YELLOW).scale(0.7)
        lbl_lam.next_to(eq[3], UP, buff=0.5)
        arr_lam = Arrow(lbl_lam.get_bottom(), eq[3].get_top(), buff=0.06,
                        color=YELLOW, stroke_width=2.5, max_tip_length_to_length_ratio=0.3)
        self.play(FadeIn(lbl_M), GrowArrow(arr_M), run_time=0.5)
        self.play(FadeIn(lbl_lam), GrowArrow(arr_lam), run_time=0.5)
        self.wait(0.7)

        self.play(FadeOut(lbl_M), FadeOut(arr_M), FadeOut(lbl_lam), FadeOut(arr_lam),
                  eq.animate.shift(UP * 0.1), run_time=0.5)

        # reciprocal pair -> two directions
        pair = MathTex(r"\lambda \;\;\text{and}\;\; \tfrac{1}{\lambda}",
                       color=INK).scale(0.85)
        pair.next_to(eq, DOWN, buff=0.45).align_to(eq, RIGHT).shift(LEFT * 0.2)
        self.play(Write(pair), run_time=0.8)

        rules = VGroup(
            self.body("λ > 1:  nudges GROW  →  unstable tube", color=ORANGE).scale(0.78),
            self.body("λ < 1:  nudges SHRINK  →  stable tube", color=TEAL).scale(0.78),
        ).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
        rules.next_to(pair, DOWN, buff=0.4).to_edge(RIGHT, buff=0.7)
        for r in rules:
            self.play(FadeIn(r, shift=RIGHT * 0.1), run_time=0.6)
        self.wait(0.8)

        recipe = self.body(
            "Nudge a point on the loop by a tiny ε along\neach eigenvector, then integrate:\nstable → backward in time,  unstable → forward.",
            color=MUTED).scale(0.78)
        recipe.next_to(rules, DOWN, buff=0.4).to_edge(RIGHT, buff=0.7)
        self.play(FadeIn(recipe, shift=UP * 0.1), run_time=0.8)

        # ---------------------------------------------------------------
        # 3b) the epsilon arrow blossoming into the tube (on the left picture)
        # ---------------------------------------------------------------
        loop_c = loop.get_center()
        sa, sb = loop.width / 2, loop.height / 2
        seed_pt = loop_point(loop_c, sa, sb, PI * 0.25)
        eps = Arrow(seed_pt, seed_pt + np.array([0.35, 0.18, 0]),
                    color=TEAL, buff=0.0, stroke_width=3,
                    max_tip_length_to_length_ratio=0.4).set_z_index(10)
        eps_lbl = MathTex(r"\varepsilon", color=TEAL).scale(0.6).next_to(eps, UP, buff=0.04)
        eps_lbl.set_z_index(10)
        self.play(GrowArrow(eps), FadeIn(eps_lbl), run_time=0.6)
        self.play(Indicate(stube, color=TEAL, scale_factor=1.0), run_time=0.9)
        self.play(FadeOut(eps), FadeOut(eps_lbl), run_time=0.4)
        self.wait(0.6)

        self.play(FadeOut(how_t), FadeOut(mono), FadeOut(eq), FadeOut(pair),
                  FadeOut(rules), FadeOut(recipe), run_time=0.7)

        # restore brightness of both tubes for the finale
        self.play(picture.animate.scale(1 / 0.66).to_edge(LEFT, buff=0.5).shift(UP * 0.0),
                  run_time=0.9)
        self.play(stube.animate.set_stroke(opacity=0.55),
                  utube.animate.set_stroke(opacity=0.55), run_time=0.5)

        # ---------------------------------------------------------------
        # 4) THE HEADLINE — zero-fuel demo, THRUST: OFF
        # ---------------------------------------------------------------
        # recompute geometry of the (re-scaled) loop & tubes for the ride
        loop_c = loop.get_center()
        sa, sb = loop.width / 2, loop.height / 2

        head = VGroup(
            self.ttl("Engines off. Zero fuel.", color=GREEN).scale(0.56),
            self.body("Ride in on the green tube, loop the orbit,\nride out on the orange tube.",
                      color=MUTED).scale(0.86),
        ).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        head.to_edge(UP, buff=0.5).to_edge(RIGHT, buff=0.6)
        self.play(FadeIn(head[0], shift=DOWN * 0.1), run_time=0.7)
        self.play(FadeIn(head[1], shift=UP * 0.1), run_time=0.7)

        # THRUST: OFF badge
        badge_box = RoundedRectangle(corner_radius=0.08, width=2.0, height=0.55,
                                     color=GREEN, stroke_width=2.5)
        badge_txt = self.body("THRUST: OFF", color=GREEN, weight=BOLD).scale(0.85)
        badge_txt.move_to(badge_box.get_center())
        badge = VGroup(badge_box, badge_txt).set_z_index(12)
        badge.next_to(head, DOWN, buff=0.5).to_edge(RIGHT, buff=0.9)
        self.play(FadeIn(badge, scale=0.85), run_time=0.6)
        self.play(badge_box.animate.set_fill(GREEN, opacity=0.12), run_time=0.4)

        # build the full ride: pick one stable curve in, half a loop, one unstable curve out
        idx = 4
        n = len(stube.paths)
        in_path = stube.paths[idx]
        out_path = utube.paths[idx]
        # anchors must match the tube angle formulas exactly
        in_anchor_t = (-0.42 + (idx / (n - 1)) * 0.46) * PI       # upper-right
        out_anchor_t = (-0.04 - (idx / (n - 1)) * 0.46) * PI      # lower-right
        # loop arc: go the LONG way round (through the left of the loop) so the
        # craft visibly "loops the orbit" between entering and leaving.
        loop_arc_pts = [loop_point(loop_c, sa, sb, t)
                        for t in np.linspace(in_anchor_t, out_anchor_t - TAU, 80)]
        loop_arc = VMobject().set_points_smoothly(loop_arc_pts).set_z_index(7)

        bright = glow_dot(in_path.point_from_proportion(0.0), GREEN, radius=0.07, glow=0.6)
        bright.set_z_index(13)
        self.add(bright)

        # ride in (green), highlight the in-curve
        in_hi = in_path.copy().set_stroke(GREEN, width=4, opacity=1.0).set_z_index(5)
        self.add(in_hi)
        self.play(MoveAlongPath(bright, in_path), Create(in_hi),
                  run_time=2.0, rate_func=rate_functions.ease_in_out_sine)
        # loop the orbit
        self.play(MoveAlongPath(bright, loop_arc), run_time=1.4, rate_func=linear)
        # ride out (orange)
        out_hi = out_path.copy().set_stroke(ORANGE, width=4, opacity=1.0).set_z_index(5)
        self.add(out_hi)
        self.play(MoveAlongPath(bright, out_path), Create(out_hi),
                  run_time=2.0, rate_func=rate_functions.ease_in_out_sine)
        self.wait(0.4)

        # ---------------------------------------------------------------
        # 5) Final line
        # ---------------------------------------------------------------
        final = VGroup(
            self.ttl("These tubes are the currents.", color=INK).scale(0.55),
            self.ttl("This is the whole game.", color=TEAL).scale(0.55),
        ).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        final.next_to(badge, DOWN, buff=0.6).to_edge(RIGHT, buff=0.6)
        self.play(FadeIn(final[0], shift=UP * 0.1), run_time=0.8)
        self.play(FadeIn(final[1], shift=UP * 0.1), run_time=0.8)
        self.wait(1.5)

        self.play(FadeOut(VGroup(picture, in_hi, out_hi, bright, head, badge, final, l1m)),
                  FadeOut(stars), run_time=1.1)
        self.wait(0.3)
