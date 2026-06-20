import * as THREE from 'three';
import { Stage } from '../core/Stage.js';
import { PALETTE } from '../core/palette.js';
import { omega, zvField } from '../core/mathField.js';
import { glowTexture } from './terrain.js';

// Stage 2 — "the gates opening".
// The same terrain, now draped with the live zero-velocity boundary set by the
// Jacobi constant C_J. Lower C_J -> the forbidden region recedes and necks open
// at L1, then L2, then L3. Driven live by the control slider (bus 'cj'), with a
// one-time auto-sweep on enter to demonstrate the sequence.

const GRID = 96;           // resolution of the gate shell (downsampled for perf)
const PASSES = ['L1', 'L2', 'L3'];

export class GatesStage extends Stage {
  static id = 'gates';
  static label = 'Gates';

  build() {
    const { data, coords, mu } = this.app;
    const pot = data.potential;
    const { xRange, yRange, floor } = pot;
    this._xRange = xRange;
    this._yRange = yRange;
    this._floor = floor;

    // --- dim terrain underlay (recomputed via omega; no shared geometry) ---
    this._buildTerrainUnderlay();

    // --- the gate shell ----------------------------------------------------
    // A plane at GRID x GRID, draped a touch above the terrain. Per-vertex we
    // store the reachability field value `aReach` (= 2*Omega - C_J). A shader
    // shows forbidden cells (aReach < 0) as an opaque dark curtain and lights
    // the zero level as a glowing contour.
    const geo = new THREE.PlaneGeometry(1, 1, GRID - 1, GRID - 1);
    const pos = geo.attributes.position;
    const aReach = new Float32Array(pos.count);
    const heights = new Float32Array(pos.count); // terrain height at each cell

    let k = 0;
    for (let j = 0; j < GRID; j++) {
      const y = yRange[0] + ((yRange[1] - yRange[0]) * j) / (GRID - 1);
      for (let i = 0; i < GRID; i++) {
        const x = xRange[0] + ((xRange[1] - xRange[0]) * i) / (GRID - 1);
        const H = Math.max(-omega(x, y, 0, mu), -floor);
        const [wx, wz] = coords.terrainXZ(x, y);
        const wy = coords.terrainY(H) + 0.04; // hover just above the ground
        pos.setXYZ(k, wx, wy, wz);
        heights[k] = wy;
        k++;
      }
    }
    geo.setAttribute('aReach', new THREE.BufferAttribute(aReach, 1));
    geo.computeVertexNormals();
    this._reachAttr = geo.attributes.aReach;

    const mat = new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      side: THREE.DoubleSide,
      blending: THREE.NormalBlending,
      uniforms: {
        uForbidden: { value: new THREE.Color(PALETTE.forbidden) },
        uEdge: { value: new THREE.Color(PALETTE.zvc) },
        uTime: { value: 0 },
      },
      vertexShader: /* glsl */`
        attribute float aReach;
        varying float vReach;
        void main() {
          vReach = aReach;
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }
      `,
      fragmentShader: /* glsl */`
        uniform vec3 uForbidden;
        uniform vec3 uEdge;
        uniform float uTime;
        varying float vReach;
        void main() {
          // Forbidden: vReach < 0 -> opaque dark curtain. Reachable -> clear.
          float wall = smoothstep(0.04, -0.02, vReach);          // 1 inside wall
          // Glowing zero-velocity contour band around vReach == 0.
          float edge = exp(-pow(vReach / 0.06, 2.0));
          float pulse = 0.75 + 0.25 * sin(uTime * 1.6);
          vec3 col = mix(uForbidden, uEdge, edge * 0.9);
          col += uEdge * edge * 1.6 * pulse;                      // bloom the rim
          float alpha = max(wall * 0.82, edge * 0.9);
          if (alpha < 0.01) discard;
          gl_FragColor = vec4(col, alpha);
        }
      `,
    });

    const shell = new THREE.Mesh(geo, mat);
    shell.renderOrder = 3;
    this.group.add(shell);
    this._shell = shell;
    this._shellMat = mat;

    // --- L1/L2/L3 gate markers --------------------------------------------
    this._gates = [];
    for (const name of PASSES) {
      const node = data.lagrange[name];
      if (!node) continue;
      const [lx, ly] = node.pos;
      const H = Math.max(-omega(lx, ly, 0, mu), -floor);
      const [wx, wz] = coords.terrainXZ(lx, ly);
      const wy = coords.terrainY(H);

      const mk = new THREE.Mesh(
        new THREE.SphereGeometry(0.075, 20, 20),
        new THREE.MeshStandardMaterial({
          color: PALETTE.lagrangePass,
          emissive: PALETTE.lagrangePass,
          emissiveIntensity: 0.5,
          roughness: 0.3,
        }),
      );
      mk.position.set(wx, wy + 0.08, wz);
      mk.renderOrder = 4;

      const halo = new THREE.Sprite(new THREE.SpriteMaterial({
        map: glowTexture(),
        color: PALETTE.gateway,
        transparent: true,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
        opacity: 0.0,
      }));
      halo.scale.setScalar(0.6);
      halo.position.copy(mk.position);
      halo.renderOrder = 3;

      this.group.add(mk);
      this.group.add(halo);
      this._gates.push({ name, cj: node.Cj, mesh: mk, halo, open: false });
    }

    this._lastCj = null;
    this._unsub = null;
    this._sweep = null;
  }

  _buildTerrainUnderlay() {
    const { data, coords, mu } = this.app;
    const pot = data.potential;
    const { xRange, yRange, nx, ny, z, floor } = pot;

    let hMin = Infinity, hMax = -Infinity;
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
      const v = z[j][i];
      if (v < hMin) hMin = v;
      if (v > hMax) hMax = v;
    }

    const geo = new THREE.PlaneGeometry(1, 1, nx - 1, ny - 1);
    const pos = geo.attributes.position;
    const colors = new Float32Array(pos.count * 3);
    const cWell = new THREE.Color(PALETTE.wellDeep);
    const cMid = new THREE.Color(PALETTE.wellMid);
    const cRidge = new THREE.Color(PALETTE.ridge);
    const tmp = new THREE.Color();

    let k = 0;
    for (let j = 0; j < ny; j++) {
      const y = yRange[0] + ((yRange[1] - yRange[0]) * j) / (ny - 1);
      for (let i = 0; i < nx; i++) {
        const x = xRange[0] + ((xRange[1] - xRange[0]) * i) / (nx - 1);
        const H = z[j][i];
        const [wx, wz] = coords.terrainXZ(x, y);
        pos.setXYZ(k, wx, coords.terrainY(H), wz);
        const t = (H - hMin) / (hMax - hMin || 1);
        if (t < 0.6) tmp.copy(cWell).lerp(cMid, t / 0.6);
        else tmp.copy(cMid).lerp(cRidge, (t - 0.6) / 0.4);
        colors[k * 3] = tmp.r; colors[k * 3 + 1] = tmp.g; colors[k * 3 + 2] = tmp.b;
        k++;
      }
    }
    geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    geo.computeVertexNormals();

    const mat = new THREE.MeshStandardMaterial({
      vertexColors: true,
      emissive: 0xffffff,
      emissiveIntensity: 0.35, // dimmer than Stage 1: the gates are the subject
      roughness: 0.6,
      side: THREE.DoubleSide,
    });
    mat.onBeforeCompile = (shader) => {
      shader.fragmentShader = shader.fragmentShader.replace(
        '#include <emissivemap_fragment>',
        '#include <emissivemap_fragment>\n  totalEmissiveRadiance *= vColor.rgb;',
      );
    };
    const surface = new THREE.Mesh(geo, mat);
    surface.renderOrder = 0;
    this.group.add(surface);

    const wireGeo = new THREE.WireframeGeometry(geo);
    const wire = new THREE.LineSegments(wireGeo, new THREE.LineBasicMaterial({
      color: PALETTE.ridge,
      transparent: true,
      opacity: 0.05,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    }));
    wire.renderOrder = 1;
    this.group.add(wire);
  }

  // Recompute the reachability field at the current C_J and push to the GPU.
  _recompute(cj) {
    const field = zvField(this.app.mu, cj, this._xRange, this._yRange, GRID, GRID);
    this._reachAttr.array.set(field);
    this._reachAttr.needsUpdate = true;

    // Brighten gate markers whose neck has opened (cj below their C_J).
    for (const g of this._gates) {
      const open = cj < g.cj;
      g.open = open;
      g.mesh.material.emissiveIntensity = open ? 2.6 : 0.5;
      g.mesh.material.color.set(open ? PALETTE.gateway : PALETTE.lagrangePass);
      g.mesh.material.emissive.set(open ? PALETTE.gateway : PALETTE.lagrangePass);
    }
    this._lastCj = cj;
  }

  enter(prev) {
    super.enter(prev);
    const { coords, renderer, cjRange } = this.app;
    const cx = coords.worldX(0.5);
    renderer.tweenCamera([cx, 11, 7], [cx, -1, 0], 1.8);
    renderer.setBloom({ strength: 1.2, radius: 0.9, threshold: 0.16 });
    this.app.setCaption(
      'The <b>gates</b>. Set the energy (Jacobi constant C<sub>J</sub>) and the '
      + 'forbidden region — where no real motion exists — recedes. As C<sub>J</sub> '
      + 'falls, necks open at L1, then L2, then L3: free roads between the worlds.',
    );

    // Listen for user slider input. Any cj that isn't the one WE just set means
    // the user grabbed control, so we cancel the auto-sweep.
    this._unsub = this.app.bus.on('cj', (cj) => {
      if (this._sweep && Math.abs(cj - this._sweep.lastSet) > 1e-9) {
        this._sweep = null; // user took over
      }
      this._recompute(cj);
    });

    // One-time gentle sweep: from fully sealed (high C_J) down through the gate
    // sequence (low C_J) over ~5s. update() drives it via setCj each frame; the
    // first setCj below seeds the sealed state and triggers the first recompute.
    this._sweep = { from: cjRange.max, to: cjRange.min, dur: 5.0, t: 0, lastSet: cjRange.max };
    this.app.setCj(cjRange.max);
  }

  exit(next) {
    super.exit(next);
    if (this._unsub) { this._unsub(); this._unsub = null; }
    this._sweep = null;
  }

  update(dt, t) {
    if (this._shellMat) this._shellMat.uniforms.uTime.value = t;

    // One-time auto-sweep: high C_J (sealed) -> low C_J (gates open) over ~5s.
    if (this._sweep) {
      const s = this._sweep;
      s.t += dt;
      const k = Math.min(s.t / s.dur, 1);
      const e = 1 - Math.pow(1 - k, 3); // easeOutCubic — quick open, gentle settle
      const cj = s.from + (s.to - s.from) * e;
      s.lastSet = cj;
      this.app.setCj(cj); // ticks equation panel + triggers our listener -> recompute
      if (k >= 1) this._sweep = null;
    }

    // Pulse open gate halos.
    if (this._gates) {
      for (const g of this._gates) {
        const target = g.open ? 0.55 + 0.35 * (0.5 + 0.5 * Math.sin(t * 2.5)) : 0.0;
        g.halo.material.opacity += (target - g.halo.material.opacity) * Math.min(1, dt * 6);
        const s = g.open ? 1 + 0.15 * (0.5 + 0.5 * Math.sin(t * 2.5)) : 1;
        g.mesh.scale.setScalar(s);
      }
    }
  }
}
