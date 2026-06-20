// In-browser CR3BP field math. Cheap enough to evaluate live every frame, so
// the Jacobi slider (Stage 2 gates) and the equation panel's C_J value move
// together with the visuals — the coupling that makes it feel like a real
// instrument. Mirrors physics/cr3bp.py exactly.

// Effective potential Omega(x,y,z).
export function omega(x, y, z, mu) {
  const r1 = Math.hypot(x + mu, y, z);
  const r2 = Math.hypot(x - 1 + mu, y, z);
  return 0.5 * (x * x + y * y) + (1 - mu) / r1 + mu / r2 + 0.5 * mu * (1 - mu);
}

// Jacobi constant for a full state [x,y,z,vx,vy,vz].
export function jacobi(state, mu) {
  const [x, y, z, vx, vy, vz] = state;
  return 2 * omega(x, y, z, mu) - (vx * vx + vy * vy + vz * vz);
}

// Jacobi constant of a rest point (velocity zero) — used for Lagrange gate C_J.
export function jacobiRest(x, y, z, mu) {
  return 2 * omega(x, y, z, mu);
}

// Evaluate the zero-velocity test on a grid: a point (x,y) at energy C_J is
// FORBIDDEN when 2*Omega(x,y) < C_J  (no real velocity). Returns a Float32
// field of (2*Omega - C_J); >= 0 is reachable, < 0 is walled off. Used to
// build/animate the zero-velocity curve as the slider moves.
export function zvField(mu, cj, xRange, yRange, nx, ny) {
  const field = new Float32Array(nx * ny);
  const [x0, x1] = xRange;
  const [y0, y1] = yRange;
  let k = 0;
  for (let j = 0; j < ny; j++) {
    const y = y0 + ((y1 - y0) * j) / (ny - 1);
    for (let i = 0; i < nx; i++) {
      const x = x0 + ((x1 - x0) * i) / (nx - 1);
      field[k++] = 2 * omega(x, y, 0, mu) - cj;
    }
  }
  return field;
}

// Reasonable C_J slider bounds for a system: span from a sealed interior
// (above C(L1)) down through the gate-opening sequence (below C(L3)).
export function jacobiRange(lagrange) {
  const cL1 = lagrange.L1.Cj;
  const cL3 = lagrange.L3.Cj;
  return { min: cL3 - 0.06, max: cL1 + 0.04, cL1, cL2: lagrange.L2.Cj, cL3 };
}
