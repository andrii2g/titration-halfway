"""Generate a standalone SVG of the two acetic acid titrations."""

import argparse
from pathlib import Path
import xml.etree.ElementTree as ET

from titration import (
    ACID_PRESETS,
    ACID_VOLUME_ML,
    BASE_MOLARITY,
    PKA,
    equivalence_volume_ml,
    solve_ph,
)


WIDTH, HEIGHT = 960, 600
LEFT, RIGHT = 82, 910
TOP, BOTTOM = 140, 511
MAX_VOLUME_ML = 35
MAX_PH = 14
CURVE_COLORS = ("#126782", "#a34028")


def sample_volumes_ml(equivalence_ml: float) -> list[float]:
    """Include a 0.05 mL grid, exact landmarks, and finer points near equivalence."""
    volumes = {step / 20 for step in range(MAX_VOLUME_ML * 20 + 1)}
    volumes.update((equivalence_ml / 2, equivalence_ml))
    for offset_ml in (0.001, 0.005, 0.01, 0.025):
        volumes.update((equivalence_ml - offset_ml, equivalence_ml + offset_ml))
    return sorted(volumes)


def plot_x(volume_ml: float) -> float:
    return LEFT + (RIGHT - LEFT) * volume_ml / MAX_VOLUME_ML


def plot_y(ph: float) -> float:
    return BOTTOM - (BOTTOM - TOP) * ph / MAX_PH


def label(parent: ET.Element, x: float, y: float, value: str, **attributes: str) -> ET.Element:
    node = ET.SubElement(parent, "text", x=f"{x:.3f}", y=f"{y:.3f}", attrib=attributes)
    node.text = value
    return node


def line(parent: ET.Element, x1: float, y1: float, x2: float, y2: float, **attributes: str) -> None:
    ET.SubElement(parent, "line", attrib={
        "x1": f"{x1:.3f}", "y1": f"{y1:.3f}",
        "x2": f"{x2:.3f}", "y2": f"{y2:.3f}", **attributes,
    })


def draw_axes(svg: ET.Element) -> None:
    axes = ET.SubElement(svg, "g", {"class": "axes"})
    for ph in range(0, MAX_PH + 1, 2):
        y = plot_y(ph)
        line(axes, LEFT, y, RIGHT, y, **{"class": "grid"})
        label(axes, LEFT - 12, y + 5, str(ph), **{"text-anchor": "end"})
    for volume_ml in range(0, MAX_VOLUME_ML + 1, 5):
        x = plot_x(volume_ml)
        line(axes, x, TOP, x, BOTTOM, **{"class": "grid"})
        label(axes, x, BOTTOM + 24, str(volume_ml), **{"text-anchor": "middle"})

    line(axes, LEFT, TOP, LEFT, BOTTOM, **{"class": "axis"})
    line(axes, LEFT, BOTTOM, RIGHT, BOTTOM, **{"class": "axis"})
    label(axes, (LEFT + RIGHT) / 2, BOTTOM + 57, f"{BASE_MOLARITY:.4f} M NaOH added (mL)", **{
        "class": "axis-title", "text-anchor": "middle",
    })
    label(axes, 29, (TOP + BOTTOM) / 2, "pH", **{
        "class": "axis-title", "text-anchor": "middle",
        "transform": f"rotate(-90 29 {(TOP + BOTTOM) / 2})",
    })

    y = plot_y(PKA)
    line(axes, LEFT, y, RIGHT, y, **{"class": "pka-guide"})
    label(axes, RIGHT - 8, y - 8, f"pKa {PKA:.2f}", **{"text-anchor": "end"})


def draw_marker(
    parent: ET.Element,
    volume_ml: float,
    ph: float,
    color: str,
    *,
    half: bool,
) -> None:
    x, y = plot_x(volume_ml), plot_y(ph)
    kind = "Half-equivalence" if half else "Equivalence"
    marker = ET.SubElement(parent, "g", {"class": "landmark", "fill": color})
    ET.SubElement(marker, "title").text = f"{kind}, {volume_ml:.2f} mL, pH {ph:.4f}"

    if half:
        ET.SubElement(marker, "circle", cx=f"{x:.3f}", cy=f"{y:.3f}", r="5")
        line(marker, x, y + 6, x, y + 20, stroke=color)
        text_x, text_y, anchor = x, y + 36, "middle"
    else:
        points = ((x, y - 7), (x + 7, y), (x, y + 7), (x - 7, y))
        ET.SubElement(marker, "polygon", points=" ".join(f"{px:.3f},{py:.3f}" for px, py in points))
        line(marker, x - 6, y - 3, x - 24, y - 22, stroke=color)
        text_x, text_y, anchor = x - 29, y - 25, "end"

    label(marker, text_x, text_y, kind, **{"class": "landmark-name", "text-anchor": anchor})
    label(marker, text_x, text_y + 18, f"{volume_ml:.2f} mL · pH {ph:.4f}", **{
        "class": "landmark-value", "text-anchor": anchor,
    })


