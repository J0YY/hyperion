// Stage 3 — Currents: the centerpiece. The L1 (and L2) gateway orbits rendered
// as glowing interchange stations, with their stable (green, funnels IN) and
// unstable (orange, flings OUT) invariant manifolds lofted into translucent,
// additively-blended "current" surfaces. Particles flow along the currents to
// make the direction of gravitational transport literal.

import * as THREE from 'three';
import { Line2 } from 'three/addons/lines/Line2.js';
import { LineGeometry } from 'three/addons/lines/LineGeometry.js';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';
import { Stage } from '../core/Stage.js';
import { PALETTE } from '../core/palette.js';

const NEAR_RES = new THREE.Vector2(window.innerWidth, window.innerHeight);
window.addEventListener('resize', () => NEAR_RES.set(window.innerWidth, window.innerHeight));

export class CurrentsStage extends Stage {
  static id = 'currents';
  static label = 'Currents';

  build() {
    this.coords = this.app.coords;
    this.lineMaterials = [];        // LineMaterials needing resolution updates
    this.tubeMats = [];             // surface materials for opacity shimmer
    this.flows = [];                // particle flow systems
    this.t = 0;

    // Center of the L1 orbit in world space — used for camera framing.
    this.heroCenter = this._curveCenter(this.app.data.manifolds.L1.orbit);

    const data = this.app.data.manifolds;
    // Render L1 prominently; render L2 if present (dimmer, secondary station).
    if (data.L1) this._buildGateway('L1', data.L1, 1.0);
    if (data.L2) this._buildGateway('L2', data.L2, 0.62);

    // Body markers so the currents read as anchored to real worlds.
    this._buildBodies();

    // Optional show/emphasis control.
    this._unsub = this.app.bus.on('currents:show', (mode) => this._setEmphasis(mode));
  }

  // ---- gateway: orbit loop + stable/unstable surfaces + filaments + flow ----
  _buildGateway(key, m, intensity) {
    const grp = new THREE.Group();
    grp.name = key;
    this.group.add(grp);

    // (a) The periodic orbit — a bright, glowing closed loop (the station).
    const orbitFlat = this.coords.pointsToFlat(m.orbit);
    const lg = new LineGeometry();
    const pos = new Array(orbitFlat.length);
    for (let i = 0; i < orbitFlat.length; i++) pos[i] = orbitFlat[i];
    // Close the loop.
    pos.push(orbitFlat[0], orbitFlat[1], orbitFlat[2]);
    lg.setPositions(pos);
    const lm = new LineMaterial({
      color: PALETTE.gateway,
      linewidth: 3.0 * intensity + 1.0,
      transparent: true,
      opacity: 0.95 * intensity,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      dashed: false,
    });
    lm.resolution.copy(NEAR_RES);
    this.lineMaterials.push(lm);
    const orbitLine = new Line2(lg, lm);
    orbitLine.computeLineDistances();
    orbitLine.renderOrder = 4;
    grp.add(orbitLine);

    // (b) Stable + unstable lofted current surfaces.
    this._buildTube(grp, m.stable, PALETTE.stable, PALETTE.stableGlow, intensity, 'stable');
    this._buildTube(grp, m.unstable, PALETTE.unstable, PALETTE.unstableGlow, intensity, 'unstable');

    grp.userData.station = grp; // ref
  }

  // Loft a [22][130] trajectory grid into a translucent additive surface, plus
  // faint filament lines and a flowing particle system.
  _buildTube(grp, trajs, color, glow, intensity, kind) {
    const nT = trajs.length;          // trajectories (rings around the tube)
    const nS = trajs[0].length;       // samples along each trajectory
    const verts = nT * nS;

    // Precompute world positions for the whole grid (also reused by particles).
    const grid = new Float32Array(verts * 3);
    for (let i = 0; i < nT; i++) {
      const flat = this.coords.pointsToFlat(trajs[i]);
      grid.set(flat, i * nS * 3);
    }

    // --- surface mesh (triangulate quads between adjacent trajectories) ---
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(grid, 3));
    const idx = [];
    for (let i = 0; i < nT - 1; i++) {
      for (let j = 0; j < nS - 1; j++) {
        const a = i * nS + j;
        const b = i * nS + j + 1;
        const c = (i + 1) * nS + j;
        const d = (i + 1) * nS + j + 1;
        idx.push(a, b, d, a, d, c);
      }
    }
    geo.setIndex(idx);
    geo.computeVertexNormals();

