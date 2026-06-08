# Multi-Agent ESG Data Extraction & Reconciliation Engine

An institutional-grade sustainability data extraction framework designed to process complex corporate Business Responsibility and Sustainability Reports (BRSR). 

## 🛠️ Architectural Thesis
This system leverages a highly optimized **Multi-Agent Swarm** pattern built on top of quantized open-source local LLMs (`DeepSeek-R1`). To completely bypass context window degradation and VRAM spikes during full-document processing, the engine programmatically slices target document layers into isolated, single-page sub-contexts before routing them to decoupled micro-agents.

## 📊 Core Capabilities & Precision Matrix
* **Hydrological Balancing (Water Sub-Agent):** Self-healing tabular parsing with integrated programmatic fallbacks to catch digit-clipping or token truncation failures.
* **Atmospheric Pollutant Auditing (Air Emissions Sub-Agent):** Cross-checks physical documents to accurately extract operational metrics (NOx, SOx, PM) that are inherently omitted from structured registries due to asset-light corporate scope exclusions.
* **Carbon Accounting (GHG Cargo Agent):** Employs semantic attention mapping to confidently extract non-standardized layout variables (Scope 1 & Scope 2 data) where traditional spatial-grid bounding box parsers fail.
* **Circular Economy Tracking (Waste Sub-Agent):** Extracts high-risk fluctuating material loop decimals with absolute mathematical perfection.
* **Deterministic Dual-Engine Scorecards:** Every AI extraction is audited side-by-side against a programmatic data extraction baseline inside a dedicated verification matrix, ensuring **100% data quality control** before report compilation.