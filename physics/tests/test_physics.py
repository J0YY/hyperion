"""Verification tests for the CR3BP core. Run:  python -m physics.tests.test_physics
or  pytest physics/tests/.  Asserts physical correctness against known values.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from physics import cr3bp
from physics.cr3bp import MU_EARTH_MOON, MU_SUN_EARTH


def test_lagrange_points_earth_moon():
    L = cr3bp.lagrange_points(MU_EARTH_MOON)
    # Published Earth-Moon collinear x-positions (nondimensional).
    assert abs(L["L1"][0] - 0.8369151) < 1e-4, L["L1"]
    assert abs(L["L2"][0] - 1.1556821) < 1e-4, L["L2"]
    assert abs(L["L3"][0] - (-1.0050626)) < 1e-4, L["L3"]
    # Triangular points exact.
    assert abs(L["L4"][0] - (0.5 - MU_EARTH_MOON)) < 1e-12
    assert abs(L["L4"][1] - np.sqrt(3) / 2) < 1e-12


def test_gradient_vanishes_at_lagrange():
    for mu in (MU_EARTH_MOON, MU_SUN_EARTH):
        L = cr3bp.lagrange_points(mu)
        for name, p in L.items():
            g = cr3bp.omega_gradient(*p, mu)
            assert np.allclose(g, 0.0, atol=1e-8), (name, g)


def test_jacobi_ordering():
    # Gates open in order L1 -> L2 -> L3 as Cj decreases: C(L1) > C(L2) > C(L3).
    L = cr3bp.lagrange_points(MU_EARTH_MOON)
    c1 = cr3bp.jacobi_at_point(L["L1"], MU_EARTH_MOON)
    c2 = cr3bp.jacobi_at_point(L["L2"], MU_EARTH_MOON)
    c3 = cr3bp.jacobi_at_point(L["L3"], MU_EARTH_MOON)
    assert c1 > c2 > c3, (c1, c2, c3)


def test_jacobi_conserved_along_trajectory():
    mu = MU_EARTH_MOON
    s0 = [0.85, 0.0, 0.05, 0.0, 0.12, 0.0]
    c0 = cr3bp.jacobi(s0, mu)
    sol = cr3bp.propagate(s0, (0, 6.0), mu, rtol=1e-12, atol=1e-12)
    cf = cr3bp.jacobi(sol.y[:, -1], mu)
    assert abs(cf - c0) < 1e-8, (c0, cf)


def test_stm_identity_at_zero():
    mu = MU_EARTH_MOON
    s0 = [0.85, 0.0, 0.0, 0.0, 0.1, 0.0]
    sol = cr3bp.propagate(s0, (0, 1e-9), mu, with_stm=True)
    phi = sol.y[6:, -1].reshape(6, 6)
    assert np.allclose(phi, np.eye(6), atol=1e-6)


def test_stm_det_unity():
    # trace(A) = 0 along the flow, so by Liouville det(Phi) = 1 for all time.
    # This guarantees the reciprocal eigenvalue pairs the manifold step relies on.
    mu = MU_EARTH_MOON
    s0 = [0.85, 0.0, 0.0, 0.0, 0.15, 0.0]
    sol = cr3bp.propagate(s0, (0, 2.0), mu, with_stm=True, rtol=1e-12, atol=1e-12)
    phi = sol.y[6:, -1].reshape(6, 6)
    assert abs(np.linalg.det(phi) - 1.0) < 1e-6, np.linalg.det(phi)


def test_lyapunov_orbit_closes():
    from physics import orbits
    mu = MU_EARTH_MOON
    L = cr3bp.lagrange_points(mu)
    fam = orbits.lyapunov_family(L["L1"][0], mu, n=8)
    assert len(fam) >= 6, len(fam)
    for o in fam:
        sol = cr3bp.propagate(o["x0"], (0, o["period"]), mu, rtol=3e-12, atol=1e-12)
        closure = np.linalg.norm(sol.y[:, -1] - np.array(o["x0"]))
        assert closure < 1e-7, (o["Cj"], closure)
    # Jacobi decreases monotonically as the family grows (energy increases).
    cjs = [o["Cj"] for o in fam]
    assert all(cjs[i] >= cjs[i + 1] - 1e-9 for i in range(len(cjs) - 1)), cjs


def test_halo_orbit_is_3d_and_closes():
    from physics import orbits
    mu = MU_EARTH_MOON
    L = cr3bp.lagrange_points(mu)
    fam = orbits.halo_family(L["L1"][0], mu, n=6)
    assert len(fam) >= 4, len(fam)
    assert fam[-1]["Az"] > fam[0]["Az"]              # out-of-plane amplitude grows
    assert fam[-1]["Az"] > 0.05                      # genuinely 3D
    for o in fam:
        sol = cr3bp.propagate(o["x0"], (0, o["period"]), mu, rtol=3e-12, atol=1e-12)
        assert np.linalg.norm(sol.y[:, -1] - np.array(o["x0"])) < 1e-7


def test_monodromy_reciprocal_eigenvalues():
    from physics import orbits, manifolds
    mu = MU_EARTH_MOON
    L = cr3bp.lagrange_points(mu)
    o = orbits.lyapunov_family(L["L1"][0], mu, n=10)[6]
    M, _ = manifolds.monodromy(o["x0"], o["period"], mu)
    assert abs(np.linalg.det(M) - 1.0) < 1e-5
    lam_u, _, lam_s, _ = manifolds.stability_eigvectors(M)
    assert lam_u > 1.0 and 0 < lam_s < 1.0
    assert abs(lam_u * lam_s - 1.0) < 1e-4, lam_u * lam_s


def _run_all():
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for fn in fns:
        try:
            fn()
            print(f"  PASS  {fn.__name__}")
        except AssertionError as e:
            failed += 1
            print(f"  FAIL  {fn.__name__}: {e}")
    print(f"\n{len(fns) - failed}/{len(fns)} passed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if _run_all() else 0)
