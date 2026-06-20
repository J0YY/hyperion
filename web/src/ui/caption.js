// Narration caption: one legible line per stage, bottom-center. Listens for
// 'caption' (free text from a stage) and falls back to a per-stage default.

const DEFAULTS = {
  terrain: 'This is the <b>terrain of space</b> — gravity’s effective potential. Two funnels are the worlds; the rim is the centrifugal hill. The low passes between them are the <span class="accent">Lagrange gateways</span>.',
  gates: 'One number — the <span class="accent">Jacobi constant</span> — sets which gates are open. Lower the energy and necks unlock at <b>L1</b>, then <b>L2</b>, then <b>L3</b>.',
  currents: 'Out of each gateway orbit twist two <b>currents</b>: a <span style="color:var(--stable)">stable tube</span> that funnels you in for free, and an <span style="color:var(--unstable)">unstable tube</span> that flings you out. These are the roads.',
  ride: 'A spacecraft released onto the stable tube coasts <b>engines cold</b> — through the gateway and out toward the next world. No fuel. Just the way.',
  network: 'Where one current meets another, you transfer for almost nothing. Chain them and you get a <span class="accent">map of free roads</span> — here a handful; at full compute, the whole solar system.',
};

export function createCaption(app, el) {
  let custom = null;
  app.bus.on('caption', (html) => { custom = html; el.innerHTML = html || ''; });
  app.bus.on('stage', ({ id }) => {
    custom = null;
    el.style.opacity = '0';
    setTimeout(() => {
      el.innerHTML = DEFAULTS[id] || '';
      el.style.opacity = '1';
    }, 260);
  });
}
