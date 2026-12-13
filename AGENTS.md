# Instructions for future maintainers and coding agents

Start with [docs/RECOVERY_RESEARCH.md](docs/RECOVERY_RESEARCH.md), the detailed engineering handover, before modifying code. Read [docs/v8_repair_windows.csv](docs/v8_repair_windows.csv) for the exact final repair plan and [tools/recovery_core.py](tools/recovery_core.py) for the published core.

- The approved December 2026 Blueshift v8 listening master is frozen. New discs and algorithm experiments should have independent outputs. Do not overwrite or automatically reprocess the published case.
- Keep immutable source rips, original confidence mask and archival recovery separate from estimated listening output. A matching donor or multiple identical rips do not prove original PCM. Do not describe estimated samples as bit-perfect recovery.
- Preserve physical drive identity, local timing maps, candidate provenance, uncertainty, sample units and zero-based half-open intervals. Never apply the Blueshift-specific offsets and windows to arbitrary discs.
- Validate on synthetic signals with known ground truth and independent holdouts; check roundtrip PCM hashes and untouched regions. Listening evaluation complements numerical metrics.
- Do not commit any music, encoded PCM, donor recordings or third-party artwork. MIT applies to the project's software and associated original documentation, not those assets.
- Ask the owner for the historical local archives listed in the engineering record if required. The repository is not currently a complete reproducible v2–v8 pipeline. Clearly identify any missing source, configuration or evidence; do not invent experimental results.
- Keep the technical handover updated when implementation, assumptions, tests or file formats change. The public website is independently hosted; repository changes must not be presented as website deployments.