    // Fade the surface toward the far end of the manifold so it reads as a
    // current dissolving into space (vertex alpha via color attribute trick:
    // we modulate with a per-vertex brightness baked into vertexColors).
    const col = new Float32Array(verts * 3);
    const cBase = new THREE.Color(color);
    const cGlow = new THREE.Color(glow);
    for (let i = 0; i < nT; i++) {
      for (let j = 0; j < nS; j++) {
        // brightest near the orbit (j small), fading outward.
        const f = 1 - j / (nS - 1);
        const fade = 0.25 + 0.75 * f;
        const c = cBase.clone().lerp(cGlow, 0.4 * f);
        const o = (i * nS + j) * 3;
        col[o] = c.r * fade; col[o + 1] = c.g * fade; col[o + 2] = c.b * fade;
      }
    }
    geo.setAttribute('color', new THREE.BufferAttribute(col, 3));

    const mat = new THREE.MeshBasicMaterial({
      vertexColors: true,
      transparent: true,
      opacity: (kind === 'stable' ? 0.24 : 0.26) * intensity,
      blending: THREE.AdditiveBlending,
      side: THREE.DoubleSide,
      depthWrite: false,
    });
    mat.userData = { base: mat.opacity, kind };
    this.tubeMats.push(mat);
    const surf = new THREE.Mesh(geo, mat);
    surf.renderOrder = 2;
    surf.userData.kind = kind;
    grp.add(surf);

