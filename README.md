# Hyperion

**▶ Live demo: https://j0yy.github.io/hyperion/**

Hyperion is an interactive and cinematic explanation of low-energy space transport in the Circular Restricted Three-Body Problem (CR3BP). It combines a Python physics pipeline, a Three.js web experience, and Manim scenes to show how Lagrange gateways, periodic orbits, invariant manifolds, and transport graphs form "currents" through the solar system.

The premise: *imagine near-infinite compute.* The routes through the solar system are real and 300-year-old physics — the only thing between us and using them is the cost of searching a chaotic gravitational field. Hyperion builds the laptop-scale miniature of that search honestly (same method, lower resolution) and narrates what changes when compute is free.

The current project is organized around two deliverables:

- A browser experience that renders precomputed CR3BP geometry for the Earth-Moon and Sun-Earth systems.
- A narrated Manim film that explains the same ideas chapter by chapter.

## Visual Tour

The interactive app is a five-stage Three.js instrument. These screenshots were captured from the local Vite site with Python Playwright.

| Terrain | Gates |
| --- | --- |
| <img src="docs/assets/ui-terrain.png" alt="Hyperion terrain stage showing the CR3BP potential surface" width="420"> | <img src="docs/assets/ui-gates.png" alt="Hyperion gates stage showing Jacobi zero-velocity curves" width="420"> |

| Currents | Ride |
| --- | --- |
| <img src="docs/assets/ui-currents.png" alt="Hyperion currents stage showing invariant manifold tubes" width="420"> | <img src="docs/assets/ui-ride.png" alt="Hyperion ride stage showing an engines-off transfer path" width="420"> |

| Network |
| --- |
| <img src="docs/assets/ui-network.png" alt="Hyperion network stage showing a route comparison over the transport graph" width="860"> |

The Manim film explains the same pipeline as motion graphics. These short GIFs were cut from the rendered chapter videos.

| Potential terrain | Energy gates |
| --- | --- |
| <img src="docs/assets/manim-potential.gif" alt="Manim clip of the CR3BP potential landscape" width="420"> | <img src="docs/assets/manim-gates.gif" alt="Manim clip of Jacobi gates opening and closing" width="420"> |

| Invariant manifolds | Transport network |
| --- | --- |
| <img src="docs/assets/manim-manifolds.gif" alt="Manim clip of stable and unstable manifold currents" width="420"> | <img src="docs/assets/manim-network.gif" alt="Manim clip of the low-energy transport network" width="420"> |

## What This Project Shows

Hyperion treats orbital transport as a map-reading problem. Instead of presenting trajectories as isolated mission designs, it builds a visual current chart:

- The CR3BP effective potential becomes a terrain of wells, ridges, and saddle passes.
- L1, L2, and L3 appear as gateway passes in that terrain.
- Jacobi energy controls which zero-velocity gates are open.
- Lyapunov and halo orbit families sit around the gateways.
- Stable and unstable invariant manifolds form tube-like transport currents.
- Poincare sections reveal where two tubes nearly intersect.
- A simple graph layer turns gateways, ports, and tube connections into route options.

## Repository Layout

```text
hyperion/
  physics/             CR3BP dynamics, orbit families, manifolds, connections, graph builder
    build.py           Offline data-generation pipeline for the web app
    cr3bp.py           Core nondimensional CR3BP equations and Lagrange points
    orbits.py          Lyapunov and halo family generation
    manifolds.py       Stable/unstable manifold tube generation
    connections.py     Poincare-section matching and hero ride construction
    graph.py           Transport graph and unit conversion helpers
    tests/             Physics verification tests

  web/                 Vite + Three.js interactive browser app
    public/data/       Generated CR3BP JSON data consumed by the app
    src/core/          App state, coordinates, data loading, renderer, math helpers
    src/stages/        Five visual stages: Terrain, Gates, Currents, Ride, Network
    src/ui/            Stage rail, controls, caption, equation panel, route bar

  video/               Manim film source
    scenes/            Ordered chapter scenes
    hyperion_theme.py  Shared palette, CR3BP helpers, and Manim utilities
    build_film.sh      Render and concatenate the full film

  docs/assets/         README screenshots and GIF clips
```

## Physics Pipeline

The physics package uses nondimensional rotating-frame CR3BP units:

