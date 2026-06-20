// Control panel — the instrument's physical surface. System selector, the
// hero energy dial (Jacobi C_J), and stage quick-jumps. The energy slider calls
// app.setCj on input, which drives BOTH the gates in 3D and the live C_J number
// in the equation panel — they move together.

const STAGE_LABELS = ['Terrain', 'Gates', 'Currents', 'Ride', 'Network'];
const fmt = (v) => (Number.isFinite(v) ? v.toFixed(4) : '—');

export function createControlPanel(app, el) {
  el.innerHTML = '';

  const title = document.createElement('div');
  title.className = 'panel-title';
  title.textContent = 'Navigation';
  el.appendChild(title);

  // ---- System segmented control ------------------------------------------
  const sysRow = document.createElement('div');
  sysRow.className = 'ctl-row';
  const sysLabel = document.createElement('div');
  sysLabel.className = 'ctl-label';
  sysLabel.innerHTML = '<span>System</span>';
  const sysSeg = document.createElement('div');
  sysSeg.className = 'seg';
  const sysButtons = new Map();
  app.manifest.systems.forEach((s) => {
    const b = document.createElement('button');
    b.textContent = s.label;
    b.addEventListener('click', () => app.bus.emit('request-system', s.id));
    sysSeg.appendChild(b);
    sysButtons.set(s.id, b);
  });
  sysRow.append(sysLabel, sysSeg);
  el.appendChild(sysRow);

  function syncSystem() {
    sysButtons.forEach((b, id) => b.classList.toggle('on', id === app.meta.id));
  }

  // ---- Energy slider (the main dial) -------------------------------------
  const enRow = document.createElement('div');
  enRow.className = 'ctl-row';
  const enLabel = document.createElement('div');
  enLabel.className = 'ctl-label';
  const enVal = document.createElement('span');
  enVal.className = 'val';
  const enName = document.createElement('span');
  enName.innerHTML = 'Jacobi energy&nbsp; C<sub>J</sub>';
  enLabel.append(enName, enVal);

  const slider = document.createElement('input');
  slider.type = 'range';

  enRow.append(enLabel, slider);
  el.appendChild(enRow);

  function syncRange() {
    const { min, max } = app.cjRange;
    slider.min = String(min);
    slider.max = String(max);
    slider.step = String((max - min) / 600);
  }

  // Slider drag -> setCj (drives gates + equation panel together).
  slider.addEventListener('input', () => {
    app.setCj(parseFloat(slider.value));
  });

  // Reflect external cj changes (gate auto-sweep) without feedback loops.
  function syncCj(cj) {
    enVal.textContent = fmt(cj);
    const v = String(cj);
    if (slider.value !== v && parseFloat(slider.value) !== cj) slider.value = v;
  }

  // ---- Stage quick-jump segmented control --------------------------------
  const stRow = document.createElement('div');
  stRow.className = 'ctl-row';
  const stLabel = document.createElement('div');
  stLabel.className = 'ctl-label';
  stLabel.innerHTML = '<span>Stage</span>';
  const stSeg = document.createElement('div');
  stSeg.className = 'seg';
  const stButtons = [];
  STAGE_LABELS.forEach((label, i) => {
    const b = document.createElement('button');
    b.textContent = label;
    b.style.minWidth = '0';
    b.addEventListener('click', () => app.setStage(i));
    stSeg.appendChild(b);
    stButtons.push(b);
  });
  stRow.append(stLabel, stSeg);
  el.appendChild(stRow);

  function syncStage(index) {
    stButtons.forEach((b, i) => b.classList.toggle('on', i === index));
  }

  // ---- init + wire up ----------------------------------------------------
  syncSystem();
  syncRange();
  syncCj(app.state.cj);
  slider.value = String(app.state.cj);
  syncStage(app.stageIndex);

  app.bus.on('cj', syncCj);
  app.bus.on('stage', ({ index }) => syncStage(index));
  app.bus.on('system', () => {
    syncSystem();
    syncRange();
    syncCj(app.state.cj);
    slider.value = String(app.state.cj);
  });
}