    // --- faint filament lines (one per trajectory) for the braided look ---
    const fmat = new THREE.LineBasicMaterial({
      color: glow,
      transparent: true,
      opacity: 0.14 * intensity,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    this.tubeMats.push(Object.assign(fmat, { userData: { base: fmat.opacity, kind } }));
    // One LineSegments would mix endpoints; use a single geometry with one Line
    // per trajectory via a shared LineSegments built from segment pairs.
    const segPos = new Float32Array((nS - 1) * nT * 2 * 3);
    let p = 0;
    for (let i = 0; i < nT; i++) {
      const base = i * nS * 3;
      for (let j = 0; j < nS - 1; j++) {
        const o0 = base + j * 3;
        const o1 = base + (j + 1) * 3;
        segPos[p++] = grid[o0]; segPos[p++] = grid[o0 + 1]; segPos[p++] = grid[o0 + 2];
        segPos[p++] = grid[o1]; segPos[p++] = grid[o1 + 1]; segPos[p++] = grid[o1 + 2];
      }
    }
    const fgeo = new THREE.BufferGeometry();
    fgeo.setAttribute('position', new THREE.BufferAttribute(segPos, 3));
    const fil = new THREE.LineSegments(fgeo, fmat);
    fil.renderOrder = 3;
    fil.userData.kind = kind;
    grp.add(fil);

    // --- flowing particles ---
    this._buildFlow(grp, grid, nT, nS, glow, intensity, kind);
  }

  // Particle cloud riding along each trajectory. Each particle has a fixed
  // trajectory index and a phase that advances every frame; for stable the
  // flow moves INWARD (toward orbit, j decreasing), unstable moves OUTWARD.
  _buildFlow(grp, grid, nT, nS, glow, intensity, kind) {
    const perTraj = 5;                       // particles per trajectory
    const N = nT * perTraj;
    const pos = new Float32Array(N * 3);
    const col = new Float32Array(N * 3);
    const phase = new Float32Array(N);       // 0..1 along trajectory
    const traj = new Int32Array(N);
    const c = new THREE.Color(glow);
    for (let i = 0; i < nT; i++) {
      for (let k = 0; k < perTraj; k++) {
        const n = i * perTraj + k;
        traj[n] = i;
        phase[n] = k / perTraj + Math.random() * (1 / perTraj);
        col[n * 3] = c.r; col[n * 3 + 1] = c.g; col[n * 3 + 2] = c.b;
      }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
    const mat = new THREE.PointsMaterial({
      size: 0.075,
      vertexColors: true,
      transparent: true,
      opacity: 0.95 * intensity,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      sizeAttenuation: true,
    });
    const points = new THREE.Points(geo, mat);
    points.renderOrder = 5;
    points.userData.kind = kind;
    points.frustumCulled = false;
    grp.add(points);

    // speed: unstable accelerates outward, stable accelerates inward.
    this.flows.push({
      grid, nT, nS, N, perTraj, phase, traj, pos,
      attr: geo.attributes.position,
      dir: kind === 'stable' ? -1 : 1,     // sign of phase advance (visual)
      speed: 0.16,
      mat,
      baseOpacity: mat.opacity,
    });
  }

  _buildBodies() {
    const mu = this.app.mu;
    // Secondary body (Moon) — the destination the L1/L2 currents thread to.
    const moon = new THREE.Mesh(
      new THREE.SphereGeometry(0.09, 24, 24),
      new THREE.MeshBasicMaterial({ color: PALETTE.moon }));
    moon.position.fromArray(this.coords.toWorld([1 - mu, 0, 0]));
    moon.renderOrder = 6;
    this.group.add(moon);
    const halo = new THREE.Mesh(
      new THREE.SphereGeometry(0.16, 24, 24),
      new THREE.MeshBasicMaterial({
        color: PALETTE.moon, transparent: true, opacity: 0.22,
        blending: THREE.AdditiveBlending, depthWrite: false }));
    halo.position.copy(moon.position);
    this.group.add(halo);
  }

  _curveCenter(points) {
    const c = new THREE.Vector3();
    const v = new THREE.Vector3();
    for (const p of points) { v.fromArray(this.coords.toWorld(p)); c.add(v); }
    c.multiplyScalar(1 / points.length);
    return c;
  }

  _setEmphasis(mode) {
    // mode: 'stable' | 'unstable' | 'both'
    this.group.traverse((o) => {
      const kind = o.userData && o.userData.kind;
      if (!kind) return;
      const on = mode === 'both' || mode === kind;
      if (o.material) o.material.visible = on;
    });
  }

  enter(prev) {
    super.enter(prev);
    this._setEmphasis('both');
    this.app.renderer.setBloom({ strength: 1.3, radius: 0.9, threshold: 0.12 });
    // Hero 3/4 view: frame the orbit + both tubes.
    const c = this.heroCenter;
    this.app.renderer.tweenCamera(
      [c.x + 2.5, c.y + 2.2, c.z + 4.0],
      [c.x - 0.4, c.y, c.z],
      1.6);
    for (const lm of this.lineMaterials) lm.resolution.copy(NEAR_RES);
  }

  update(dt, t) {
    this.t += dt;
    // Keep fat-line resolution synced (cheap).
    for (const lm of this.lineMaterials) {
      if (lm.resolution.x !== NEAR_RES.x || lm.resolution.y !== NEAR_RES.y) lm.resolution.copy(NEAR_RES);
    }

    // Subtle opacity shimmer on the surfaces (breathing currents).
    const shimmer = 0.85 + 0.15 * Math.sin(this.t * 0.9);
    for (const m of this.tubeMats) m.opacity = m.userData.base * shimmer;

    // Advance flowing particles, allocation-free.
    for (const f of this.flows) {
      const { grid, nS, perTraj, phase, traj, pos, dir, speed, N } = f;
      const adv = dir * speed * dt;
      for (let n = 0; n < N; n++) {
        let ph = phase[n] + adv;
        // wrap 0..1
        if (ph >= 1) ph -= 1; else if (ph < 0) ph += 1;
        phase[n] = ph;
        const i = traj[n];
        const fpos = ph * (nS - 1);
        const j0 = Math.min(nS - 2, fpos | 0);
        const frac = fpos - j0;
        const o0 = (i * nS + j0) * 3;
        const o1 = o0 + 3;
        const dst = n * 3;
        pos[dst] = grid[o0] + (grid[o1] - grid[o0]) * frac;
        pos[dst + 1] = grid[o0 + 1] + (grid[o1 + 1] - grid[o0 + 1]) * frac;
        pos[dst + 2] = grid[o0 + 2] + (grid[o1 + 2] - grid[o0 + 2]) * frac;
      }
      f.attr.needsUpdate = true;
      f.mat.opacity = f.baseOpacity * (0.7 + 0.3 * Math.sin(this.t * 1.4 + (dir > 0 ? 0 : 1.6)));
    }
  }

  exit(next) {
    super.exit(next);
    if (this._unsub) { /* keep subscription alive across re-entries */ }
  }

  dispose() {
    if (this._unsub) this._unsub();
    super.dispose();
  }
}