- Total mass is 1.
- Primary separation is 1.
- Mean motion is 1.
- The larger primary sits at `(-mu, 0, 0)`.
- The smaller primary sits at `(1 - mu, 0, 0)`.
- State vectors use `[x, y, z, vx, vy, vz]`.

The generated systems are currently:

- `earth-moon`, using `MU_EARTH_MOON = 0.01215058560962404`
- `sun-earth`, using `MU_SUN_EARTH = 3.0034805965e-06`

`physics/build.py` runs the full offline data pipeline:

1. Compute the five Lagrange points and their Jacobi constants.
2. Build a clamped effective-potential height field for rendering.
3. Generate L1/L2 planar Lyapunov families.
4. Generate L1/L2 halo families.
5. Sample representative periodic orbits.
6. Compute stable and unstable manifold tubes from representative gateway orbits.
7. Search for a heteroclinic-style connection on a Poincare section.
8. Build a continuous "ride" polyline: inbound stable tube, gateway orbit, outbound unstable tube.
9. Build a small transport graph with ports, gateways, orbits, burns, and tube edges.
10. Write `web/public/data/manifest.json` plus one JSON file per system.

Run the generator from the repository root:

```bash
python3 -m physics.build
```

For faster iteration:

```bash
python3 -m physics.build --fast
```

## Web App

The web app is a Vite project in `web/`. It loads precomputed JSON from `web/public/data/` and renders it with Three.js.

Core pieces:

- `web/src/main.js` bootstraps the renderer, loads the default system, registers stages, creates UI panels, and starts the render loop.
- `web/src/app.js` owns shared state, the event bus, the active system, the Jacobi slider value, and stage transitions.
- `web/src/core/data.js` fetches the manifest and system data.
- `web/src/core/renderer.js` wraps the Three.js renderer, camera, orbit controls, bloom pass, grain/vignette shader, starfield, resize handling, camera tweening, and idle auto-rotation.
- `web/src/core/coords.js` maps CR3BP coordinates into scene coordinates.
- `web/src/core/mathField.js` mirrors lightweight CR3BP math needed by the browser.

The intended stage sequence is:

1. `Terrain`: the effective-potential surface with primaries and Lagrange markers.
2. `Gates`: Jacobi-controlled zero-velocity gateways.
3. `Currents`: stable and unstable manifold tubes.
4. `Ride`: a continuous ballistic coast through the currents.
5. `Network`: a route graph over ports, gateways, orbits, burns, and tube hops.

Current implementation note: the core visual stages are implemented around the generated data, with the terrain, gate, current, ride, and network views wired into the shared renderer and UI event bus. The route comparison and some UI polish are still demo-oriented rather than production-grade.

### Run The Web App

Install dependencies:

```bash
cd web
npm install
```

Start the development server:

```bash
npm run dev
```

Build production assets:

```bash
npm run build
```

Preview a production build:

```bash
npm run preview
```

### Regenerate README Screenshots

With the Vite dev server running, screenshots can be refreshed with Python Playwright:

```bash
cd web
npm run dev -- --host 127.0.0.1
```

Then, from the repository root, use a Playwright script to visit `http://127.0.0.1:5173/`, press stage keys `1` through `5`, and write images into `docs/assets/`.

## Data Contract

Each generated system JSON includes:

- `id` and `mu`
- `lagrange`: positions and Jacobi constants for L1-L5
- `potential`: height-field grid used by the terrain stage
- `families`: sampled L1/L2 Lyapunov and halo families
- `manifolds`: stable and unstable tube samples for representative L1/L2 orbits
- `poincare`: stable/unstable section crossings and the closest match
- `ride`: an engines-off polyline built from manifold flow
- `graph`: transport nodes and edges
- `routes`: route comparison data for the engine-vs-current view

The manifest at `web/public/data/manifest.json` lists available systems, their display labels, mass ratios, and data file names.

## Video Pipeline

The `video/` directory contains Manim scenes for a linear film explanation of Hyperion. `video/build_film.sh` renders each chapter at 1080p30 and stitches the results with `ffmpeg`.

The ordered chapters are:

1. Title and hook
2. Metaphor
3. Chaos
4. CR3BP setup
5. Potential terrain
6. Equations of motion
7. Jacobi constant
8. Lagrange points
9. Gates
10. Periodic orbits
11. Manifolds
12. Connections
13. Network
14. Why now

