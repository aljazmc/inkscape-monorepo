"""A universal test, for every extension."""

import os
from xml.etree import ElementTree

INX = "{http://www.inkscape.org/namespace/inkscape/extension}"


def test_inx(module, folder):
    """The .inx is an Inkscape extension with an id."""
    name = os.path.basename(folder)
    inx = ElementTree.parse(os.path.join(folder, name + ".inx")).getroot()
    assert inx.tag == f"{INX}inkscape-extension", "not an .inx"
    assert inx.findtext(f"{INX}id"), "the .inx has no id"
