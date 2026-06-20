"""Chapter 12 — The Map: a subway map of gravity (the transport graph)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from manim import *
from hyperion_theme import *


class S12_Network(HScene):
    def construct(self):
        self.chapter_card("PART 12", "A Subway Map of Gravity", "the transport graph")

        stars = starfield(110)
        self.add(stars)
        self.play(LaggedStartMap(FadeIn, stars, lag_ratio=0.004, run_time=0.9))

        # ===============================================================
        # 1) Collect orbits (nodes) + connections (edges) into a GRAPH.
        # ===============================================================
        intro = self.body(
            "Collect every pass-orbit and every connection into one picture.",
            color=INK).scale(0.92).to_edge(UP, buff=0.5)
        self.play(FadeIn(intro, shift=DOWN * 0.12), run_time=0.7)
        self.wait(0.4)

        defn = self.ttl("A graph", color=YELLOW).scale(0.5)
        defn_sub = self.body("dots (nodes) joined by links (edges).",
                             color=MUTED).scale(0.8)
        dg = VGroup(defn, defn_sub).arrange(RIGHT, buff=0.25)
        dg.next_to(intro, DOWN, buff=0.25)
        self.play(Write(defn), FadeIn(defn_sub), run_time=0.8)
        self.wait(1.6)
        self.play(FadeOut(intro), dg.animate.scale(0.85).to_corner(UL, buff=0.4),
                  run_time=0.7)

        # --- Node layout: a luminous subway map. ------------------------
        nodes = {
            "LEO":      np.array([-5.4, -2.4, 0.0]),
            "EM L1":    np.array([-3.3, -1.0, 0.0]),
            "Lunar":    np.array([-1.2, -2.0, 0.0]),
            "EM L2":    np.array([-1.6, 0.5, 0.0]),
            "ES L2":    np.array([0.9, 1.7, 0.0]),
            "Belt":     np.array([2.9, 0.2, 0.0]),
            "Mars":     np.array([3.4, 2.3, 0.0]),
            "Europa":   np.array([5.3, -1.4, 0.0]),
        }
        labels = {
            "LEO": "Low Earth Orbit",
            "EM L1": "Earth–Moon L1",
            "Lunar": "Lunar orbit",
            "EM L2": "Earth–Moon L2",
            "ES L2": "Earth–Sun L2",
            "Belt": "Asteroid belt",
            "Mars": "Mars",
            "Europa": "Europa orbit",
        }
        # Edges: (a, b, free?) free=cheap TEAL, else MUTED
        edges = [
            ("LEO", "EM L1", False),
            ("EM L1", "Lunar", True),
            ("EM L1", "EM L2", True),
            ("EM L2", "ES L2", True),
            ("ES L2", "Belt", True),
            ("ES L2", "Mars", True),
            ("Belt", "Mars", True),
            ("Belt", "Europa", True),
            ("Mars", "Europa", True),
            ("EM L2", "Belt", True),
            ("Lunar", "EM L2", True),
        ]

        node_dots = {}
        node_tags = {}
        for name, pt in nodes.items():
            col = EARTH if name in ("LEO",) else (
                YELLOW if "L" in name and name not in ("Lunar",) else TEAL)
            d = glow_dot(pt, col, radius=0.085, glow=0.45)
            node_dots[name] = d
            tag = self.body(labels[name], color=INK).scale(0.6)
            # place tag away from cluster center
            direction = UP if pt[1] >= 0 else DOWN
            tag.next_to(pt, direction, buff=0.13)
            node_tags[name] = tag

        edge_lines = {}
        for a, b, free in edges:
            col = TEAL if free else ORANGE
            ln = Line(nodes[a], nodes[b], color=col,
                      stroke_width=3 if free else 4)
            ln.set_stroke(opacity=0.85)
            edge_lines[(a, b)] = ln

        # Build the map: edges first (under), then nodes (over).
        self.play(LaggedStart(*[Create(e) for e in edge_lines.values()],
                              lag_ratio=0.08), run_time=1.6)
        self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in node_dots.values()],
                              lag_ratio=0.08), run_time=1.3)
        self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.06) for t in node_tags.values()],
                              lag_ratio=0.06), run_time=1.3)
        self.wait(1.5)

        # --- Edge weights: tiny Δv + travel time. -----------------------
        wkey = self.body(
            "Each link is weighted:\n(tiny Δv to hop tubes) + (travel time).",
            color=MUTED).scale(0.72)
        wkey.to_corner(DR, buff=0.4)
        self.play(FadeIn(wkey, shift=UP * 0.1), run_time=0.7)

        def weight_label(a, b, txt, color=TEAL):
            mid = (nodes[a] + nodes[b]) / 2
            box = self.body(txt, color=color).scale(0.52)
            bg = BackgroundRectangle(box, color=BG, fill_opacity=0.85,
                                     buff=0.05)
            grp = VGroup(bg, box).move_to(mid + UP * 0.18)
            return grp

        w1 = weight_label("EM L1", "EM L2", "Δv 12 m/s · 11 d")
        w2 = weight_label("ES L2", "Belt", "Δv 30 m/s · 220 d")
        self.play(FadeIn(w1), FadeIn(w2), run_time=0.8)
        self.wait(2.6)
        self.play(FadeOut(w1), FadeOut(w2), FadeOut(wkey), run_time=0.6)

        # ===============================================================
        # 2) ROUTING = shortest path (Dijkstra).
        # ===============================================================
        route_ttl = self.body(
            "Routing = the shortest path on this graph.",
            color=INK).scale(0.88).to_edge(UP, buff=0.5)
        route_sub = self.body(
            "(Dijkstra: ask the map for the cheapest chain of currents from A to B.)",
            color=MUTED).scale(0.66)
        route_sub.next_to(route_ttl, DOWN, buff=0.18)
        self.play(FadeIn(route_ttl, shift=DOWN * 0.1), run_time=0.7)
        self.play(FadeIn(route_sub), run_time=0.6)
        self.wait(1.4)

        # Query: origin LEO -> destination Europa.
        q = self.body("query:  Low Earth Orbit  →  Europa orbit",
                      color=YELLOW).scale(0.72).to_corner(DL, buff=0.4)
        self.play(FadeIn(q, shift=UP * 0.1), run_time=0.6)

        # Highlight origin + destination.
        self.play(Indicate(node_dots["LEO"], color=YELLOW, scale_factor=1.4),
                  Indicate(node_dots["Europa"], color=YELLOW, scale_factor=1.4),
                  run_time=0.9)

        # Cheapest chain threads through Lagrange nodes.
        path = ["LEO", "EM L1", "EM L2", "Belt", "Europa"]
        path_edges = []
        for i in range(len(path) - 1):
            a, b = path[i], path[i + 1]
            key = (a, b) if (a, b) in edge_lines else (b, a)
            path_edges.append(edge_lines[key])

        glow_edges = VGroup()
        for ln in path_edges:
            ge = ln.copy().set_stroke(YELLOW, width=6, opacity=1.0)
            glow_edges.add(ge)
        self.play(LaggedStartMap(Create, glow_edges, lag_ratio=0.4),
                  run_time=2.0)
        for name in path:
            self.play(Indicate(node_dots[name], color=YELLOW,
                               scale_factor=1.3), run_time=0.35)
        self.wait(2.4)

        self.play(FadeOut(route_ttl), FadeOut(route_sub), FadeOut(q),
                  FadeOut(glow_edges), run_time=0.7)

        # ===============================================================
        # 3) THE MONEY SHOT — engine route vs current route.
        # ===============================================================
        # Dim the whole map to set the stage.
        map_grp = VGroup(*edge_lines.values(), *node_dots.values(),
                         *node_tags.values(), dg)
        self.play(map_grp.animate.set_opacity(0.18), run_time=0.7)

        money_ttl = self.ttl("Same destination. Two ways to get there.",
                             color=INK).scale(0.6).to_edge(UP, buff=0.5)
        self.play(Write(money_ttl), run_time=0.8)

        # --- ENGINE route: fat straight orange/red arrow. ---------------
        eng = Arrow(nodes["LEO"], nodes["Europa"], color=RED,
                    buff=0.25, stroke_width=14,
                    max_tip_length_to_length_ratio=0.06,
                    max_stroke_width_to_length_ratio=14)
        eng.set_fill(RED).set_stroke(RED)
        eng_tag = VGroup(
            self.ttl("ENGINE route", color=RED).scale(0.46),
            self.body("Δv: huge", color=RED).scale(0.7),
            self.body("fuel: enormous", color=ORANGE).scale(0.7),
        ).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        eng_tag.to_corner(UR, buff=0.5).shift(DOWN * 0.4)
        self.play(GrowArrow(eng), FadeIn(eng_tag, shift=LEFT * 0.1),
                  run_time=1.0)
        row = self.body("(this is rowing)", color=MUTED).scale(0.66)
        row.next_to(eng_tag, DOWN, buff=0.25, aligned_edge=LEFT)
        self.play(FadeIn(row), run_time=0.5)
        self.wait(2.2)

        # --- CURRENT route: thin teal path threading the tubes. ---------
        current = VGroup()
        for i in range(len(path) - 1):
            a, b = path[i], path[i + 1]
            current.add(Line(nodes[a], nodes[b], color=TEAL, stroke_width=5))
        cur_tag = VGroup(
            self.ttl("CURRENT route", color=TEAL).scale(0.46),
            self.body("cruise fuel ~ 0", color=TEAL).scale(0.7),
            self.body("time: longer", color=MUTED).scale(0.7),
        ).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        cur_tag.to_corner(DR, buff=0.5).shift(UP * 0.3)

        self.play(eng.animate.set_opacity(0.22),
                  FadeOut(row), eng_tag.animate.set_opacity(0.5),
                  run_time=0.6)
        self.play(LaggedStartMap(Create, current, lag_ratio=0.35),
                  FadeIn(cur_tag, shift=LEFT * 0.1), run_time=2.0)
        # light up the nodes along the way
        for name in path:
            node_dots[name].set_opacity(1.0)
        self.play(*[Indicate(node_dots[n], color=TEAL, scale_factor=1.25)
                    for n in path], run_time=0.9)
        self.wait(1.4)

        # --- FUEL SAVED + headline. -------------------------------------
        saved = self.ttl("FUEL SAVED", color=YELLOW).scale(0.55)
        pct = Text("~ 90%", font="Helvetica Neue", weight=BOLD,
                   color=YELLOW).scale(1.3)
        sg = VGroup(saved, pct).arrange(DOWN, buff=0.14)
        sg.move_to([0.0, -3.0, 0.0])
        self.play(FadeIn(saved, shift=UP * 0.1), run_time=0.5)
        self.play(Write(pct), Flash(pct.get_center(), color=YELLOW,
                  line_length=0.25, num_lines=14, flash_radius=0.8),
                  run_time=0.9)
        self.wait(1.6)

        headline = self.ttl(
            "Same destination. You traded weeks of time\nfor a near-empty tank.",
            color=INK).scale(0.5)
        headline.move_to([0.0, 3.0, 0.0])
        self.play(FadeOut(money_ttl), run_time=0.4)
        self.play(Write(headline), run_time=1.3)
        self.wait(3.0)

        # ===============================================================
        # END
        # ===============================================================
        self.play(FadeOut(VGroup(
            *edge_lines.values(), *node_dots.values(), *node_tags.values(),
            dg, eng, eng_tag, current, cur_tag, sg, headline)),
            FadeOut(stars), run_time=1.0)
        self.wait(0.3)
