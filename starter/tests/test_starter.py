"""The tests of starter."""

import inkex

from test import DRAWING, run_inkex, run_inkscape


def squares(svg):
    return [rect for rect in svg.descendants().filter(inkex.Rectangle)
            if rect.get("id", "").startswith("starter")]


def test_square(module, folder):
    """A 40 px square, in the middle of the 200 × 100 page."""
    svg = run_inkex(module, "Starter", ["--size=40"], DRAWING)
    [square] = squares(svg)
    assert (square.left, square.top, square.width, square.height) == (
        80, 30, 40, 40), square.attrib
    assert square.style["fill"] == module.COLOR


def test_in_inkscape(module, folder):
    """The default size, from the .inx, run by Inkscape itself."""
    svg = run_inkscape(folder, "org.aljazmc.starter.noprefs", DRAWING)
    [square] = squares(svg)
    assert square.width == 100, square.attrib
