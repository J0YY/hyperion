"""Periodic orbit families around the collinear Lagrange points.

Planar **Lyapunov** orbits: linearized seed + single-shooting differential
correction (perpendicular x-axis crossing), then natural-parameter continuation.

3D **halo** orbits: Richardson third-order analytical seed + 3D differential
correction, then continuation in the out-of-plane amplitude.

Reference: Richardson (1980); Koon, Lo, Marsden & Ross (2011).
"""
from __future__ import annotations

import numpy as np

from . import cr3bp
from .cr3bp import omega_gradient, propagate


# ---------------------------------------------------------------------------
# Linear analysis at a collinear point
# ---------------------------------------------------------------------------
def collinear_linear(Lx, mu):
    """Return (lam, wp, wz, c2, gamma, side) for a collinear point at x=Lx.

    lam = hyperbolic (real) rate; wp = in-plane center frequency;
    wz = out-of-plane frequency; c2..c4 Richardson coefficients via gamma.
    """
    # gamma = distance from the nearer primary; side picks L1 (-1) vs L2 (+1)/L3.
    if Lx > 1 - mu:                 # L2
        gamma = Lx - (1 - mu)
        side = "L2"
    elif Lx > -mu:                  # L1
        gamma = (1 - mu) - Lx
        side = "L1"
    else:                           # L3
        gamma = -Lx - (1 - mu) if Lx < -mu else abs(Lx)
        side = "L3"

    def cn(n):
        if side == "L1":
            return (1 / gamma ** 3) * (mu + (-1) ** n * (1 - mu) * gamma ** (n + 1) / (1 - gamma) ** (n + 1))
        if side == "L2":
            return (1 / gamma ** 3) * ((-1) ** n * mu + (-1) ** n * (1 - mu) * gamma ** (n + 1) / (1 + gamma) ** (n + 1))
        # L3
        return (1 / gamma ** 3) * (1 - mu + mu * gamma ** (n + 1) / (1 + gamma) ** (n + 1))

    c2, c3, c4 = cn(2), cn(3), cn(4)
    # In-plane quartic root (matches the Hessian eigen-analysis at the point).
    disc = np.sqrt(9 * c2 ** 2 - 8 * c2)
    lam = np.sqrt((c2 - 2 + disc) / 2)      # real, hyperbolic
    wp = np.sqrt((2 - c2 + disc) / 2)       # in-plane center frequency
    wz = np.sqrt(c2)                        # out-of-plane frequency
    return dict(lam=lam, wp=wp, wz=wz, c2=c2, c3=c3, c4=c4, gamma=gamma, side=side)


# ---------------------------------------------------------------------------
# y = 0 crossing event (the *return* crossing, not the start)
# ---------------------------------------------------------------------------
def _half_period_state(s0, mu, t_max=12.0):
    """Integrate to the first *returning* y=0 crossing; return (t_half, state,
    STM).  The orbit starts on y=0 moving with velocity vy0, so the return
    crossing has the opposite sign of dy/dt — we set the event direction to
    -sign(vy0) so the spurious trigger at t0 is excluded."""
    vy0 = s0[4]
    cross_dir = -1.0 if vy0 > 0 else 1.0

    def event(t, s, mu):
        return s[1]
    event.terminal = True
    event.direction = cross_dir

    sol = propagate(s0, (0.0, t_max), mu, with_stm=True, events=event,
                    rtol=3e-12, atol=1e-12)
    if sol.t_events[0].size == 0:
        return None
    t_half = sol.t_events[0][0]
    sf = sol.y_events[0][0]
    return t_half, sf[:6], sf[6:].reshape(6, 6)


