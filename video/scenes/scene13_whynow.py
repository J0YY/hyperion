"""Chapter 13 — Why Now: thesis + closing."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from manim import *
from hyperion_theme import *


class S13_WhyNow(HScene):
    def construct(self):
        self.chapter_card("PART 13", "Why It Needed Infinite Compute")

        stars = starfield(120)
        self.add(stars)
        self.play(LaggedStartMap(FadeIn, stars, lag_ratio=0.004, run_time=0.9))

        # ===============================================================
        # 1a) The LAPTOP CORE — what actually runs today.
        # ===============================================================
        scaling = self.body("The honest scaling argument.",
                            color=INK).scale(0.95).to_edge(UP, buff=0.5)
        self.play(FadeIn(scaling, shift=DOWN * 0.1), run_time=0.7)
        self.wait(0.4)

        # A small cluster of a few nodes/tubes on the left.
        rng = np.random.default_rng(13)
        core_center = np.array([-3.6, 0.0, 0.0])
        core_nodes_pts = [
            core_center + np.array([0.0, 0.0, 0.0]),
            core_center + np.array([1.1, 0.7, 0.0]),
            core_center + np.array([1.0, -0.8, 0.0]),
            core_center + np.array([-1.0, 0.5, 0.0]),
            core_center + np.array([-0.9, -0.7, 0.0]),
        ]
        core_nodes = VGroup(*[glow_dot(p, TEAL, radius=0.08, glow=0.45)
                              for p in core_nodes_pts])
        core_edges = VGroup()
        core_links = [(0, 1), (0, 2), (0, 3), (0, 4), (1, 2), (3, 4)]
        for a, b in core_links:
            core_edges.add(Line(core_nodes_pts[a], core_nodes_pts[b],
                                color=TEAL, stroke_width=2.5).set_stroke(opacity=0.8))

        self.play(LaggedStart(*[Create(e) for e in core_edges], lag_ratio=0.12),
                  LaggedStart(*[FadeIn(d, scale=0.5) for d in core_nodes],
                              lag_ratio=0.12), run_time=1.3)

        laptop = self.ttl("The laptop core", color=YELLOW).scale(0.6)
        laptop.to_edge(RIGHT, buff=0.7).shift(UP * 1.6)
        laptop_body = self.body(
            "1–2 three-body systems\n"
            "(Earth–Moon, Sun–Earth),\n"
            "a handful of orbit families,\n"
            "tubes at moderate resolution,\n"
            "a few connections.",
            color=MUTED).scale(0.82)
        laptop_body.next_to(laptop, DOWN, buff=0.28, aligned_edge=RIGHT)
        self.play(Write(laptop), run_time=0.7)
        self.play(FadeIn(laptop_body, shift=UP * 0.12), run_time=0.8)

        runs = self.body("runs on a laptop, in seconds.",
                         color=TEAL).scale(0.78)
        runs.next_to(core_center + DOWN * 1.4, DOWN, buff=0.1)
        self.play(FadeIn(runs, shift=UP * 0.1), run_time=0.6)
        self.wait(1.2)

        self.play(FadeOut(laptop), FadeOut(laptop_body), FadeOut(runs),
                  FadeOut(scaling), run_time=0.6)

        # ===============================================================
        # 1b) THE PREMISED WORLD — near-infinite compute.
        # ===============================================================
        premised = self.ttl("The premised world", color=YELLOW).scale(0.62)
        premised.to_edge(UP, buff=0.5)
        self.play(Write(premised), run_time=0.7)

        steps = VGroup(
            self.body("tile the ENTIRE solar system as overlapping three-body systems", color=MUTED),
            self.body("('patched three-body': Sun-with-each-planet, planet-with-each-moon)", color=FAINT),
            self.body("compute EVERY orbit family at EVERY energy", color=MUTED),
            self.body("generate ALL tubes · exhaustively find ALL connections", color=MUTED),
            self.body("assemble ONE giant weighted graph", color=MUTED),
            self.body("refine every route under full N-body dynamics", color=MUTED),
        )
        for m in steps:
            m.scale(0.62)
        steps.arrange(DOWN, buff=0.16, aligned_edge=LEFT)
        steps.next_to(premised, DOWN, buff=0.3)
        for m in steps:
            self.play(FadeIn(m, shift=RIGHT * 0.1), run_time=0.45)
        self.wait(0.8)
        self.play(steps.animate.set_opacity(0.0), run_time=0.6)
        self.remove(steps)

        # --- The EXPLOSION: small graph replicates into a galaxy. -------
        # Re-center the core to the middle so it can explode outward.
        small_graph = VGroup(core_edges, core_nodes)
        self.play(small_graph.animate.move_to(ORIGIN).scale(0.7),
                  FadeOut(premised), run_time=0.9)

        # Generate a dense galaxy-like network filling the screen.
        rng2 = np.random.default_rng(99)
        galaxy_pts = []
        n_dense = 150
        for _ in range(n_dense):
            # cluster toward center with spiral-ish spread
            ang = rng2.uniform(0, 2 * np.pi)
            r = rng2.uniform(0.3, 6.4) ** 0.85
            x = r * np.cos(ang) * 1.05
            y = r * np.sin(ang) * 0.62
            if abs(x) < 6.7 and abs(y) < 3.7:
                galaxy_pts.append(np.array([x, y, 0.0]))

        dense_nodes = VGroup()
        for p in galaxy_pts:
            col = rng2.choice([TEAL, GREEN, SKY, YELLOW], p=[0.5, 0.2, 0.2, 0.1])
            dense_nodes.add(Dot(p, radius=rng2.uniform(0.018, 0.05),
                                color=col).set_opacity(rng2.uniform(0.5, 1.0)))

        # Edges: connect each node to a near neighbor.
        dense_edges = VGroup()
        for i, p in enumerate(galaxy_pts):
            # find a couple of nearest neighbors
            dists = [(np.linalg.norm(p - q), j) for j, q in enumerate(galaxy_pts) if j != i]
            dists.sort()
            for _, j in dists[:2]:
                if rng2.uniform() < 0.5:
                    ln = Line(p, galaxy_pts[j], color=TEAL,
                              stroke_width=0.8).set_stroke(opacity=0.32)
                    dense_edges.add(ln)

        galaxy = VGroup(dense_edges, dense_nodes)
        self.play(
            LaggedStartMap(lambda m: FadeIn(m, scale=0.3), dense_edges,
                           lag_ratio=0.004),
            LaggedStartMap(lambda m: GrowFromCenter(m), dense_nodes,
                           lag_ratio=0.006),
            small_graph.animate.set_opacity(0.0),
            run_time=3.0)
        self.remove(small_graph)

        chart_lbl = self.ttl("the complete current-chart of the solar system",
                             color=INK).scale(0.5)
        chart_lbl.to_edge(DOWN, buff=0.5)
        chbg = BackgroundRectangle(chart_lbl, color=BG, fill_opacity=0.7, buff=0.12)
        self.play(FadeIn(chbg), Write(chart_lbl), run_time=1.2)
        self.wait(1.4)

        self.play(FadeOut(galaxy), FadeOut(chart_lbl), FadeOut(chbg),
                  run_time=1.0)

        # ===============================================================
        # 2) THE CRUX — only resolution changes.
        # ===============================================================
        crux1 = self.ttl("Only the RESOLUTION changes.", color=YELLOW).scale(0.62)
        crux1.move_to(UP * 1.7)
        crux2 = self.body("The method is identical.", color=INK).scale(0.85)
        crux2.next_to(crux1, DOWN, buff=0.3)
        self.play(Write(crux1), run_time=0.9)
        self.play(FadeIn(crux2, shift=UP * 0.1), run_time=0.7)
        self.wait(0.6)

        crux3 = VGroup(
            self.body("We don't lack the physics  (Newton, 300 years old)", color=MUTED),
            self.body("or the algorithm —", color=MUTED),
            self.body("we lack the CYCLES.", color=YELLOW),
        )
        for m in crux3:
            m.scale(0.78)
        crux3.arrange(DOWN, buff=0.2)
        crux3.next_to(crux2, DOWN, buff=0.45)
        for m in crux3:
            self.play(FadeIn(m, shift=UP * 0.1), run_time=0.55)
        self.wait(0.6)

        crux4 = self.body(
            "The search costs more compute than anyone can spend.\n"
            "That is the entire bottleneck.",
            color=INK).scale(0.78)
        crux4.next_to(crux3, DOWN, buff=0.45)
        self.play(FadeIn(crux4, shift=UP * 0.1), run_time=0.9)
        self.wait(1.5)
        self.play(FadeOut(VGroup(crux1, crux2, crux3, crux4)), run_time=0.7)

        # Contrast: sketch of a few highways vs charted continent.
        sketch_lbl = self.body("a sketch of a few highways",
                               color=MUTED).scale(0.72).move_to([-3.5, 2.6, 0.0])
        # crude hand-drawn highways
        sk = VGroup(
            Line([-5.5, 1.5, 0], [-2.0, 2.0, 0], color=FAINT, stroke_width=2),
            Line([-5.0, 0.5, 0], [-2.2, 1.0, 0], color=FAINT, stroke_width=2),
            Line([-4.5, -0.5, 0], [-2.5, 0.0, 0], color=FAINT, stroke_width=2),
            Line([-5.5, 1.5, 0], [-4.5, -0.5, 0], color=FAINT, stroke_width=2),
        )
        for p in [[-5.5, 1.5, 0], [-2.0, 2.0, 0], [-5.0, 0.5, 0],
                  [-2.5, 0.0, 0]]:
            sk.add(Dot(p, radius=0.05, color=MUTED))

        cont_lbl = self.body("the full charted continent",
                             color=TEAL).scale(0.72).move_to([3.3, 2.6, 0.0])
        rng3 = np.random.default_rng(7)
        cont = VGroup()
        cpts = []
        for _ in range(70):
            x = rng3.uniform(1.5, 6.3)
            y = rng3.uniform(-2.3, 1.9)
            cpts.append(np.array([x, y, 0.0]))
            cont.add(Dot([x, y, 0], radius=rng3.uniform(0.02, 0.045),
                         color=rng3.choice([TEAL, GREEN, SKY])).set_opacity(0.9))
        for i, p in enumerate(cpts):
            dists = [(np.linalg.norm(p - q), j) for j, q in enumerate(cpts) if j != i]
            dists.sort()
            for _, j in dists[:1]:
                cont.add(Line(p, cpts[j], color=TEAL,
                              stroke_width=1).set_stroke(opacity=0.35))

        divider = DashedLine([-0.2, 3.0, 0], [-0.2, -2.6, 0],
                             color=FAINT, stroke_width=1.5)
        self.play(Create(divider), run_time=0.5)
        self.play(FadeIn(sketch_lbl), Create(sk), run_time=1.0)
        self.play(FadeIn(cont_lbl),
                  LaggedStartMap(lambda m: FadeIn(m, scale=0.5), cont,
                                 lag_ratio=0.01), run_time=1.6)
        self.wait(1.4)
        self.play(FadeOut(VGroup(sketch_lbl, sk, cont_lbl, cont, divider)),
                  run_time=0.8)

        # ===============================================================
        # 3) THE PAYOFF.
        # ===============================================================
        payoff = self.body(
            "The payoff: cheap access to the whole solar system —",
            color=INK).scale(0.85).to_edge(UP, buff=0.6)
        self.play(FadeIn(payoff, shift=DOWN * 0.1), run_time=0.7)

        dests = VGroup(
            self.body("cargo to Mars", color=RED),
            self.body("the asteroid belt", color=ORANGE),
            self.body("the moons of Jupiter and Saturn", color=SKY),
        )
        for m in dests:
            m.scale(0.78)
        dests.arrange(DOWN, buff=0.25)
        dests.next_to(payoff, DOWN, buff=0.4)
        for m in dests:
            self.play(FadeIn(m, shift=RIGHT * 0.1), run_time=0.5)
        frac = self.body("...for a fraction of the fuel.",
                         color=TEAL).scale(0.85)
        frac.next_to(dests, DOWN, buff=0.4)
        self.play(FadeIn(frac, shift=UP * 0.1), run_time=0.7)
        self.wait(0.8)

        tyranny = self.ttl(
            "Fuel is the tyranny of spaceflight;\nthe currents break it.",
            color=YELLOW).scale(0.6)
        tyranny.next_to(frac, DOWN, buff=0.6)
        self.play(Write(tyranny), run_time=1.3)
        self.wait(1.6)
        self.play(FadeOut(VGroup(payoff, dests, frac, tyranny)), run_time=0.8)

        # ===============================================================
        # 4) CLOSING TITLE — echo the opening, on starfield.
        # ===============================================================
        lines = [
            ("The cheapest roads through space already exist.", INK),
            ("Gravity built them.", BLUE),
            ("We just couldn't afford to find them —", MUTED),
            ("until now.", YELLOW),
        ]
        tl = VGroup(*[Text(t, font="Helvetica Neue", color=c).scale(0.6)
                      for t, c in lines])
        tl.arrange(DOWN, buff=0.34, aligned_edge=LEFT).move_to(DOWN * 0.2)
        for m in tl:
            self.play(FadeIn(m, shift=RIGHT * 0.2), run_time=0.85)
            self.wait(0.35)
        self.wait(1.6)
        self.play(FadeOut(tl), run_time=1.0)

        # Final card.
        title = Text("HYPERION", font="Helvetica Neue", weight=BOLD,
                     color=INK).scale(1.5)
        title.set_stroke(BLUE, width=0.5, opacity=0.4)
        sub = Text("The Current-Chart of the Solar System",
                   font="Helvetica Neue", color=BLUE).scale(0.5)
        sub.next_to(title, DOWN, buff=0.35)
        rule = Line(LEFT, RIGHT, color=YELLOW, stroke_width=2).set_width(0).move_to(
            (title.get_bottom() + sub.get_top()) / 2)
        self.play(Write(title, run_time=1.6))
        self.play(GrowFromCenter(rule.set_width(title.width * 0.7)),
                  FadeIn(sub, shift=UP * 0.15), run_time=1.0)
        self.wait(2.0)

        # Fade to black.
        self.play(FadeOut(VGroup(title, sub, rule)), FadeOut(stars),
                  run_time=1.5)
        self.wait(0.3)
