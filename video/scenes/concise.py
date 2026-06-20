"""Hyperion — the 2-minute cut.

Six fast beats that explain the whole research intuitively: what the method is
(terrain -> passes -> gates -> currents -> network), why it works (you ride free
trajectories with engines off), and why it scales (same physics, just tile the
solar system; the only bottleneck is compute). Reuses the real CR3BP math.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from manim import *
from hyperion_theme import *

LP = lagrange_points()


def cap(text, t2c=None, scale=0.46, edge=UP, buff=0.45):
    """A short caption pinned to the top or bottom edge."""
    m = Text(text, font="Helvetica Neue", color=INK, t2c=(t2c or {})).scale(scale)
    m.to_edge(edge, buff=buff)
    return m


# ---------------------------------------------------------------------------
# 1 — THE HOOK : rowing vs sailing -> gravity has free currents
# ---------------------------------------------------------------------------
class C1_Hook(HScene):
    def construct(self):
        stars = starfield(120)
        # --- ocean ---
        water = VGroup(*[
            FunctionGraph(lambda x, k=k: 0.10 * np.sin(1.6 * x + k) - 1.0 - 0.32 * k,
                          x_range=[-7, 7], color=BLUE).set_stroke(opacity=0.5 - 0.05 * k)
            for k in range(5)])
        boat = Triangle(color=INK, fill_opacity=1).scale(0.18).rotate(-PI / 2)
        boat.move_to(LEFT * 5 + UP * 0.5)

        t1 = cap("Crossing an ocean by rowing — you fight the water the whole way.",
                 {"rowing": ORANGE})
        self.play(FadeIn(stars, run_time=0.4), Create(water, run_time=0.8), FadeIn(boat))
        self.play(Write(t1), run_time=0.7)
        row = Arrow(LEFT * 5 + UP * 0.5, RIGHT * 5 + UP * 0.5, color=ORANGE, buff=0,
                    stroke_width=7)
        fuel1 = Text("fuel: enormous", color=ORANGE).scale(0.4).next_to(row, UP, buff=0.15)
        self.play(GrowArrow(row), boat.animate.move_to(RIGHT * 5 + UP * 0.5),
                  FadeIn(fuel1), run_time=1.6)
        self.wait(0.3)

        # --- ride the current ---
        t2 = cap("Or ride the currents the water already has — and pay almost nothing.",
                 {"currents": TEAL})
        cur = VGroup(*[
            ArcBetweenPoints(LEFT * 5 + UP * (0.4 - 0.8 * j),
                             RIGHT * 5 + UP * (-0.1 - 0.8 * j),
                             angle=-0.4, color=TEAL).set_stroke(opacity=0.7)
            for j in range(3)])
        boat2 = boat.copy().move_to(LEFT * 5 + DOWN * 0.4)
        fuel2 = Text("fuel: ~0", color=TEAL).scale(0.42)
        self.play(FadeOut(VGroup(row, fuel1, boat)), Transform(t1, t2),
                  LaggedStartMap(Create, cur, lag_ratio=0.2), FadeIn(boat2), run_time=1.2)
        fuel2.next_to(boat2, UP, buff=0.2)
        self.play(MoveAlongPath(boat2, cur[1].copy()), FadeIn(fuel2), run_time=1.8)
        self.wait(0.4)

        # --- the reveal ---
        self.play(FadeOut(VGroup(water, cur, boat2, fuel2, t1)), run_time=0.7)
        e = glow_dot(LEFT * 3.2, EARTH, radius=0.22)
        m = glow_dot(RIGHT * 3.2, ORANGE, radius=0.16)
        tube = VGroup(*[
            ParametricFunction(
                lambda t, o=o: np.array([t, 0.5 * np.sin(0.45 * t) + o, 0]),
                t_range=[-3.0, 3.0], color=TEAL).set_stroke(opacity=0.5 - abs(o))
            for o in np.linspace(-0.35, 0.35, 5)])
        big = Text("Space has currents too. Gravity built them.",
                   font="Helvetica Neue", color=INK,
                   t2c={"currents": TEAL, "Gravity": YELLOW}).scale(0.6).move_to(UP * 2.2)
        self.play(FadeIn(e), FadeIn(m), Write(big), run_time=1.0)
        self.play(LaggedStartMap(Create, tube, lag_ratio=0.1), run_time=1.2)
        sub = cap("Invisible tubes of gravity that carry a spacecraft between worlds for nearly free.",
                  {}, scale=0.42, edge=DOWN)
        self.play(FadeIn(sub, shift=UP * 0.15), run_time=0.8)
        rider = glow_dot(tube[2].get_start(), INK, radius=0.06)
        self.play(FadeIn(rider), MoveAlongPath(rider, tube[2].copy()), run_time=2.4)
        self.wait(1.2)
        self.play(FadeOut(VGroup(stars, e, m, tube, big, sub, rider)), run_time=0.7)


# ---------------------------------------------------------------------------
# 2 — THE MODEL : freeze two worlds -> an energy terrain with passes
# ---------------------------------------------------------------------------
class C2_Model(HScene):
    def construct(self):
        t = cap("The method: take two worlds — say Earth and the Moon —",
                {"two worlds": BLUE}, scale=0.48)
        prim = make_primaries()
        self.play(Write(t), FadeIn(prim), run_time=1.1)
        lblE = Text("Earth", color=EARTH).scale(0.34).next_to(prim.p1, DOWN, 0.18)
        lblM = Text("Moon", color=MOON).scale(0.32).next_to(prim.p2, DOWN, 0.16)
        self.play(FadeIn(lblE), FadeIn(lblM), run_time=0.5)

        t2 = cap("spin your viewpoint with them so they sit still, and gravity + spin "
                 "become a fixed landscape.", {"fixed landscape": YELLOW}, scale=0.42)
        # contour terrain (real level sets of the potential)
        contours = VGroup(*[zvc(cj, color=interpolate_color(ManimColor(PURPLE), ManimColor(TEAL), i / 4),
                                stroke=2.2, opacity=0.7)
                            for i, cj in enumerate([3.20, 3.17, 3.10, 3.02, 2.99])])
        terrain = VGroup(prim, lblE, lblM, contours)
        self.play(Transform(t, t2),
                  LaggedStart(*[Create(c) for c in contours], lag_ratio=0.15),
                  run_time=1.8)
        ring_lbl = Text("each ring = one energy level of the terrain",
                        color=MUTED).scale(0.34).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(ring_lbl), run_time=0.6)
        self.wait(1.3)
        ring_lbl2 = Text("valleys pull you in  ·  the outer rim is the spin pushing out",
                         color=MUTED).scale(0.34).to_edge(DOWN, buff=0.4)
        self.play(Transform(ring_lbl, ring_lbl2), run_time=0.7)
        self.wait(1.5)

        # Lagrange passes
        t3 = cap("Five spots are perfectly flat — you can park there. Two are mountain "
                 "passes between the worlds.", {"passes": YELLOW}, scale=0.42)
        lag = make_lagrange(which=("L1", "L2", "L3", "L4", "L5"))
        self.play(Transform(t, t3), FadeOut(ring_lbl),
                  LaggedStart(*[GrowFromCenter(m) for m in lag], lag_ratio=0.12),
                  run_time=1.6)
        # highlight L1, L2
        pass_lbl = Text("L1, L2  →  the doorways", color=YELLOW).scale(0.42)
        pass_lbl.to_edge(DOWN, buff=0.4)
        ring1 = Circle(radius=0.3, color=YELLOW).move_to(cr(*LP["L1"]))
        ring2 = Circle(radius=0.3, color=YELLOW).move_to(cr(*LP["L2"]))
        self.play(FadeIn(pass_lbl), Create(ring1), Create(ring2), run_time=0.9)
        self.play(ring1.animate.scale(1.4).set_opacity(0),
                  ring2.animate.scale(1.4).set_opacity(0), run_time=0.8)
        self.wait(1.6)
        self.play(FadeOut(VGroup(t, terrain, lag, pass_lbl, ring1, ring2)), run_time=0.7)


# ---------------------------------------------------------------------------
# 3 — THE GATES : your energy opens the doorways at the passes
# ---------------------------------------------------------------------------
class C3_Gates(HScene):
    def construct(self):
        prim = make_primaries()
        lag = make_lagrange(which=("L1", "L2"))
        self.add(prim, lag)

        t = cap("One number — your energy — decides which doors are open.",
                {"energy": YELLOW}, scale=0.48)
        self.play(Write(t), run_time=0.8)

        cj = ValueTracker(3.205)
        wall = always_redraw(lambda: zvc(cj.get_value(), color=PURPLE, stroke=3.2))
        self.add(wall)

        # right-side readout + running note
        panel = VGroup(
            Text("energy", color=MUTED).scale(0.36),
            VGroup(MathTex(r"C_J=", color=INK).scale(0.7),
                   DecimalNumber(cj.get_value(), num_decimal_places=3, color=YELLOW)
                   .scale(0.7)).arrange(RIGHT, buff=0.12),
        ).arrange(DOWN, buff=0.18).move_to(RIGHT * 4.6 + UP * 1.6)
        panel[1][1].add_updater(lambda d: d.set_value(cj.get_value()))
        self.play(FadeIn(panel), run_time=0.6)

        note = Text("low energy:\ntrapped around one world",
                    color=MUTED, line_spacing=0.8).scale(0.4).move_to(RIGHT * 4.5 + DOWN * 0.6)
        self.play(FadeIn(note), run_time=0.6)
        self.wait(1.5)

        def msg(s, col):
            return Text(s, color=col, line_spacing=0.8).scale(0.4).move_to(
                RIGHT * 4.5 + DOWN * 0.6)

        n1 = msg("gate 1 opens at L1:\nEarth ↔ Moon connect", TEAL)
        self.play(cj.animate.set_value(3.190), run_time=2.0)
        self.play(Transform(note, n1), Flash(cr(*LP["L1"]), color=YELLOW), run_time=0.8)
        self.wait(1.2)

        n2 = msg("gate 2 opens at L2:\nescape outward, past the Moon", ORANGE)
        self.play(cj.animate.set_value(3.175), run_time=1.8)
        self.play(Transform(note, n2), Flash(cr(*LP["L2"]), color=YELLOW), run_time=0.8)
        self.wait(1.2)

        n3 = msg("more energy:\nthe whole region opens up", INK)
        self.play(cj.animate.set_value(3.01), Transform(note, n3), run_time=2.0)
        self.wait(1.2)

        punch = Text("The passes are the doorways. The currents live right here.",
                     color=YELLOW).scale(0.44).to_edge(DOWN, buff=0.45)
        self.play(FadeIn(punch, shift=UP * 0.15), run_time=0.8)
        self.wait(1.6)
        panel[1][1].clear_updaters()
        self.play(FadeOut(VGroup(t, prim, lag, wall, panel, note, punch)), run_time=0.7)


# ---------------------------------------------------------------------------
# helper: a manifold "funnel" — a bundle of curves meeting a small loop
# ---------------------------------------------------------------------------
def funnel(center, side, color, n=9, reach=3.6, spread=1.35):
    g = VGroup()
    for s in np.linspace(-1, 1, n):
        pts = []
        for f in (1.0, 0.62, 0.32, 0.13):
            pts.append(np.array([center[0] + side * reach * f,
                                 center[1] + s * spread * (f ** 0.7), 0]))
        pts.append(center + np.array([side * 0.24, s * 0.16, 0]))
        c = VMobject().set_points_smoothly(pts)
        c.set_stroke(color, width=2.2, opacity=0.55)
        g.add(c)
    return g


# ---------------------------------------------------------------------------
# 4 — THE CURRENTS : ride the tubes engines-off (why it works)
# ---------------------------------------------------------------------------
class C4_Currents(HScene):
    def construct(self):
        ctr = LEFT * 0.4
        loop = ParametricFunction(
            lambda u: ctr + np.array([0.22 * np.cos(u), 0.42 * np.sin(u), 0]),
            t_range=[0, TAU], color=YELLOW).set_stroke(width=3)
        passlbl = Text("an unstable orbit, looping a pass (Earth–Moon L1)",
                       color=MUTED).scale(0.36).to_edge(UP, buff=0.45)
        self.play(Write(passlbl), Create(loop), run_time=1.0)
        craft0 = glow_dot(ctr + RIGHT * 0.22, INK, radius=0.06)
        self.play(FadeIn(craft0), MoveAlongPath(craft0, loop.copy()), run_time=1.2)

        why = Text("Unstable means special paths peel off it — or fall onto it — for FREE.",
                   color=INK, t2c={"FREE": TEAL}).scale(0.42).to_edge(DOWN, buff=0.45)
        self.play(FadeIn(why, shift=UP * 0.1), run_time=0.7)

        stable = funnel(ctr, -1, TEAL)      # falls ONTO the loop, from the left
        unstable = funnel(ctr, +1, ORANGE)  # flung OFF the loop, to the right
        s_lbl = Text("stable tube → onto the orbit", color=TEAL).scale(0.34)
        u_lbl = Text("unstable tube → off the orbit", color=ORANGE).scale(0.34)
        s_lbl.next_to(stable, UP, buff=0.1).shift(LEFT * 0.3)
        u_lbl.next_to(unstable, DOWN, buff=0.1).shift(RIGHT * 0.3)
        self.play(LaggedStartMap(Create, stable, lag_ratio=0.06), FadeIn(s_lbl),
                  run_time=1.3)
        self.play(LaggedStartMap(Create, unstable, lag_ratio=0.06), FadeIn(u_lbl),
                  run_time=1.3)

        self.wait(0.8)
        why2 = Text("no engine needed — the tube IS a free-fall path; gravity carries you.",
                    color=INK, t2c={"free-fall": TEAL}).scale(0.4).to_edge(DOWN, buff=0.45)
        self.play(Transform(why, why2), run_time=0.7)
        self.wait(1.4)
        name = Text("these tubes are the currents — \"invariant manifolds\"",
                    color=YELLOW).scale(0.4)
        self.play(FadeOut(why), FadeIn(name.to_edge(DOWN, buff=0.45), shift=UP * 0.1),
                  run_time=0.8)
        self.wait(0.5)

        # the ride: in on green, loop, out on orange — THRUST OFF
        badge = VGroup(
            Dot(color=GREEN, radius=0.07),
            Text("THRUST: OFF", color=GREEN, weight=BOLD).scale(0.4),
        ).arrange(RIGHT, buff=0.15).to_corner(UR, buff=0.5)
        in_path = stable[4].copy()
        out_path = unstable[4].copy().reverse_points()
        craft = glow_dot(in_path.get_start(), INK, radius=0.07)
        self.play(FadeOut(craft0), FadeIn(badge), FadeIn(craft), run_time=0.5)
        self.play(MoveAlongPath(craft, in_path), run_time=1.6)
        self.play(MoveAlongPath(craft, loop.copy()), run_time=1.3)
        self.play(MoveAlongPath(craft, out_path), run_time=1.6)
        zero = Text("zero fuel — gravity does the work", color=TEAL).scale(0.44)
        self.play(FadeOut(name), FadeIn(zero.to_edge(DOWN, buff=0.45)), run_time=0.7)
        self.wait(1.6)
        self.play(FadeOut(VGroup(passlbl, loop, stable, unstable, s_lbl, u_lbl,
                                 name, zero, badge, craft)), run_time=0.7)


# ---------------------------------------------------------------------------
# 5 — THE NETWORK : stitch tubes into a map; engine vs current
# ---------------------------------------------------------------------------
class C5_Network(HScene):
    def construct(self):
        t = cap("Where one current's exit meets another's entrance, you hop between "
                "them — and chain them into a map.", {"map": TEAL}, scale=0.42)
        self.play(Write(t), run_time=0.9)

        # quick junction
        loopA = Dot(LEFT * 3.3, color=YELLOW)
        loopB = Dot(LEFT * 0.6 + UP * 0.6, color=YELLOW)
        ua = CurvedArrow(LEFT * 3.1, LEFT * 0.8 + UP * 0.5, color=ORANGE, angle=-0.5)
        sb = CurvedArrow(LEFT * 0.8 + UP * 0.5, UP * 0.8 + RIGHT * 1.6, color=TEAL, angle=-0.5)
        self.play(FadeIn(loopA), FadeIn(loopB), Create(ua), Create(sb), run_time=1.1)
        self.wait(0.4)
        self.play(FadeOut(VGroup(loopA, loopB, ua, sb)), run_time=0.5)

        # the subway graph
        nodes = {
            "LEO": LEFT * 5 + DOWN * 1.4, "EM L1": LEFT * 2.6 + UP * 0.2,
            "Lunar": LEFT * 0.2 + UP * 1.4, "ES L2": LEFT * 0.4 + DOWN * 1.6,
            "Mars": RIGHT * 2.4 + DOWN * 0.4, "Belt": RIGHT * 3.0 + UP * 1.5,
            "Europa": RIGHT * 5 + UP * 0.2,
        }
        edges = [("LEO", "EM L1"), ("EM L1", "Lunar"), ("EM L1", "ES L2"),
                 ("ES L2", "Mars"), ("Mars", "Belt"), ("ES L2", "Europa"),
                 ("Belt", "Europa")]
        emob = VGroup(*[Line(nodes[a], nodes[b], color=TEAL).set_stroke(opacity=0.55)
                        for a, b in edges])
        nmob = VGroup()
        for name, p in nodes.items():
            d = glow_dot(p, SKY, radius=0.09, glow=0.4)
            lab = Text(name, color=INK).scale(0.32).next_to(p, UP, buff=0.12)
            nmob.add(VGroup(d, lab))
        self.play(LaggedStart(*[Create(e) for e in emob], lag_ratio=0.1),
                  LaggedStart(*[FadeIn(n) for n in nmob], lag_ratio=0.1), run_time=1.8)
        graph_lbl = Text("a subway map of gravity — cheapest path = a chain of currents",
                         color=MUTED).scale(0.34).to_edge(DOWN, buff=0.4)
        self.play(Transform(t, graph_lbl), run_time=0.7)
        self.wait(0.6)

        # money shot: engine vs current  LEO -> Europa
        self.play(emob.animate.set_stroke(opacity=0.18),
                  nmob.animate.set_opacity(0.4), FadeOut(t), run_time=0.6)
        engine = Arrow(nodes["LEO"], nodes["Europa"], color=RED, buff=0.1, stroke_width=9)
        eng_lbl = Text("ENGINE route: fuel enormous", color=RED).scale(0.4)
        eng_lbl.next_to(engine, UP, buff=0.1).shift(DOWN * 0.1)
        self.play(GrowArrow(engine), FadeIn(eng_lbl), run_time=1.0)
        self.wait(0.4)
        path_nodes = ["LEO", "EM L1", "ES L2", "Europa"]
        cur = VMobject().set_points_smoothly([nodes[k] for k in path_nodes])
        cur.set_stroke(TEAL, width=5)
        cur_lbl = Text("CURRENT route: cruise fuel ~ 0", color=TEAL).scale(0.4)
        cur_lbl.next_to(cur, DOWN, buff=0.15).shift(DOWN * 0.4)
        self.play(Create(cur), FadeIn(cur_lbl), run_time=1.3)
        rider = glow_dot(cur.get_start(), YELLOW, radius=0.08)
        self.play(FadeIn(rider), MoveAlongPath(rider, cur.copy()), run_time=2.2)
        saved = Text("≈ 90% less fuel", color=YELLOW, weight=BOLD).scale(0.6)
        saved.to_edge(UP, buff=0.5)
        self.play(FadeIn(saved, scale=1.2), run_time=0.7)
        self.wait(1.8)
        self.play(FadeOut(VGroup(emob, nmob, engine, eng_lbl, cur, cur_lbl, saved, rider)),
                  run_time=0.7)


# ---------------------------------------------------------------------------
# 6 — WHY IT SCALES + close
# ---------------------------------------------------------------------------
class C6_Scale(HScene):
    def construct(self):
        recap = VGroup(*[Text(w, color=c).scale(0.46) for w, c in [
            ("terrain", PURPLE), ("passes", YELLOW), ("gates", TEAL),
            ("currents", ORANGE), ("network", SKY)]])
        recap.arrange(RIGHT, buff=0.55).move_to(UP * 2.6)
        arrows = VGroup(*[
            Arrow(recap[i].get_right(), recap[i + 1].get_left(), color=MUTED,
                  buff=0.12, stroke_width=3, max_tip_length_to_length_ratio=0.18)
            for i in range(len(recap) - 1)])
        title = Text("That is the entire method.", color=INK).scale(0.5).move_to(UP * 1.6)
        self.play(LaggedStartMap(FadeIn, recap, lag_ratio=0.2),
                  LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.2),
                  run_time=1.6)
        self.play(FadeIn(title, shift=UP * 0.1), run_time=0.6)
        self.wait(0.4)

        # laptop core -> whole solar system
        small = VGroup()
        c0 = ORIGIN + DOWN * 0.6
        for ang in np.linspace(0, TAU, 5, endpoint=False):
            p = c0 + 0.7 * np.array([np.cos(ang), 0.6 * np.sin(ang), 0])
            small.add(Line(c0, p, color=TEAL).set_stroke(opacity=0.5),
                      Dot(p, color=SKY, radius=0.06))
        small.add(Dot(c0, color=YELLOW, radius=0.08))
        lap = Text("Earth–Moon on a laptop: seconds.", color=MUTED).scale(0.4)
        lap.move_to(DOWN * 2.4)
        self.play(FadeOut(VGroup(recap, arrows, title)), FadeIn(small), FadeIn(lap),
                  run_time=1.0)
        self.wait(1.4)

        # explode into a dense network
        rng = np.random.default_rng(3)
        big = VGroup()
        pts = [np.array([rng.uniform(-6.3, 6.3), rng.uniform(-3.4, 3.4), 0])
               for _ in range(70)]
        for p in pts:
            big.add(Dot(p, color=interpolate_color(ManimColor(SKY), ManimColor(TEAL), rng.uniform(0, 1)),
                        radius=0.035).set_opacity(0.9))
        for _ in range(95):
            a, b = pts[rng.integers(len(pts))], pts[rng.integers(len(pts))]
            if 0.4 < np.linalg.norm(a - b) < 3.2:
                big.add(Line(a, b, color=TEAL).set_stroke(width=1, opacity=0.3))
        whole = Text("The solar system is just thousands of these — tiled together.",
                     color=INK).scale(0.42).to_edge(UP, buff=0.5)
        self.play(FadeOut(VGroup(small, lap)), run_time=0.4)
        self.play(LaggedStartMap(FadeIn, big, lag_ratio=0.01), FadeIn(whole),
                  run_time=2.0)
        self.wait(1.2)

        crux = VGroup(
            Text("Same physics. Same algorithm.", color=INK).scale(0.46),
            Text("Only the resolution grows.", color=YELLOW).scale(0.46),
            Text("The one bottleneck is compute — not the physics.",
                 color=MUTED).scale(0.42),
        ).arrange(DOWN, buff=0.22).move_to(DOWN * 0.2)
        box = SurroundingRectangle(crux, color=FAINT, buff=0.3, corner_radius=0.1)
        box.set_fill(BG, opacity=0.85)
        self.play(big.animate.set_opacity(0.25), FadeIn(box), FadeIn(crux),
                  run_time=1.0)
        self.wait(2.6)
        self.play(FadeOut(VGroup(big, whole, box, crux)), run_time=0.8)

        # close
        stars = starfield(150)
        lines = VGroup(
            Text("The cheapest roads through space already exist.", color=INK).scale(0.52),
            Text("Gravity built them.", color=BLUE).scale(0.52),
            Text("Now we can finally afford the map.", color=YELLOW).scale(0.52),
        ).arrange(DOWN, buff=0.3)
        self.play(FadeIn(stars), run_time=0.6)
        for ln in lines:
            self.play(FadeIn(ln, shift=UP * 0.12), run_time=0.8)
            self.wait(0.5)
        self.wait(1.4)
        self.play(FadeOut(lines), run_time=0.6)
        title = Text("HYPERION", font="Helvetica Neue", weight=BOLD, color=INK).scale(1.3)
        sub = Text("The Current-Chart of the Solar System", color=BLUE).scale(0.42)
        sub.next_to(title, DOWN, buff=0.3)
        self.play(Write(title), FadeIn(sub), run_time=1.2)
        self.wait(1.8)
        self.play(FadeOut(VGroup(title, sub, stars)), run_time=1.0)
        self.wait(0.3)