# ---------------------------------------------------------------------------
# Lyapunov orbits (planar)
# ---------------------------------------------------------------------------
def correct_lyapunov(x0, vy0, mu, tol=1e-11, itmax=60):
    """Differential-correct a planar orbit: vary vy0 so vx = 0 at the x-axis
    crossing.  Returns (state6, period) or None."""
    vy = vy0
    for _ in range(itmax):
        s0 = np.array([x0, 0.0, 0.0, 0.0, vy, 0.0])
        res = _half_period_state(s0, mu)
        if res is None:
            return None
        t_half, sf, phi = res
        vxf = sf[3]
        if abs(vxf) < tol:
            return s0, 2 * t_half
        vyf = sf[4]
        ax = 2 * vyf + omega_gradient(sf[0], sf[1], sf[2], mu)[0]
        denom = phi[3, 4] - ax * phi[1, 4] / vyf
        if abs(denom) < 1e-14:
            return None
        step = -vxf / denom
        # Damp the Newton step so continuation cannot leap into a far branch.
        step = float(np.clip(step, -0.05, 0.05))
        vy += step
    return None


def _lyap_residual(x0, vy0, mu):
    """Return (vxf, dvxf/dx0, dvxf/dvy0, period) at the x-axis return crossing,
    with the crossing-time variation folded in (perpendicular-crossing residual).
    """
    s0 = np.array([x0, 0.0, 0.0, 0.0, vy0, 0.0])
    res = _half_period_state(s0, mu)
    if res is None:
        return None
    t_half, sf, phi = res
    vxf, vyf = sf[3], sf[4]
    ax = 2 * vyf + omega_gradient(sf[0], sf[1], sf[2], mu)[0]
    dvxf_dx0 = phi[3, 0] - ax * phi[1, 0] / vyf
    dvxf_dvy0 = phi[3, 4] - ax * phi[1, 4] / vyf
    return vxf, dvxf_dx0, dvxf_dvy0, 2 * t_half


def lyapunov_family(Lx, mu, n=22, ds=None, max_x_extent=None):
    """Planar Lyapunov family via pseudo-arclength continuation.

    F(x0,vy0) = vx at the perpendicular x-axis crossing = 0 defines a 1-D family;
    we predict along its tangent and correct with an arclength constraint, which
    traces the family smoothly from the tiny seed to large amplitude without
    leaping branches.  Step sizes scale with the local length scale gamma so the
    same code works for any mass ratio.  Returns list of {x0(6), period, Cj}.
    """
    lin = collinear_linear(Lx, mu)
    wp, c2, gamma = lin["wp"], lin["c2"], lin["gamma"]
    if ds is None:
        ds = 0.08 * gamma
    if max_x_extent is None:
        max_x_extent = 1.3 * gamma
    kappa = (wp ** 2 + 1 + 2 * c2) / (2 * wp)
    Ax = 5e-3 * gamma
    direction = -1.0 if Lx < 1 - mu else 1.0
    seed = correct_lyapunov(Lx + direction * Ax, -direction * kappa * wp * Ax, mu)
    if seed is None:
        return []
    s6, period = seed
    u = np.array([s6[0], s6[4]])             # (x0, vy0)

    fam = [{"x0": s6.tolist(), "period": float(period), "Cj": float(cr3bp.jacobi(s6, mu))}]
    tangent = None
    for _ in range(n - 1):
        r = _lyap_residual(u[0], u[1], mu)
        if r is None:
            break
        _, dFx, dFv, _ = r
        # Tangent to the family: orthogonal to grad F, oriented to grow amplitude.
        t = np.array([dFv, -dFx])
        nt = np.linalg.norm(t)
        if nt < 1e-14:
            break
        t /= nt
        if tangent is not None and np.dot(t, tangent) < 0:
            t = -t
        if tangent is None and (u[0] - Lx) * t[0] < 0:   # grow away from Lx
            t = -t
        tangent = t

        u_pred = u + ds * t
        # Corrector: solve F=0 and (u-u_pred).t = 0 by Newton.
        uk = u_pred.copy()
        ok = False
        for _ in range(40):
            rr = _lyap_residual(uk[0], uk[1], mu)
            if rr is None:
                break
            F, dFx, dFv, per = rr
            g = np.dot(uk - u_pred, t)
            if abs(F) < 1e-11 and abs(g) < 1e-12:
                ok = True
                break
            J = np.array([[dFx, dFv], [t[0], t[1]]])
            try:
                duv = np.linalg.solve(J, [-F, -g])
            except np.linalg.LinAlgError:
                break
            uk = uk + duv
        if not ok:
            break
        u = uk
        s6 = np.array([u[0], 0.0, 0.0, 0.0, u[1], 0.0])
        Cj = cr3bp.jacobi(s6, mu)
        fam.append({"x0": s6.tolist(), "period": float(per), "Cj": float(Cj)})
        if abs(u[0] - Lx) > max_x_extent:
            break
    return fam


