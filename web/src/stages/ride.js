// Stage 4 — Ride: the emotional core. A spacecraft coasts along the ballistic
// transfer (data.ride.points) with its engine COLD — in along the stable
// current, around the L1 gateway orbit, out along the unstable current toward
// the next world. The whole way, a HUD reads THRUST: OFF. No fuel. Just the
// shape of gravity.

import * as THREE from 'three';
import { Line2 } from 'three/addons/lines/Line2.js';
import { LineGeometry } from 'three/addons/lines/LineGeometry.js';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';
import { Stage } from '../core/Stage.js';
import { PALETTE } from '../core/palette.js';

const RES = new THREE.Vector2(window.innerWidth, window.innerHeight);
window.addEventListener('resize', () => RES.set(window.innerWidth, window.innerHeight));

const TRAIL_N = 64;   // trail samples

export class RideStage extends Stage {
  static id = 'ride';
  static label = 'Ride';

  build() {
    this.coords = this.app.coords;
    this.lineMaterials = [];
    this.t = 0;
    this.s = 0;                       // arc-length parameter 0..1 along the path

    // --- precompute the ride path in world space + cumulative arc length ---
    const ride = this.app.data.ride;
    const pts = ride.points;
    this.pathFlat = this.coords.pointsToFlat(pts);   // Float32 [n*3]
    this.nPath = pts.length;
    this.cum = new Float32Array(this.nPath);         // cumulative length
    let total = 0;
    const v = new THREE.Vector3();
    for (let i = 1; i < this.nPath; i++) {
      const a = (i - 1) * 3, b = i * 3;
      v.set(this.pathFlat[b] - this.pathFlat[a],
            this.pathFlat[b + 1] - this.pathFlat[a + 1],
            this.pathFlat[b + 2] - this.pathFlat[a + 2]);
      total += v.length();
      this.cum[i] = total;
    }
    this.totalLen = total || 1;

    // Bounding box of the path for camera framing.
    this.bbox = new THREE.Box3();
    for (let i = 0; i < this.nPath; i++) {
      this.bbox.expandByPoint(v.set(this.pathFlat[i * 3], this.pathFlat[i * 3 + 1], this.pathFlat[i * 3 + 2]));
    }
    this.bbCenter = this.bbox.getCenter(new THREE.Vector3());
    this.bbSize = this.bbox.getSize(new THREE.Vector3());

    // --- context: L1 orbit + faint manifold tubes (dimmer than Stage 3) ---
    this._buildContext();

    // --- the faint full path as a guide rail ---
    this._buildPathGuide();

    // --- bodies: origin (near secondary/Moon) + destination world ---
    this._buildBodies();

    // --- spacecraft marker + glow ---
    this._buildCraft();

    // --- fading trail ---
    this._buildTrail();

    // --- HUD ---
    this._buildReadout();
  }

