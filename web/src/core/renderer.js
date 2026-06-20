// The stage: Three.js renderer + camera + post-processing (UnrealBloom + film
// grain). Deep-space void, everything bloom-lit. Exposes a small API the app
// and stages use: scene, camera, controls, render(dt), tweenCamera(), and an
// idle slow auto-rotate.

import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { PALETTE } from './palette.js';

// Subtle film grain + vignette, applied after bloom.
const GrainShader = {
  uniforms: {
    tDiffuse: { value: null },
    amount: { value: 0.045 },
    time: { value: 0 },
    vignette: { value: 0.85 },
  },
  vertexShader: /* glsl */`
    varying vec2 vUv;
    void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }
  `,
  fragmentShader: /* glsl */`
    uniform sampler2D tDiffuse; uniform float amount; uniform float time; uniform float vignette;
    varying vec2 vUv;
    float rand(vec2 co){ return fract(sin(dot(co.xy, vec2(12.9898,78.233))) * 43758.5453); }
    void main() {
      vec4 c = texture2D(tDiffuse, vUv);
      float g = rand(vUv + fract(time)) - 0.5;
      c.rgb += g * amount;
      vec2 d = vUv - 0.5;
      float v = smoothstep(0.85, vignette * 0.35, dot(d, d) * 2.0);
      c.rgb *= mix(0.72, 1.0, v);
      gl_FragColor = c;
    }
  `,
};

export class Renderer {
  constructor(canvas) {
    this.canvas = canvas;
    this.renderer = new THREE.WebGLRenderer({
      canvas, antialias: true, powerPreference: 'high-performance',
    });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    this.renderer.setSize(window.innerWidth, window.innerHeight);
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.05;

    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(PALETTE.void0);
    this.scene.fog = new THREE.FogExp2(PALETTE.void0, 0.018);

    this.camera = new THREE.PerspectiveCamera(
      48, window.innerWidth / window.innerHeight, 0.05, 2000);
    this.camera.position.set(0, 7.5, 11);

    this.controls = new OrbitControls(this.camera, canvas);
    this.controls.enableDamping = true;
    this.controls.dampingFactor = 0.06;
    this.controls.rotateSpeed = 0.6;
    this.controls.minDistance = 1.5;
    this.controls.maxDistance = 80;

    // Lighting — mostly emissive materials, but a soft ambient + key fill.
    this.scene.add(new THREE.AmbientLight(0x4060a0, 0.35));
    const key = new THREE.PointLight(0xbcd6ff, 0.5, 0, 2);
    key.position.set(6, 12, 8);
    this.scene.add(key);

    // Starfield backdrop.
    this.scene.add(this._starfield());

    this._setupPost();

    // Idle auto-rotate: kicks in after no interaction.
    this.idle = true;
    this.idleTimer = 0;
    this.controls.addEventListener('start', () => { this.idle = false; this.idleTimer = 0; });
    this.controls.addEventListener('end', () => { this.idleTimer = 0; });

    this._tween = null;
    window.addEventListener('resize', () => this._onResize());
  }

  _starfield() {
    const N = 2600;
    const pos = new Float32Array(N * 3);
    const col = new Float32Array(N * 3);
    for (let i = 0; i < N; i++) {
      const r = 120 + Math.random() * 600;
      const th = Math.random() * Math.PI * 2;
      const ph = Math.acos(2 * Math.random() - 1);
      pos[i * 3] = r * Math.sin(ph) * Math.cos(th);
      pos[i * 3 + 1] = r * Math.sin(ph) * Math.sin(th);
      pos[i * 3 + 2] = r * Math.cos(ph);
      const t = 0.5 + Math.random() * 0.5;
      col[i * 3] = t * 0.8; col[i * 3 + 1] = t * 0.9; col[i * 3 + 2] = t;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    const m = new THREE.PointsMaterial({ size: 1.1, sizeAttenuation: true, vertexColors: true, transparent: true, opacity: 0.85 });
    const pts = new THREE.Points(g, m);
    pts.renderOrder = -10;
    return pts;
  }

  _setupPost() {
    this.composer = new EffectComposer(this.renderer);
    this.composer.addPass(new RenderPass(this.scene, this.camera));

    this.bloom = new UnrealBloomPass(
      new THREE.Vector2(window.innerWidth, window.innerHeight),
      1.15,   // strength
      0.85,   // radius
      0.18,   // threshold
    );
    this.composer.addPass(this.bloom);

    this.grain = new ShaderPass(GrainShader);
    this.composer.addPass(this.grain);

    this.composer.addPass(new OutputPass());
  }

  setBloom({ strength, radius, threshold }) {
    if (strength != null) this.bloom.strength = strength;
    if (radius != null) this.bloom.radius = radius;
    if (threshold != null) this.bloom.threshold = threshold;
  }

  // Smoothly fly the camera to a new position + target over `dur` seconds.
  tweenCamera(position, target, dur = 1.6) {
    this.idle = false;
    this.idleTimer = -2.0; // suppress auto-rotate briefly after a tween
    this._tween = {
      t: 0, dur,
      fromPos: this.camera.position.clone(),
      toPos: new THREE.Vector3().fromArray(position),
      fromTgt: this.controls.target.clone(),
      toTgt: new THREE.Vector3().fromArray(target),
    };
  }

  _onResize() {
    const w = window.innerWidth, h = window.innerHeight;
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(w, h);
    this.composer.setSize(w, h);
    this.bloom.setSize(w, h);
  }

  render(dt, elapsed) {
    // Camera tween
    if (this._tween) {
      const tw = this._tween;
      tw.t += dt;
      const k = Math.min(tw.t / tw.dur, 1);
      const e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2; // easeInOutQuad
      this.camera.position.lerpVectors(tw.fromPos, tw.toPos, e);
      this.controls.target.lerpVectors(tw.fromTgt, tw.toTgt, e);
      if (k >= 1) this._tween = null;
    }

    // Idle auto-rotate
    this.idleTimer += dt;
    if (!this._tween && this.idleTimer > 3.0) {
      this.controls.autoRotate = true;
      this.controls.autoRotateSpeed = 0.35;
    } else {
      this.controls.autoRotate = false;
    }

    this.controls.update();
    this.grain.uniforms.time.value = elapsed;
    this.composer.render();
  }
}
