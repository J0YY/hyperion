"""Invariant manifolds — the currents.

Each unstable periodic orbit has a stable manifold (trajectories that spiral
onto it for free) and an unstable manifold (flung off it for free).  Compute by
propagating the monodromy matrix over one period, taking its reciprocal-pair
eigenvalues (lambda>1 unstable, lambda<1 stable), mapping the eigenvectors to
points around the orbit via the state-transition matrix, nudging each point by a
tiny epsilon along the eigenvector, and integrating: backward in time -> stable
tube, forward in time -> unstable tube.
"""
from __future__ import annotations

import numpy as np

from . import cr3bp
from .cr3bp import propagate


def monodromy(x0, period, mu):
    """Return (M, eig) where M = Phi(T) is the monodromy matrix and eig is its
    eigendecomposition (values, vectors)."""
    sol = propagate(x0, (0, period), mu, with_stm=True, rtol=3e-12, atol=1e-12)
    M = sol.y[6:, -1].reshape(6, 6)
    vals, vecs = np.linalg.eig(M)
    return M, (vals, vecs)


def stability_eigvectors(M):
    """Pick the real unstable (lambda>1) and stable (lambda<1) eigen-pairs.

    Returns (lambda_u, v_u, lambda_s, v_s) as real vectors.
    """
    vals, vecs = np.linalg.eig(M)
    real_mask = np.abs(vals.imag) < 1e-6
    real_vals = vals[real_mask]
    real_vecs = vecs[:, real_mask]
    # Unstable = max |lambda|, stable = its reciprocal (min |lambda|).
    iu = np.argmax(np.abs(real_vals))
    is_ = np.argmin(np.abs(real_vals))
    lam_u = real_vals[iu].real
    lam_s = real_vals[is_].real
    v_u = np.real(real_vecs[:, iu])
    v_s = np.real(real_vecs[:, is_])
    return lam_u, v_u / np.linalg.norm(v_u[:3]), lam_s, v_s / np.linalg.norm(v_s[:3])


def manifold_seeds(x0, period, mu, kind="unstable", branch=+1, n_traj=40, eps=1e-5):
    """Return n_traj seeded 6-states on a manifold (orbit point nudged by eps
    along the local stable/unstable eigenvector).  Used for Poincare sections."""
    sol = propagate(x0, (0, period), mu, with_stm=True, dense=True,
                    rtol=3e-12, atol=1e-12)
    M = sol.y[6:, -1].reshape(6, 6)
    lam_u, v_u, lam_s, v_s = stability_eigvectors(M)
    v0 = v_u if kind == "unstable" else v_s
    seeds = []
    for t in np.linspace(0, period, n_traj, endpoint=False):
        st = sol.sol(t)
        phi = st[6:].reshape(6, 6)
        v = phi @ v0
        v = v / np.linalg.norm(v[:3])
        seeds.append(st[:6] + branch * eps * v)
    return seeds


def manifold_tube(x0, period, mu, kind="unstable", branch=+1,
                  n_traj=40, eps=1e-5, t_integrate=None, n_samples=180):
    """Build one manifold tube.

    kind   : 'stable' (integrate backward) or 'unstable' (integrate forward)
    branch : +1 / -1 picks which side of the orbit (interior vs exterior)
    Returns (trajectories, meta) where trajectories is a list of (n_samples,3)
    position arrays, one per seeded point around the orbit.
    """
    if t_integrate is None:
        t_integrate = 2.6 * period

    # Sample the orbit and the STM at each fixed point, in one dense pass.
    sol = propagate(x0, (0, period), mu, with_stm=True, dense=True,
                    rtol=3e-12, atol=1e-12)
    M = sol.y[6:, -1].reshape(6, 6)
    lam_u, v_u, lam_s, v_s = stability_eigvectors(M)
    v0 = v_u if kind == "unstable" else v_s
    lam = lam_u if kind == "unstable" else lam_s

    ts = np.linspace(0, period, n_traj, endpoint=False)
    trajs = []
    for t in ts:
        state_t = sol.sol(t)
        s = state_t[:6]
        phi = state_t[6:].reshape(6, 6)
        v = phi @ v0                      # map eigenvector to this point
        v = v / np.linalg.norm(v[:3])     # unit position displacement
        s_seed = s + branch * eps * v

        if kind == "stable":
            tspan = (0.0, -t_integrate)
        else:
            tspan = (0.0, t_integrate)
        traj = propagate(s_seed, tspan, mu, dense=True, rtol=1e-10, atol=1e-12)
        tt = np.linspace(tspan[0], tspan[1], n_samples)
        pts = traj.sol(tt)[:3].T
        trajs.append(pts)

    meta = {"lambda_unstable": float(lam_u), "lambda_stable": float(lam_s),
            "kind": kind, "branch": int(branch), "eps": eps}
    return trajs, meta
