# Manuscript rendering

The standard manuscript sources live in `docs/manuscript/`:

- `config.yaml` — title, version `0.1.0-draft`, authors, ordered `files`, and public
  repository publication metadata
- `references.bib` — bibliography records for the manuscript
- numbered sections listed in `files`
- `figures/` — reserved figure notes; no new figures are invented here

Validate, render Markdown/HTML, and verify digests offline:

```bash
python3 scripts/render_manuscript.py --root . --validate-only
python3 scripts/render_manuscript.py --root . --formats md,html --output-dir output/manuscript
python3 scripts/render_manuscript.py --root . --check
```

Rendered outputs live under `output/manuscript/` (git-ignored, regenerable) and
must not be hand-edited. The standard manuscript is a factual software/repository
companion; it points to the existing Lean registry, README, docs index, and
experiment records rather than duplicating or inventing research claims. The
repository's existing publication PDFs and editions under `papers/` and `docs/`
retain their own provenance and are untouched.