def make_svg() -> ET.Element:
    svg = ET.Element("svg", {
        "xmlns": "http://www.w3.org/2000/svg",
        "width": str(WIDTH), "height": str(HEIGHT), "viewBox": f"0 0 {WIDTH} {HEIGHT}",
        "role": "img", "aria-labelledby": "title description",
    })
    ET.SubElement(svg, "title", id="title").text = "Acetic acid titration"
    ET.SubElement(svg, "desc", id="description").text = (
        "Modeled titration of two 25 mL acetic acid samples with 0.1000 M sodium hydroxide. "
        "The 0.0500 M and 0.1000 M samples reach equivalence at 12.50 and 25.00 mL, "
        "respectively. Both half-equivalence points lie near pH 4.76."
    )
    ET.SubElement(svg, "style").text = """
    text { font-family: system-ui, 'Segoe UI', sans-serif; }
    .title { fill: #182b34; font-size: 32px; font-weight: 700; }
    .subtitle, .legend { fill: #40535c; font-size: 15px; }
    .axes { fill: #40535c; font-size: 14px; }
    .axis { stroke: #61727a; }
    .axis-title { fill: #182b34; font-size: 16px; font-weight: 600; }
    .grid { stroke: #e5eaec; }
    .pka-guide { stroke: #71858e; stroke-dasharray: 4 5; }
    .curve { fill: none; stroke-width: 2.8; stroke-linejoin: round; stroke-linecap: round; }
    .landmark circle, .landmark polygon { stroke: #fff; stroke-width: 1.5; }
    .landmark-name, .landmark-value { paint-order: stroke; stroke: #fff; stroke-width: 4px; }
    .landmark-name { font-size: 14px; font-weight: 700; }
    .landmark-value { font-size: 13px; }
    """
    ET.SubElement(svg, "rect", width="100%", height="100%", fill="#fff")
    label(svg, LEFT, 58, "Acetic acid titration", **{"class": "title"})
    label(svg, LEFT, 88, f"{ACID_VOLUME_ML:.2f} mL samples · Ideal aqueous equilibrium", **{
        "class": "subtitle",
    })
    draw_axes(svg)

    legend = ET.SubElement(svg, "g", {"class": "legend"})
    markers = []
    for index, (acid_molarity, color) in enumerate(zip(ACID_PRESETS, CURVE_COLORS)):
        dash = {} if index == 0 else {"stroke-dasharray": "8 5"}
        legend_x = RIGHT - 386 + index * 194
        line(legend, legend_x, 109, legend_x + 30, 109, stroke=color, **{"class": "curve", **dash})
        label(legend, legend_x + 39, 114, f"{acid_molarity:.4f} M acetic acid")

        equivalence_ml = equivalence_volume_ml(acid_molarity)
        volumes_ml = sample_volumes_ml(equivalence_ml)
        points = " ".join(
            f"{plot_x(volume_ml):.3f},{plot_y(solve_ph(acid_molarity, volume_ml)):.3f}"
            for volume_ml in volumes_ml
        )
        curve = ET.SubElement(svg, "polyline", {
            "class": "curve", "points": points, "stroke": color, **dash,
        })
        ET.SubElement(curve, "title").text = f"{acid_molarity:.4f} M acetic acid"
        markers.append((acid_molarity, color, equivalence_ml))

    annotations = ET.SubElement(svg, "g")
    for acid_molarity, color, equivalence_ml in markers:
        half_ml = equivalence_ml / 2
        draw_marker(annotations, half_ml, solve_ph(acid_molarity, half_ml), color, half=True)
        draw_marker(annotations, equivalence_ml, solve_ph(acid_molarity, equivalence_ml), color, half=False)
    return svg


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", default=Path("titration.svg"),
                        help="output path (default: titration.svg)")
    args = parser.parse_args(argv)

    tree = ET.ElementTree(make_svg())
    ET.indent(tree, space="  ")
    tree.write(args.output, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