# ---------------------------------------------------------------------------
# Halo orbits (3D) — Richardson seed + 3D differential correction
# ---------------------------------------------------------------------------
def richardson_seed(Lx, mu, Az, northern=True, phase=0.0):
    """Third-order Richardson analytic seed for a halo of out-of-plane
    amplitude Az (nondimensional).  Returns a 6-state at tau = phase."""
    lin = collinear_linear(Lx, mu)
    c2, c3, c4 = lin["c2"], lin["c3"], lin["c4"]
    gamma = lin["gamma"]
    wp = lin["wp"]
    lam = wp                                 # Richardson's lambda is the in-plane freq
    k = (lam ** 2 + 1 + 2 * c2) / (2 * lam)

    d1 = (3 * lam ** 2 / k) * (k * (6 * lam ** 2 - 1) - 2 * lam)
    d2 = (8 * lam ** 2 / k) * (k * (11 * lam ** 2 - 1) - 2 * lam)

    a21 = 3 * c3 * (k ** 2 - 2) / (4 * (1 + 2 * c2))
    a22 = 3 * c3 / (4 * (1 + 2 * c2))
    a23 = -3 * c3 * lam / (4 * k * d1) * (3 * k ** 3 * lam - 6 * k * (k - lam) + 4)
    a24 = -3 * c3 * lam / (4 * k * d1) * (2 + 3 * k * lam)
    b21 = -3 * c3 * lam / (2 * d1) * (3 * k * lam - 4)
    b22 = 3 * c3 * lam / d1
    d21 = -c3 / (2 * lam ** 2)

    a31 = (-9 * lam / (4 * d2) * (4 * c3 * (k * a23 - b21) + k * c4 * (4 + k ** 2))
           + (9 * lam ** 2 + 1 - c2) / (2 * d2) * (3 * c3 * (2 * a23 - k * b21) + c4 * (2 + 3 * k ** 2)))
    a32 = (-1 / d2 * (9 * lam / 4 * (4 * c3 * (k * a24 - b22) + k * c4)
           + 3 / 2 * (9 * lam ** 2 + 1 - c2) * (c3 * (k * b22 + d21 - 2 * a24) - c4)))
    b31 = (3 / (8 * d2) * (8 * lam * (3 * c3 * (k * b21 - 2 * a23) - c4 * (2 + 3 * k ** 2))
           + (9 * lam ** 2 + 1 + 2 * c2) * (4 * c3 * (k * a23 - b21) + k * c4 * (4 + k ** 2))))
    b32 = (1 / d2 * (9 * lam * (c3 * (k * b22 + d21 - 2 * a24) - c4)
           + 3 / 8 * (9 * lam ** 2 + 1 + 2 * c2) * (4 * c3 * (k * a24 - b22) + k * c4)))
    d31 = 3 / (64 * lam ** 2) * (4 * c3 * a24 + c4)
    d32 = 3 / (64 * lam ** 2) * (4 * c3 * (a23 - d21) + c4 * (4 + k ** 2))

    s1 = ((3 / 2 * c3 * (2 * a21 * (k ** 2 - 2) - a23 * (k ** 2 + 2) - 2 * k * b21)
           - 3 / 8 * c4 * (3 * k ** 4 - 8 * k ** 2 + 8))
          / (2 * lam * (lam * (1 + k ** 2) - 2 * k)))
    s2 = ((3 / 2 * c3 * (2 * a22 * (k ** 2 - 2) + a24 * (k ** 2 + 2) + 2 * k * b22 + 5 * d21)
           + 3 / 8 * c4 * (12 - k ** 2))
          / (2 * lam * (lam * (1 + k ** 2) - 2 * k)))
    l1 = -3 / 2 * c3 * (2 * a21 + a23 + 5 * d21) - 3 / 8 * c4 * (12 - k ** 2) + 2 * lam ** 2 * s1
    l2 = 3 / 2 * c3 * (a24 - 2 * a22) + 9 / 8 * c4 + 2 * lam ** 2 * s2
    delta = lam ** 2 - c2

    # Amplitude constraint: l1 Ax^2 + l2 Az^2 + delta = 0  ->  Ax from Az.
    Az_g = Az / gamma
    Ax_g2 = -(l2 * Az_g ** 2 + delta) / l1
    if Ax_g2 < 0:
        Ax_g2 = abs(Ax_g2)
    Ax_g = np.sqrt(Ax_g2)

    dm = 2 - 1 if northern else 3 - 1      # m = 1 (N) or 3 (S) -> dm = +/-? use n switch
    n_switch = 1 if northern else -1

    tau = phase
    cos, sin = np.cos, np.sin
    c1t, s1t = cos(tau), sin(tau)
    c2t, s2t = cos(2 * tau), sin(2 * tau)
    c3t, s3t = cos(3 * tau), sin(3 * tau)

    x_g = (a21 * Ax_g ** 2 + a22 * Az_g ** 2 - Ax_g * c1t
           + (a23 * Ax_g ** 2 - a24 * Az_g ** 2) * c2t
           + (a31 * Ax_g ** 3 - a32 * Ax_g * Az_g ** 2) * c3t)
    y_g = (k * Ax_g * s1t
           + (b21 * Ax_g ** 2 - b22 * Az_g ** 2) * s2t
           + (b31 * Ax_g ** 3 - b32 * Ax_g * Az_g ** 2) * s3t)
    z_g = (n_switch * Az_g * c1t
           + n_switch * d21 * Ax_g * Az_g * (c2t - 3)
           + n_switch * (d32 * Az_g * Ax_g ** 2 - d31 * Az_g ** 3) * c3t)

    # Velocities (d/dtau) * (dtau/dt = wp), in gamma units.
    xd_g = (Ax_g * s1t
            - 2 * (a23 * Ax_g ** 2 - a24 * Az_g ** 2) * s2t
            - 3 * (a31 * Ax_g ** 3 - a32 * Ax_g * Az_g ** 2) * s3t)
    yd_g = (k * Ax_g * c1t
            + 2 * (b21 * Ax_g ** 2 - b22 * Az_g ** 2) * c2t
            + 3 * (b31 * Ax_g ** 3 - b32 * Ax_g * Az_g ** 2) * c3t)
    zd_g = (-n_switch * Az_g * s1t
            + n_switch * d21 * Ax_g * Az_g * 2 * s2t
            - n_switch * (d32 * Az_g * Ax_g ** 2 - d31 * Az_g ** 3) * 3 * s3t)

    # Richardson coords are centered on the libration point and scaled by gamma;
    # map back to the synodic frame.
    x = Lx + gamma * x_g
    y = gamma * y_g
    z = gamma * z_g
    vx = gamma * wp * xd_g
    vy = gamma * wp * yd_g
    vz = gamma * wp * zd_g
    return np.array([x, y, z, vx, vy, vz])


