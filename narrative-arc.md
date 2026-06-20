Why it's impossible today (and this is the whole reason the premise matters): These pathways live inside the three-body problem — the chaotic gravitational field where tiny changes in your starting point explode into wildly different destinations. Finding the special trajectories that thread the currents means searching that chaos at brutal resolution. Mission designers do it painstakingly, one route at a time, exploring a sliver of the possibility space. Most of the network is uncharted not because the physics is unknown — Newton handed it to us 300 years ago — but purely because the search costs more compute than anyone can spend. We are using a hand-drawn sketch of a continent's highways.
Why this is the only path: You can't shortcut this with better engines, more money, or new materials. The routes physically exist right now; the single thing standing between us and using them is the cost of the search. That's what makes it the perfect "infinite compute" project — the bottleneck isn't energy or engineering, it's literally cycles. Scarcity-world aerospace will keep finding routes one at a time forever. Only free compute charts the whole ocean.
The payoff / so-what: Cheap access to the entire solar system. Getting cargo to Mars, the asteroid belt, and the moons of Jupiter and Saturn for a fraction of the fuel — which is the thing that actually makes settlement economically possible. Fuel is the tyranny of spaceflight; the currents break it.
Tagline for your title slide: "The cheapest roads through space already exist. Gravity built them. We just couldn't afford to find them — until now."

Research framework spec
The physical model: the Circular Restricted Three-Body Problem (CR3BP)
This is your honest core. The full solar system is the infinite-compute version; the CR3BP is the laptop-scale miniature that produces all the real structures (currents, gateways, tubes) at small scale. It's the genuine mathematical foundation of the Interplanetary Transport Network — not a toy stand-in.
Setup. Two massive bodies (the "primaries" — e.g. Sun + Earth, or Earth + Moon) orbit their shared center of mass in circles. A spacecraft, too light to affect them, moves in their combined gravity. You work in a rotating reference frame that spins with the two primaries, so they sit still and the math becomes time-independent.
Nondimensionalize so total mass = 1, primary separation = 1, rotation rate = 1. The one parameter that defines the whole system is the mass ratio:
μ = m₂ / (m₁ + m₂)        (Sun–Earth: μ ≈ 3.0e-6 ; Earth–Moon: μ ≈ 0.0123)

Large primary (mass 1−μ) sits at (−μ, 0, 0); small primary (mass μ) at (1−μ, 0, 0).
Equation 1 — the effective potential (gravity from both bodies plus the centrifugal term from the rotating frame):
Ω(x,y,z) = ½(x² + y²) + (1−μ)/r₁ + μ/r₂ + ½μ(1−μ)

  r₁ = √((x+μ)²   + y² + z²)      distance to large primary
  r₂ = √((x−1+μ)² + y² + z²)      distance to small primary

The ½(x²+y²) is the centrifugal hill; the two 1/r terms are the gravity funnels.
Equation 2 — the equations of motion (the 2ẏ, 2ẋ terms are the Coriolis force from the rotating frame — this is what makes the dynamics interesting):
ẍ − 2ẏ = ∂Ω/∂x
ÿ + 2ẋ = ∂Ω/∂y
z̈      = ∂Ω/∂z

Equation 3 — the Jacobi constant (the single conserved quantity — the "energy currency" of the entire network):
C_J = 2Ω(x,y,z) − (ẋ² + ẏ² + ż²)

Conserved along every trajectory. This one number is the key to everything below.
The five structures you compute (and what each one is in the narrative)
1 — The energy landscape (the terrain). Just Ω(x,y) itself. Plotted as a height-field it shows two funnels (the gravity wells of the primaries) and a raised rim (centrifugal). This is "the terrain of space," and it makes the whole concept visible in one image.
2 — Lagrange points (the mountain passes). The five equilibria where the gradient of Ω vanishes — where a spacecraft can sit still in the rotating frame. Find the three collinear ones (L1, L2, L3, on the x-axis) by Newton-solving:
x − (1−μ)(x+μ)/r₁³ − μ(x−1+μ)/r₂³ = 0

in the three x-intervals. The triangular ones are closed-form: L4, L5 = (½−μ, ±√3/2). The collinear points L1 and L2 are saddle points — the low passes in the energy terrain between the regions around each body. They are the doorways.
3 — Zero-velocity surfaces (the gates opening). Set velocity to zero in the Jacobi constant: the surface 2Ω(x,y,z) = C_J is the wall the spacecraft cannot cross at that energy. At high C_J (low energy), the accessible region is sealed around one primary. As you lower C_J, a neck opens at L1, then L2, then L3 — gateways unlocking between regions, in that exact order. This is your energy slider's payoff: watch the gates open at the Lagrange passes.
4 — Periodic orbits around the passes (the on-ramps). Around each collinear point sit families of unstable periodic orbits — planar Lyapunov orbits and 3D halo orbits. Get them by linearizing near the Lagrange point for an initial guess, then differential correction (a shooting method: integrate, measure how far from closing, adjust, repeat until the orbit closes on itself). Sweep the family across a range of C_J. These orbits are the network's interchange stations.
5 — Invariant manifolds (the currents themselves — your hero object). This is the actual highway. Each unstable periodic orbit has two tube-shaped manifolds:
the stable manifold — trajectories that spiral onto the orbit for free, and
the unstable manifold — trajectories that get flung off it for free.
Compute them like this: integrate the orbit while propagating the state-transition (monodromy) matrix over one period; its eigenvalues come in reciprocal pairs. The eigenvalue > 1 is the unstable direction, < 1 the stable direction. Take many points around the orbit, nudge each by a tiny ε along the stable eigenvector and integrate backward in time → the stable tube; nudge along the unstable eigenvector and integrate forward → the unstable tube. The bundle of trajectories sweeps out a tube in space. A spacecraft inside the stable tube gets funneled to the orbit with engines off. On the unstable tube, it gets carried away toward the next region. Zero fuel. These tubes are the currents.
The transport network: stitching currents into routes
Where the unstable tube of one orbit intersects the stable tube of another, a spacecraft can coast from one to the other for nearly nothing — a heteroclinic connection. Detect these with a Poincaré section: pick a plane, record where each tube's trajectories pierce it, and look for an unstable-tube crossing that lands on top of a stable-tube crossing (matching position and velocity). Each match is a free transfer.
Assemble the graph: nodes = periodic orbits (and Lagrange gateways), edges = tube connections, each edge weighted by the tiny Δv needed to hop tubes and the travel time. Routing across the solar system becomes a shortest-path query on this graph — "cheapest path from low-Earth orbit to a Europa orbit" — answered by chaining currents.
The honest scaling — what the premise actually changes
State this explicitly; it's your intellectual integrity and the answer to "why does this need infinite compute."
Laptop core (what you build): one or two three-body systems (Sun–Earth, Earth–Moon), a handful of orbit families, manifold tubes at moderate resolution, and a few discovered connections. Runs in seconds to minutes. Same code, same physics.
The premised-world version (what you narrate): tile the entire solar system as overlapping three-body systems (Sun-with-each-planet, each-planet-with-each-moon — the "patched three-body" decomposition), compute every periodic-orbit family across every energy level, generate all manifold tubes, exhaustively find all heteroclinic and homoclinic connections, assemble one giant weighted graph of the whole solar system, then refine each candidate route under the full N-body dynamics. That last sweep — searching the entire chaotic field for every current and every junction — is the part that's intractable today. Only resolution changes. The method is identical. That's the whole claim: we don't lack the physics or the algorithm; we lack the cycles, and the premise hands them to us.
