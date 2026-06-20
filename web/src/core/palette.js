// Shared visual palette for Hyperion. Deep-space void, luminous currents.
// All stages and panels import from here so the instrument reads as one piece.

export const PALETTE = {
  // Background / void
  void0: 0x03040a,
  void1: 0x070b1a,

  // Terrain emissive gradient: deep indigo wells -> cyan passes
  wellDeep: 0x1a0f3a,
  wellMid: 0x2b1a6b,
  ridge: 0x3aa0ff,
  pass: 0x49f2ff,

  // Bodies
  sun: 0xffb455,
  earth: 0x4ea6ff,
  moon: 0xc9d2e0,

  // Lagrange markers
  lagrange: 0xfff1a8,
  lagrangePass: 0x6cf6ff,

  // Currents (manifold tubes)
  stable: 0x39ffc6,   // cool green/cyan — funnels IN
  stableGlow: 0x66ffe0,
  unstable: 0xff7a3c,  // warm orange/red — flings OUT
  unstableGlow: 0xffb070,

  // Orbits / gateways
  orbit: 0x9fd8ff,
  gateway: 0xffe27a,

  // Spacecraft
  craft: 0xffffff,
  craftTrail: 0x8fe9ff,

  // Zero-velocity shell (gates)
  zvc: 0x5b6cff,
  forbidden: 0x0a0e22,

  // Route money-shot
  engine: 0xff5470,    // brute-force burn
  current: 0x46f0b0,   // gravity current

  // UI accents
  ink: 0xeaf2ff,
  accent: 0x49f2ff,
  accentWarm: 0xff9a52,
};

// CSS-string helpers (for DOM / UI usage)
export const hex = (n) => '#' + n.toString(16).padStart(6, '0');

export const CSS = {
  ink: '#eaf2ff',
  dim: 'rgba(200,220,255,0.55)',
  accent: '#49f2ff',
  accentWarm: '#ff9a52',
  stable: '#39ffc6',
  unstable: '#ff7a3c',
  engine: '#ff5470',
  current: '#46f0b0',
  glassBg: 'rgba(10,16,34,0.55)',
  glassBorder: 'rgba(120,160,255,0.18)',
};
