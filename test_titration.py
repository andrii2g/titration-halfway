import math
import unittest

from titration import (
    ACID_PRESETS,
    ACID_VOLUME_ML,
    BASE_MOLARITY,
    PKA,
    equivalence_volume_ml,
    solve_ph,
)


class TitrationTests(unittest.TestCase):
    def test_equivalence_matches_mole_balance_and_half_equivalence_is_near_pka(self):
        for acid_molarity, expected_volume_ml in zip(ACID_PRESETS, (12.5, 25.0)):
            with self.subTest(acid_molarity=acid_molarity):
                equivalence_ml = equivalence_volume_ml(acid_molarity)
                self.assertAlmostEqual(equivalence_ml, expected_volume_ml)
                acid_moles = acid_molarity * ACID_VOLUME_ML / 1000
                base_moles = BASE_MOLARITY * equivalence_ml / 1000
                self.assertAlmostEqual(acid_moles, base_moles, delta=1e-12)

                half_equivalence_ph = solve_ph(acid_molarity, equivalence_ml / 2)
                self.assertAlmostEqual(half_equivalence_ph, PKA, delta=0.01)

    def test_ph_increases_through_the_titration(self):
        for acid_molarity in ACID_PRESETS:
            with self.subTest(acid_molarity=acid_molarity):
                eq = equivalence_volume_ml(acid_molarity)
                volumes_ml = (0, eq / 2, eq - 0.005, eq, eq + 0.005, 35)
                values = [solve_ph(acid_molarity, volume_ml) for volume_ml in volumes_ml]
                self.assertTrue(all(left < right for left, right in zip(values, values[1:])))
                self.assertGreater(values[3], 7)

    def test_openstax_preset_agrees_with_worked_example(self):
        # OpenStax uses Ka = 1.8e-5 and rounded intermediate concentrations.
        for volume_ml, expected_ph in ((0, 2.87), (25.0, 8.72), (37.5, 12.30)):
            with self.subTest(volume_ml=volume_ml):
                self.assertAlmostEqual(solve_ph(0.1000, volume_ml), expected_ph, delta=0.02)

    def test_invalid_inputs_fail_clearly(self):
        for acid_molarity in (0, -0.0500, math.inf, math.nan):
            with self.subTest(acid_molarity=acid_molarity):
                with self.assertRaisesRegex(ValueError, "Acetic acid concentration"):
                    equivalence_volume_ml(acid_molarity)
                with self.assertRaisesRegex(ValueError, "Acetic acid concentration"):
                    solve_ph(acid_molarity, 0)

        for volume_ml in (-1, math.inf, math.nan):
            with self.subTest(volume_ml=volume_ml):
                with self.assertRaisesRegex(ValueError, "Added NaOH volume"):
                    solve_ph(0.0500, volume_ml)

        with self.assertRaisesRegex(ValueError, "does not bracket"):
            solve_ph(1e9, 0)
