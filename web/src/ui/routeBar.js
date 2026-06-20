// Route bar (bottom-center, #route-bar .glass) — the "money-shot" control.
//
// Origin / Destination selects (seeded from data.routes keys), a glowing
// "Find Route" button. On Find it asks the NetworkStage to draw both paths
// (route:find), then reveals the comparison readout in the bar and a big
// headline above it — engine first, current snaps in ~0.9s later. The bar only
// appears on the Network stage; leaving the stage (or switching systems) clears
// the route and hides the headline.

const fmtDv = (n) => `${Math.round(n)} m/s`;
const fmtTof = (n) => {
  // tof comes in days; show whole days, or rounded when long.
  if (n >= 10) return `${Math.round(n)} d`;
  return `${Math.round(n * 10) / 10} d`;
};

export function createRouteBar(app, el) {
  // ---- derive routes + nice labels ----------------------------------------
  const routes = app.data.routes || {};
  const routeKeys = Object.keys(routes);

  // node id -> human label, from the graph.
  const labelById = new Map();
  for (const n of (app.data.graph && app.data.graph.nodes) || []) {
    labelById.set(n.id, n.label || n.id);
  }
  const nice = (id) => labelById.get(id) || id;

  // Parse "LEO->LLO" into { key, from, to }. Build the option set.
  const parsed = routeKeys.map((key) => {
    const [from, to] = key.split('->');
    return { key, from, to };
  });
  // Default to the first (and for the demo, only) route key.
  const defaultRoute = parsed[0] || { key: 'LEO->LLO', from: 'LEO', to: 'LLO' };

  // Distinct origins / destinations (preserve order of appearance).
  const origins = [...new Set(parsed.map((p) => p.from))];
  const dests = [...new Set(parsed.map((p) => p.to))];

  // ---- DOM ----------------------------------------------------------------
  el.innerHTML = '';

  const mkSel = (labelText, ids, selected) => {
    const wrap = document.createElement('div');
    wrap.className = 'route-sel';
    const label = document.createElement('label');
    label.textContent = labelText;
    const select = document.createElement('select');
    for (const id of ids) {
      const opt = document.createElement('option');
      opt.value = id;
      opt.textContent = nice(id);
      if (id === selected) opt.selected = true;
      select.appendChild(opt);
    }
    wrap.append(label, select);
    return { wrap, select };
  };

  const origin = mkSel('Origin', origins, defaultRoute.from);
  const arrow = document.createElement('span');
  arrow.className = 'route-arrow';
  arrow.textContent = '→';
  const dest = mkSel('Destination', dests, defaultRoute.to);

  const go = document.createElement('button');
  go.className = 'route-go';
  go.textContent = 'Find Route';

  const readout = document.createElement('div');
  readout.className = 'route-readout';

  el.append(origin.wrap, arrow, dest.wrap, go, readout);

  // ---- headline (lives above the bar; styled by .route-headline CSS) -------
  let headline = document.querySelector('.route-headline');
  if (!headline) {
    headline = document.createElement('div');
    headline.className = 'route-headline';
    headline.innerHTML =
      '<div class="big"></div><div class="sub"></div>';
    (document.getElementById('app') || document.body).appendChild(headline);
  }
  const bigEl = headline.querySelector('.big');
  const subEl = headline.querySelector('.sub');

  // ---- reveal timing handles (so we can cancel a stale staggered reveal) ---
  let revealTimer = null;
  const cancelReveal = () => { if (revealTimer) { clearTimeout(revealTimer); revealTimer = null; } };

  function clearAll() {
    cancelReveal();
    readout.innerHTML = '';
    headline.classList.remove('show');
    app.bus.emit('route:clear', {});
  }

  function pickKey() {
    const liveRoutes = app.data.routes || {};
    // Prefer an exact origin->dest match; fall back to the first route key.
    const k = `${origin.select.value}->${dest.select.value}`;
    if (liveRoutes[k]) return k;
    return Object.keys(liveRoutes)[0] || defaultRoute.key;
  }

  function findRoute() {
    cancelReveal();
    const key = pickKey();
    const r = (app.data.routes || {})[key];
    if (!r) return;

    // Ask the NetworkStage to draw both paths.
    app.bus.emit('route:find', { key });

    // Engine readout appears first.
    const eng = r.engine || {};
    const cur = r.current || {};
    readout.innerHTML =
      `<span class="engine">ENGINE ${fmtDv(eng.dv || 0)} · ${fmtTof(eng.tof || 0)}</span>`;

    // Current readout + headline snap in ~0.9s later (matches the path stagger).
    revealTimer = setTimeout(() => {
      const cruise = cur.cruiseDv != null
        ? ` · cruise ~${Math.round(cur.cruiseDv)}`
        : '';
      readout.innerHTML =
        `<span class="engine">ENGINE ${fmtDv(eng.dv || 0)} · ${fmtTof(eng.tof || 0)}</span>` +
        `<span class="current">CURRENT ${fmtDv(cur.dv || 0)} · ${fmtTof(cur.tof || 0)}${cruise}</span>`;

      const saved = cur.fuelSavedPct != null ? cur.fuelSavedPct : 0;
      const cruiseTxt = cur.cruiseDv != null && cur.cruiseDv < 1
        ? '~0'
        : `${Math.round(cur.cruiseDv || 0)} m/s`;
      bigEl.innerHTML =
        `Cruise fuel: <span class="saved">${cruiseTxt}</span>. Same destination.`;
      subEl.innerHTML =
        `You traded weeks of time for a near-empty tank — ` +
        `<span class="saved">${saved}%</span> less fuel.`;
      headline.classList.add('show');
      revealTimer = null;
    }, 900);
  }

  go.addEventListener('click', findRoute);
  // Re-running on selection change keeps the readout in sync if expanded later.
  origin.select.addEventListener('change', clearAll);
  dest.select.addEventListener('change', clearAll);

  // ---- visibility + lifecycle ---------------------------------------------
  let onNetwork = false;
  app.bus.on('stage', ({ id }) => {
    const isNet = id === 'network';
    el.classList.toggle('show', isNet);
    // Leaving the network stage clears the comparison.
    if (onNetwork && !isNet) clearAll();
    onNetwork = isNet;
  });

  // System change: rebuild the selects from the new data and clear everything.
  app.bus.on('system', () => {
    clearAll();
    // Re-seed labels + selects from the new system.
    labelById.clear();
    for (const n of (app.data.graph && app.data.graph.nodes) || []) {
      labelById.set(n.id, n.label || n.id);
    }
    const rk = Object.keys(app.data.routes || {});
    const ps = rk.map((key) => {
      const [from, to] = key.split('->');
      return { from, to };
    });
    const defFrom = ps[0] ? ps[0].from : '';
    const defTo = ps[0] ? ps[0].to : '';
    const reseed = (select, ids, selected) => {
      select.innerHTML = '';
      for (const id of ids) {
        const opt = document.createElement('option');
        opt.value = id;
        opt.textContent = nice(id);
        if (id === selected) opt.selected = true;
        select.appendChild(opt);
      }
    };
    reseed(origin.select, [...new Set(ps.map((p) => p.from))], defFrom);
    reseed(dest.select, [...new Set(ps.map((p) => p.to))], defTo);
  });
}
