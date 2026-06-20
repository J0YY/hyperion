// Demos gallery (self-contained) — a small set of preset, clickable "play" demos
// for the Hyperion main page. Each demo drives the 3D scene to a specific
// route/current and pops a glass stats card listing the real computed variables
// (Δv, travel time, Jacobi energy, fuel saved), a "why this route is good" line,
// and an unmissable "⚡ why near-infinite compute is what makes this possible"
// callout — the thesis of the piece.
//
// Integrator adds two lines to main.js:
//   import { createDemoGallery } from './ui/demos.js';
//   createDemoGallery(app);
//
// Bus events relied on (confirmed against the stages):
//   'route:find' {key}      -> NetworkStage.showRoute   (network.js:42)
//   'route:clear'           -> NetworkStage.clearRoute  (network.js:43)
//   'currents:show' mode    -> CurrentsStage emphasis    (currents.js:40)
//   'request-system' id     -> async system switch        (main.js:48)
// Stage indices (main.js order): 0 terrain, 1 gates, 2 currents, 3 ride, 4 network.

import './demos.css';

// Earth–Moon characteristic velocity (km/s) for converting nondimensional Δv to
// physical units. v* = sqrt(G(m1+m2)/L) ≈ 1.023 km/s for Earth–Moon.
const VSTAR_EM_MS = 1023; // m/s per nondimensional velocity unit (Earth–Moon)

const STAGE = { TERRAIN: 0, GATES: 1, CURRENTS: 2, RIDE: 3, NETWORK: 4 };
const SWITCH_DELAY_MS = 650; // scene rebuilds asynchronously after request-system

