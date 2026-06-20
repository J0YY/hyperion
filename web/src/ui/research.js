// Research tab — a full-screen glass deck of pre-rendered manim explainers that
// walk through the physics of low-energy transfers in the CR3BP. Self-contained:
// this module injects its OWN trigger button and its OWN overlay into the DOM,
// so integration is just `createResearchTab(app)`. A single reused <video>
// element is swapped per slide for performance; only the active video plays.

import './research.css';

// Ordered slide deck. Titles + plain-language explanations of the physics.
const SLIDES = [
  {
    file: '00-title.mp4',
    section: 'Overture',
    title: 'The Current-Chart of the Solar System',
    text: "The cheapest roads through space already exist. Gravity built them — a hidden network of natural currents that carry a spacecraft between worlds for almost zero fuel. We've only ever mapped a few by hand. Near-infinite compute charts them all.",
  },
  {
    file: '02-chaos.mp4',
    section: 'The Problem',
    title: "Why It's Hard: Chaos",
    text: 'These pathways live inside the three-body problem — a chaotic gravitational field where a tiny change in where you start explodes into a wildly different destination. Finding the special trajectories means searching that chaos at brutal resolution. The physics is 300 years old; the bottleneck is purely compute.',
  },
  {
    file: '03-setup.mp4',
    section: 'The Model',
    title: 'The Model: CR3BP',
    text: 'Two massive bodies (the primaries) orbit their shared center of mass; a massless spacecraft moves in their combined gravity. We work in a rotating frame that spins with them, so they sit still. One number defines everything: the mass ratio μ = m₂ / (m₁ + m₂).',
  },
  {
    file: '04-potential.mp4',
    section: 'The Model',
    title: 'The Terrain of Space',
    text: 'The effective potential Ω combines both gravity wells with the centrifugal hill of the rotating frame. Plotted as a landscape it shows two funnels at the worlds, a raised rim, and saddle passes between them. This single image makes the whole idea visible.',
  },
  {
    file: '05-motion.mp4',
    section: 'The Model',
    title: 'Equations of Motion',
    text: "The spacecraft obeys Newton's laws in the rotating frame. The 2ẏ and 2ẋ terms are the Coriolis force — the twist the rotating frame adds, and exactly what makes these dynamics rich enough to hide free routes.",
  },
  {
    file: '06-jacobi.mp4',
    section: 'The Model',
    title: 'The Energy Currency',
    text: 'The Jacobi constant C_J is the one quantity conserved along every trajectory. It is the energy budget of the whole network — a single number that decides which regions of space you can reach.',
  },
  {
    file: '07-lagrange.mp4',
    section: 'The Structure',
    title: 'The Mountain Passes',
    text: 'Five equilibrium points where a craft can sit still in the rotating frame. The three collinear ones — L1, L2, L3 — are saddle points: the low passes between the gravity wells. They are the doorways.',
  },
  {
    file: '08-gates.mp4',
    section: 'The Structure',
    title: 'The Gates Open',
    text: 'Set velocity to zero in the energy equation and you get the wall a craft cannot cross at a given energy. Lower the energy and a neck opens at L1, then L2, then L3 — gateways unlocking between regions, in that exact order.',
  },
  {
    file: '09-orbits.mp4',
    section: 'The Structure',
    title: 'The On-Ramps',
    text: 'Around each pass sit families of unstable periodic orbits — planar Lyapunov and 3D halo orbits. We find them by differential correction: integrate, measure how far the orbit misses closing, adjust, repeat until it closes on itself. These orbits are the network’s interchange stations.',
  },
  {
    file: '10-manifolds.mp4',
    section: 'The Currents',
    title: 'The Currents',
    text: 'Each unstable orbit has two tube-shaped manifolds: a stable tube whose trajectories spiral onto the orbit for free, and an unstable tube that flings them off for free. Ride the stable tube in, the unstable tube out — engines cold. These tubes are the currents.',
  },
  {
    file: '11-connections.mp4',
    section: 'The Currents',
    title: 'Free Transfers',
    text: "Where one orbit's unstable tube intersects another's stable tube, a spacecraft coasts between them for nearly nothing — a heteroclinic connection. We detect them with a Poincaré section: record where each tube pierces a chosen plane and look for a match.",
  },
  {
    file: '12-network.mp4',
    section: 'The Network',
    title: 'The Network',
    text: 'Stitch the connections together and the orbits become nodes, the currents become edges, each weighted by the tiny Δv and the travel time. Routing across the solar system becomes a shortest-path query — chaining currents.',
  },
  {
    file: '13-whynow.mp4',
    section: 'The Thesis',
    title: 'Why Infinite Compute',
    text: "We don't lack the physics or the algorithm — we lack the cycles. Scarcity-world aerospace finds routes one at a time, forever. Near-infinite compute tiles the entire solar system as overlapping three-body systems, computes every orbit family, every tube, every junction, and assembles one giant chart. Same method. Only the resolution changes.",
  },
];