def correct_halo(seed, mu, tol=1e-10, itmax=80, max_drift=0.5):
    """3D differential correction: fix z0, vary x0 & vy0 so vx=vz=0 at the
    x-axis crossing.  Returns (state6, period) or None.  Steps are damped and
    the orbit is rejected if it drifts far from the seed (which would mean the
    corrector jumped onto a spurious distant solution)."""
    s = np.array(seed, dtype=float)
    s[1] = s[3] = s[5] = 0.0       # enforce symmetric start [x,0,z,0,vy,0]
    x0_seed = s[0]
    for _ in range(itmax):
        res = _half_period_state(s, mu)
        if res is None:
            return None
        t_half, sf, phi = res
        vxf, vzf = sf[3], sf[5]
        if abs(vxf) < tol and abs(vzf) < tol:
            return s, 2 * t_half
        vyf = sf[4]
        ox, oy, oz = omega_gradient(sf[0], sf[1], sf[2], mu)
        ax = 2 * vyf + ox
        az = oz
        # Constrain y=0 crossing -> dt from dy=0; free vars dx0, dvy0.
        M = np.array([
            [phi[3, 0] - ax * phi[1, 0] / vyf, phi[3, 4] - ax * phi[1, 4] / vyf],
            [phi[5, 0] - az * phi[1, 0] / vyf, phi[5, 4] - az * phi[1, 4] / vyf],
        ])
        rhs = np.array([-vxf, -vzf])
        try:
            d = np.linalg.solve(M, rhs)
        except np.linalg.LinAlgError:
            return None
        # Damp the step so the corrector cannot leap onto a distant branch.
        nd = np.linalg.norm(d)
        if nd > 0.05:
            d *= 0.05 / nd
        s[0] += d[0]
        s[4] += d[1]
        if abs(s[0] - x0_seed) > max_drift:
            return None
    return None


