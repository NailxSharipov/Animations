from manim import *
import numpy as np

MAPLE12 = [
    [0, -10, 0],
    [-9, -14, 0],
    [-8, -8, 0],
    [-16, -4, 0],
    [-13, -2, 0],
    [-16, 2, 0],
    [-12, 2, 0],
    [-12, 5, 0],
    [-6, 3, 0],
    [-7, 11, 0],
    [-4, 10, 0],
    [0, 14, 0],
    [4, 10, 0],
    [7, 11, 0],
    [6, 3, 0],
    [12, 5, 0],
    [12, 2, 0],
    [16, 2, 0],
    [13, -2, 0],
    [16, -4, 0],
    [8, -8, 0],
    [9, -14, 0],
]


class ShoelaceMaple(Scene):
    def construct(self):
        self.camera.background_color = WHITE

        MAIN_COLOR = BLACK
        SCAN_COLOR = "#3333ff"
        FAIL_COLOR = "#ff3333"
        NEON_GREEN = "#00aa00"
        BACKGROUND = "#ffffff00"

        # BACKGROUND = "#0f0f0f"
        # MAIN_COLOR = WHITE
        # SCAN_COLOR = YELLOW
        # FAIL_COLOR = RED
        # NEON_GREEN = "#39FF14"

        scale = 0.2
        pnts = [scale * np.array([x, y, z]) for x, y, z in MAPLE12]
        mapper = Polygon(*pnts, color=PURPLE_B)
        self.play(Create(mapper))

        self.wait(0.6)
