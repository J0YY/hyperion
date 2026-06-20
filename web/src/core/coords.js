// Coordinate mapping: CR3BP nondimensional rotating-frame -> Three.js world.
//
// One consistent horizontal layout across ALL stages:
//   world X = (x - center) * scale       (the primary axis)
//   world Z = -y * scale                  (in-plane, into the screen)
// The vertical world axis (world Y) is reinterpreted per stage:
//   - "space" stages (currents / ride / network): world Y = z * scale   (out-of-plane)
//   - "terrain" stages (terrain / gates):          world Y = potential height H
// Because the horizontal (x,y) layout is identical, camera tweens between
// stages feel continuous — only the vertical meaning morphs.
//
// Per-system center/scale so both Earth–Moon and the extreme Sun–Earth ratio
// frame nicely.

const SYSTEM_VIEW = {
  'earth-moon': { center: 0.5, scale: 4.0, terrainScale: 1.4 },
  'sun-earth': { center: 1.0, scale: 220.0, terrainScale: 1.4 },
};

export function makeCoords(systemId) {
  const view = SYSTEM_VIEW[systemId] || { center: 0.5, scale: 4.0, terrainScale: 1.4 };
  const { center, scale, terrainScale } = view;

  return {
    center,
    scale,
    terrainScale,

    // CR3BP [x,y,z] -> THREE.Vector3-ready [X,Y,Z] in "space" stages.
    toWorld([x, y, z = 0]) {
      return [(x - center) * scale, z * scale, -y * scale];
    },

    // Flatten a CR3BP point onto the horizontal plane (Y=0), for ground tracks.
    toGround([x, y]) {
      return [(x - center) * scale, 0, -y * scale];
    },

    // Horizontal position for terrain (x,y), with height supplied separately.
    terrainXZ(x, y) {
      return [(x - center) * scale, -y * scale];
    },

    // Map a potential height-field value H -> world Y.
    terrainY(H) {
      return H * terrainScale;
    },

    // Convenience: world X for a given CR3BP x (for markers / labels).
    worldX(x) {
      return (x - center) * scale;
    },

    // Map a flat array of CR3BP points -> flat Float32 world array (space stages).
    pointsToFlat(points) {
      const out = new Float32Array(points.length * 3);
      for (let i = 0; i < points.length; i++) {
        const p = points[i];
        out[i * 3] = (p[0] - center) * scale;
        out[i * 3 + 1] = (p[2] || 0) * scale;
        out[i * 3 + 2] = -p[1] * scale;
      }
      return out;
    },
  };
}