The script expects a Manim virtual environment at `video/.venv/`:

```bash
cd video
./build_film.sh
```

To concatenate already-rendered chapter files:

```bash
./build_film.sh concat
```

Generated Manim media, virtual environments, and final movie outputs are intentionally ignored by Git. The README GIFs in `docs/assets/` are intentionally committed because they are compact documentation assets.

## Tests

The physics tests verify:

- Earth-Moon collinear Lagrange point positions against known values.
- Vanishing potential gradient at all Lagrange points.
- Correct Jacobi ordering of L1, L2, and L3 gates.
- Jacobi conservation along an integrated trajectory.
- State-transition matrix identity at zero time.
- State-transition matrix determinant consistency with Liouville's theorem.
- Closure of representative Lyapunov orbits.
- Closure and out-of-plane amplitude of representative halo orbits.
- Reciprocal monodromy eigenvalue pairing for manifold computation.

Run them directly:

```bash
python3 -m physics.tests.test_physics
```

Or with pytest:

```bash
pytest physics/tests/
```

## Development Workflow

Typical loop for the interactive app:

```bash
python3 -m physics.build --fast
cd web
npm run dev
```

When changing physics behavior:

```bash
python3 -m physics.tests.test_physics
python3 -m physics.build --fast
cd web
npm run build
```

When changing the film:

```bash
cd video
./build_film.sh concat
```

Use a full film render only when the scene source is ready because Manim output is generated and can be large.

## Implementation Status

Implemented:

- Core CR3BP equations, potential, gradient, Jacobi constant, STM integration, and Lagrange point solving.
- Planar Lyapunov orbit continuation and Richardson-seeded halo orbit generation.
- Stable and unstable manifold tube generation from monodromy eigenvectors.
- Poincare-section connection search.
- Generated JSON data for Earth-Moon and Sun-Earth systems.
- Three.js renderer with orbit controls, bloom, grain, vignette, starfield, camera tweening, and resize handling.
- Terrain, Gates, Currents, Ride, and Network stage visualizations.
- Navigation controls, equation panel, captions, stage rail, and route comparison bar.
- Manim chapter sources and full-film render script.

Partially implemented or placeholder:

- Production-level route selection UI.
- Automated browser visual tests.

## Research Tab and Demos

The web app includes two presentation layers on top of the five-stage instrument:

- **Research tab** (top-right `▦ Research`) — a full-screen slide deck of the 13 rendered Manim chapters (chaos → CR3BP setup → potential → motion → Jacobi → Lagrange → gates → orbits → manifolds → connections → network → why-now), each auto-playing with a plain-language explanation of the physics beneath it.
- **Demos** (bottom-left `▶ Demos`) — preset flythroughs that drive the 3D scene to a specific route and pop a stats card with the real variables (Δv, travel time, Jacobi energy, fuel saved) plus a "why infinite compute" callout: *Earth → Moon on the current*, *the free L1⇄L2 heteroclinic transfer*, and *the Sun–Earth gateway*. Every number is read live from the computed JSON.

## Deployment

The site deploys to GitHub Pages from `web/` via GitHub Actions (`.github/workflows/deploy.yml`). On every push to `main` the workflow runs `npm ci && npm run build` in `web/` and publishes `web/dist`. Vite is configured with `base: './'` so all asset and data fetches resolve correctly under the `/hyperion/` project subpath. Pages is set to the "GitHub Actions" build source; no `gh-pages` branch is needed.

```bash
# the build the workflow runs
cd web && npm ci && npm run build   # outputs web/dist
```

## Design Notes

Hyperion deliberately separates expensive numerical computation from rendering. The browser does not integrate manifolds live. Instead, the Python pipeline builds a compact JSON artifact that the web app can render interactively. This keeps the web experience fast while preserving physically meaningful geometry.

The codebase also keeps the film and web app aligned around the same conceptual model. The Manim theme contains lightweight CR3BP helpers for explanatory scenes, while the `physics/` package contains the higher-fidelity computation used to generate app data.

## Requirements

Python side:

- Python 3
- NumPy
- SciPy

Web side:

- Node.js
- npm
- Vite
- Three.js
- KaTeX

Video side:

- Manim
- ffmpeg
- ffprobe
