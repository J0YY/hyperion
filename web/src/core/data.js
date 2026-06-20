// Data loading. Fetches the precomputed CR3BP geometry (built offline by
// physics/build.py) from /data and exposes parsed systems.

const BASE = import.meta.env.BASE_URL || '/';

export async function loadManifest() {
  const res = await fetch(`${BASE}data/manifest.json`);
  if (!res.ok) throw new Error('failed to load manifest.json');
  return res.json();
}

export async function loadSystem(file) {
  const res = await fetch(`${BASE}data/${file}`);
  if (!res.ok) throw new Error(`failed to load ${file}`);
  return res.json();
}

// Load manifest + the default system in one shot.
export async function bootstrapData() {
  const manifest = await loadManifest();
  const def = manifest.systems.find((s) => s.id === manifest.default) || manifest.systems[0];
  const system = await loadSystem(def.file);
  return { manifest, meta: def, system };
}
