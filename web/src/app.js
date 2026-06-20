// App context: shared state, event bus, and the stage manager. Created once in
// main.js and passed to every stage and UI panel. Keeps the pieces decoupled —
// the control panel emits, the equation panel and stages listen.

import { makeCoords } from './core/coords.js';
import { jacobiRange } from './core/mathField.js';

class Bus {
  constructor() { this.map = new Map(); }
  on(evt, cb) {
    if (!this.map.has(evt)) this.map.set(evt, new Set());
    this.map.get(evt).add(cb);
    return () => this.map.get(evt).delete(cb);
  }
  emit(evt, payload) {
    const s = this.map.get(evt);
    if (s) s.forEach((cb) => cb(payload));
  }
}

export class App {
  constructor({ renderer, manifest, meta, system }) {
    this.renderer = renderer;
    this.manifest = manifest;
    this.bus = new Bus();

    this.stages = [];           // ordered Stage instances
    this.stageIndex = -1;
    this.current = null;

    this.setSystem(meta, system);
  }

  setSystem(meta, system) {
    this.meta = meta;
    this.data = system;
    this.mu = system.mu;
    this.coords = makeCoords(system.id);
    this.cjRange = jacobiRange(system.lagrange);
    // Default slider energy: just below C(L1) so the first gate is about to open.
    this.state = { cj: this.cjRange.cL1 - 0.005 };
    this.bus.emit('system', { meta, system });
  }

  registerStages(stageInstances) {
    this.stages = stageInstances;
  }

  setStage(index) {
    if (index < 0 || index >= this.stages.length || index === this.stageIndex) return;
    const prev = this.current;
    const next = this.stages[index];
    if (prev) prev.exit(next);
    next.enter(prev);
    this.current = next;
    this.stageIndex = index;
    this.bus.emit('stage', { index, stage: next, id: next.constructor.id });
  }

  setCaption(html) {
    this.bus.emit('caption', html);
  }

  // Live Jacobi value (drives gates + equation panel together).
  setCj(cj) {
    this.state.cj = cj;
    this.bus.emit('cj', cj);
  }
}
