"""Ideal aqueous equilibrium for acetic acid titrated with sodium hydroxide."""

import math


ACID_VOLUME_ML = 25.00
BASE_MOLARITY = 0.1000
ACID_PRESETS = (0.0500, 0.1000)
PKA = 4.76
KA = 10 ** -PKA
KW = 1e-14
PH_TOLERANCE = 1e-8


def equivalence_volume_ml(acid_molarity: float) -> float:
    """Return the NaOH volume needed to match the initial moles of acid."""
    if not math.isfinite(acid_molarity) or acid_molarity <= 0:
        raise ValueError("Acetic acid concentration must be finite and positive")
    return (acid_molarity / BASE_MOLARITY) * ACID_VOLUME_ML


def solve_ph(acid_molarity: float, added_base_ml: float) -> float:
    """Solve electroneutrality at the given volume of added NaOH."""
    if not math.isfinite(acid_molarity) or acid_molarity <= 0:
        raise ValueError("Acetic acid concentration must be finite and positive")
    if not math.isfinite(added_base_ml) or added_base_ml < 0:
        raise ValueError("Added NaOH volume must be finite and nonnegative")

    total_volume_ml = ACID_VOLUME_ML + added_base_ml
    total_acetate = acid_molarity * (ACID_VOLUME_ML / total_volume_ml)
    sodium = BASE_MOLARITY * (added_base_ml / total_volume_ml)

    def charge_residual(ph: float) -> float:
        hydrogen = 10 ** -ph
        hydroxide = KW / hydrogen
        acetate = total_acetate * (KA / (KA + hydrogen))
        return hydrogen + sodium - hydroxide - acetate

    lower_ph, upper_ph = 0.0, 14.0
    if charge_residual(lower_ph) < 0 or charge_residual(upper_ph) > 0:
        raise ValueError("Charge balance does not bracket a root between pH 0 and 14")

    # Increasing pH lowers hydrogen and raises hydroxide and acetate.
    while upper_ph - lower_ph > PH_TOLERANCE:
        middle_ph = (lower_ph + upper_ph) / 2
        if charge_residual(middle_ph) > 0:
            lower_ph = middle_ph
        else:
            upper_ph = middle_ph

    return (lower_ph + upper_ph) / 2
