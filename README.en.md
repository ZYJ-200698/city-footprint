# city-footprint

> Light up every city you've visited on a map. Data never leaves your device.

> [中文 README](README.md) · Live Demo: [https://zyj-200698.github.io/city-footprint/](https://zyj-200698.github.io/city-footprint/)

<p align="center">
  <img src="docs/screenshots/china-map.jpeg" width="32%" alt="China footprint map">
  <img src="docs/screenshots/world-map.jpeg" width="32%" alt="World footprint map">
  <img src="docs/screenshots/footprint-stats.jpeg" width="32%" alt="Footprint stats">
</p>

## What it is

An offline-first PWA (installable on iOS and Android home screens, works offline) with a Capacitor 8 native wrapper (`src/native.js`, `src/privacy.html`) for iOS and Android builds. No backend, no accounts, and no telemetry.

## Features

- **Visited map** — tap a province on the China map, drill down to cities, and mark "I've been here"; the city lights up and province saturation scales with coverage. World map marks by country.
- **Wish list** — places you want to go, rendered with a dashed border so they read differently from places you've visited.
- **Nearby Discovery** — from your geolocation, a tap on the map, or an offline village name search, list every village within 5 / 10 / 20 / 50 km sorted by distance:
  - **736,156 village points across 33 provincial units of China** (~42.2 MB total), partitioned into per-province JSON files loaded on demand.
  - **Offline village name search** via a 2-character prefix + FNV-1a 32-bit hash-bucketed static index (**736,108** indexed points, **137,374** prefixes across **1,024** JSON buckets, every bucket < 3 MB; each search fetches only 1 bucket and loads zero full province files).
- **Stats & share card** — visited cities, trips, China progress (`x/370`), world progress (`x/111`), yearly timeline, and a one-tap share image composer.
- **Notes & photos** — records stored in `localStorage`, compressed photos stored locally in `IndexedDB`.
- **Backup** — full JSON export / import.

## Technical notes

- **Zero-framework frontend**: vanilla HTML/CSS/JS (`src/app.js`, `src/styles.css`, `src/index.html`, `src/native.js`, `src/privacy.html`) + local ECharts 5.6.0 (`src/lib/echarts.min.js`) + Service Worker (`src/sw.js`) for full offline caching.
- **Village dataset boundaries**: sourced from the third-party open collection [`china-village-boundaries`](https://github.com/thedavidweng/china-village-boundaries) (CC0 declaration with an unclear original rights holder). Treated strictly as **reference data** — not authoritative and not for navigation. Coverage is **84.1%** of the upstream 875,140 record count; Hong Kong (`5,571` points) mixes census units and constituencies rather than representing a complete village gazetteer.
- **Coordinate verification**: all village coordinates are normalised to GCJ-02, with WGS84 → GCJ-02 conversion applied to browser geolocation and verified empirically against prefecture polygons (0.25% outside before conversion → 0.08% after).
- **Reproducible data pipeline**:
  - `tools/village/build_provinces.py` reads ZIP central directories over HTTP Range requests to stream only `.shp`/`.dbf` members from 7.58 GB of provincial archives.
  - `tools/build_village_search.py` compiles the 1,024-bucket FNV-1a prefix search index (`assets/data/village/search/`).

## Run locally

```bash
python -m http.server 8770 --directory dist --bind 127.0.0.1
# open http://127.0.0.1:8770/
```

## Tests

Headless Playwright and pipeline suites in `tests/`:

- `tests/verify25.py` — full regression suite across all 33 provincial datasets
- `tests/verify_search.py` — offline prefix search, single-bucket loading, concurrency, and offline checks
- `tests/verify_native.py` — Capacitor 8 native bridge & privacy gate checks
- `tests/verify_village_pipeline.py` — village extraction & coordinate verification pipeline tests
- `tests/verify_live.py` — live deployed URL smoke check

## License

Code is licensed under the [MIT License](LICENSE) (`Copyright (c) 2026 ZYJ-200698`).  
Village point data under `assets/data/village/` comes from a third-party open compilation and remains governed by its upstream terms (reference only).
