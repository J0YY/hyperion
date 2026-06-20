// Stage 5 — NetworkStage: the "subway map of the solar system".
//
// Renders the transport graph as a luminous constellation: glowing node spheres
// (port / gateway / orbit), glowing edges (free "tube" currents in cyan-green,
// "burn" hops in dim warm red), with a traveling flow dot along the currents.
// A faint procedural starfield-of-nodes in the deep background hints that the
// chart scales to thousands.
//
// On 'route:find' it draws the money-shot comparison for data.routes[key]:
//   * a FAT bright ENGINE trajectory (red/pink), drawn in over ~1s
//   * a THIN elegant CURRENT path (cyan-green), staggered ~0.8s later
// Both stay visible for direct comparison. 'route:clear' disposes them.

import * as THREE from 'three';
import { Stage } from '../core/Stage.js';
import { PALETTE } from '../core/palette.js';

const NODE_STYLE = {
  port: { color: PALETTE.craft, glow: PALETTE.craftTrail, radius: 0.16 },
  gateway: { color: PALETTE.gateway, glow: PALETTE.lagrange, radius: 0.13 },
  orbit: { color: PALETTE.orbit, glow: PALETTE.orbit, radius: 0.10 },
};

// CR3BP x is roughly in [-0.1, 1.3] for Earth–Moon; reject corrupt node data.
function sanePos(pos) {
  return pos && pos.every((v) => Number.isFinite(v)) && Math.abs(pos[0]) < 10;
}

export class NetworkStage extends Stage {
  static id = 'network';
  static label = 'Network';

  constructor(app) {
    super(app);
    this._nodeMeshes = [];   // { mesh, baseScale, glowMat, phase }
    this._tubeFlow = [];      // { dot, curve, speed, offset }
    this._labels = [];        // sprites (for cheap dispose tracking)
    this._route = null;       // { group, engine:{...}, current:{...} }
    this._bbox = new THREE.Box3();

    // Route draw requests come from the route bar.
    this._offFind = app.bus.on('route:find', ({ key }) => this.showRoute(key));
    this._offClear = app.bus.on('route:clear', () => this.clearRoute());
    // A system change rebuilds geometry; the route is cleared by the route bar.
    this._offSystem = app.bus.on('system', () => { this.clearRoute(); });
  }

  // ---- node label sprite (CanvasTexture, lives in 3D) --------------------
  _makeLabel(text, tint) {
    const pad = 8, fs = 30;
    const cv = document.createElement('canvas');
    const cx = cv.getContext('2d');
    cx.font = `600 ${fs}px 'Space Grotesk', system-ui, sans-serif`;
    const w = Math.ceil(cx.measureText(text).width) + pad * 2;
    const h = fs + pad * 2;
    cv.width = w; cv.height = h;
    const c2 = cv.getContext('2d');
    c2.font = `600 ${fs}px 'Space Grotesk', system-ui, sans-serif`;
    c2.textBaseline = 'middle';
    c2.fillStyle = '#' + tint.toString(16).padStart(6, '0');
    c2.shadowColor = c2.fillStyle;
    c2.shadowBlur = 12;
    c2.fillText(text, pad, h / 2);

    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 4;
    const mat = new THREE.SpriteMaterial({
      map: tex, transparent: true, depthWrite: false,
      opacity: 0.92, blending: THREE.AdditiveBlending,
    });
    const sp = new THREE.Sprite(mat);
    const sc = 0.0055; // world units per px
    sp.scale.set(w * sc, h * sc, 1);
    sp.renderOrder = 5;
    return sp;
  }

