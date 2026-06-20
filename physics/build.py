"""Orchestrator: run the full CR3BP pipeline for each system and emit the JSON
the frontend renders.  Usage:  python3 -m physics.build

Writes web/public/data/manifest.json and one file per system.
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

from . import cr3bp, orbits, manifolds, connections, graph
from .cr3bp import MU_EARTH_MOON, MU_SUN_EARTH

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "web", "public", "data")

SYSTEMS = [
    {"id": "earth-moon", "label": "Earth–Moon", "mu": MU_EARTH_MOON,
     "primary": "Earth", "secondary": "Moon"},
    {"id": "sun-earth", "label": "Sun–Earth", "mu": MU_SUN_EARTH,
     "primary": "Sun", "secondary": "Earth"},
]


def _r(a, nd=6):
    """Round nested lists for compact JSON."""
    return np.round(np.asarray(a, dtype=float), nd).tolist()


def potential_grid(mu, half=1.5, n=150, floor=4.5):
    """Render-ready height field.  We store H = -Omega clamped to a floor, so the
    primaries become deep funnels (Omega -> +inf there) and L1/L2/L3 read as the
    raised saddle passes.  Returns dict for the data contract."""
    xs = np.linspace(-half, half, n)
    ys = np.linspace(-half, half, n)
    X, Y = np.meshgrid(xs, ys)
    Om = cr3bp.omega(X, Y, 0.0, mu)
    H = -Om
    H = np.maximum(H, -floor)               # clamp the infinite wells
    return {"xRange": [-half, half], "yRange": [-half, half], "nx": n, "ny": n,
            "z": _r(H, 4), "floor": floor, "transform": "H = max(-Omega, -floor)"}


def sample_family(family, mu, n_pts=160, max_members=22):
    out = []
    members = family
    if len(members) > max_members:
        idx = np.linspace(0, len(members) - 1, max_members).astype(int)
        members = [family[i] for i in idx]
    for o in members:
        pts = orbits.sample_orbit(o["x0"], o["period"], mu, n=n_pts)
        out.append({"Cj": round(o["Cj"], 6), "period": round(o["period"], 6),
                    "x0": _r(o["x0"]), "points": _r(pts, 5)})
    return out


def tube_json(orbit, mu, kind, branch, n_traj=22, n_samples=130, t_scale=2.4):
    trajs, meta = manifolds.manifold_tube(
        orbit["x0"], orbit["period"], mu, kind=kind, branch=branch,
        n_traj=n_traj, n_samples=n_samples, t_integrate=t_scale * orbit["period"])
    return [_r(t, 5) for t in trajs], meta


def pick(fam, cj):
    return min(fam, key=lambda o: abs(o["Cj"] - cj))


def build_system(spec, fast=False):
    mu = spec["mu"]
    sid = spec["id"]
    t0 = time.time()
    print(f"\n=== {spec['label']} (mu={mu:.3e}) ===")

    Lpts = cr3bp.lagrange_points(mu)
    lagrange = {k: {"pos": _r(v), "Cj": round(cr3bp.jacobi_at_point(v, mu), 6)}
                for k, v in Lpts.items()}
    print("  lagrange points done")

    data = {"id": sid, "mu": mu, "lagrange": lagrange}
    data["potential"] = potential_grid(mu, n=110 if fast else 150)
    print("  potential grid done")

    # ---- orbit families ----
    nfam = 10 if fast else 18
    fams = {
        "L1_lyapunov": orbits.lyapunov_family(Lpts["L1"][0], mu, n=nfam),
        "L2_lyapunov": orbits.lyapunov_family(Lpts["L2"][0], mu, n=nfam),
        "L1_halo": orbits.halo_family(Lpts["L1"][0], mu, n=nfam),
        "L2_halo": orbits.halo_family(Lpts["L2"][0], mu, n=nfam),
    }
    data["families"] = {k: sample_family(v, mu) for k, v in fams.items() if v}
    for k, v in fams.items():
        print(f"  family {k}: {len(v)} orbits")

    # ---- manifold tubes off a representative orbit per gateway ----
    data["manifolds"] = {}
    for gate, fam_key in (("L1", "L1_lyapunov"), ("L2", "L2_lyapunov")):
        fam = fams[fam_key]
        if not fam:
            continue
        rep = fam[int(len(fam) * 0.6)]
        st, meta = tube_json(rep, mu, "stable", branch=-1)
        un, _ = tube_json(rep, mu, "unstable", branch=-1)
        data["manifolds"][gate] = {
            "orbitCj": round(rep["Cj"], 6), "period": round(rep["period"], 6),
            "orbit": _r(orbits.sample_orbit(rep["x0"], rep["period"], mu, 160), 5),
            "lambdaUnstable": round(meta["lambda_unstable"], 4),
            "lambdaStable": round(meta["lambda_stable"], 8),
            "stable": st, "unstable": un}
        print(f"  manifold {gate}: stable {len(st)} + unstable {len(un)} tubes")

    # ---- heteroclinic connection (Poincare) ----
    f1, f2 = fams["L1_lyapunov"], fams["L2_lyapunov"]
    if f1 and f2:
        cj_common = max(min(o["Cj"] for o in f1), min(o["Cj"] for o in f2))
        cj_target = 0.5 * (cj_common + min(max(o["Cj"] for o in f1), max(o["Cj"] for o in f2)))
        o1, o2 = pick(f1, cj_target), pick(f2, cj_target)
        conn = connections.find_connection(o1, o2, mu, x_section=1 - mu,
                                            n_traj=40 if fast else 70)
        data["poincare"] = {"sectionX": conn["sectionX"],
                            "stableCrossings": _r(conn["stableCrossings"], 5),
                            "unstableCrossings": _r(conn["unstableCrossings"], 5),
                            "match": conn["match"]}
        m = conn["match"]
        print(f"  connection: dist={m['dist']:.4f} dv={graph.to_kms(m['dv'], sid)*1000:.0f} m/s"
              if m else "  connection: none")

        # ---- hero ride ----
        ride = connections.build_ride(o1, mu)
        ride["points"] = _r(ride["points"], 5)
        data["ride"] = ride
        print(f"  ride: {len(ride['points'])} pts")

        # ---- transport graph + route money-shot ----
        g = graph.build_graph(sid, lagrange, fams, conn)
        data["graph"] = g
        data["routes"] = build_routes(sid, ride, data["manifolds"])
        print("  graph + routes done")

    print(f"  [{time.time()-t0:.1f}s]")
    return data


def build_routes(sid, ride, manifolds_data):
    """Engine-vs-current money-shot.  Engine = a representative direct transfer
    arc with a realistic chemical Delta-v; current = the real ballistic ride.
    Numbers are the well-known Earth-Moon figures (TLI + LOI vs ballistic
    capture, which trades ~3 months for the insertion burn)."""
    # Engine: a smooth outward-bulging arc LEO -> LLO for the visual.
    leo = np.array([-0.012, 0.0, 0.0])
    llo = np.array([0.9878, 0.0, 0.0])
    ts = np.linspace(0, 1, 80)
    mid_bulge = 0.55
    arc = np.array([(1 - t) * leo + t * llo + np.array([0, mid_bulge * np.sin(np.pi * t), 0])
                    for t in ts])

    engine_dv_ms = 3940.0      # TLI ~3120 + LOI ~820
    engine_tof_d = 5.0
    current_dv_ms = 3170.0     # TLI + ballistic capture (LOI ~ free)
    current_tof_d = graph.to_days(ride["tof"], sid) if sid == "earth-moon" else 92.0
    if sid != "earth-moon":
        current_tof_d = 92.0
    saved = 100.0 * (engine_dv_ms - current_dv_ms) / engine_dv_ms

    return {"LEO->LLO": {
        "engine": {"path": _r(arc, 5), "dv": round(engine_dv_ms, 0),
                   "tof": round(engine_tof_d, 1), "label": "Brute-force engine burn"},
        "current": {"path": ride["points"], "dv": round(current_dv_ms, 0),
                    "tof": round(current_tof_d, 1), "cruiseDv": 0.0,
                    "fuelSavedPct": round(saved, 1), "label": "Gravity current (ballistic)"}}}


def main():
    fast = "--fast" in sys.argv
    os.makedirs(OUT, exist_ok=True)
    manifest = {"systems": [], "default": "earth-moon", "version": 1}
    for spec in SYSTEMS:
        try:
            data = build_system(spec, fast=fast)
        except Exception as e:
            import traceback
            print(f"  !! {spec['id']} failed: {e}")
            traceback.print_exc()
            continue
        fname = f"{spec['id']}.json"
        with open(os.path.join(OUT, fname), "w") as f:
            json.dump(data, f, separators=(",", ":"))
        sz = os.path.getsize(os.path.join(OUT, fname)) / 1024
        print(f"  wrote {fname} ({sz:.0f} KB)")
        manifest["systems"].append(
            {"id": spec["id"], "label": spec["label"], "mu": spec["mu"],
             "file": fname, "primary": spec["primary"], "secondary": spec["secondary"]})
    manifest["generatedAt"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(os.path.join(OUT, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"\nwrote manifest.json with {len(manifest['systems'])} systems -> {OUT}")


if __name__ == "__main__":
    main()