const VIDEO_BASE = `${import.meta.env.BASE_URL}research/`;
const pad2 = (n) => String(n).padStart(2, '0');

export function createResearchTab(app) {
  // ---- trigger button ----------------------------------------------------
  const trigger = document.createElement('button');
  trigger.id = 'research-trigger';
  trigger.type = 'button';
  trigger.setAttribute('aria-label', 'Open research deck');
  trigger.innerHTML = '<span class="rt-glyph">▦</span><span>Research</span>';
  document.body.appendChild(trigger);

  // ---- overlay scaffold --------------------------------------------------
  const overlay = document.createElement('div');
  overlay.id = 'research-overlay';
  overlay.setAttribute('role', 'dialog');
  overlay.setAttribute('aria-modal', 'true');
  overlay.setAttribute('aria-label', 'Research deck');
  overlay.innerHTML = `
    <div class="rsh-header">
      <div class="rsh-brand">
        <span class="rsh-mark">HYPERION</span>
        <span class="rsh-tag">Research · the physics of free transfers</span>
      </div>
      <button class="rsh-close" type="button" aria-label="Close research deck">×</button>
    </div>

    <div class="rsh-stage">
      <div class="rsh-meta">
        <span class="rsh-step"></span>
        <span class="rsh-sep">·</span>
        <span class="rsh-section"></span>
      </div>
      <div class="rsh-title"></div>
      <div class="rsh-frame">
        <video class="rsh-video" muted loop playsinline preload="metadata"></video>
        <div class="rsh-fallback">
          <div class="rsh-fb-icon">▦</div>
          <div class="rsh-fb-title"></div>
          <div class="rsh-fb-note">video unavailable — explanation below</div>
        </div>
      </div>
      <p class="rsh-explain"></p>
    </div>

    <div class="rsh-footer">
      <div class="rsh-nav">
        <button class="rsh-btn rsh-prev" type="button">‹ Prev</button>
        <button class="rsh-btn rsh-next" type="button">Next ›</button>
      </div>
      <div class="rsh-strip"></div>
    </div>
  `;
  document.body.appendChild(overlay);

  // ---- element handles ---------------------------------------------------
  const closeBtn = overlay.querySelector('.rsh-close');
  const stepEl = overlay.querySelector('.rsh-step');
  const sectionEl = overlay.querySelector('.rsh-section');
  const titleEl = overlay.querySelector('.rsh-title');
  const frameEl = overlay.querySelector('.rsh-frame');
  const video = overlay.querySelector('.rsh-video');
  const fbTitle = overlay.querySelector('.rsh-fb-title');
  const explainEl = overlay.querySelector('.rsh-explain');
  const prevBtn = overlay.querySelector('.rsh-prev');
  const nextBtn = overlay.querySelector('.rsh-next');
  const strip = overlay.querySelector('.rsh-strip');

  // ---- filmstrip dots ----------------------------------------------------
  const dots = SLIDES.map((s, i) => {
    const d = document.createElement('button');
    d.type = 'button';
    d.className = 'rsh-dot';
    d.title = `${pad2(i + 1)} · ${s.title}`;
    d.setAttribute('aria-label', d.title);
    d.addEventListener('click', () => go(i));
    strip.appendChild(d);
    return d;
  });

  let index = 0;
  let isOpen = false;

  // ---- render a slide ----------------------------------------------------
  function render(i) {
    const s = SLIDES[i];
    stepEl.textContent = `${pad2(i + 1)} / ${pad2(SLIDES.length)}`;
    sectionEl.textContent = s.section;
    titleEl.textContent = s.title;
    fbTitle.textContent = s.title;
    explainEl.textContent = s.text;

    prevBtn.disabled = i === 0;
    nextBtn.disabled = i === SLIDES.length - 1;
    dots.forEach((d, di) => d.classList.toggle('on', di === i));

    // Single reused <video>: reset state, swap src, play.
    frameEl.classList.remove('failed');
    frameEl.classList.add('swapping');
    video.pause();
    video.src = VIDEO_BASE + s.file;
    // load() then play() — re-clears the previous decode and starts fresh.
    video.load();
    const p = video.play();
    if (p && typeof p.catch === 'function') p.catch(() => {});
    // un-fade once we have data (or shortly regardless, so it never sticks).
    requestAnimationFrame(() => frameEl.classList.remove('swapping'));
  }

  function go(i) {
    index = Math.max(0, Math.min(SLIDES.length - 1, i));
    render(index);
  }

  // Missing-file guard: show the placeholder card with title + text.
  video.addEventListener('error', () => {
    frameEl.classList.add('failed');
    frameEl.classList.remove('swapping');
  });

  // ---- open / close ------------------------------------------------------
  function open() {
    if (isOpen) return;
    isOpen = true;
    overlay.classList.add('open');
    document.addEventListener('keydown', onKey, true);
    render(index);
    app?.bus?.emit?.('research:open', true);
  }

  function close() {
    if (!isOpen) return;
    isOpen = false;
    overlay.classList.remove('open');
    document.removeEventListener('keydown', onKey, true);
    video.pause();
    video.removeAttribute('src');
    video.load(); // release the decode/buffer
    app?.bus?.emit?.('research:open', false);
  }

  // Capture-phase: when the overlay is open we own the keys (Left/Right/Esc)
  // and must stop them reaching the app's global stage-navigation handler.
  function onKey(e) {
    if (!isOpen) return;
    if (e.key === 'Escape') {
      e.preventDefault();
      e.stopPropagation();
      close();
    } else if (e.key === 'ArrowRight') {
      e.preventDefault();
      e.stopPropagation();
      go(index + 1);
    } else if (e.key === 'ArrowLeft') {
      e.preventDefault();
      e.stopPropagation();
      go(index - 1);
    } else if (/^[1-9]$/.test(e.key) || e.key === '0') {
      // 1-9 jump, 0 -> slide 10; harmless beyond range.
      const n = e.key === '0' ? 10 : parseInt(e.key, 10);
      if (n <= SLIDES.length) {
        e.preventDefault();
        e.stopPropagation();
        go(n - 1);
      }
    }
  }

  // ---- wire up -----------------------------------------------------------
  trigger.addEventListener('click', open);
  closeBtn.addEventListener('click', close);
  prevBtn.addEventListener('click', () => go(index - 1));
  nextBtn.addEventListener('click', () => go(index + 1));
  // click the dark backdrop (but not the deck contents) to close.
  overlay.addEventListener('click', (e) => {
    if (e.target === overlay) close();
  });

  // Initial paint of static slide text (cheap; video only mounts on open).
  render(0);

  return { open, close, get index() { return index; }, go };
}