// ---- formatters -----------------------------------------------------------
const fmtDv = (n) => (Number.isFinite(n) ? `${Math.round(n)} m/s` : null);
const fmtDays = (n) => (Number.isFinite(n) ? `${(Math.round(n * 10) / 10).toFixed(1)} d` : null);
const fmtMu = (n) => {
  if (!Number.isFinite(n)) return null;
  const exp = Math.floor(Math.log10(n));
  const mant = n / Math.pow(10, exp);
  return `${(Math.round(mant * 100) / 100)} × 10${supExp(exp)}`;
};
const fmtLambda = (n) => (Number.isFinite(n) ? `λ ≈ ${Math.round(n)}` : null);
const supExp = (e) => {
  const map = { '-': '⁻', 0: '⁰', 1: '¹', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹' };
  return String(e).split('').map((c) => map[c] ?? c).join('');
};

export function createDemoGallery(app) {
  const offs = [];        // bus unsubscribers for cleanup
  let switchTimer = null; // pending system-switch drive

  // ===========================================================================
  // DOM
  // ===========================================================================
  const trigger = document.createElement('button');
  trigger.className = 'demos-trigger';
  trigger.id = 'demos-trigger';
  trigger.innerHTML = `<span class="demos-glyph">▶</span><span>Demos</span>`;

  const panel = document.createElement('div');
  panel.className = 'demos-panel';
  panel.id = 'demos-panel';
  panel.innerHTML = `<div class="demos-panel-title">Preset flythroughs</div>`;
  const list = document.createElement('div');
  list.className = 'demos-list';
  panel.appendChild(list);

  const card = document.createElement('div');
  card.className = 'demos-card';
  card.id = 'demos-card';

  const host = document.getElementById('app') || document.body;
  host.append(trigger, panel, card);

  // ===========================================================================
  // demo definitions — actions read REAL data at click-time (re-read after switch)
  // ===========================================================================
  const demos = [
    {
      id: 'em-current',
      title: 'Earth → Moon, on the current',
      teaser: 'Pay the lunar capture with gravity, not fuel.',
      run: () => driveEarthMoonRoute(),
    },
    {
      id: 'free-transfer',
      title: 'The free transfer: L1 ⇄ L2',
      teaser: 'Cross between gateways for almost nothing.',
      run: () => driveFreeTransfer(),
    },
    {
      id: 'sun-earth',
      title: 'Sun–Earth gateway',
      teaser: 'The same machinery, scaled to the whole system.',
      run: () => driveSunEarth(),
    },
  ];

  for (const d of demos) {
    const item = document.createElement('div');
    item.className = 'demo-item';
    item.innerHTML =
      `<div class="demo-item-text">` +
      `<div class="demo-item-title">${d.title}</div>` +
      `<div class="demo-item-teaser">${d.teaser}</div></div>`;
    const play = document.createElement('button');
    play.className = 'demo-play';
    play.innerHTML = `<span>▶</span><span>Play</span>`;
    play.addEventListener('click', () => { closePanel(); d.run(); });
    item.appendChild(play);
    list.appendChild(item);
  }

  // ===========================================================================
  // panel + card open/close
  // ===========================================================================
  function openPanel() { panel.classList.add('show'); trigger.classList.add('is-open'); }
  function closePanel() { panel.classList.remove('show'); trigger.classList.remove('is-open'); }
  function togglePanel() { panel.classList.contains('show') ? closePanel() : openPanel(); }

  trigger.addEventListener('click', togglePanel);

  function stopDemo() {
    if (switchTimer) { clearTimeout(switchTimer); switchTimer = null; }
    app.bus.emit('route:clear', {});
    card.classList.remove('show');
  }

  // Render the stats card. `spec`:
  //   { title, sys, rows:[{label,value,tone}], why (html), compute (html) }
  function showCard(spec) {
    const rows = (spec.rows || [])
      .filter((r) => r && r.value != null)
      .map((r) => {
        const tone = r.tone ? ` is-${r.tone}` : '';
        if (r.divider) return `<div class="demos-divider"></div>`;
        return (
          `<div class="demos-row-label">${r.label}</div>` +
          `<div class="demos-row-val${tone}">${r.value}</div>`
        );
      })
      .join('');

    card.innerHTML =
      `<div class="demos-card-head">` +
        `<div><div class="demos-card-title">${spec.title}</div>` +
        `<div class="demos-card-sys">${spec.sys}</div></div>` +
        `<button class="demos-card-close" aria-label="Close">×</button>` +
      `</div>` +
      `<div class="demos-grid">${rows}</div>` +
      `<div class="demos-why">${spec.why}</div>` +
      `<div class="demos-compute"><span class="bolt">⚡</span>` +
        `<span class="lede">Why near-infinite compute</span>${spec.compute}</div>` +
      `<button class="demos-card-stop">Stop · Clear</button>`;

    card.querySelector('.demos-card-close').addEventListener('click', stopDemo);
    card.querySelector('.demos-card-stop').addEventListener('click', stopDemo);

    // animate in (force reflow so the transition always plays)
    card.classList.remove('show');
    void card.offsetWidth;
    card.classList.add('show');
  }

  // ===========================================================================
  // demo 1 — Earth → Moon, on the current  (Earth–Moon · Network stage)
  // ===========================================================================
  function driveEarthMoonRoute() {
    const go = () => {
      app.setStage(STAGE.NETWORK);
      app.bus.emit('route:find', { key: 'LEO->LLO' });
      // Clean three-quarter overview (NetworkStage frames on enter; we nudge in).
      try { app.renderer.tweenCamera([1.6, 4.4, 6.6], [0.4, 0, 0], 1.6); } catch (e) {}

      const data = app.data;
      const r = (data.routes && data.routes['LEO->LLO']) || {};
      const eng = r.engine || {};
      const cur = r.current || {};
      const cruise = cur.cruiseDv != null && cur.cruiseDv < 1 ? '~0 m/s' : fmtDv(cur.cruiseDv);

      showCard({
        title: 'Earth → Moon, on the current',
        sys: `${app.meta.label} · gravity route vs engine burn`,
        rows: [
          { label: 'Engine Δv', value: fmtDv(eng.dv), tone: 'engine' },
          { label: 'Engine travel time', value: fmtDays(eng.tof), tone: 'engine' },
          { divider: true, value: '-' },
          { label: 'Current Δv', value: fmtDv(cur.dv), tone: 'current' },
          { label: 'Current travel time', value: fmtDays(cur.tof), tone: 'current' },
          { label: 'Cruise Δv', value: cruise, tone: 'current' },
          { divider: true, value: '-' },
          { label: 'Fuel saved', value: cur.fuelSavedPct != null ? `${cur.fuelSavedPct}%` : null, tone: 'accent' },
        ],
        why:
          `<b>Why this route is good.</b> The lunar-capture burn is paid by ` +
          `gravity instead of fuel — you trade weeks of time for a near-empty tank.`,
        compute:
          `Finding this single low-energy capture took mission designers months ` +
          `by hand; charting every such capture for every destination is what ` +
          `free compute unlocks.`,
      });
    };
    ensureSystem('earth-moon', go);
  }

  // ===========================================================================
  // demo 2 — The free transfer: L1 ⇄ L2  (Earth–Moon · Currents stage)
  // ===========================================================================
  function driveFreeTransfer() {
    const go = () => {
      app.setStage(STAGE.CURRENTS);
      app.bus.emit('currents:show', 'both');

      const data = app.data;
      const match = (data.poincare && data.poincare.match) || {};
      const lam = data.manifolds && data.manifolds.L1 && data.manifolds.L1.lambdaUnstable;
      const dvND = match.dv;
      const dvMs = Number.isFinite(dvND) ? dvND * VSTAR_EM_MS : null;

      showCard({
        title: 'The free transfer: L1 ⇄ L2',
        sys: `${app.meta.label} · heteroclinic connection`,
        rows: [
          { label: 'Connection Δv (nondim.)', value: Number.isFinite(dvND) ? dvND.toFixed(4) : null, tone: 'current' },
          { label: 'Connection Δv', value: dvMs != null ? `≈ ${Math.round(dvMs)} m/s` : null, tone: 'current' },
          { label: 'Section mismatch', value: Number.isFinite(match.dist) ? match.dist.toExponential(2) : null, tone: 'accent' },
          { divider: true, value: '-' },
          { label: 'L1 manifold stretch', value: fmtLambda(lam), tone: 'warm' },
        ],
        why:
          `<b>Why this route is good.</b> Where the unstable tube of the L1 orbit ` +
          `meets the stable tube of the L2 orbit, you cross between gateways for ` +
          `almost nothing — a genuine near-zero-fuel transfer.`,
        compute:
          `Each connection is one needle in a chaotic haystack found via Poincaré ` +
          `search; infinite compute finds every needle, in every haystack, at once.`,
      });
    };
    ensureSystem('earth-moon', go);
  }

  // ===========================================================================
  // demo 3 — Sun–Earth gateway  (Sun–Earth · Currents stage)
  // ===========================================================================
  function driveSunEarth() {
    ensureSystem('sun-earth', () => {
      app.setStage(STAGE.CURRENTS);
      app.bus.emit('currents:show', 'both');

      const data = app.data;
      const lamL1 = data.manifolds && data.manifolds.L1 && data.manifolds.L1.lambdaUnstable;
      const lamL2 = data.manifolds && data.manifolds.L2 && data.manifolds.L2.lambdaUnstable;

      showCard({
        title: 'Sun–Earth gateway',
        sys: `${app.meta.label} · same code, μ changed`,
        rows: [
          { label: 'Mass ratio μ', value: fmtMu(app.mu), tone: 'accent' },
          { label: 'L1 gateway (SOHO)', value: 'halo orbit', tone: 'current' },
          { label: 'L2 gateway (JWST)', value: 'halo orbit', tone: 'current' },
          { divider: true, value: '-' },
          { label: 'L1 manifold stretch', value: fmtLambda(lamL1), tone: 'warm' },
          { label: 'L2 manifold stretch', value: fmtLambda(lamL2), tone: 'warm' },
        ],
        why:
          `<b>Why this route is good.</b> The exact same machinery scales from the ` +
          `Moon to the entire Sun–Earth system — the gateways real missions like ` +
          `SOHO (L1) and JWST (L2) actually use — and to every planet–moon pair.`,
        compute:
          `Tiling the whole solar system as overlapping three-body systems and ` +
          `solving them all is intractable today purely on cycles — that's the one ` +
          `thing the premise changes.`,
      });
    });
  }

  // ===========================================================================
  // helpers
  // ===========================================================================
  // Switch system if needed, then run `cb` once the scene has rebuilt. If we are
  // already on the target system, run immediately. Re-reads app.data via closure.
  function ensureSystem(id, cb) {
    if (switchTimer) { clearTimeout(switchTimer); switchTimer = null; }
    if (app.meta && app.meta.id === id) { cb(); return; }
    app.bus.emit('request-system', id);
    switchTimer = setTimeout(() => { switchTimer = null; cb(); }, SWITCH_DELAY_MS);
  }

  // Close the panel when switching systems out from under us (keeps state clean).
  offs.push(app.bus.on('system', () => { /* card stays; data re-read on next run */ }));

  // cleanup handle (no global teardown in main.js, but provided for completeness)
  return {
    el: { trigger, panel, card },
    destroy() {
      if (switchTimer) clearTimeout(switchTimer);
      offs.forEach((off) => { try { off(); } catch (e) {} });
      trigger.remove(); panel.remove(); card.remove();
    },
  };
}
