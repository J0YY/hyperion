"""Hyperion, the technical 2.5 minute cut.

Six beats that explain the research with its actual equations: the model and the
mass ratio, the effective potential, the equations of motion and the Jacobi
constant, the zero velocity gates and the Lagrange condition, the periodic
orbits and their invariant manifolds, and finally the transport network plus the
reason near infinite compute is the thing that turns a 70 year hand search into
a complete map. No water metaphors. No em dashes. Real CR3BP math throughout.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from manim import *
from hyperion_theme import *

LP = lagrange_points()


# ---------------------------------------------------------------------------
# small layout helpers (built to never overlap)
# ---------------------------------------------------------------------------
def topcap(text, t2c=None, scale=0.46):
    m = Text(text, font="Helvetica Neue", color=INK, t2c=(t2c or {})).scale(scale)
    m.to_edge(UP, buff=0.45)
    return m


def para(lines, scale=0.43, color=INK, t2c=None, buff=0.3):
    g = VGroup(*[Text(l, font="Helvetica Neue", color=color, t2c=(t2c or {})).scale(scale)
                 for l in lines])
    g.arrange(DOWN, buff=buff)
    return g


def explain(scene, part, text, color, hold=1.4):
    """Indicate a piece of an equation, then label it with a brace. One at a time."""
    scene.play(Indicate(part, color=color, scale_factor=1.12), run_time=0.5)
    br = Brace(part, DOWN, color=color)
    lbl = Text(text, font="Helvetica Neue", color=color).scale(0.4)
    lbl.next_to(br, DOWN, buff=0.16)
    half = lbl.width / 2
    lbl.set_x(min(max(lbl.get_x(), -7.0 + half + 0.25), 7.0 - half - 0.25))
    scene.play(GrowFromCenter(br), FadeIn(lbl), run_time=0.5)
    scene.wait(hold)
    scene.play(FadeOut(br), FadeOut(lbl), run_time=0.35)


def funnel(center, side, color, n=9, reach=3.4, spread=1.3):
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
# 1 - THE PREMISE AND THE MODEL  (mass ratio mu)
# ---------------------------------------------------------------------------
class C1_Premise(HScene):
    def construct(self):
        stars = starfield(120)
        self.add(stars)

        intro = para([
            "The solar system is laced with natural transport tubes:",
            "trajectories that carry a spacecraft between worlds using",
            "almost no propellant. They physically exist right now.",
        ], scale=0.46, t2c={"transport tubes": TEAL})
        self.play(LaggedStartMap(FadeIn, intro, lag_ratio=0.3, shift=UP * 0.1),
                  run_time=2.2)
        self.wait(1.6)
        thesis = para([
            "Finding one means searching a chaotic gravitational field,",
            "and that search is the entire cost. The physics is 300 years old.",
            "The bottleneck is compute.",
        ], scale=0.46, t2c={"chaotic": ORANGE, "compute": YELLOW})
        self.play(FadeOut(intro), run_time=0.5)
        self.play(LaggedStartMap(FadeIn, thesis, lag_ratio=0.3, shift=UP * 0.1),
                  run_time=2.0)
        self.wait(1.8)
        self.play(FadeOut(thesis), run_time=0.6)

        # the model
        mt = topcap("The model: the Circular Restricted Three Body Problem.",
                    {"Circular Restricted Three Body Problem": BLUE})
        prim = make_primaries()
        craft = glow_dot(cr(0.5, 0.55), INK, radius=0.05)
        self.play(Write(mt), FadeIn(prim), run_time=1.1)
        lblE = Text("Earth", color=EARTH).scale(0.34).next_to(prim.big, DOWN, 0.15)
        lblM = Text("Moon", color=MOON).scale(0.32).next_to(prim.small, DOWN, 0.15)
        cl = Text("massless spacecraft", color=MUTED).scale(0.3).next_to(
            cr(0.5, 0.55), UP, 0.15)
        self.play(FadeIn(lblE), FadeIn(lblM), FadeIn(craft), FadeIn(cl), run_time=0.8)
        desc = para([
            "Two massive bodies (the primaries) orbit their shared center of mass.",
            "A spacecraft too light to affect them drifts in their combined gravity.",
            "We ride a frame that rotates with the primaries, so the two sit still.",
        ], scale=0.4, color=MUTED, buff=0.22).to_edge(DOWN, buff=0.5)
        self.play(LaggedStartMap(FadeIn, desc, lag_ratio=0.25), run_time=1.8)
        self.wait(1.8)
        self.play(FadeOut(VGroup(prim, lblE, lblM, craft, cl, desc)), run_time=0.6)

        # mass ratio equation
        mu = MathTex(r"\mu", r"=", r"\frac{m_2}{m_1+m_2}").scale(1.25).move_to(UP * 0.6)
        mu[0].set_color(YELLOW)
        self.play(Transform(mt, topcap("One number defines the entire system.",
                                       {"One number": YELLOW})),
                  Write(mu), run_time=1.2)
        explain(self, mu[2], "the smaller mass divided by the total mass",
                YELLOW, hold=1.4)
        vals = para([
            "It is the only free parameter. Fix mu and the whole landscape is set.",
            "Earth-Moon:  mu = 0.01215            Sun-Earth:  mu = 0.000003",
        ], scale=0.42, color=INK, buff=0.28).move_to(DOWN * 1.4)
        self.play(FadeIn(vals), run_time=0.9)
        self.wait(2.0)
        self.play(FadeOut(VGroup(mt, mu, vals, stars)), run_time=0.8)


# ---------------------------------------------------------------------------
# 2 - THE EFFECTIVE POTENTIAL  (Omega)
# ---------------------------------------------------------------------------
class C2_Potential(HScene):
    def construct(self):
        cap = topcap("Gravity plus the spin become one fixed landscape: the potential.",
                     {"potential": PURPLE})
        self.play(Write(cap), run_time=1.0)

        om = MathTex(
            r"\Omega(x,y)=",
            r"\tfrac{1}{2}\left(x^2+y^2\right)",
            r"+", r"\frac{1-\mu}{r_1}",
            r"+", r"\frac{\mu}{r_2}",
            r"+", r"\tfrac{1}{2}\mu(1-\mu)",
        ).scale(0.95).move_to(UP * 0.9)
        self.play(Write(om), run_time=1.6)
        rdef = MathTex(r"r_1=\sqrt{(x+\mu)^2+y^2}\qquad r_2=\sqrt{(x-1+\mu)^2+y^2}")
        rdef.scale(0.6).set_color(MUTED).next_to(om, DOWN, buff=0.4)
        self.play(FadeIn(rdef), run_time=0.8)
        self.wait(0.6)
        self.play(rdef.animate.to_edge(DOWN, buff=0.4), run_time=0.6)

        explain(self, om[1],
                "centrifugal term: the outward push of the rotating frame", TEAL)
        explain(self, om[3],
                "gravity well of the large primary (r1 is the distance to it)", BLUE)
        explain(self, om[5],
                "gravity well of the small primary (r2 is the distance to it)", ORANGE)
        self.play(FadeOut(rdef), run_time=0.4)

        # show the terrain as real level sets of Omega
        self.play(FadeOut(om),
                  Transform(cap, topcap("Each contour is one level of that landscape.",
                                        {"contour": PURPLE})), run_time=1.0)
        prim = make_primaries()
        contours = VGroup(*[zvc(c, color=interpolate_color(ManimColor(PURPLE),
                                ManimColor(TEAL), i / 4), stroke=2.2, opacity=0.75)
                            for i, c in enumerate([3.20, 3.17, 3.10, 3.02, 2.99])])
        terrain = VGroup(prim, contours).scale(0.8).shift(DOWN * 0.35)
        self.play(FadeIn(prim), LaggedStart(*[Create(c) for c in contours],
                  lag_ratio=0.15), run_time=2.0)
        note = Text("valleys are the two gravity wells, the outer rim is the spin",
                    color=MUTED).scale(0.36).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(note), run_time=0.7)
        self.wait(2.0)
        self.play(FadeOut(VGroup(cap, terrain, note)), run_time=0.8)


# ---------------------------------------------------------------------------
# 3 - EQUATIONS OF MOTION (Coriolis) AND THE JACOBI CONSTANT
# ---------------------------------------------------------------------------
class C3_Dynamics(HScene):
    def construct(self):
        cap = topcap("How the spacecraft moves on that landscape.")
        self.play(Write(cap), run_time=0.9)

        l1 = MathTex(r"\ddot{x}-", r"2\dot{y}", r"=\frac{\partial\Omega}{\partial x}")
        l2 = MathTex(r"\ddot{y}+", r"2\dot{x}", r"=\frac{\partial\Omega}{\partial y}")
        l3 = MathTex(r"\ddot{z}", r"=\frac{\partial\Omega}{\partial z}")
        l1[1].set_color(YELLOW)
        l2[1].set_color(YELLOW)
        eom = VGroup(l1, l2, l3).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        eom.move_to(UP * 0.7)
        self.play(Write(eom), run_time=1.8)
        dot = Text("a dot means rate of change in time: x-dot is velocity, "
                   "x-double-dot is acceleration", color=MUTED).scale(0.34)
        dot.to_edge(DOWN, buff=0.55)
        self.play(FadeIn(dot), run_time=0.8)
        self.wait(1.4)

        # highlight Coriolis
        cor = VGroup(l1[1], l2[1])
        br = Brace(cor, RIGHT, color=YELLOW)
        clbl = para([
            "These are the Coriolis terms.",
            "A sideways deflection that appears only",
            "because the frame is rotating. It is what",
            "lets the free currents exist at all.",
        ], scale=0.36, color=YELLOW, buff=0.16)
        clbl.next_to(br, RIGHT, buff=0.25)
        self.play(GrowFromCenter(br), FadeIn(clbl), run_time=0.8)
        self.wait(2.2)
        self.play(FadeOut(VGroup(br, clbl, dot)), run_time=0.5)
        self.play(eom.animate.scale(0.7).to_corner(UL, buff=0.5).set_opacity(0.8),
                  run_time=0.8)

        # Jacobi constant
        self.play(Transform(cap, topcap("One quantity stays constant along every coast.",
                                        {"constant": GREEN})), run_time=0.6)
        cj = MathTex(r"C_J", r"=", r"2\,\Omega(x,y,z)", r"-",
                     r"\left(\dot{x}^2+\dot{y}^2+\dot{z}^2\right)").scale(1.0)
        cj.move_to(UP * 0.3)
        cj[0].set_color(GREEN)
        self.play(Write(cj), run_time=1.4)
        explain(self, cj[2], "twice the height on the landscape (the potential)", PURPLE)
        explain(self, cj[4], "the speed squared (the kinetic part)", SKY)
        line = para([
            "C_J is the Jacobi constant, the energy currency of the network.",
            "With engines off it never changes. Firing a thruster is the only",
            "way to move to a different value of C_J.",
        ], scale=0.4, color=INK, buff=0.24).to_edge(DOWN, buff=0.5)
        self.play(FadeIn(line), run_time=1.0)
        self.wait(2.2)
        self.play(FadeOut(VGroup(cap, eom, cj, line)), run_time=0.8)


# ---------------------------------------------------------------------------
# 4 - ZERO VELOCITY GATES AND THE LAGRANGE CONDITION
# ---------------------------------------------------------------------------
class C4_Gates(HScene):
    def construct(self):
        cap = topcap("Set the speed to zero, and C_J draws a wall.")
        self.play(Write(cap), run_time=0.9)
        zv = MathTex(r"\dot{x}=\dot{y}=\dot{z}=0", r"\;\Rightarrow\;",
                     r"2\,\Omega(x,y)=C_J").scale(1.0).move_to(UP * 0.6)
        self.play(Write(zv), run_time=1.3)
        zlbl = para([
            "At a given energy C_J, the curve 2 Omega = C_J is a boundary",
            "the spacecraft cannot cross. Beyond it the kinetic energy would",
            "be negative, which is impossible. That region is forbidden.",
        ], scale=0.4, color=MUTED, buff=0.24).move_to(DOWN * 1.2)
        self.play(FadeIn(zlbl), run_time=1.0)
        self.wait(2.0)

        # the Lagrange condition for the collinear points
        self.play(FadeOut(zlbl), zv.animate.scale(0.62).to_corner(UR, buff=0.4)
                  .set_opacity(0.8), Transform(cap, topcap(
                      "The passes sit where the landscape is exactly flat.")),
                  run_time=1.0)
        lag = MathTex(r"x-\frac{(1-\mu)(x+\mu)}{r_1^{3}}-"
                      r"\frac{\mu(x-1+\mu)}{r_2^{3}}=0").scale(0.9).move_to(UP * 0.4)
        self.play(Write(lag), run_time=1.4)
        llbl = Text("solve this for x and you get the collinear points L1, L2, L3",
                    color=YELLOW).scale(0.4).next_to(lag, DOWN, buff=0.45)
        self.play(FadeIn(llbl), run_time=0.7)
        self.wait(1.8)
        self.play(FadeOut(VGroup(lag, llbl, zv, cap)), run_time=0.7)

        # live gates opening
        prim = make_primaries()
        marks = make_lagrange(which=("L1", "L2"))
        self.add(prim, marks)
        cap2 = topcap("Lower C_J, and the gates open in order.",
                      {"open in order": TEAL})
        self.play(Write(cap2), run_time=0.8)

        cjv = ValueTracker(3.205)
        wall = always_redraw(lambda: zvc(cjv.get_value(), color=PURPLE, stroke=3.2))
        self.add(wall)
        panel = VGroup(
            Text("energy", color=MUTED).scale(0.34),
            VGroup(MathTex(r"C_J=", color=INK).scale(0.7),
                   DecimalNumber(cjv.get_value(), num_decimal_places=3, color=YELLOW)
                   .scale(0.7)).arrange(RIGHT, buff=0.12),
        ).arrange(DOWN, buff=0.18).move_to(RIGHT * 4.7 + UP * 1.7)
        panel[1][1].add_updater(lambda d: d.set_value(cjv.get_value()))
        self.play(FadeIn(panel), run_time=0.5)

        def note(s, col):
            t = Text(s, color=col, line_spacing=0.85).scale(0.4)
            t.move_to(RIGHT * 4.7 + DOWN * 0.7)
            return t

        n0 = note("sealed:\ntrapped near one body", MUTED)
        self.play(FadeIn(n0), run_time=0.5)
        self.wait(1.4)
        n1 = note("gate 1 at L1:\nEarth and Moon connect", TEAL)
        self.play(cjv.animate.set_value(3.190), run_time=2.0)
        self.play(Transform(n0, n1), Flash(cr(*LP["L1"]), color=YELLOW), run_time=0.8)
        self.wait(1.4)
        n2 = note("gate 2 at L2:\nescape outward, past the Moon", ORANGE)
        self.play(cjv.animate.set_value(3.172), run_time=1.8)
        self.play(Transform(n0, n2), Flash(cr(*LP["L2"]), color=YELLOW), run_time=0.8)
        self.wait(1.6)
        panel[1][1].clear_updaters()
        self.play(FadeOut(VGroup(cap2, prim, marks, wall, panel, n0)), run_time=0.8)


# ---------------------------------------------------------------------------
# 5 - PERIODIC ORBITS, MONODROMY EIGENVALUES, AND THE TUBES
# ---------------------------------------------------------------------------
class C5_Currents(HScene):
    def construct(self):
        cap = topcap("At each pass sits an unstable periodic orbit.")
        self.play(Write(cap), run_time=0.9)
        intro = para([
            "A periodic orbit is a path that closes back on itself and repeats.",
            "Around L1 and L2 these orbits exist, but they are unstable:",
            "the smallest nudge sends the spacecraft sliding away. That",
            "instability is exactly what builds the free on and off ramps.",
        ], scale=0.42, color=MUTED, buff=0.26)
        self.play(LaggedStartMap(FadeIn, intro, lag_ratio=0.25), run_time=2.0)
        self.wait(1.8)
        self.play(FadeOut(intro), run_time=0.5)

        # the eigenvalue idea
        self.play(Transform(cap, topcap("Linearize one loop, and the math splits cleanly.")),
                  run_time=0.6)
        mono = MathTex(r"M\,\mathbf{v}", r"=", r"\lambda\,\mathbf{v}").scale(1.2)
        mono.move_to(UP * 0.7)
        self.play(Write(mono), run_time=1.1)
        explain(self, mono[0],
                "M is the monodromy matrix: how a tiny nudge grows over one full loop",
                BLUE, hold=1.8)
        pair = VGroup(
            Text("Its eigenvalues come in reciprocal pairs, lambda and 1 over lambda.",
                 font="Helvetica Neue", color=INK).scale(0.42),
            Text("lambda > 1: nudges grow, this is the unstable escape direction.",
                 font="Helvetica Neue", color=ORANGE).scale(0.42),
            Text("lambda < 1: nudges shrink, this is the stable capture direction.",
                 font="Helvetica Neue", color=TEAL).scale(0.42),
        ).arrange(DOWN, buff=0.26).move_to(DOWN * 1.2)
        self.play(FadeIn(pair), run_time=1.1)
        self.wait(2.2)
        recipe = Text("Nudge along each eigenvector and integrate: backward in time "
                      "for the stable tube, forward for the unstable tube.",
                      color=MUTED).scale(0.34).to_edge(DOWN, buff=0.4)
        self.play(FadeOut(pair), FadeIn(recipe), run_time=0.8)
        self.wait(1.8)
        self.play(FadeOut(VGroup(mono, recipe)),
                  Transform(cap, topcap("The bundle of those paths sweeps out a tube.",
                                        {"tube": TEAL})), run_time=0.8)

        # the tubes
        ctr = LEFT * 0.4 + DOWN * 0.2
        loop = ParametricFunction(
            lambda u: ctr + np.array([0.22 * np.cos(u), 0.42 * np.sin(u), 0]),
            t_range=[0, TAU], color=YELLOW).set_stroke(width=3)
        stable = funnel(ctr, -1, TEAL)
        unstable = funnel(ctr, +1, ORANGE)
        s_lbl = Text("stable tube: falls onto the orbit for free", color=TEAL).scale(0.34)
        u_lbl = Text("unstable tube: flung off the orbit for free", color=ORANGE).scale(0.34)
        s_lbl.next_to(stable, UP, buff=0.15).shift(LEFT * 0.2)
        u_lbl.next_to(unstable, DOWN, buff=0.15).shift(RIGHT * 0.2)
        self.play(Create(loop), run_time=0.6)
        self.play(LaggedStart(*[Create(c) for c in stable], lag_ratio=0.06),
                  FadeIn(s_lbl), run_time=1.3)
        self.play(LaggedStart(*[Create(c) for c in unstable], lag_ratio=0.06),
                  FadeIn(u_lbl), run_time=1.3)

        why = Text("These tubes are invariant manifolds. A trajectory inside one is a "
                   "free-fall solution of the equations of motion,",
                   color=INK).scale(0.34)
        why2 = Text("so no thrust appears anywhere in it. The fuel cost is zero.",
                    color=TEAL).scale(0.34)
        whyg = VGroup(why, why2).arrange(DOWN, buff=0.16).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(whyg), run_time=0.9)

        badge = VGroup(Dot(color=GREEN, radius=0.07),
                       Text("THRUST: OFF", color=GREEN, weight=BOLD).scale(0.4)
                       ).arrange(RIGHT, buff=0.15).to_corner(UR, buff=0.5)
        craft = glow_dot(stable[4].get_start(), INK, radius=0.07)
        self.play(FadeIn(badge), FadeIn(craft), run_time=0.5)
        self.play(MoveAlongPath(craft, stable[4].copy()), run_time=1.6)
        self.play(MoveAlongPath(craft, loop.copy()), run_time=1.3)
        self.play(MoveAlongPath(craft, unstable[4].copy().reverse_points()), run_time=1.6)
        self.wait(1.6)
        self.play(FadeOut(VGroup(cap, loop, stable, unstable, s_lbl, u_lbl,
                                 whyg, badge, craft)), run_time=0.8)


# ---------------------------------------------------------------------------
# 6 - THE NETWORK, AND WHY INFINITE COMPUTE
# ---------------------------------------------------------------------------
class C6_Network(HScene):
    def construct(self):
        cap = topcap("Where one unstable tube meets another's stable tube,")
        self.play(Write(cap), run_time=0.8)
        match = MathTex(r"\mathbf{x}^{u}(t_1)", r"=", r"\mathbf{x}^{s}(t_2)").scale(1.05)
        match.move_to(UP * 0.7)
        match[0].set_color(ORANGE)
        match[2].set_color(TEAL)
        self.play(Write(match), run_time=1.0)
        mlbl = para([
            "the position and velocity agree. The spacecraft coasts off the first",
            "tube and onto the second for nearly nothing: a heteroclinic connection.",
            "A Poincare section finds these matches by recording where the tubes cross",
            "a chosen plane and looking for an overlap.",
        ], scale=0.39, color=MUTED, buff=0.22).move_to(DOWN * 1.0)
        self.play(FadeIn(mlbl), run_time=1.1)
        self.wait(2.2)
        self.play(FadeOut(VGroup(match, mlbl)),
                  Transform(cap, topcap("Chain the connections into one weighted graph.",
                                        {"weighted graph": SKY})), run_time=0.8)

        # graph
        nodes = {"LEO": LEFT * 5 + DOWN * 1.5, "EM L1": LEFT * 2.6 + UP * 0.1,
                 "Lunar": LEFT * 0.2 + UP * 1.5, "ES L2": LEFT * 0.4 + DOWN * 1.7,
                 "Mars": RIGHT * 2.4 + DOWN * 0.5, "Belt": RIGHT * 3.0 + UP * 1.6,
                 "Europa": RIGHT * 5 + UP * 0.2}
        edges = [("LEO", "EM L1"), ("EM L1", "Lunar"), ("EM L1", "ES L2"),
                 ("ES L2", "Mars"), ("Mars", "Belt"), ("ES L2", "Europa"),
                 ("Belt", "Europa")]
        emob = VGroup(*[Line(nodes[a], nodes[b], color=TEAL).set_stroke(opacity=0.5)
                        for a, b in edges])
        nmob = VGroup()
        for nm, p in nodes.items():
            d = glow_dot(p, SKY, radius=0.09, glow=0.4)
            lab = Text(nm, color=INK).scale(0.3).next_to(p, UP, buff=0.12)
            nmob.add(VGroup(d, lab))
        self.play(LaggedStart(*[Create(e) for e in emob], lag_ratio=0.1),
                  LaggedStart(*[FadeIn(n) for n in nmob], lag_ratio=0.1), run_time=1.8)
        glbl = Text("nodes are orbits, edges are tube connections weighted by fuel "
                    "and time. Routing is a shortest path query.",
                    color=MUTED).scale(0.32).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(glbl), run_time=0.7)
        self.wait(1.8)

        # money shot
        self.play(emob.animate.set_stroke(opacity=0.16), nmob.animate.set_opacity(0.4),
                  FadeOut(glbl), Transform(cap, topcap("Engine route versus current route, "
                  "same destination.")), run_time=0.7)
        engine = Arrow(nodes["LEO"], nodes["Europa"], color=RED, buff=0.1, stroke_width=9)
        eng_lbl = Text("ENGINE route: fuel enormous", color=RED).scale(0.38)
        eng_lbl.move_to([0, 0.85, 0])
        self.play(GrowArrow(engine), FadeIn(eng_lbl), run_time=1.0)
        self.wait(0.6)
        cur = VMobject().set_points_smoothly(
            [nodes[k] for k in ["LEO", "EM L1", "ES L2", "Europa"]])
        cur.set_stroke(TEAL, width=5)
        cur_lbl = Text("CURRENT route: cruise fuel near zero", color=TEAL).scale(0.38)
        cur_lbl.to_edge(DOWN, buff=0.55)
        self.play(Create(cur), FadeIn(cur_lbl), run_time=1.3)
        rider = glow_dot(cur.get_start(), YELLOW, radius=0.08)
        self.play(FadeIn(rider), MoveAlongPath(rider, cur.copy()), run_time=2.0)
        saved = Text("about 90 percent less fuel", color=YELLOW, weight=BOLD).scale(0.52)
        saved.to_edge(UP, buff=1.1)
        self.play(FadeIn(saved, scale=1.15), run_time=0.7)
        self.wait(1.6)
        self.play(FadeOut(VGroup(cap, emob, nmob, engine, eng_lbl, cur, cur_lbl,
                                 saved, rider)), run_time=0.8)

        # WHY INFINITE COMPUTE
        why_cap = topcap("Why this needs near infinite compute.", {"near infinite compute": YELLOW})
        self.play(Write(why_cap), run_time=0.9)
        w1 = para([
            "The dynamics are chaotic. Nearby starting points diverge exponentially,",
            "so every tube and every junction has to be found by brute force search",
            "across the field at extreme resolution. There is no shortcut formula.",
        ], scale=0.4, color=INK, buff=0.26, t2c={"chaotic": ORANGE,
            "brute force search": YELLOW}).move_to(UP * 0.7)
        self.play(LaggedStartMap(FadeIn, w1, lag_ratio=0.25), run_time=1.8)
        self.wait(2.2)
        w2 = para([
            "The full chart tiles the whole solar system as overlapping three body",
            "systems, computes every orbit family at every energy, generates every",
            "tube, finds every connection, then refines under full N body gravity.",
        ], scale=0.4, color=MUTED, buff=0.26).move_to(DOWN * 1.2)
        self.play(LaggedStartMap(FadeIn, w2, lag_ratio=0.2), run_time=1.8)
        self.wait(2.4)
        self.play(FadeOut(VGroup(w1, w2)), run_time=0.6)
        crux = para([
            "Only the resolution changes. The physics and the algorithm are identical.",
            "The single bottleneck is cycles, and near infinite compute removes it.",
            "A 70 year hand search becomes the complete current chart of the solar system.",
        ], scale=0.42, color=INK, buff=0.3, t2c={"resolution": YELLOW,
            "cycles": YELLOW, "complete current chart": TEAL}).move_to(ORIGIN)
        self.play(LaggedStartMap(FadeIn, crux, lag_ratio=0.3, shift=UP * 0.1), run_time=2.2)
        self.wait(2.6)
        self.play(FadeOut(VGroup(why_cap, crux)), run_time=0.8)

        # close
        stars = starfield(150)
        lines = VGroup(
            Text("The cheapest roads through space already exist.", color=INK).scale(0.5),
            Text("Gravity built them.", color=BLUE).scale(0.5),
            Text("Infinite compute is what finally lets us chart all of them.",
                 color=YELLOW).scale(0.5),
        ).arrange(DOWN, buff=0.32)
        self.play(FadeIn(stars), run_time=0.6)
        for ln in lines:
            self.play(FadeIn(ln, shift=UP * 0.12), run_time=0.8)
            self.wait(0.5)
        self.wait(1.4)
        self.play(FadeOut(lines), run_time=0.7)
        title = Text("HYPERION", font="Helvetica Neue", weight=BOLD, color=INK).scale(1.3)
        sub = Text("The Current-Chart of the Solar System", color=BLUE).scale(0.42)
        sub.next_to(title, DOWN, buff=0.3)
        self.play(Write(title), FadeIn(sub), run_time=1.2)
        self.wait(1.8)
        self.play(FadeOut(VGroup(title, sub, stars)), run_time=1.0)
        self.wait(0.3)
