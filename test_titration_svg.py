from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

from titration import ACID_PRESETS, equivalence_volume_ml, solve_ph
from titration_svg import main, sample_volumes_ml


SVG = {"svg": "http://www.w3.org/2000/svg"}


class TitrationSvgTests(unittest.TestCase):
    def test_sampled_curves_include_landmarks_and_increase(self):
        for acid_molarity in ACID_PRESETS:
            with self.subTest(acid_molarity=acid_molarity):
                equivalence_ml = equivalence_volume_ml(acid_molarity)
                volumes_ml = sample_volumes_ml(equivalence_ml)
                self.assertEqual((volumes_ml[0], volumes_ml[-1]), (0, 35))
                self.assertIn(equivalence_ml / 2, volumes_ml)
                index = volumes_ml.index(equivalence_ml)
                self.assertAlmostEqual(equivalence_ml - volumes_ml[index - 1], 0.001)
                self.assertAlmostEqual(volumes_ml[index + 1] - equivalence_ml, 0.001)
                values = [solve_ph(acid_molarity, volume_ml) for volume_ml in volumes_ml]
                self.assertTrue(all(left < right for left, right in zip(values, values[1:])))

    def test_generated_svg_contains_both_curves_and_all_landmarks(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "chart.svg"
            main([str(path)])
            root = ET.parse(path).getroot()

        self.assertEqual(root.tag, f"{{{SVG['svg']}}}svg")
        self.assertEqual(root.attrib["role"], "img")
        curves = root.findall("svg:polyline", SVG)
        self.assertEqual(len(curves), 2)
        self.assertNotEqual(curves[0].get("stroke-dasharray"), curves[1].get("stroke-dasharray"))
        markers = root.findall(".//svg:g[@class='landmark']", SVG)
        self.assertEqual(
            [marker.findtext("svg:title", namespaces=SVG) for marker in markers],
            [
                "Half-equivalence, 6.25 mL, pH 4.7608",
                "Equivalence, 12.50 mL, pH 8.6415",
                "Half-equivalence, 12.50 mL, pH 4.7605",
                "Equivalence, 25.00 mL, pH 8.7295",
            ],
        )
