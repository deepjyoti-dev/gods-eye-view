# gods-eye-view 🌐

**Open-source 3D geospatial intelligence & real-time spatial awareness dashboard.**  
Unify live aviation, maritime, orbital, weather, environmental, and infrastructure telemetry onto a single interactive globe—built with a modular Vite/JavaScript frontend, a Node.js provider backend, and native **Model Context Protocol (MCP)** integration for AI agents.

---

## ✨ Key Features

- **Real-Time Multi-Layer Globe:** Combine aircraft (OpenSky, ADSB.lol, local ADS-B receivers), maritime vessels (AIS), satellites & launches (CelesTrak, Launch Library), wildfire hotspots (FIRMS), wind/weather grids (GFS/IFS), earthquakes, submarine cables, public transit, bikeshare (GBFS), global radio, street-level imagery (Mapillary), and regional CCTV feeds.
- **3D Assets & Director Mode:** Ships with reusable `.glb` models (`public/models/`), event replay packs, hybrid world/screen annotations (`src/annotations/`), and scripted camera flythroughs with shareable scene documents.
- **AI-Native & Voice-Ready (MCP):** Built-in MCP server (`server/mcp/`) lets AI coding agents and voice assistants query active layers, steer the camera, and annotate regions programmatically.
- **Zero-Cost Local-First Overlay:** Pair with `gods-eye-view-free-bundle.zip` to run local Ollama inference (`11434`) and a SQLite WAL caching proxy (`8787`) that enforces host allowlisting and prevents upstream `429` rate limits.
- **One-Click & Developer Friendly:** Includes Pinokio launcher configs (`pinokio/`), strict module-boundary checks, unit tests, and automated QA scripts (`scripts/qa-*.mjs`).

---

## 🗂️ Repository Layout

```text
gods-eye-view-main/
├── src/                  # 3D globe viewer, layers, camera verbs, annotations
├── server/
│   ├── providers/        # Live feed adapters (aviation, space, AIS, CCTV, weather)
│   └── mcp/              # Built-in Model Context Protocol (MCP) server
├── public/               # 3D .glb models, event replay packs, icons
├── config/               # Regional CCTV source catalogs
├── pinokio/              # One-click local install & launch scripts
├── scripts/              # Build utilities, QA suites, voice benchmarks
└── docs/                 # Architecture, MCP setup, and data source guides
```

---

## 🚀 Quickstart

### 1. Standard Setup
```bash
git clone https://github.com/<your-username>/gods-eye-view.git
cd gods-eye-view
npm install
cp .env.example .env
npm run dev
```

### 2. Free Local-First Stack (Optional Recommended)
Extract `gods-eye-view-free-bundle.zip` into the same workspace as `gods-eye-view-main/`:

```bash
# Start local Ollama (11434) + SQLite WAL caching proxy (8787)
docker compose -f godseye-free-overlay/docker-compose.free.yml up -d

# Verify Node/Docker toolchain, Ollama, cache proxy, and archive integrity
python3 godseye-free-overlay/godseye_free_doctor.py --archive gods-eye-view-main.zip
```

---

## 🔌 Connect to an MCP Client

Add the built-in stdio MCP server to your AI client configuration (Claude Code, Cursor, Gemini CLI, etc.):

```json
{
  "mcpServers": {
    "gods-eye-view": {
      "command": "node",
      "args": ["server/mcp/stdio.js"]
    }
  }
}
```

---

## 🛠️ Verification & QA

```bash
# Run unit tests
node scripts/run-unit-tests.mjs

# Check environment & provider setup
node scripts/setup-doctor.mjs
```

---

## 📄 License

See `LICENSE` and `THIRD_PARTY_NOTICES.md` in the repository root for license and data-source attribution details.