  build() {
    const { coords, data } = this.app;
    const graph = data.graph || { nodes: [], edges: [] };

    // Index nodes -> world position, skipping corrupt entries.
    const worldById = new Map();
    for (const n of graph.nodes) {
      if (!sanePos(n.pos)) continue;
      worldById.set(n.id, new THREE.Vector3().fromArray(coords.toWorld(n.pos)));
    }

    // ---- background "scale to thousands" flourish (cheap, dim, secondary) ----
    this._buildBackdrop();

    // ---- edges --------------------------------------------------------------
    const tubePts = [];   // flat positions for cyan current lines
    const burnPts = [];   // flat positions for warm burn lines
    for (const e of graph.edges || []) {
      const a = worldById.get(e.from), b = worldById.get(e.to);
      if (!a || !b) continue;
      const arr = e.kind === 'burn' ? burnPts : tubePts;
      arr.push(a.x, a.y, a.z, b.x, b.y, b.z);
      if (e.kind !== 'burn') {
        // Traveling flow dot along this current edge.
        const curve = new THREE.LineCurve3(a.clone(), b.clone());
        this._addFlowDot(curve, 0.6 + Math.random() * 0.3, Math.random());
      }
    }

    if (tubePts.length) {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(tubePts), 3));
      const m = new THREE.LineBasicMaterial({
        color: PALETTE.current, transparent: true, opacity: 0.85,
        blending: THREE.AdditiveBlending, depthWrite: false,
      });
      this.group.add(new THREE.LineSegments(g, m));
    }
    if (burnPts.length) {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(burnPts), 3));
      const m = new THREE.LineDashedMaterial({
        color: PALETTE.engine, transparent: true, opacity: 0.4,
        dashSize: 0.12, gapSize: 0.1,
        blending: THREE.AdditiveBlending, depthWrite: false,
      });
      const ls = new THREE.LineSegments(g, m);
      ls.computeLineDistances();
      this.group.add(ls);
    }

    // ---- nodes (shared sphere geometry) ------------------------------------
    const sphere = new THREE.SphereGeometry(1, 20, 16);
    const glowSphere = new THREE.SphereGeometry(1, 16, 12);

    for (const n of graph.nodes) {
      if (!worldById.has(n.id)) continue;
      const style = NODE_STYLE[n.kind] || NODE_STYLE.orbit;
      const w = worldById.get(n.id);

      const core = new THREE.Mesh(sphere, new THREE.MeshBasicMaterial({ color: style.color }));
      core.position.copy(w);
      core.scale.setScalar(style.radius);
      this.group.add(core);

      const glowMat = new THREE.MeshBasicMaterial({
        color: style.glow, transparent: true, opacity: 0.28,
        blending: THREE.AdditiveBlending, depthWrite: false,
      });
      const glow = new THREE.Mesh(glowSphere, glowMat);
      glow.position.copy(w);
      glow.scale.setScalar(style.radius * 2.6);
      glow.renderOrder = -1;
      this.group.add(glow);

      this._nodeMeshes.push({
        glow, glowMat,
        baseScale: style.radius * 2.6,
        phase: Math.random() * Math.PI * 2,
      });

      // label
      const sp = this._makeLabel(n.label, style.color);
      sp.position.copy(w).add(new THREE.Vector3(0, style.radius * 2.4 + 0.18, 0));
      this.group.add(sp);
      this._labels.push(sp);

      // expand bbox only over real nodes
      this._bbox.expandByPoint(w);
    }

    if (this._bbox.isEmpty()) this._bbox.set(new THREE.Vector3(-2, -1, -2), new THREE.Vector3(2, 1, 2));
  }

  _buildBackdrop() {
    // Faint cloud of secondary nodes + a few connecting threads, far back and
    // dim, to imply the full chart scales to thousands. Purely decorative.
    const N = 90;
    const pos = new Float32Array(N * 3);
    const pts = [];
    for (let i = 0; i < N; i++) {
      const r = 6 + Math.random() * 14;
      const th = Math.random() * Math.PI * 2;
      const ph = (Math.random() - 0.5) * 0.9;
      const v = new THREE.Vector3(
        Math.cos(th) * r * Math.cos(ph),
        (Math.random() - 0.5) * 3.5 - 1.5,
        Math.sin(th) * r * Math.cos(ph),
      );
      pos[i * 3] = v.x; pos[i * 3 + 1] = v.y; pos[i * 3 + 2] = v.z;
      pts.push(v);
    }
    const pg = new THREE.BufferGeometry();
    pg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    const pm = new THREE.PointsMaterial({
      color: PALETTE.orbit, size: 0.07, sizeAttenuation: true,
      transparent: true, opacity: 0.32, depthWrite: false,
      blending: THREE.AdditiveBlending,
    });
    const ghostNodes = new THREE.Points(pg, pm);
    ghostNodes.renderOrder = -5;
    this.group.add(ghostNodes);

    // A few faint threads between nearby ghost nodes.
    const lp = [];
    for (let i = 0; i < N; i++) {
      const a = pts[i];
      const b = pts[(i + 7) % N];
      if (a.distanceTo(b) < 7) lp.push(a.x, a.y, a.z, b.x, b.y, b.z);
    }
    if (lp.length) {
      const lg = new THREE.BufferGeometry();
      lg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(lp), 3));
      const lm = new THREE.LineBasicMaterial({
        color: PALETTE.current, transparent: true, opacity: 0.07,
        blending: THREE.AdditiveBlending, depthWrite: false,
      });
      const threads = new THREE.LineSegments(lg, lm);
      threads.renderOrder = -6;
      this.group.add(threads);
    }
  }

  _addFlowDot(curve, speed, offset) {
    const g = new THREE.SphereGeometry(0.045, 10, 8);
    const m = new THREE.MeshBasicMaterial({
      color: PALETTE.stableGlow, transparent: true, opacity: 0.95,
      blending: THREE.AdditiveBlending, depthWrite: false,
    });
    const dot = new THREE.Mesh(g, m);
    this.group.add(dot);
    this._tubeFlow.push({ dot, curve, speed, offset });
  }

  enter(prev) {
    super.enter(prev);
    this.app.renderer.setBloom({ strength: 1.2, radius: 0.85, threshold: 0.15 });

    // Frame all real nodes: tween to a clean three-quarter overview of the bbox.
    const c = new THREE.Vector3();
    this._bbox.getCenter(c);
    const size = new THREE.Vector3();
    this._bbox.getSize(size);
    const span = Math.max(size.x, size.z, 1.5);
    const dist = span * 1.35 + 2.2;
    this.app.renderer.tweenCamera(
      [c.x + dist * 0.18, c.y + dist * 0.62, c.z + dist],
      [c.x, c.y, c.z],
      1.4,
    );

    this.app.setCaption(
      `<b>The network.</b> Ports, gateways and orbits, threaded by free <span class="accent">currents</span>. ` +
      `Pick an origin and destination to compare a brute-force burn against a gravity route.`,
    );
  }

  exit(next) {
    super.exit(next);
    // Leaving the network: clear any drawn route so it doesn't linger in scene.
    this.clearRoute();
  }

  update(dt, t) {
    // Pulse node glows.
    for (const n of this._nodeMeshes) {
      const p = 1 + 0.18 * Math.sin(t * 1.8 + n.phase);
      n.glow.scale.setScalar(n.baseScale * p);
      n.glowMat.opacity = 0.22 + 0.12 * (0.5 + 0.5 * Math.sin(t * 1.8 + n.phase));
    }
    // Animate flow dots along current edges.
    for (const f of this._tubeFlow) {
      f.offset = (f.offset + dt * f.speed) % 1;
      f.curve.getPoint(f.offset, f.dot.position);
    }
    // Animate the route reveal (drawing-in + staggered current).
    if (this._route) this._tickRoute(dt);
  }

  // ---- route money-shot ----------------------------------------------------
  showRoute(key) {
    this.clearRoute();
    const route = this.app.data.routes && this.app.data.routes[key];
    if (!route) return;

    const grp = new THREE.Group();
    this.group.add(grp);
    const state = { group: grp, key };

    // ENGINE: fat bright tube, drawn in over ~1s, starts immediately.
    if (route.engine && route.engine.path && route.engine.path.length > 1) {
      state.engine = this._makeRouteTube(route.engine.path, {
        color: PALETTE.engine, radius: 0.055, segments: 360,
        delay: 0, draw: 1.0, opacity: 0.95,
      });
      grp.add(state.engine.mesh);
    }

    // CURRENT: thin elegant path, staggered ~0.8s later, longer & curvier.
    if (route.current && route.current.path && route.current.path.length > 1) {
      state.current = this._makeRouteTube(route.current.path, {
        color: PALETTE.current, radius: 0.022, segments: 600,
        delay: 0.8, draw: 1.4, opacity: 0.95,
      });
      grp.add(state.current.mesh);
    }

    this._route = state;
  }

  _makeRouteTube(path, opts) {
    const { coords } = this.app;
    const pts = path
      .filter(sanePos)
      .map((p) => new THREE.Vector3().fromArray(coords.toWorld(p)));
    if (pts.length < 2) {
      const m = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial());
      return { mesh: m, total: 0, elapsed: 0, delay: 0, draw: 1 };
    }
    const curve = new THREE.CatmullRomCurve3(pts);
    const geo = new THREE.TubeGeometry(curve, opts.segments, opts.radius, 10, false);
    const total = geo.index ? geo.index.count : geo.attributes.position.count;
    geo.setDrawRange(0, 0); // animate in
    const mat = new THREE.MeshBasicMaterial({
      color: opts.color, transparent: true, opacity: opts.opacity,
      blending: THREE.AdditiveBlending, depthWrite: false,
    });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.renderOrder = 3;
    return { mesh, total, elapsed: 0, delay: opts.delay, draw: opts.draw };
  }

  _tickRoute(dt) {
    for (const part of [this._route.engine, this._route.current]) {
      if (!part || part.total === 0) continue;
      part.elapsed += dt;
      const k = Math.max(0, Math.min((part.elapsed - part.delay) / part.draw, 1));
      // easeOutCubic for a satisfying "drawing in" feel
      const e = 1 - Math.pow(1 - k, 3);
      part.mesh.geometry.setDrawRange(0, Math.floor(part.total * e));
    }
  }

  clearRoute() {
    if (!this._route) return;
    const grp = this._route.group;
    grp.traverse((o) => {
      if (o.geometry) o.geometry.dispose();
      if (o.material) {
        const mats = Array.isArray(o.material) ? o.material : [o.material];
        mats.forEach((m) => m.dispose());
      }
    });
    this.group.remove(grp);
    this._route = null;
  }

  dispose() {
    // NOTE: main.js reuses this instance across systems (dispose + rebuild), so
    // bus subscriptions are intentionally left intact here.
    this.clearRoute();
    this._labels.forEach((sp) => { if (sp.material.map) sp.material.map.dispose(); });
    this._nodeMeshes = [];
    this._tubeFlow = [];
    this._labels = [];
    this._bbox.makeEmpty();
    super.dispose();
  }
}
