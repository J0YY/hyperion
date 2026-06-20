// STUB — to be implemented by agent.
const STAGES = [['Terrain','1'],['Gates','2'],['Currents','3'],['Ride','4'],['Network','5']];
export function createStageRail(app, el) {
  el.innerHTML = '';
  STAGES.forEach(([label, num], i) => {
    const item = document.createElement('div');
    item.className = 'rail-item';
    item.innerHTML = `<span class="rail-num">${num}</span><span class="dot"></span><span class="rail-label">${label}</span>`;
    item.onclick = () => app.setStage(i);
    el.appendChild(item);
  });
  app.bus.on('stage', ({ index }) => {
    [...el.children].forEach((c, i) => c.classList.toggle('active', i === index));
  });
}
