import * as THREE from 'three';
import { Stage } from '../core/Stage.js';
import { PALETTE } from '../core/palette.js';
import { omega } from '../core/mathField.js';

// Stage 1 — "the terrain of space".
// A glowing height-field of the CR3BP effective potential: two deep funnels at
// the primaries, a raised centrifugal rim, three saddle passes at L1/L2/L3.
// The goal is wordless: you SEE that gravity carves roads.

const LAGRANGE = ['L1', 'L2', 'L3', 'L4', 'L5'];
const PASSES = new Set(['L1', 'L2', 'L3']);

export class TerrainStage extends Stage {
  static id = 'terrain';
  static label = 'Terrain';

  build() {
    const { data, coords, mu, meta } = this.app;
    const pot = data.potential;
    const { xRange, yRange, nx, ny, z, floor } = pot;

    // --- height range, for the color gradient -----------------------------
    let hMin = Infinity, hMax = -Infinity;
    for (let j = 0; j < ny; j++) {
      const row = z[j];
      for (let i = 0; i < nx; i++) {
        const v = row[i];
        if (v < hMin) hMin = v;
        if (v > hMax) hMax = v;
      }
    }
    this._hMin = hMin;
    this._hMax = hMax;

    // --- height-field mesh -------------------------------------------------
    // PlaneGeometry is laid out in its own XY; we remap each vertex onto the
    // terrain (worldX, worldY=height, worldZ). Vertices march x-fastest, with
    // the first row at +halfHeight (top), matching z[0] = yRange[0].
    const geo = new THREE.PlaneGeometry(1, 1, nx - 1, ny - 1);
    const pos = geo.attributes.position;
    const colors = new Float32Array(pos.count * 3);

    const cWellDeep = new THREE.Color(PALETTE.wellDeep);
    const cWellMid = new THREE.Color(PALETTE.wellMid);
    const cRidge = new THREE.Color(PALETTE.ridge);
    const cPass = new THREE.Color(PALETTE.pass);
    const tmp = new THREE.Color();

    let k = 0;
    for (let j = 0; j < ny; j++) {
      const y = yRange[0] + ((yRange[1] - yRange[0]) * j) / (ny - 1);
      const row = z[j];
      for (let i = 0; i < nx; i++) {
        const x = xRange[0] + ((xRange[1] - xRange[0]) * i) / (nx - 1);
        const H = row[i];
        const [wx, wz] = coords.terrainXZ(x, y);
        const wy = coords.terrainY(H);
        pos.setXYZ(k, wx, wy, wz);

        // normalized height 0 (deep well) .. 1 (high rim)
        const t = (H - hMin) / (hMax - hMin || 1);
        // Three-stop emissive gradient: indigo well -> blue ridge -> cyan pass.
        if (t < 0.55) {
          tmp.copy(cWellDeep).lerp(cWellMid, t / 0.55);
        } else if (t < 0.82) {
          tmp.copy(cWellMid).lerp(cRidge, (t - 0.55) / 0.27);
        } else {
          tmp.copy(cRidge).lerp(cPass, (t - 0.82) / 0.18);
        }
        // Darkening curve so the broad mid-level surface stays deep and only the
        // high ground (ridge / passes) actually glows — otherwise bloom turns
        // the whole sheet white. Wells -> near-black, peaks -> full color.
        const glow = 0.10 + 0.90 * Math.pow(t, 2.6);
        colors[k * 3] = tmp.r * glow;
        colors[k * 3 + 1] = tmp.g * glow;
        colors[k * 3 + 2] = tmp.b * glow;
        k++;
      }
    }
    geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    geo.computeVertexNormals();

    const mat = new THREE.MeshStandardMaterial({
      vertexColors: true,
      emissive: 0xffffff,
      emissiveIntensity: 0.5,
      roughness: 0.55,
      metalness: 0.0,
      side: THREE.DoubleSide,
    });
    // MeshStandardMaterial has no per-vertex emissive. Drive emissive from the
    // vertex colors via onBeforeCompile so the surface glows by height.
    mat.onBeforeCompile = (shader) => {
      shader.fragmentShader = shader.fragmentShader.replace(
        '#include <emissivemap_fragment>',
        '#include <emissivemap_fragment>\n  totalEmissiveRadiance *= vColor.rgb;',
      );
    };

    const surface = new THREE.Mesh(geo, mat);
    surface.renderOrder = 0;
    this.group.add(surface);
    this._surface = surface;

    // --- additive wireframe contour overlay --------------------------------
    const wireGeo = new THREE.WireframeGeometry(geo);
    const wireMat = new THREE.LineBasicMaterial({
      color: PALETTE.pass,
      transparent: true,
      opacity: 0.15,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    const wire = new THREE.LineSegments(wireGeo, wireMat);
    wire.renderOrder = 1;
    this.group.add(wire);
    this._wire = wire;

    // --- the two primaries -------------------------------------------------
    const isSun = (meta.primary || '').toLowerCase().includes('sun')
      || (meta.id || '').includes('sun');
    const bigColor = isSun ? PALETTE.sun : PALETTE.earth;
    const smallId = (meta.secondary || meta.id || '').toLowerCase();
    const smallColor = smallId.includes('moon') ? PALETTE.moon : PALETTE.earth;

    this._addPrimary(-mu, 0, 0.30, bigColor, true);
    this._addPrimary(1 - mu, 0, 0.18, smallColor, false);

    // --- Lagrange markers --------------------------------------------------
    this._markers = [];
    const lagrange = data.lagrange;
    for (const name of LAGRANGE) {
      const node = lagrange[name];
      if (!node) continue;
      const [lx, ly] = node.pos;
      const H = Math.max(-omega(lx, ly, 0, mu), -floor);
      const [wx, wz] = coords.terrainXZ(lx, ly);
      const wy = coords.terrainY(H);
      const isPass = PASSES.has(name);
      const r = isPass ? 0.085 : 0.065;
      const color = isPass ? PALETTE.lagrangePass : PALETTE.lagrange;

      const mk = new THREE.Mesh(
        new THREE.SphereGeometry(r, 20, 20),
        new THREE.MeshStandardMaterial({
          color,
          emissive: color,
          emissiveIntensity: isPass ? 2.4 : 1.6,
          roughness: 0.3,
        }),
      );
      mk.position.set(wx, wy + r * 0.6, wz);
      mk.renderOrder = 2;
      mk.userData = { isPass, base: isPass ? 2.4 : 1.6, baseScale: 1, phase: Math.random() * Math.PI * 2 };
      this.group.add(mk);
      this._markers.push(mk);

      // soft halo sprite for the passes — reads as a glowing gateway
      if (isPass) {
        const halo = new THREE.Sprite(new THREE.SpriteMaterial({
          map: glowTexture(),
          color,
          transparent: true,
          blending: THREE.AdditiveBlending,
          depthWrite: false,
          opacity: 0.6,
        }));
        halo.scale.setScalar(0.55);
        halo.position.copy(mk.position);
        halo.renderOrder = 1;
        mk.userData.halo = halo;
        this.group.add(halo);
      }
    }
  }

  // A glowing sphere sitting at the bottom of a funnel, with a point light and
  // an additive halo sprite so it blooms.
  _addPrimary(cx, cy, radius, color, big) {
    const { coords, mu, data } = this.app;
    const floor = data.potential.floor;
    // Funnel floor height at this primary (clamped to -floor by transform).
    const Hfloor = Math.max(-omega(cx, cy, 0, mu), -floor);
    const [wx, wz] = coords.terrainXZ(cx, cy);
    const wy = coords.terrainY(Hfloor) + radius * 0.7;

    const body = new THREE.Mesh(
      new THREE.SphereGeometry(radius, 32, 32),
      new THREE.MeshStandardMaterial({
        color,
        emissive: color,
        emissiveIntensity: big ? 1.8 : 1.3,
        roughness: 0.4,
        metalness: 0.0,
      }),
    );
    body.position.set(wx, wy, wz);
    body.renderOrder = 2;
    this.group.add(body);

    const light = new THREE.PointLight(color, big ? 3.0 : 1.6, big ? 14 : 8, 2.0);
    light.position.set(wx, wy + radius, wz);
    this.group.add(light);

    const halo = new THREE.Sprite(new THREE.SpriteMaterial({
      map: glowTexture(),
      color,
      transparent: true,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      opacity: big ? 0.55 : 0.45,
    }));
    halo.scale.setScalar(radius * (big ? 3.6 : 3.2));
    halo.position.set(wx, wy, wz);
    halo.renderOrder = 1;
    this.group.add(halo);
  }

  enter(prev) {
    super.enter(prev);
    const { coords, renderer } = this.app;
    const cx = coords.worldX(0.5);
    // Oblique low angle so the funnels read in 3D relief; the terrain sits
    // around world Y -2..-6, so we look down and across it.
    renderer.tweenCamera([cx - 2.5, 4.0, 10.5], [cx - 1.5, -3.4, 0], 1.8);
    // Gentle bloom for this stage — the terrain is a broad sheet and full bloom
    // washes it out. Only the bright passes / contours should glow.
    renderer.setBloom({ strength: 0.55, radius: 0.7, threshold: 0.4 });
    this.app.setCaption(
      'The terrain of space. Gravity and rotation carve deep wells around each '
      + 'body and raise a rim between them — and the saddle <b>passes</b> at '
      + 'L1, L2, L3 are the low gateways from one world to the next.',
    );
  }

  update(dt, t) {
    if (!this._markers) return;
    for (const mk of this._markers) {
      const u = mk.userData;
      const pulse = 0.5 + 0.5 * Math.sin(t * (u.isPass ? 2.4 : 1.6) + u.phase);
      mk.material.emissiveIntensity = u.base * (0.7 + 0.6 * pulse);
      const s = 1 + 0.12 * pulse;
      mk.scale.setScalar(s);
      if (u.halo) u.halo.material.opacity = 0.35 + 0.4 * pulse;
    }
    // very slow contour shimmer
    if (this._wire) this._wire.material.opacity = 0.05 + 0.025 * (0.5 + 0.5 * Math.sin(t * 0.6));
  }
}

// --- shared soft radial glow texture (one per module) --------------------
let _glowTex = null;
export function glowTexture() {
  if (_glowTex) return _glowTex;
  const size = 128;
  const c = document.createElement('canvas');
  c.width = c.height = size;
  const ctx = c.getContext('2d');
  const g = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  g.addColorStop(0.0, 'rgba(255,255,255,1)');
  g.addColorStop(0.25, 'rgba(255,255,255,0.55)');
  g.addColorStop(0.6, 'rgba(255,255,255,0.12)');
  g.addColorStop(1.0, 'rgba(255,255,255,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, size, size);
  _glowTex = new THREE.CanvasTexture(c);
  _glowTex.colorSpace = THREE.SRGBColorSpace;
  return _glowTex;
}
