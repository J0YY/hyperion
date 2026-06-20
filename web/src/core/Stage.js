// Base class every stage extends. A stage owns one THREE.Group; the app shows
// exactly one stage's group at a time and drives its update() each frame.
//
// Lifecycle:
//   build()        once, lazily on first enter — create geometry, add to .group
//   enter(prev)    show .group, tween the camera, kick animations
//   exit(next)     hide .group, stop animations
//   update(dt, t)  per-frame while active (dt seconds, t total elapsed)
//   dispose()      free GPU resources (optional)
//
// `app` (see app.js) gives you: renderer (scene/camera/controls/tweenCamera/
// setBloom), data (current system JSON), meta, coords, mu, bus, setCaption.

import * as THREE from 'three';

export class Stage {
  static id = 'stage';
  static label = 'Stage';

  constructor(app) {
    this.app = app;
    this.group = new THREE.Group();
    this.group.visible = false;
    app.renderer.scene.add(this.group);
    this.built = false;
    this.active = false;
  }

  ensureBuilt() {
    if (!this.built) { this.build(); this.built = true; }
  }

  build() {}

  enter(prev) {
    this.ensureBuilt();
    this.group.visible = true;
    this.active = true;
  }

  exit(next) {
    this.group.visible = false;
    this.active = false;
  }

  update(dt, t) {}

  dispose() {
    this.group.traverse((o) => {
      if (o.geometry) o.geometry.dispose();
      if (o.material) {
        const mats = Array.isArray(o.material) ? o.material : [o.material];
        mats.forEach((m) => m.dispose());
      }
    });
  }
}
