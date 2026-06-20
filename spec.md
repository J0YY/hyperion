# Hyperion — *The Current-Chart of the Solar System*

> **"The cheapest roads through space already exist. Gravity built them. We just couldn't afford to find them — until now."**

A hackathon project for the prompt **"Imagine near-infinite compute, near-zero latency. Build as if that world is today."**

---

## 1. The narrative (one breath)

The solar system has a hidden network of natural currents — invisible tubes of gravity that carry a
spacecraft between worlds for almost zero fuel. They are **real**, they already exist, and real missions
(Genesis, ARTEMIS, the Hiten rescue) have used a handful of them. But finding them means searching a
chaotic gravitational field so expensive to compute that in 70 years of spaceflight we've mapped only a
few by hand. **Near-infinite compute maps all of them** — the complete current-chart of the solar
system. Space travel stops being about engines and starts being about *knowing the way*.

**The metaphor:** before we charted ocean currents and trade winds, crossing an ocean meant rowing the
whole way. Then sailors mapped the currents and the same crossing cost almost nothing — you let the
ocean carry you. Every interplanetary mission today is *rowing*: fighting gravity with enormous engines
and enormous fuel because we navigate blind. The currents are there. We've just never been able to
afford the map.

**Why it's impossible today:** these pathways live inside the three-body problem — a chaotic field where
tiny changes in the start explode into wildly different ends. The physics is 300 years old (Newton handed
it to us); the bottleneck is *purely cycles*. You cannot shortcut it with better engines, more money, or
new materials. The routes physically exist right now; the only thing between us and using them is the cost
of the search. That is the perfect "infinite compute" project.

**The payoff:** cheap access to the entire solar system — cargo to Mars, the belt, and the moons of
Jupiter and Saturn for a fraction of the fuel. Fuel is the tyranny of spaceflight; the currents break it.

---

## 2. The physics — Circular Restricted Three-Body Problem (CR3BP)

The honest core. The full solar system is the infinite-compute version; the CR3BP is the laptop-scale
miniature that produces every real structure — currents, gateways, tubes — at small scale. It is the
genuine mathematical foundation of the **Interplanetary Transport Network** (Conley–McGehee tube
dynamics; Koon, Lo, Marsden & Ross, *Dynamical Systems, the Three-Body Problem and Space Mission
Design*, 2011), not a toy stand-in.

**Setup.** Two massive bodies (the *primaries*) orbit their common barycenter in circles. A massless
spacecraft moves in their combined gravity. Work in a **rotating frame** spinning with the primaries so
they sit still and the dynamics are time-independent. Nondimensionalize: total mass = 1, separation = 1,
rotation rate = 1. The single defining parameter is the mass ratio:

```
μ = m₂ / (m₁ + m₂)        Sun–Earth: μ ≈ 3.003e-6      Earth–Moon: μ ≈ 0.012150
```

Large primary (mass `1−μ`) at `(−μ, 0, 0)`; small primary (mass `μ`) at `(1−μ, 0, 0)`.

**Eq. 1 — effective potential** (both gravity wells + the centrifugal hill of the rotating frame):

```
Ω(x,y,z) = ½(x² + y²) + (1−μ)/r₁ + μ/r₂ + ½ μ(1−μ)
  r₁ = √((x+μ)²   + y² + z²)     distance to large primary
  r₂ = √((x−1+μ)² + y² + z²)     distance to small primary
```

**Eq. 2 — equations of motion** (the `2ẏ`, `2ẋ` terms are the Coriolis force — what makes it interesting):

```
ẍ − 2ẏ = ∂Ω/∂x = x − (1−μ)(x+μ)/r₁³ − μ(x−1+μ)/r₂³
ÿ + 2ẋ = ∂Ω/∂y = y − (1−μ)y/r₁³     − μ y/r₂³
z̈      = ∂Ω/∂z =   − (1−μ)z/r₁³     − μ z/r₂³
```

