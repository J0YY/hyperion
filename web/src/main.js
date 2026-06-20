// Hyperion bootstrap: load data, build the stage, register the 5 stages and the
// UI panels, run the render loop.

import * as THREE from 'three';
import './style.css';

import { Renderer } from './core/renderer.js';
import { bootstrapData, loadSystem } from './core/data.js';
import { App } from './app.js';

import { TerrainStage } from './stages/terrain.js';
import { GatesStage } from './stages/gates.js';
import { CurrentsStage } from './stages/currents.js';
import { RideStage } from './stages/ride.js';
import { NetworkStage } from './stages/network.js';

import { createStageRail } from './ui/stageRail.js';
import { createControlPanel } from './ui/controlPanel.js';
import { createEquationPanel } from './ui/equationPanel.js';
import { createRouteBar } from './ui/routeBar.js';
import { createCaption } from './ui/caption.js';
import { createResearchTab } from './ui/research.js';
import { createDemoGallery } from './ui/demos.js';

async function main() {
  const canvas = document.getElementById('stage');
  const renderer = new Renderer(canvas);

  const { manifest, meta, system } = await bootstrapData();
  const app = new App({ renderer, manifest, meta, system });

  // Stages, in rail order.
  const stages = [
    new TerrainStage(app),
    new GatesStage(app),
    new CurrentsStage(app),
    new RideStage(app),
    new NetworkStage(app),
  ];
  app.registerStages(stages);

  // UI panels.
  createStageRail(app, document.getElementById('stage-rail'));
  createControlPanel(app, document.getElementById('control-panel'));
  createEquationPanel(app, document.getElementById('equation-panel'));
  createRouteBar(app, document.getElementById('route-bar'));
  createCaption(app, document.getElementById('caption'));
  createResearchTab(app);
  createDemoGallery(app);

  // System switching (control panel emits 'request-system').
  app.bus.on('request-system', async (id) => {
    const m = manifest.systems.find((s) => s.id === id);
    if (!m || m.id === app.meta.id) return;
    const data = await loadSystem(m.file);
    stages.forEach((s) => { s.dispose(); s.group.clear(); s.built = false; });
    app.setSystem(m, data);
    const idx = app.stageIndex;
    app.stageIndex = -1;
    app.setStage(idx < 0 ? 0 : idx);
  });

  // Reveal + start at Terrain.
  document.getElementById('loader')?.classList.add('hidden');
  app.setStage(0);

  // Render loop.
  const clock = new THREE.Clock();
  function frame() {
    const dt = Math.min(clock.getDelta(), 0.05);
    const t = clock.elapsedTime;
    if (app.current) app.current.update(dt, t);
    renderer.render(dt, t);
    requestAnimationFrame(frame);
  }
  frame();

  // Keyboard: arrows / number keys to move between stages.
  window.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowRight') app.setStage(Math.min(app.stageIndex + 1, stages.length - 1));
    else if (e.key === 'ArrowLeft') app.setStage(Math.max(app.stageIndex - 1, 0));
    else if (/^[1-5]$/.test(e.key)) app.setStage(parseInt(e.key, 10) - 1);
  });

  window.__hyperion = app; // debugging handle
}

main().catch((err) => {
  console.error(err);
  const l = document.getElementById('loader');
  if (l) l.querySelector('.loader-text').textContent = 'failed to load: ' + err.message;
});
