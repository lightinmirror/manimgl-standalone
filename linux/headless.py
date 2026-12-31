"""Linux batch entry point for ManimGL 1.7.2."""

import os, sys, re
from functools import partial

os.environ["PYGLET_HEADLESS"] = "true"
os.environ.setdefault("EGL_PLATFORM", "surfaceless")
if not any(x in sys.argv for x in ("-w", "--write_file", "--version", "--help", "-h")):
    sys.argv.append("-w")
import moderngl

moderngl.create_standalone_context = partial(
    moderngl.create_standalone_context, backend="egl"
)
from manimlib.utils import tex_file_writing as tex
from manimlib.__main__ import main
from glyphs import defined_glyphs


def check(svg, status):
    if status or "<svg" not in svg:
        raise tex.LatexError("dvisvgm failed")
    paths = defined_glyphs(svg, re.compile(r"""<path\b[^>]*\bid=['"]([^'"]+)['"]"""))
    refs = set(re.findall(r"""<use\b[^>]*\bhref=['"]#([^'"]+)['"]""", svg))
    if refs - paths:
        raise tex.LatexError(f"Unresolved glyphs: {refs - paths}")


tex._check_dvisvgm_output = check
original = tex.get_tex_config


def config(template=""):
    if template and template != "default":
        return original(template)
    return (
        "xelatex",
        r"""
\usepackage{amsmath,amssymb,xcolor,fontspec}
\setmainfont{Noto Serif CJK SC}
\setsansfont{DejaVu Sans}
""",
    )


tex.get_tex_config = config
convert = tex.full_tex_to_svg


def checked(*args, **kwargs):
    svg = convert(*args, **kwargs)
    check(svg, 0)
    return svg


tex.full_tex_to_svg = checked
if __name__ == "__main__":
    main()
