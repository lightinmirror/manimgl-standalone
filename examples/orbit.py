"""Render with: manimgl.exe orbit.py Orbit -w -l"""
from manimlib import *


class Orbit(Scene):
    def construct(self):
        # The moving point on the circle and the tip of the wave share a height.
        mint, gold, grid = "#5FE3CB", "#FFBD64", "#35435A"
        origin = 4.25 * LEFT + .60 * DOWN
        radius = 1.58
        phase = ValueTracker(0)
        def point():
            t = phase.get_value()
            return origin + radius * np.array([np.cos(t), np.sin(t), 0])

        title = Tex(r"\textsf{\textbf{ManimGL Standalone}}", font_size=60)
        title.to_edge(UP, buff=.48)
        axis = Line(origin + LEFT * 2, origin + RIGHT * 10.45, color=grid)
        ticks = VGroup(*[
            Line(origin + x * RIGHT + UP * 1.9, origin + x * RIGHT + DOWN * 1.9,
                 color=grid, stroke_width=1.3)
            for x in (0, 2.6, 4.4, 6.2, 8, 9.8)
        ])
        ring = Circle(radius=radius, stroke_color=mint, stroke_width=4).move_to(origin)
        wave = ParametricCurve(
            lambda t: origin + (2.6 + t * 7.2 / TAU) * RIGHT + radius * np.sin(t) * UP,
            t_range=(0, TAU, .025), color=gold, stroke_width=5,
        )
        radial = always_redraw(lambda: Line(origin, point(), color=mint))
        dot = always_redraw(lambda: Dot(point(), color=mint, radius=.102))
        def tip():
            return origin + RIGHT * (2.6 + phase.get_value() * 7.2 / TAU) + radius * np.sin(phase.get_value()) * UP
        guide = always_redraw(lambda: DashedLine(point(), tip(), color=GREY_B, stroke_width=2))
        cursor = always_redraw(lambda: Dot(tip(), color=gold, radius=.092))
        caption = Tex(r"e^{i\theta}=\cos\theta+i\sin\theta", font_size=48)
        caption.to_edge(DOWN, buff=.46)
        self.add(title, ticks, axis, ring, caption, radial, guide, dot, cursor)
        self.play(phase.animate.set_value(TAU), ShowCreation(wave), run_time=4, rate_func=linear)
        self.wait(1)
