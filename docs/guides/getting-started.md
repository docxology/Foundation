# Getting started with Foundation

Foundation is the Lean 4 proof library and open research laboratory of
[Coherence Lattice](https://coherence.greenloom.org/). Start with the
[repository README](../../README.md), [agent guide](../../AGENTS.md), and the
[documentation map](../README.md).

## Read first

- [Categorized documentation index](../INDEX.md)
- [Repository standard](../repository-standard.md)
- [Contribution guide](../../CONTRIBUTING.md)
- [Open problems](../../OPEN_PROBLEMS.md) and [vision](../../VISION.md)

## Run the lightweight local checks

From the repository root, with Python 3.11+ and PyYAML available:

```bash
PYTHON=python3 ./run.sh
```

See [verification.md](../verification.md) for each command, expected results, and
the heavy Lean/Mathlib prerequisites for the full `foundation-ci` gates.