  _buildContext() {
    const m = this.app.data.manifolds && this.app.data.manifolds.L1;
    if (!m) return;

    // L1 orbit loop (dim, the gateway it threads through).
    const orbitFlat = this.coords.pointsToFlat(m.orbit);
    const lg = new LineGeometry();
    const pos = Array.from(orbitFlat);
    pos.push(orbitFlat[0], orbitFlat[1], orbitFlat[2]);
    lg.setPositions(pos);
    const lm = new LineMaterial({
      color: PALETTE.gateway,
      linewidth: 2.0,
      transparent: true,
      opacity: 0.5,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    lm.resolution.copy(RES);
    this.lineMaterials.push(lm);
    const orbit = new Line2(lg, lm);
    orbit.computeLineDistances();
    orbit.renderOrder = 3;
    this.group.add(orbit);

    // Faint manifold surfaces: stable (green) + unstable (orange) as context.
    this._faintTube(m.stable, PALETTE.stable, 'stable');
    this._faintTube(m.unstable, PALETTE.unstable, 'unstable');
  }

  _faintTube(trajs, color, kind) {
    const nT = trajs.length, nS = trajs[0].length;
    const grid = new Float32Array(nT * nS * 3);
    for (let i = 0; i < nT; i++) grid.set(this.coords.pointsToFlat(trajs[i]), i * nS * 3);
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(grid, 3));
    const idx = [];
    for (let i = 0; i < nT - 1; i++) {
      for (let j = 0; j < nS - 1; j++) {
        const a = i * nS + j, b = a + 1, c = (i + 1) * nS + j, d = c + 1;
        idx.push(a, b, d, a, d, c);
      }
    }
    geo.setIndex(idx);
    const mat = new THREE.MeshBasicMaterial({
      color,
      transparent: true,
      opacity: kind === 'stable' ? 0.08 : 0.09,
      blending: THREE.AdditiveBlending,
      side: THREE.DoubleSide,
      depthWrite: false,
    });
    const surf = new THREE.Mesh(geo, mat);
    surf.renderOrder = 1;
    this.group.add(surf);
  }

  _buildPathGuide() {
    // Color the guide rail: green on the inbound (stable) half, orange on the
    // outbound (unstable) half — split at orbitIndex.
    const lg = new LineGeometry();
    const pos = Array.from(this.pathFlat);
    const orbitIndex = this.app.data.ride.orbitIndex || (this.nPath >> 1);
    const cStable = new THREE.Color(PALETTE.stableGlow);
    const cUnstable = new THREE.Color(PALETTE.unstableGlow);
    const colors = new Array(this.nPath * 3);
    for (let i = 0; i < this.nPath; i++) {
      const c = i <= orbitIndex ? cStable : cUnstable;
      colors[i * 3] = c.r; colors[i * 3 + 1] = c.g; colors[i * 3 + 2] = c.b;
    }
    lg.setPositions(pos);
    lg.setColors(colors);
    const lm = new LineMaterial({
      vertexColors: true,
      linewidth: 1.6,
      transparent: true,
      opacity: 0.32,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    lm.resolution.copy(RES);
    this.lineMaterials.push(lm);
    const guide = new Line2(lg, lm);
    guide.computeLineDistances();
    guide.renderOrder = 2;
    this.group.add(guide);
  }

  _buildBodies() {
    const mu = this.app.mu;
    const mk = (cr3bp, color, r, haloOp) => {
      const body = new THREE.Mesh(
        new THREE.SphereGeometry(r, 28, 28),
        new THREE.MeshBasicMaterial({ color }));
      body.position.fromArray(this.coords.toWorld(cr3bp));
      body.renderOrder = 6;
      this.group.add(body);
      const halo = new THREE.Mesh(
        new THREE.SphereGeometry(r * 1.9, 24, 24),
        new THREE.MeshBasicMaterial({
          color, transparent: true, opacity: haloOp,
          blending: THREE.AdditiveBlending, depthWrite: false }));
      halo.position.copy(body.position);
      this.group.add(halo);
    };
    // Primary (Earth) at (-mu,0,0) and secondary (Moon) at (1-mu,0,0).
    mk([-mu, 0, 0], PALETTE.earth, 0.16, 0.28);
    mk([1 - mu, 0, 0], PALETTE.moon, 0.085, 0.3);
  }

  _buildCraft() {
    // Bright core + soft halo sprite-like spheres.
    this.craft = new THREE.Group();
    const core = new THREE.Mesh(
      new THREE.SphereGeometry(0.035, 16, 16),
      new THREE.MeshBasicMaterial({ color: PALETTE.craft }));
    core.renderOrder = 8;
    this.craft.add(core);
    const glow = new THREE.Mesh(
      new THREE.SphereGeometry(0.11, 20, 20),
      new THREE.MeshBasicMaterial({
        color: PALETTE.craftTrail, transparent: true, opacity: 0.5,
        blending: THREE.AdditiveBlending, depthWrite: false }));
    glow.renderOrder = 7;
    this.craftGlow = glow;
    this.craft.add(glow);
    this.craft.position.set(this.pathFlat[0], this.pathFlat[1], this.pathFlat[2]);
    this.group.add(this.craft);
  }

  _buildTrail() {
    // A fat fading line built from the last TRAIL_N visited samples. We update
    // its positions + per-vertex alpha (via vertex colors) each frame.
    const lg = new LineGeometry();
    const init = new Array(TRAIL_N * 3).fill(this.pathFlat[0]);
    for (let i = 0; i < TRAIL_N; i++) {
      init[i * 3] = this.pathFlat[0];
      init[i * 3 + 1] = this.pathFlat[1];
      init[i * 3 + 2] = this.pathFlat[2];
    }
    lg.setPositions(init);
    const cols = new Array(TRAIL_N * 3).fill(0);
    lg.setColors(cols);
    const lm = new LineMaterial({
      vertexColors: true,
      linewidth: 2.6,
      transparent: true,
      opacity: 0.95,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    lm.resolution.copy(RES);
    this.lineMaterials.push(lm);
    const trail = new Line2(lg, lm);
    trail.computeLineDistances();
    trail.renderOrder = 6;
    trail.frustumCulled = false;
    this.trail = trail;
    this.trailGeo = lg;
    // Cache the underlying interleaved arrays so update() can mutate in place
    // (allocation-free) instead of calling setPositions/setColors each frame.
    this.posArr = lg.attributes.instanceStart.data.array;       // (N-1)*6
    this.posBuf = lg.attributes.instanceStart.data;
    this.colArr = lg.attributes.instanceColorStart.data.array;
    this.colBuf = lg.attributes.instanceColorStart.data;
    this.trailColObj = new THREE.Color(PALETTE.craftTrail);
    this.group.add(trail);
  }

  _buildReadout() {
    let el = document.getElementById('thrust-readout');
    if (!el) {
      el = document.createElement('div');
      el.id = 'thrust-readout';
      document.body.appendChild(el);
    }
    el.innerHTML = '<span class="dot"></span>THRUST <span class="off">OFF</span>';
    this.readout = el;
    this.readoutDot = () => el.querySelector('.dot');
  }

  // --- sample world position at arc-length fraction s (0..1) ---
  _sampleAt(s, out) {
    const target = s * this.totalLen;
    // binary search in cumulative array
    let lo = 0, hi = this.nPath - 1;
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (this.cum[mid] < target) lo = mid + 1; else hi = mid;
    }
    let i = lo;
    if (i <= 0) { out.set(this.pathFlat[0], this.pathFlat[1], this.pathFlat[2]); return 0; }
    const segLen = this.cum[i] - this.cum[i - 1] || 1;
    const frac = (target - this.cum[i - 1]) / segLen;
    const a = (i - 1) * 3, b = i * 3;
    out.set(
      this.pathFlat[a] + (this.pathFlat[b] - this.pathFlat[a]) * frac,
      this.pathFlat[a + 1] + (this.pathFlat[b + 1] - this.pathFlat[a + 1]) * frac,
      this.pathFlat[a + 2] + (this.pathFlat[b + 2] - this.pathFlat[a + 2]) * frac);
    return i;
  }

  enter(prev) {
    super.enter(prev);
    this.s = 0;
    this.app.renderer.setBloom({ strength: 1.15, radius: 0.85, threshold: 0.14 });

    // Frame the whole ride path: place the camera above/behind the bbox.
    const c = this.bbCenter, sz = this.bbSize;
    const span = Math.max(sz.x, sz.z, 1);
    this.app.renderer.tweenCamera(
      [c.x + span * 0.15, c.y + span * 0.85 + 2.0, c.z + span * 0.95 + 3.5],
      [c.x, c.y, c.z],
      1.7);

    for (const lm of this.lineMaterials) lm.resolution.copy(RES);

    if (this.readout) this.readout.classList.add('show');
    this.app.setCaption(
      'Engine cold. The craft falls <b class="accent">in along the stable current</b>, ' +
      'rounds the gateway, and is <b>flung outward</b> toward the next world — ' +
      '<b>thrust off the entire way</b>.');
  }

  exit(next) {
    super.exit(next);
    if (this.readout) this.readout.classList.remove('show');
  }

  update(dt, t) {
    this.t += dt;
    for (const lm of this.lineMaterials) {
      if (lm.resolution.x !== RES.x || lm.resolution.y !== RES.y) lm.resolution.copy(RES);
    }

    // Advance arc-length param; cruise duration ~ 16s across the whole path,
    // loop seamlessly. Arc-length parametrization makes the craft speed up
    // where the path samples are sparse (the "fast" tube sections).
    const CRUISE = 16.0;
    this.s += dt / CRUISE;
    if (this.s >= 1) this.s -= 1;

    // craft position
    const p = this._tmp || (this._tmp = new THREE.Vector3());
    this._sampleAt(this.s, p);
    this.craft.position.copy(p);
    // craft glow pulse
    this.craftGlow.material.opacity = 0.42 + 0.18 * Math.sin(this.t * 3.0);

    // --- trail: sample TRAIL_N points just behind the craft along arc-len ---
    // Write directly into the interleaved buffers (allocation-free). Each
    // segment k occupies 6 floats: [startXYZ (point k), endXYZ (point k+1)].
    const span = 0.085;                  // arc fraction the trail spans
    const pa = this.posArr, ca = this.colArr;
    const tmp = this._tmp2 || (this._tmp2 = new THREE.Vector3());
    const prev = this._tmp3 || (this._tmp3 = new THREE.Vector3());
    const base = this.trailColObj;
    // k=0 is the head (at the craft); increasing k goes backward along the path.
    for (let k = 0; k < TRAIL_N; k++) {
      let s = this.s - span * (k / (TRAIL_N - 1));
      if (s < 0) s += 1;                 // wrap so the trail never breaks at loop
      this._sampleAt(s, tmp);
      const f = 1 - k / (TRAIL_N - 1);
      const a = f * f;                   // fade bright head -> dark tail
      if (k > 0) {
        const so = (k - 1) * 6;          // this point is the END of segment k-1
        pa[so + 3] = tmp.x; pa[so + 4] = tmp.y; pa[so + 5] = tmp.z;
        ca[so + 3] = base.r * a; ca[so + 4] = base.g * a; ca[so + 5] = base.b * a;
      }
      if (k < TRAIL_N - 1) {
        const so = k * 6;                // this point is the START of segment k
        pa[so] = tmp.x; pa[so + 1] = tmp.y; pa[so + 2] = tmp.z;
        ca[so] = base.r * a; ca[so + 1] = base.g * a; ca[so + 2] = base.b * a;
      }
    }
    this.posBuf.needsUpdate = true;
    this.colBuf.needsUpdate = true;

    // --- HUD pulse: gentle breathing on the OFF dot ---
    if (this.readout) {
      const dot = this.readoutDot();
      if (dot) {
        const glow = 6 + 6 * (0.5 + 0.5 * Math.sin(this.t * 2.2));
        dot.style.boxShadow = `0 0 ${glow}px var(--stable)`;
        dot.style.opacity = 0.7 + 0.3 * (0.5 + 0.5 * Math.sin(this.t * 2.2));
      }
    }
  }

  dispose() {
    if (this.readout && this.readout.parentNode) this.readout.parentNode.removeChild(this.readout);
    super.dispose();
  }
}
