"""Heteroclinic connections and the hero "ride".

A Poincare section turns the search for a free transfer into a 2-D picture:
record where the unstable tube of one orbit and the stable tube of another pierce
a chosen plane.  Where an unstable crossing lands on a stable crossing (matching
y and y-dot at equal Jacobi constant), a spacecraft coasts from one current to
the other for nearly nothing.
"""
from __future__ import annotations

import numpy as np

from . import cr3bp, manifolds
from .cr3bp import propagate


def section_crossings(seeds, mu, x_section, forward=True, t_max=6.0,
                      direction=0, max_cross=1):
    """Integrate each seeded manifold trajectory and record its first crossings
    of the plane x = x_section.  Returns list of (y, ydot, vx) tuples."""
    pts = []
    for s in seeds:
        def event(t, st, mu, _xs=x_section):
            return st[0] - _xs
        event.terminal = False
        event.direction = direction
        tf = t_max if forward else -t_max
        sol = propagate(s, (0.0, tf), mu, events=event, rtol=1e-10, atol=1e-12)
        ev = sol.y_events[0]
        if ev.size == 0:
            continue
        for k in range(min(max_cross, ev.shape[0])):
            st = ev[k]
            pts.append((float(st[1]), float(st[4]), float(st[3])))
    return pts


def _best_match(cu, cs):
    best = None
    for (yu, vyu, vxu) in cu:
        for (ys, vys, vxs) in cs:
            # Same plane, same Cj => x matches; compare (y, ydot). The residual
            # dv also charges the unmatched |vx| (Cj fixes |vx| up to sign).
            d = float(np.hypot(yu - ys, vyu - vys))
            if best is None or d < best["dist"]:
                dv = d + abs(abs(vxu) - abs(vxs))
                best = {"dist": d, "y": 0.5 * (yu + ys),
                        "ydot": 0.5 * (vyu + vys), "dv": float(dv)}
    return best


def find_connection(orbit_u, orbit_s, mu, x_section, eps=1e-5, n_traj=80):
    """Closest heteroclinic match between orbit_u's unstable tube and orbit_s's
    stable tube on x = x_section.  Scans both branches and several section
    crossings (the tube winds and re-pierces the plane) and keeps the global
    best.  Returns the crossing point-clouds and the best (y, ydot, dv) match.
    """
    best, cu_best, cs_best = None, [], []
    for bu in (+1, -1):
        seeds_u = manifolds.manifold_seeds(orbit_u["x0"], orbit_u["period"], mu,
                                           kind="unstable", branch=bu, n_traj=n_traj, eps=eps)
        cu = section_crossings(seeds_u, mu, x_section, forward=True, max_cross=3)
        if not cu:
            continue
        for bs in (+1, -1):
            seeds_s = manifolds.manifold_seeds(orbit_s["x0"], orbit_s["period"], mu,
                                               kind="stable", branch=bs, n_traj=n_traj, eps=eps)
            cs = section_crossings(seeds_s, mu, x_section, forward=False, max_cross=3)
            if not cs:
                continue
            m = _best_match(cu, cs)
            if m and (best is None or m["dist"] < best["dist"]):
                best, cu_best, cs_best = m, cu, cs
    return {"sectionX": float(x_section),
            "unstableCrossings": [[y, v] for (y, v, _) in cu_best],
            "stableCrossings": [[y, v] for (y, v, _) in cs_best],
            "match": best}


def build_ride(orbit, mu, eps=1e-5, t_in=None, t_out=None, n=420):
    """Construct the hero coast: in along the stable tube, around the gateway
    orbit, out along the unstable tube — one continuous engines-off polyline.

    Returns dict with the point list and the index where it passes the orbit.
    """
    period = orbit["period"]
    t_in = t_in or 2.2 * period
    t_out = t_out or 2.2 * period

    # One representative stable-tube trajectory (interior branch): integrate
    # backward, then reverse so time flows inbound toward the orbit.
    s_seeds = manifolds.manifold_seeds(orbit["x0"], period, mu, kind="stable",
                                       branch=-1, n_traj=24, eps=eps)
    u_seeds = manifolds.manifold_seeds(orbit["x0"], period, mu, kind="unstable",
                                       branch=-1, n_traj=24, eps=eps)
    # Pick the seed pair launched from (near) the same orbit phase for continuity.
    s_seed = s_seeds[0]
    u_seed = u_seeds[0]

    sol_in = propagate(s_seed, (0.0, -t_in), mu, dense=True, rtol=1e-10, atol=1e-12)
    tin = np.linspace(-t_in, 0.0, n // 2)
    pin = sol_in.sol(tin)[:3].T

    sol_out = propagate(u_seed, (0.0, t_out), mu, dense=True, rtol=1e-10, atol=1e-12)
    tout = np.linspace(0.0, t_out, n // 2)
    pout = sol_out.sol(tout)[:3].T

    pts = np.vstack([pin, pout])
    return {"points": pts.tolist(), "thrust": "off",
            "orbitIndex": int(len(pin)), "tof": float(t_in + t_out),
            "Cj": float(orbit["Cj"])}