**Eq. 3 — Jacobi constant** (the one conserved quantity — the energy currency of the whole network):

```
C_J = 2Ω(x,y,z) − (ẋ² + ẏ² + ż²)        conserved along every trajectory
```

### The five structures

1. **Energy landscape (the terrain).** `Ω(x,y)` as a height-field: two funnels (gravity wells), a raised
   centrifugal rim, three saddle dips at L1/L2/L3. Makes the whole concept visible in one image.
2. **Lagrange points (the mountain passes).** The five equilibria where `∇Ω = 0`. Collinear L1/L2/L3 on
   the x-axis by Newton-solving `x − (1−μ)(x+μ)/r₁³ − μ(x−1+μ)/r₂³ = 0` in each interval; triangular
   `L4,L5 = (½−μ, ±√3/2)`. L1/L2 are **saddles** — the low passes, the doorways.
3. **Zero-velocity surfaces (the gates opening).** Set velocity = 0: `2Ω(x,y,z) = C_J` is the wall the
   craft cannot cross at that energy. Lower `C_J` and a neck opens at L1, then L2, then L3 — gateways
   unlocking *in that exact order*. This is the energy slider's payoff.
4. **Periodic orbits (the on-ramps).** Around each collinear point: unstable planar **Lyapunov** orbits
   and 3D **halo** orbits. Linearize for an initial guess, then **differential correction** (shooting:
   integrate, measure miss-distance at the half-period x-axis crossing, adjust, repeat until it closes).
   Sweep the family across C_J. These are the interchange stations.
5. **Invariant manifolds (the currents — the hero object).** Each unstable periodic orbit has two
   tube-shaped manifolds: the **stable** tube (trajectories that spiral *onto* the orbit for free) and the
   **unstable** tube (flung *off* it for free). Integrate the orbit while propagating the state-transition
   (monodromy) matrix over one period; its eigenvalues come in reciprocal pairs (λ, 1/λ). The λ>1
   eigenvector is the unstable direction, λ<1 the stable. Nudge points around the orbit by ε along the
   stable eigenvector and integrate **backward** → stable tube; along the unstable eigenvector and
   integrate **forward** → unstable tube. The bundle sweeps a tube. Inside the stable tube you are
   funneled to the orbit, engines off; on the unstable tube you are carried to the next region. Zero fuel.

### The transport network

Where one orbit's unstable tube intersects another's stable tube, a craft coasts between them for nearly
nothing — a **heteroclinic connection**. Detect with a **Poincaré section**: pick a plane, record each
tube's piercings, find an unstable-crossing that lands on a stable-crossing (matching position & velocity).
Each match is a free transfer. Assemble the **graph**: nodes = orbits/gateways, edges = tube connections
weighted by the tiny Δv to hop tubes and the travel time. Routing = shortest path on this graph.

### The honest scaling (intellectual integrity)

- **Laptop core (what we build):** 1–2 systems (Earth–Moon, Sun–Earth), a handful of orbit families,
  manifold tubes at moderate resolution, a few discovered connections. Seconds to minutes. Same code,
  same physics.
- **Premised world (what we narrate):** tile the *entire* solar system as overlapping three-body systems
  (patched three-body — Sun-with-each-planet, each-planet-with-each-moon), compute every orbit family
  across every energy level, generate all tubes, exhaustively find all heteroclinic/homoclinic
  connections, assemble one giant weighted graph, then refine every route under full N-body dynamics.
  **Only resolution changes. The method is identical.** We don't lack the physics or the algorithm — we
  lack the cycles, and the premise hands them to us.

---

## 3. Architecture

