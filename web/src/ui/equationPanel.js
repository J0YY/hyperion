// Equation panel — the typeset half of the instrument. Renders the real CR3BP
// math with KaTeX and keeps the Jacobi constant ticking live in lockstep with
// the energy slider / gate sweep. This LIVE coupling (drag slider -> C_J number
// ticks -> gates open in 3D) is the whole point of the panel.

import katex from 'katex';
import { CSS } from '../core/palette.js';

const tex = (latex, host) =>
  katex.render(latex, host, { throwOnError: false, displayMode: false });

// Which equation block lights up on each stage.
const STAGE_HOT = {
  terrain: 'potential',
  gates: 'jacobi',
  currents: 'manifold',
  ride: 'manifold',
  network: 'jacobi',
};

const fmt = (v, d = 4) => (Number.isFinite(v) ? v.toFixed(d) : '—');

// Compact scientific-ish μ display: full decimals for big μ, exponent for tiny.
function muLatex(mu) {
  if (mu >= 1e-3) return mu.toPrecision(4).replace(/0+$/, '').replace(/\.$/, '');
  const exp = Math.floor(Math.log10(mu));
  const mant = (mu / Math.pow(10, exp)).toPrecision(4).replace(/0+$/, '').replace(/\.$/, '');
  return `${mant}\\times10^{${exp}}`;
}

export function createEquationPanel(app, el) {
  el.innerHTML = '';

  // ---- block scaffolding -------------------------------------------------
  const blocks = {};
  function block(key, caption) {
    const wrap = document.createElement('div');
    wrap.className = 'eq-block';
    const cap = document.createElement('div');
    cap.className = 'eq-caption';
    cap.textContent = caption;
    const math = document.createElement('div');
    math.className = 'eq-math';
    wrap.append(cap, math);
    el.appendChild(wrap);
    blocks[key] = { wrap, cap, math };
    return blocks[key];
  }

  block('potential', 'Effective potential');
  block('motion', 'Equations of motion');
  const jac = block('jacobi', 'Jacobi constant');
  block('manifold', 'Manifold eigenstructure');

  // Live C_J value + gate-threshold note live under the Jacobi block.
  const jacVal = document.createElement('div');
  jacVal.className = 'eq-val';
  const gateNote = document.createElement('div');
  gateNote.className = 'eq-val';
  gateNote.style.fontSize = '11px';
  gateNote.style.color = CSS.dim;
  gateNote.style.lineHeight = '1.6';
  jac.wrap.append(jacVal, gateNote);

  // ---- render (re-run on system change) ----------------------------------
  function renderMath() {
    const mu = app.mu;
    const muTex = muLatex(mu);

    tex(
      `\\Omega = \\tfrac12(x^2+y^2) + \\dfrac{1-\\mu}{r_1} + \\dfrac{\\mu}{r_2} + \\tfrac12\\mu(1-\\mu)`,
      blocks.potential.math
    );
    // μ readout for the current system, mono.
    let muLine = blocks.potential.wrap.querySelector('.eq-val');
    if (!muLine) {
      muLine = document.createElement('div');
      muLine.className = 'eq-val';
      blocks.potential.wrap.appendChild(muLine);
    }
    katex.render(`\\mu = ${muTex} \\quad (\\text{${app.meta.primary}–${app.meta.secondary}})`, muLine, {
      throwOnError: false,
    });

    // Equations of motion — Coriolis terms tinted via \htmlColor (KaTeX trust).
    katex.render(
      `\\begin{aligned}
        \\ddot{x} - {\\color{#49f2ff}2\\dot{y}} &= \\partial_x\\Omega \\\\
        \\ddot{y} + {\\color{#49f2ff}2\\dot{x}} &= \\partial_y\\Omega \\\\
        \\ddot{z} \\;\\;\\;\\;\\; &= \\partial_z\\Omega
      \\end{aligned}`,
      blocks.motion.math,
      { throwOnError: false, displayMode: true }
    );
    let cor = blocks.motion.wrap.querySelector('.eq-caption-cor');
    if (!cor) {
      cor = document.createElement('div');
      cor.className = 'eq-val eq-caption-cor';
      cor.style.fontSize = '11px';
      cor.style.color = CSS.accent;
      blocks.motion.wrap.appendChild(cor);
    }
    cor.textContent = 'cyan terms — Coriolis (rotating frame)';

    tex(`C_J = 2\\,\\Omega(x,y,z) - (\\dot{x}^2+\\dot{y}^2+\\dot{z}^2)`, blocks.jacobi.math);

    // Manifold eigenstructure: monodromy + reciprocal pair, with real λ values.
    const man = app.data?.manifolds?.L1;
    katex.render(`M\\,\\mathbf{v} = \\lambda\\,\\mathbf{v}, \\qquad \\lambda_u\\,\\lambda_s = 1`, blocks.manifold.math, {
      throwOnError: false,
    });
    let mval = blocks.manifold.wrap.querySelector('.eq-val');
    if (!mval) {
      mval = document.createElement('div');
      mval.className = 'eq-val';
      blocks.manifold.wrap.appendChild(mval);
    }
    if (man && Number.isFinite(man.lambdaUnstable)) {
      const lu = man.lambdaUnstable;
      const ls = man.lambdaStable;
      mval.innerHTML =
        `λ<sub>u</sub> = <span style="color:${CSS.unstable}">${lu.toFixed(2)}</span>` +
        ` &nbsp; λ<sub>s</sub> = <span style="color:${CSS.stable}">${ls.toExponential(2)}</span>` +
        ` &nbsp; (L1)`;
    } else {
      mval.textContent = '';
    }
  }

  // ---- live Jacobi update ------------------------------------------------
  function updateCj(cj) {
    jacVal.textContent = `C_J = ${fmt(cj)}`;
    const { cL1, cL2, cL3 } = app.cjRange;
    const open = CSS.stable;
    const closed = CSS.dim;
    const gate = (label, thresh) => {
      const isOpen = cj < thresh;
      return `<span style="color:${isOpen ? open : closed}">${label} ${isOpen ? '◦' : '•'} ${fmt(thresh, 3)}</span>`;
    };
    gateNote.innerHTML =
      `${gate('L1', cL1)} &nbsp;·&nbsp; ${gate('L2', cL2)} &nbsp;·&nbsp; ${gate('L3', cL3)}`;
  }

  // ---- stage highlighting ------------------------------------------------
  function setStage(id) {
    const hot = STAGE_HOT[id] || 'jacobi';
    Object.entries(blocks).forEach(([key, b]) => {
      b.wrap.classList.toggle('hot', key === hot);
      b.wrap.classList.toggle('dim', key !== hot);
    });
  }

  // ---- wire up -----------------------------------------------------------
  renderMath();
  updateCj(app.state.cj);

  app.bus.on('cj', updateCj);
  app.bus.on('stage', ({ id }) => setStage(id));
  app.bus.on('system', () => {
    renderMath();
    updateCj(app.state.cj);
  });
}
