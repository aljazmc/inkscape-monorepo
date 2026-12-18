"""Tests an extension twice: its effect run with inkex on a drawing, and the
extension installed into Inkscape and run there on a virtual display.

    python3 test.py <extension>"""

import importlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
from xml.etree import ElementTree

import inkex

ROOT = os.path.dirname(os.path.abspath(__file__))
DRAWING = b"""<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100"
    viewBox="0 0 200 100"/>
"""
INX = "{http://www.inkscape.org/namespace/inkscape/extension}"


def extension():
    if len(sys.argv) != 2:
        sys.exit("usage: python3 test.py <extension>")
    name = sys.argv[1]
    folder = os.path.join(ROOT, name)
    if not os.path.isfile(os.path.join(folder, name + ".inx")):
        sys.exit(f"extension not found: {name}")
    return name, folder


def run_inkex(module, cls, args, drawing):
    """The drawing after the effect, run as Inkscape runs it."""
    with tempfile.NamedTemporaryFile(suffix=".svg") as source:
        source.write(drawing)
        source.flush()
        output = io.BytesIO()
        getattr(module, cls)().run([*args, source.name], output=output)
    return inkex.load_svg(output.getvalue()).getroot()


def run_inkscape(name, folder, action, drawing):
    """The drawing after the extension, installed and run in Inkscape."""
    with tempfile.TemporaryDirectory() as home:
        extensions = os.path.join(home, ".config", "inkscape", "extensions")
        shutil.copytree(folder, os.path.join(extensions, name),
                        ignore=shutil.ignore_patterns("__pycache__"))
        source = os.path.join(home, "in.svg")
        target = os.path.join(home, "out.svg")
        with open(source, "wb") as file:
            file.write(drawing)
        subprocess.run(
            ["xvfb-run", "-a", "inkscape", source,
             f"--actions={action};export-filename:{target};export-do"],
            env={**os.environ, "HOME": home}, check=True,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return inkex.load_svg(target).getroot()


def squares(svg):
    return [rect for rect in svg.descendants().filter(inkex.Rectangle)
            if rect.get("id", "").startswith("starter")]


def test_starter(module, name, folder):
    """A 40 px square, in the middle of the 200 × 100 page."""
    svg = run_inkex(module, "Starter", ["--size=40"], DRAWING)
    [square] = squares(svg)
    assert (square.left, square.top, square.width, square.height) == (
        80, 30, 40, 40), square.attrib
    assert square.style["fill"] == module.COLOR

    # the default size, from the .inx, run by Inkscape itself
    svg = run_inkscape(name, folder, "org.aljazmc.starter.noprefs", DRAWING)
    [square] = squares(svg)
    assert square.width == 100, square.attrib


name, folder = extension()
inx = ElementTree.parse(os.path.join(folder, name + ".inx")).getroot()
assert inx.tag == f"{INX}inkscape-extension", "not an .inx"
assert inx.findtext(f"{INX}id"), "the .inx has no id"

sys.path.insert(0, folder)
test = globals().get(f"test_{name.replace('-', '_')}")
if test is None:
    sys.exit(f"no test_{name} in test.py")
test(importlib.import_module(name), name, folder)
print(f"{name}: ok")
