"""The starter extension, and the template for new extensions: Extensions >
Starter > Starter adds a blue square of the given size in the middle of the
page, in the current layer.

test.py at the root runs it with inkex and in Inkscape; build.py at the root
packs it into build/starter-<version>.zip for inkscape.org."""

import inkex

__version__ = "1.0.0"

COLOR = "#2e73bf"


class Starter(inkex.EffectExtension):
    def add_arguments(self, pars):
        pars.add_argument("--size", type=float, default=100.0)

    def effect(self):
        svg = self.svg
        size = self.options.size
        width = svg.viewport_width / svg.scale
        height = svg.viewport_height / svg.scale

        square = inkex.Rectangle.new((width - size) / 2, (height - size) / 2,
                                     size, size)
        square.set("id", svg.get_unique_id("starter"))
        square.style = {"fill": COLOR, "stroke": "none"}
        svg.get_current_layer().append(square)


if __name__ == "__main__":
    Starter().run()