def halo_family(Lx, mu, Az_start=None, Az_step=None, n=18, northern=True,
                Az_max=None):
    """Halo family by continuation in out-of-plane amplitude Az.  Amplitudes
    scale with the local length scale gamma so the same code spans any mass
    ratio."""
    gamma = collinear_linear(Lx, mu)["gamma"]
    if Az_start is None:
        Az_start = 0.013 * gamma
    if Az_step is None:
        Az_step = 0.13 * gamma
    if Az_max is None:
        Az_max = 2.1 * gamma
    fam = []
    Az = Az_start
    for i in range(n * 3):
        # Fresh Richardson seed for each amplitude (a valid 3rd-order analytic
        # guess across the whole family), warm-started in x0/vy0 from the last
        # accepted member when available — that keeps the corrector local while
        # the analytic seed supplies the right amplitude/period.
        seed = richardson_seed(Lx, mu, Az, northern=northern)
        if fam:
            seed[0], seed[4] = fam[-1]["x0"][0], fam[-1]["x0"][4]
            seed[2] = abs(seed[2]) * (1 if northern else -1)
        sol = correct_halo(seed, mu)
        if sol is None and fam:
            # Retry from the pure analytic seed (no warm-start) once.
            sol = correct_halo(richardson_seed(Lx, mu, Az, northern=northern), mu)
        if sol is None:
            Az += Az_step
            if Az > Az_max:
                break
            continue
        s6, period = sol
        if period < 1e-3 or period > 12:
            break
        Cj = cr3bp.jacobi(s6, mu)
        fam.append({"x0": s6.tolist(), "period": float(period), "Cj": float(Cj),
                    "Az": float(abs(s6[2]))})
        Az = abs(s6[2]) + Az_step
        if Az > Az_max or len(fam) >= n:
            break
    return fam


def sample_orbit(x0, period, mu, n=240):
    """Return n points [x,y,z] sampled once around a periodic orbit."""
    sol = propagate(x0, (0, period), mu, dense=True, rtol=3e-12, atol=1e-12)
    ts = np.linspace(0, period, n)
    ys = sol.sol(ts)
    return ys[:3].T
