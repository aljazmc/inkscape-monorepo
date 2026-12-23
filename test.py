"""Tests an extension: runs the universal tests of tests/, which every
extension passes, then its own tests of <extension>/tests/. A test is a
function test_<what>(module, folder) of a file test_<what>.py; the helpers
here run the extension's effect with inkex on a drawing, or the extension
installed into Inkscape on a virtual display.

    python3 test.py <extension>"""

import importlib
import importlib.util
import io
import os
import shutil
import subprocess
import sys
import tempfile

import inkex

ROOT = os.path.dirname(os.path.abspath(__file__))
DRAWING = b"""<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100"
    viewBox="0 0 200 100"/>
"""


def run_inkex(module, cls, args, drawing):
    """The drawing after the effect, run as Inkscape runs it."""
    with tempfile.NamedTemporaryFile(suffix=".svg") as source:
        source.write(drawing)
        source.flush()
        output = io.BytesIO()
        getattr(module, cls)().run([*args, source.name], output=output)
    return inkex.load_svg(output.getvalue()).getroot()


def run_inkscape(folder, action, drawing):
    """The drawing after the extension, installed and run in Inkscape."""
    name = os.path.basename(folder)
    with tempfile.TemporaryDirectory() as home:
        extensions = os.path.join(home, ".config", "inkscape", "extensions")
        shutil.copytree(folder, os.path.join(extensions, name),
                        ignore=shutil.ignore_patterns("__pycache__", "tests"))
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


def tests(folder):
    """The test functions of the test_*.py files of a folder, in order."""
    if not os.path.isdir(folder):
        return []
    found = []
    for file in sorted(os.listdir(folder)):
        if file.startswith("test_") and file.endswith(".py"):
            path = os.path.join(folder, file)
            spec = importlib.util.spec_from_file_location(file[:-3], path)
            test_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(test_module)
            found += [(f"{file}::{name}", getattr(test_module, name))
                      for name in vars(test_module)
                      if name.startswith("test_")]
    return found


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python3 test.py <extension>")
    name = sys.argv[1]
    folder = os.path.join(ROOT, name)
    if not os.path.isfile(os.path.join(folder, name + ".inx")):
        sys.exit(f"extension not found: {name}")
    own = tests(os.path.join(folder, "tests"))
    if not own:
        sys.exit(f"no test in {name}/tests/")
    sys.path.insert(0, folder)
    module = importlib.import_module(name)
    for test_name, test in tests(os.path.join(ROOT, "tests")) + own:
        test(module, folder)
        print(f"  {test_name}: ok")
    print(f"{name}: ok")


if __name__ == "__main__":
    main()
