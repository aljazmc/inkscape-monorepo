"""Checks an extension and packs it into build/<extension>-<version>.zip, the
file inkscape.org takes: the .inx and the scripts at the top of the archive.

    python3 build.py <extension>"""

import os
import re
import sys
import zipfile
from xml.etree import ElementTree

if len(sys.argv) != 2:
    sys.exit("usage: python3 build.py <extension>")
name = sys.argv[1]
root = os.path.dirname(os.path.abspath(__file__))
folder = os.path.join(root, name)
inx = os.path.join(folder, name + ".inx")
script = os.path.join(folder, name + ".py")
if not os.path.isfile(inx):
    sys.exit(f"extension not found: {name}")

ElementTree.parse(inx)
with open(script, encoding="utf-8") as file:
    version = re.search(r'^__version__ = "([^"]+)"$', file.read(), re.MULTILINE)
if version is None:
    sys.exit(f'no __version__ = "<version>" in {name}/{name}.py')

output = os.path.join(root, "build", f"{name}-{version[1]}.zip")
os.makedirs(os.path.dirname(output), exist_ok=True)
with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
    for directory, folders, files in os.walk(folder):
        folders[:] = sorted(
            f for f in folders if f != "__pycache__"
            and (f != "tests" or directory != folder))
        for file in sorted(files):
            path = os.path.join(directory, file)
            archive.write(path, os.path.relpath(path, folder))
print(f"created: {os.path.relpath(output, root)}")
