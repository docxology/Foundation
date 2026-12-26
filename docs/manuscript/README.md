# Foundation standard manuscript companion

This directory holds a concise, factual repository companion manuscript for the
docxology public-repository standard. It is separate from the existing research
papers, experiments, and generated views elsewhere in Foundation, which retain
their own provenance.

- `config.yaml` — metadata, version `0.1.0-draft`, authors, ordered `files`
- `references.bib` — bibliography
- `00_abstract.md` … `04_limits.md`, `99_references.md` — ordered sections
- `figures/README.md` — reserved figure note; no new claims/figures are invented

The manuscript does not assert new empirical findings. It summarizes the existing
proof library and evidence boundaries documented in `README.md`, `docs/INDEX.md`,
`generated/registry.yaml`, and `experiments/README.md`.

Build and verify offline with `scripts/render_manuscript.py`; rendered outputs
stay under ignored `output/manuscript/`. See
[../guides/manuscript-rendering.md](../guides/manuscript-rendering.md).
