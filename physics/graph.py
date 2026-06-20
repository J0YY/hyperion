"""Transport graph + routing.

Nodes are periodic orbits / Lagrange gateways / ports (LEO, LLO); edges are tube
connections (cheap heteroclinic hops) and insertion burns.  Each edge is weighted
by Delta-v and time of flight.  Routing across the network is a shortest-path
(Dijkstra) query on this weighted graph — chaining currents.
"""
from __future__ import annotations

import heapq


# Characteristic units for converting nondimensional quantities to physical ones.
CHAR = {
    "earth-moon": {"L_km": 384400.0, "V_kms": 1.02323, "T_days": 4.34256},
    "sun-earth": {"L_km": 1.49598e8, "V_kms": 29.784, "T_days": 58.1313},
}


def to_kms(dv_nondim, system_id):
    return dv_nondim * CHAR[system_id]["V_kms"]


def to_days(t_nondim, system_id):
    return t_nondim * CHAR[system_id]["T_days"]


def dijkstra(nodes, edges, source, target, weight="dv"):
    """Shortest path minimizing the chosen edge weight. Returns (path, cost)."""
    adj = {n["id"]: [] for n in nodes}
    for e in edges:
        adj[e["from"]].append((e["to"], e[weight], e))
        adj[e["to"]].append((e["from"], e[weight], e))   # tubes are bidirectional

    dist = {n["id"]: float("inf") for n in nodes}
    prev = {}
    dist[source] = 0.0
    pq = [(0.0, source)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == target:
            break
        if d > dist[u]:
            continue
        for v, w, e in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))

    if target not in prev and source != target:
        return None, float("inf")
    path = [target]
    while path[-1] != source:
        path.append(prev[path[-1]])
    path.reverse()
    return path, dist[target]


def build_graph(system_id, lagrange, orbits_by_family, connection):
    """Assemble a small transport graph for the demo.

    Nodes: LEO/LLO ports, the L1/L2 gateways, and one representative orbit per
    family.  Edges: insertion burns (port<->gateway) and the discovered tube
    connection (gateway<->gateway, near-zero dv).
    """
    nodes, edges = [], []

    def add_node(nid, label, pos, kind):
        nodes.append({"id": nid, "label": label, "pos": list(pos), "kind": kind})

    # Ports near the primaries.
    add_node("LEO", "Low-Earth Orbit", [-0.012, 0.0, 0.0], "port")
    add_node("LLO", "Low-Lunar Orbit", [0.9878, 0.0, 0.0], "port")

    # Gateways at L1 / L2.
    add_node("L1", "Earth–Moon L1", list(lagrange["L1"]["pos"]), "gateway")
    add_node("L2", "Earth–Moon L2", list(lagrange["L2"]["pos"]), "gateway")

    # Representative orbits as nodes hanging off each gateway.
    for fam, members in orbits_by_family.items():
        if not members:
            continue
        rep = members[len(members) // 2]
        gid = "L1" if "L1" in fam else "L2"
        nid = f"orbit:{fam}"
        add_node(nid, fam.replace("_", " "), rep["x0"][:3], "orbit")
        edges.append({"from": gid, "to": nid, "dv": 0.0, "tof": rep["period"], "kind": "tube"})

    # Insertion burns from the ports to the gateways (engineering estimates,
    # nondimensional).  The current route makes these the only real cost.
    edges.append({"from": "LEO", "to": "L1", "dv": 3.1 / CHAR[system_id]["V_kms"],
                  "tof": 1.2, "kind": "burn"})
    edges.append({"from": "LLO", "to": "L2", "dv": 0.65 / CHAR[system_id]["V_kms"],
                  "tof": 0.9, "kind": "burn"})

    # The discovered heteroclinic current L1 <-> L2: nearly free.
    dv = connection["match"]["dv"] if connection.get("match") else 0.02
    edges.append({"from": "L1", "to": "L2", "dv": float(dv), "tof": 3.0, "kind": "tube"})

    return {"nodes": nodes, "edges": edges}