```
hyperion/
├── spec.md                  # this file (canonical)
├── README.md
├── physics/                 # offline CR3BP precompute (Python · NumPy · SciPy)
│   ├── requirements.txt
│   ├── cr3bp.py             # potential, gradient, EOM, Jacobi, Lagrange points
│   ├── orbits.py            # differential correction → Lyapunov & halo families
│   ├── manifolds.py         # monodromy matrix, eigenvectors, stable/unstable tubes
│   ├── connections.py       # Poincaré sections, heteroclinic detection, the "ride"
│   ├── graph.py             # transport graph + Dijkstra routing
│   ├── build.py             # orchestrator → writes web/public/data/*.json
│   └── tests/test_physics.py
└── web/                     # Three.js frontend (Vite, vanilla ESM)
    ├── package.json · vite.config.js · index.html
    ├── public/data/*.json   # precomputed geometry (committed)
    └── src/
        ├── main.js          # bootstrap, stage controller, camera tweens
        ├── core/            # renderer, postprocessing (bloom+grain), palette, mathField (live Ω/ZVC)
        ├── stages/          # terrain · gates · currents · ride · network
        ├── ui/              # controlPanel · equationPanel(KaTeX) · routeBar · stageRail
        └── style.css
```

**Data flow:** `physics/build.py` runs offline → emits JSON into `web/public/data/` → the frontend renders
and animates precomputed geometry so the demo stays buttery (the "infinite compute" narrative covers the
offline cost). The cheap, interactive zero-velocity gates (Stage 2) are recomputed **in-browser** each
frame from `Ω` on a grid, so equation and visual move together live.

---

## 4. Data contract (`web/public/data/`)

One file per system plus a manifest. All coordinates are nondimensional CR3BP rotating-frame units.

`manifest.json`
```json
{ "systems": [ { "id": "earth-moon", "label": "Earth–Moon", "mu": 0.01215,
                 "file": "earth-moon.json", "primary": "Earth", "secondary": "Moon" },
               { "id": "sun-earth",  "label": "Sun–Earth",  "mu": 3.003e-6,
                 "file": "sun-earth.json", "primary": "Sun", "secondary": "Earth" } ],
  "default": "earth-moon", "generatedAt": "<iso>", "version": 1 }
```

`<system>.json`
```jsonc
{
  "id": "earth-moon", "mu": 0.01215,
  "lagrange": { "L1": {"pos":[x,y,0], "Cj":..}, "L2":.., "L3":.., "L4":.., "L5":.. },
  "potential": {                       // downsampled height-field for the terrain mesh
    "xRange":[..], "yRange":[..], "nx":160, "ny":160,
    "z": [[..]], "zClampLog": true     // log-compressed Ω so funnels are renderable
  },
  "contours": { "levels":[..], "lines":[ [[x,y],..], .. ] },
  "families": {                        // orbit families, swept across energy
    "L1_lyapunov": [ { "Cj":.., "period":.., "x0":[6-vec], "points":[[x,y,z],..] }, .. ],
    "L2_lyapunov": [..], "L1_halo": [..], "L2_halo": [..]
  },
  "manifolds": {                       // tubes off one representative orbit per gateway
    "L1": { "orbitIndex":.., "Cj":..,
            "stable":   [ [[x,y,z],..], .. ],   // bundle of trajectories (cool/green)
            "unstable": [ [[x,y,z],..], .. ] }, // (warm/orange)
    "L2": { .. }
  },
  "poincare": {                        // Stage 5 evidence of a real connection
    "sectionX":.., "stableCrossings":[[y,ydot],..], "unstableCrossings":[[y,ydot],..],
    "match": {"y":.., "ydot":.., "dv":..} },
  "ride": {                            // Stage 4 hero coast: stable→orbit→unstable
    "points":[[x,y,z],..], "thrust":"off", "tof":.., "dvCruise":.. },
  "graph": { "nodes":[{"id":..,"label":..,"pos":[x,y,z],"kind":"orbit|gateway|port"}],
             "edges":[{"from":..,"to":..,"dv":..,"tof":..,"kind":"tube|burn"}] },
  "routes": {                          // Stage money-shot: precomputed engine vs current
    "LEO->LLO": { "engine": {"path":[[x,y,z],..], "dv":.., "tof":..},
                  "current":{"path":[[x,y,z],..], "dv":.., "tof":.., "fuelSavedPct":..} }
  }
}
```

