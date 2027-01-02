"""Exact CI witnesses for the Multiwell V2 structural census.

The original scientific census is still validated by its original model and
runtime. Each synthetic profile records its own recomputed values.
"""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

from experiments.lm_core import exact_tooling

# Execution authority a18f7e04. Require the reviewed mechanics independently
# of the runtime-specific numerical fingerprints below.
MODEL_SOURCE = exact_tooling.REPO_ROOT / "experiments/lm_core/nursery_multiwell_append_recall_v2/model.py"
MODEL_SHA256 = "75dd70297899e52e2ea409f4ee193085f7ddd89f4885c3ca6753c3a2a13471c4"
if MODEL_SOURCE.resolve(strict=True) != MODEL_SOURCE or exact_tooling.sha256_file(MODEL_SOURCE) != MODEL_SHA256:
    raise exact_tooling.RuntimeIdentityError("Multiwell V2 model source drift")

from experiments.lm_core.nursery_multiwell_append_recall_v2 import model



CENSUS_SHA256 = {
    exact_tooling.LINUX: "d689427f2000049c1b6e4470e797b87323f649c67b9bffafca10321b2662e78b",
    exact_tooling.MACOS: "882a7cb5c817fd8e8097c6243450572a33fdbd8752b465d503a13464674ae5e9",
}
EDGE_CURVATURE_SHA256 = "e586e4471441f02680917d7018932582586516bcb350ee470ce21959d4e65be6"
GRAPH_SHA256 = "1119ddacad923fd57349958d1d53edd0cd3658ef0332982c1858635e5cba1d1d"

# The census in source_guards of the committed result at
# experiments/lm_core/results/nursery_multiwell_append_recall_v2/governed-v2/result.json.
# Its original checksum verifies the four labeled fields and both eigenvalues
# in every row. No scientific inputs or observations outside that guard enter CI.
ORIGINAL_EXTREMA = (
    (1, 1, 0.3141756095163596, 1.4),
    (2, 1, 0.2112779627781123, 1.7325343986582797),
    (2, 2, 0.2112779627781123, 1.7325343986582797),
    (3, 1, 0.28155368725797664, 2.5440217038756594),
    (3, 2, 0.1692427336318413, 2.490975466314084),
    (3, 3, 0.28155368725797625, 2.544021703875658),
    (4, 1, 0.27490365832681507, 1.225),
    (4, 2, 0.24600237661647764, 3.129875113235567),
    (4, 3, 0.2460023766164772, 3.129875113235567),
    (4, 4, 0.27490365832681446, 1.2249999999999992),
    (5, 1, 0.2604877871133581, 1.9204924638950136),
    (5, 2, 0.18486821743084866, 1.5159675988259942),
    (5, 3, 0.21787692286611784, 5.548682624373104),
    (5, 4, 0.18486821743084908, 1.5159675988259953),
    (5, 5, 0.26048778711335724, 1.9204924638950085),
)


def _negative_eigenvalue_count(matrix: list[list[Fraction]], shift: Fraction) -> int:
    # Exact symmetric LDLᵀ elimination on the upper triangle. Sylvester's
    # law of inertia identifies negative pivots with eigenvalues below shift.
    upper = [row.copy() for row in matrix]
    for node in range(model.N):
        upper[node][node] -= shift
    negative = 0
    for index, row in enumerate(upper):
        pivot = row[index]
        model.require(pivot != 0, "structural spectrum certificate has a zero pivot")
        negative += pivot < 0
        for other in range(index + 1, model.N):
            multiplier = row[other] / pivot
            for column in range(other, model.N):
                upper[other][column] -= multiplier * row[column]
    return negative


def validate_structural_census() -> list[dict[str, Any]]:
    """Check a fresh synthetic census against its exact runtime and the original."""
    model.require(
        Path(model.__file__).resolve(strict=True) == MODEL_SOURCE
        and exact_tooling.sha256_file(MODEL_SOURCE) == MODEL_SHA256,
        "Multiwell V2 model source drift",
    )
    root = exact_tooling.toolchain_root(exact_tooling.REPO_ROOT)
    exact_tooling.authenticate_process(root)
    exact_tooling.verify_installed_numpy(root)
    rows = model.structural_census()
    model.require(
        model.sha256_bytes(model.stable_json_bytes(rows)) == CENSUS_SHA256[exact_tooling.HOST],
        "synthetic structural census digest drift",
    )
    original = [
        {
            "prefix": prefix,
            "address": address,
            "energy_abs": 0.0,
            "gradient_rms": 0.0,
            "transverse_min_eigenvalue": minimum,
            "transverse_max_eigenvalue": maximum,
        }
        for prefix, address, minimum, maximum in ORIGINAL_EXTREMA
    ]
    model.require(
        model.sha256_bytes(model.stable_json_bytes(original))
        == model.EXPECTED_STRUCTURAL_CENSUS_SHA256,
        "original structural census digest drift",
    )
    model.validate_graph()
    model.require(
        model.graph_census()["edge_rows_sha256"] == GRAPH_SHA256,
        "structural census graph digest drift",
    )
    curvatures = [
        model._edge_second_derivative(
            model._gap(model.harmonic_state(address)),
            model.Carrier("product", model.MemoryBank.prefix(prefix)),
        )
        for prefix, address, _, _ in ORIGINAL_EXTREMA
    ]
    model.require(
        model.digest_float64(curvatures) == EDGE_CURVATURE_SHA256,
        "structural census edge curvature digest drift",
    )

    # Certify both byte-identified spectra independently of Helmert and LAPACK.
    # This spectral bound is 100 times tighter than the preregistered minimum
    # precision. Both complete input censuses above must match byte for byte.
    radius = Fraction(1, 10**14)
    for row, recorded, weights in zip(rows, original, curvatures, strict=True):
        matrix = [[Fraction(0)] * model.N for _ in range(model.N)]
        for (left, right), weight in zip(model.EDGES, weights, strict=True):
            edge = Fraction(float(weight))
            model.require(edge > 0, "structural census curvature is not positive")
            matrix[left][left] += edge
            matrix[right][right] += edge
            matrix[left][right] = matrix[right][left] = -edge

        for bound, rank in (("min", 1), ("max", model.N - 1)):
            # The connected graph has one gauge eigenvalue at zero. The
            # first transverse eigenvalue is therefore at zero-based rank 1.
            field = f"transverse_{bound}_eigenvalue"
            reported = Fraction(row[field]), Fraction(recorded[field])
            lower = max(reported) - radius
            upper = min(reported) + radius
            model.require(
                0 < lower < upper
                and _negative_eigenvalue_count(matrix, lower) <= rank
                and _negative_eigenvalue_count(matrix, upper) > rank,
                f"structural spectrum drift at prefix {row['prefix']}, address {row['address']}, {field}",
            )
    return rows
