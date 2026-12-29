"""Run with manimgl.exe tests/tex_regression.py GlyphRegression -w -l."""
from manimlib import Scene, Tex, VGroup, DOWN
from manimlib.utils.tex_file_writing import LatexError, _check_dvisvgm_output


class GlyphRegression(Scene):
    def construct(self):
        def check(defs):
            svg = (
                "<svg xmlns='http://www.w3.org/2000/svg' "
                "xmlns:xlink='http://www.w3.org/1999/xlink'>"
                f"<defs>{defs}</defs><use xlink:href='#a'/></svg>"
            )
            _check_dvisvgm_output(svg, 0)

        alias = "<use id='a' xlink:href='#b' transform='scale(2)'/>"
        check(alias + "<use id='b' xlink:href='#c'/><path id='c' d='M0 0L1 1'/>")
        for broken in ("", alias, alias + "<use id='b' xlink:href='#a'/>"):
            try:
                check(broken)
            except LatexError:
                continue
            raise AssertionError("Missing or cyclic glyph accepted")

        self.add(VGroup(
            Tex(r"\left(\overline{\operatorname{Spec}\mathbf Z}\right)^{\times_{\mathbf F_1}I}"),
            Tex(r"\text{中文公式}\quad\mathbb{R}\leq\mathbb{C}"),
            Tex(r"\frac{1}{2}+\sqrt{x^2+1}=\sum_{i=1}^{n} i"),
        ).arrange(DOWN, buff=0.6))
        self.wait(0.5)