---

## 5. UI / UX

**Aesthetic:** dark deep-space void, glowing translucent currents, a luminous energy terrain, everything
bloom-lit. A *navigational instrument from a far-future ship*, not physics homework.

**Layout:** full-bleed 3D viewport as the stage. Floating glass panels — **control panel** (left), **live
equation panel** (right, KaTeX). A **stage rail** to step Terrain → Gates → Currents → Ride → Network. A
bottom-center **route bar** for the money shot. No page chrome.

**Stages (build order):**
1. **Terrain.** `Ω(x,y)` height-field mesh — two glowing funnels, raised rim, three saddle dips. Emissive
   gradient (deep indigo wells → cyan passes) + subtle wireframe. Primaries as glowing spheres (warm Sun /
   blue Earth); five Lagrange markers pulse, L1/L2/L3 tagged "pass".
2. **Gates.** Jacobi slider. Drag → translucent zero-velocity shell, necks open at L1 → L2 → L3 in real
   time, `C_J = …` ticks live in the equation panel **as the gates open**. Recomputed in-browser.
3. **Currents (centerpiece).** Manifold tubes as translucent additive emissive surfaces twisting out of a
   halo/Lyapunov orbit — stable in cool green/cyan, unstable in warm orange/red. Flowing particles along
   the surface make the current literal. Poster image.
4. **Ride.** A spacecraft (bright point + fading trail) released onto the stable tube, coasting engines-off
   to the orbit and out the unstable tube toward the next body. **THRUST: OFF** stays lit the whole cruise.
5. **Network.** Toggle the assembled graph — orbits as glowing nodes, currents as edges, a "subway map of
   the solar system." Narrate it scaling to thousands.

**Post:** `UnrealBloomPass`, subtle film grain, slow idle auto-rotate, smooth camera tweens between stages.
Lean on bloom.

**Equation panel (KaTeX), values live:** Ω with current μ; equations of motion (Coriolis highlighted);
`C_J` numeric value ticking with the slider; the manifold eigenvalue/eigenvector relation highlighted when
tubes show. The coupling — number ticks while gates open — is what makes it feel like an instrument.

**Money shot — route bar:** Origin/Destination dropdowns (LEO → Earth–Moon L1 → Lunar orbit …). *Find
Route* → a fat **engine** trajectory draws first with a big Δv fuel cost; then the thin **current** route
snaps in threading the tubes with near-zero cruise fuel and longer time. Headline: *"Cruise fuel: ~0. Same
destination. You traded weeks of time for a near-empty tank."* + percent fuel saved. Engine vs current to
the same place — the single image a judge remembers.

---

## 6. Acceptance criteria ("NASA would subscribe")

- **Physics is real and verifiable.** Lagrange points match published Earth–Moon values; `C_J` conserved
  to <1e-6 over a manifold integration; corrected orbits close to <1e-8; eigenvalues reciprocal. Unit
  tests in `physics/tests/`.
- **The data is honest.** Every rendered tube/orbit/route comes from `build.py`, not hand-drawn.
- **The demo is buttery.** 60 fps with bloom on a laptop; no jank on stage transitions.
- **One-sentence legibility.** A viewer understands "gravity makes free roads" from the terrain alone.
- **The coupling sells it.** Slider ↔ `C_J` number ↔ gates opening are visibly one thing.
- **The money shot lands.** Engine-vs-current side-by-side with a real fuel-saved percentage.

---

## 7. Build order

1. `physics/cr3bp.py` + tests (potential, Lagrange, Jacobi). 2. `orbits.py` (differential correction,
families). 3. `manifolds.py` (monodromy, tubes). 4. `connections.py` + `graph.py` (Poincaré, ride, routing).
5. `build.py` → JSON. 6. Frontend core (renderer, bloom, palette). 7. Stages 1→5. 8. Equation panel + route
bar. 9. Polish: tweens, grain, copy, README.
