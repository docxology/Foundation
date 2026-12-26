# Versioning, citation, and releases

Foundation's repository metadata currently declares version `0.1.0-draft`, aligned
across:

- `pyproject.toml` `[project].version`
- `CITATION.cff` `version` (with `date-released: 2026-11-24`)
- newest released `CHANGELOG.md` heading (`[0.1.0-draft]`)
- `docs/manuscript/config.yaml` `paper.version`

Verify alignment with:

```bash
python3 scripts/check_versioning.py --root .
```

## Licensing

LICENSE defines a three-part per-file licensing scheme: Apache-2.0 for Lean proofs,
build manifests, and axiom configuration; CC-BY-4.0 for documentation, lab records,
and generated views; AGPL-3.0-only for executable scripts unless a file declares
another SPDX header. Keep this scheme intact in metadata updates.

## Release notes

Compliance and metadata changes are recorded in `CHANGELOG.md` and
`docs/releases/v0.1.0-draft.md`. Tags, published PDFs, and DOIs must not be moved
or invented; any release action requires maintainer authorization. The Lean proof
library, registry, experiments, and licensing terms are unchanged by the
documentation/tooling compliance adoption.
