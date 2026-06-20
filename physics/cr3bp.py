"""Circular Restricted Three-Body Problem — core dynamics.

Nondimensional rotating-frame units: total mass = 1, primary separation = 1,
mean motion = 1. Large primary (mass 1-mu) at (-mu,0,0); small primary (mass mu)
at (1-mu,0,0). State vector is [x, y, z, vx, vy, vz].

All formulas follow Koon, Lo, Marsden & Ross, *Dynamical Systems, the Three-Body
Problem and Space Mission Design* (2011).
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

# ---------------------------------------------------------------------------
# Well-known mass ratios
# ---------------------------------------------------------------------------
MU_EARTH_MOON = 0.01215058560962404
MU_SUN_EARTH = 3.0034805965e-06


# ---------------------------------------------------------------------------
# Potential, gradient, energy
# ---------------------------------------------------------------------------
def distances(state, mu):
    """Distances r1 (to large primary) and r2 (to small primary)."""
    x, y, z = state[0], state[1], state[2]
    r1 = np.sqrt((x + mu) ** 2 + y * y + z * z)
    r2 = np.sqrt((x - 1 + mu) ** 2 + y * y + z * z)
    return r1, r2


def omega(x, y, z, mu):
    """Effective potential Omega(x,y,z) (Eq. 1).

    Vectorized over numpy arrays for the terrain grid.
    """
    r1 = np.sqrt((x + mu) ** 2 + y * y + z * z)
    r2 = np.sqrt((x - 1 + mu) ** 2 + y * y + z * z)
    return 0.5 * (x * x + y * y) + (1 - mu) / r1 + mu / r2 + 0.5 * mu * (1 - mu)


def omega_gradient(x, y, z, mu):
    """Partials (dOmega/dx, dOmega/dy, dOmega/dz)."""
    r1 = np.sqrt((x + mu) ** 2 + y * y + z * z)
    r2 = np.sqrt((x - 1 + mu) ** 2 + y * y + z * z)
    r1c, r2c = r1 ** 3, r2 ** 3
    ox = x - (1 - mu) * (x + mu) / r1c - mu * (x - 1 + mu) / r2c
    oy = y - (1 - mu) * y / r1c - mu * y / r2c
    oz = -(1 - mu) * z / r1c - mu * z / r2c
    return ox, oy, oz


def jacobi(state, mu):
    """Jacobi constant C_J = 2*Omega - v^2 (Eq. 3). Conserved along trajectories."""
    x, y, z, vx, vy, vz = state
    return 2 * omega(x, y, z, mu) - (vx * vx + vy * vy + vz * vz)


# ---------------------------------------------------------------------------
# Equations of motion (Eq. 2) and state-transition matrix
# ---------------------------------------------------------------------------
def eom(t, s, mu):
    """6-state CR3BP equations of motion in the rotating frame."""
    x, y, z, vx, vy, vz = s
    ox, oy, oz = omega_gradient(x, y, z, mu)
    return [vx, vy, vz, 2 * vy + ox, -2 * vx + oy, oz]


def _ud_hessian(x, y, z, mu):
    """Second partials of Omega (symmetric 3x3), for the variational equations."""
    r1 = np.sqrt((x + mu) ** 2 + y * y + z * z)
    r2 = np.sqrt((x - 1 + mu) ** 2 + y * y + z * z)
    r1_3, r2_3 = r1 ** 3, r2 ** 3
    r1_5, r2_5 = r1 ** 5, r2 ** 5
    m1, m2 = 1 - mu, mu
    px, qx = x + mu, x - 1 + mu

    Oxx = 1 - m1 / r1_3 - m2 / r2_3 + 3 * m1 * px * px / r1_5 + 3 * m2 * qx * qx / r2_5
    Oyy = 1 - m1 / r1_3 - m2 / r2_3 + 3 * m1 * y * y / r1_5 + 3 * m2 * y * y / r2_5
    Ozz = -m1 / r1_3 - m2 / r2_3 + 3 * m1 * z * z / r1_5 + 3 * m2 * z * z / r2_5
    Oxy = 3 * m1 * px * y / r1_5 + 3 * m2 * qx * y / r2_5
    Oxz = 3 * m1 * px * z / r1_5 + 3 * m2 * qx * z / r2_5
    Oyz = 3 * m1 * y * z / r1_5 + 3 * m2 * y * z / r2_5
    return np.array([[Oxx, Oxy, Oxz], [Oxy, Oyy, Oyz], [Oxz, Oyz, Ozz]])


def eom_stm(t, s, mu):
    """Coupled EOM + 36-element state-transition matrix (variational equations).

    State layout: first 6 are the trajectory, next 36 are the row-major STM.
    Used for monodromy-matrix / manifold computation.
    """
    x, y, z, vx, vy, vz = s[:6]
    phi = s[6:].reshape(6, 6)

    ox, oy, oz = omega_gradient(x, y, z, mu)
    U = _ud_hessian(x, y, z, mu)

    # A = [[0, I], [U, Omega_coriolis]]
    A = np.zeros((6, 6))
    A[0, 3] = A[1, 4] = A[2, 5] = 1.0
    A[3:6, 0:3] = U
    A[3, 4] = 2.0
    A[4, 3] = -2.0

    dphi = A @ phi
    return [vx, vy, vz, 2 * vy + ox, -2 * vx + oy, oz, *dphi.flatten()]


def propagate(s0, tspan, mu, with_stm=False, rtol=3e-12, atol=1e-12,
              dense=False, events=None, max_step=np.inf):
    """Integrate a state (optionally with STM) over tspan = (t0, tf)."""
    if with_stm:
        y0 = np.concatenate([s0, np.eye(6).flatten()])
        fun = eom_stm
    else:
        y0 = np.asarray(s0, dtype=float)
        fun = eom
    sol = solve_ivp(fun, tspan, y0, args=(mu,), method="DOP853",
                    rtol=rtol, atol=atol, dense_output=dense, events=events,
                    max_step=max_step)
    return sol


# ---------------------------------------------------------------------------
# Lagrange points
# ---------------------------------------------------------------------------
def lagrange_points(mu):
    """Return dict of the five Lagrange points as (x, y, z) tuples.

    Collinear L1/L2/L3 found by bracketed root-finding on dOmega/dx along y=z=0;
    triangular L4/L5 are closed-form.
    """
    def dOmega_dx(x):
        return omega_gradient(x, 0.0, 0.0, mu)[0]

    eps = 1e-6
    # L1 lies between the primaries: x in (-mu, 1-mu)
    L1x = brentq(dOmega_dx, -mu + eps, 1 - mu - eps, xtol=1e-14)
    # L2 lies beyond the small primary: x > 1-mu
    L2x = brentq(dOmega_dx, 1 - mu + eps, 2.0, xtol=1e-14)
    # L3 lies beyond the large primary: x < -mu
    L3x = brentq(dOmega_dx, -2.0, -mu - eps, xtol=1e-14)

    return {
        "L1": (L1x, 0.0, 0.0),
        "L2": (L2x, 0.0, 0.0),
        "L3": (L3x, 0.0, 0.0),
        "L4": (0.5 - mu, np.sqrt(3) / 2, 0.0),
        "L5": (0.5 - mu, -np.sqrt(3) / 2, 0.0),
    }


def jacobi_at_point(point, mu):
    """Jacobi constant of a zero-velocity state at a Lagrange point."""
    x, y, z = point
    return jacobi([x, y, z, 0.0, 0.0, 0.0], mu)
