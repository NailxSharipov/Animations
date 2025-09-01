from manim import *
import numpy as np
from collections import deque
from manim.constants import CapStyleType
from manim import AnimationGroup
from typing import List
from dataclasses import dataclass

@dataclass
class InnerData:
    start: List[int]
    remove: [List[int]]

@dataclass
class EarData:
    start: int
    convex: List[int]
    fail: int
    remove: List[int]
    inner: InnerData







class ElephantDraw(Scene):
    def construct(self):
        raw_points = [
            [-5.0, -8.0, 0],
            [-7.0, -9.5, 0],
            [-9.5, -9.0, 0],
            [-11.0, -6.0, 0],
            [-11.0, -0.0, 0],
            [-10.0, 2.0, 0],
            [-7.5, 2.0, 0],
            [-5.5, -0.5, 0],
            [-5.0, 3.5, 0],
            [-3.5, 1.0, 0],
            [-3.0, 4.5, 0],
            [-1.0, 7.0, 0],
            [2.0, 9.0, 0],
            [5.0, 9.0, 0],
            [8.5, 8.5, 0],
            [8.5, 6.5, 0],
            [5.5, 7.0, 0],
            [3.0, 6.5, 0],
            [1.5, 5.0, 0],
            [0.5, 3.0, 0],
            [0.5, 0.5, 0],
            [2.0, 3.5, 0],
            [2.5, 1.5, 0],
            [2.0, 0.0, 0],
            [2.5, -0.0, 0],
            [5.0, 2.0, 0],
            [7.5, 2.0, 0],
            [9.0, 0.0, 0],
            [8.5, -6.5, 0],
            [6.5, -9.0, 0],
            [4.0, -9.5, 0],
            [2.5, -8.0, 0],
            [0.0, -9.5, 0],
            [-2.5, -9.5, 0]
        ]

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

        scale = 0.3
        pnts = [scale * np.array([x, -y, z]) for x, y, z in raw_points]
        ear_lines = {}

        ear_max_key = len(pnts)


        for i in range(len(pnts)):
            line = Line(pnts[i], pnts[(i + 1) % len(pnts)], color=MAIN_COLOR, stroke_width=2, cap_style=CapStyleType.ROUND)
            ear_lines[i] = line
            self.add(line)

        def animate_ear_cut(ear):
            nonlocal ear_max_key
            start = pnts[ear.start]
            prev_pt = start

            slice_line = Line(start, start + 0.001 * RIGHT, color=SCAN_COLOR, stroke_width=3, cap_style=CapStyleType.ROUND)
            slice_line.z_index = 1
            self.add(slice_line)


            ear_group = VGroup()
            fan_pnts = []
            next_lines = []

            # scan convex
            for i in range(0, len(ear.convex)):
                j = ear.convex[i]
                pt = pnts[j]
                if i > 0 and i < len(ear.convex) - 1:
                    fan_pnts.append(pt)

                next_line = Line(prev_pt, pt, color=SCAN_COLOR, stroke_width=3, cap_style=CapStyleType.ROUND)
                next_lines.append(next_line)
                self.play(
                    slice_line.animate.put_start_and_end_on(start, pt),
                    Create(next_line),
                    run_time=0.4
                )
                ear_group.add(next_line)
                prev_pt = pt

            if ear.fail != None:
                fail = pnts[ear.fail]
                fail_line = Line(prev_pt, fail, color=FAIL_COLOR, stroke_width=3, cap_style=CapStyleType.ROUND)
                self.play(
                    AnimationGroup(
                        slice_line.animate.put_start_and_end_on(start, fail).set_color(FAIL_COLOR).set_stroke_width(4.0),
                        Create(fail_line),
                        lag_ratio=0.0,
                        run_time=0.5
                    )
                )
                self.wait(0.1)

                #step back
                self.play(
                    slice_line.animate.put_start_and_end_on(start, prev_pt).set_color(SCAN_COLOR).set_stroke_width(3.0),
                    fail_line.animate.put_start_and_end_on(prev_pt, prev_pt + 0.001 * RIGHT),
                    run_time=0.4
                )

                self.remove(fail_line)



            # inner points 
            if ear.inner != None:
                inner_map = {}
                for i in ear.inner.start:
                    pt = pnts[i]
                    dot = Dot(point=pt, radius=0.05, color=FAIL_COLOR)
                    dot.set_z_index(2)
                    self.add(dot)
                    self.play(FadeIn(dot.scale(1.5), scale=0.2), run_time=0.2)
                    inner_map[i] = dot
                for group in ear.inner.remove:
                    pt = fan_pnts.pop()
                    dot_out = VGroup()
                    for i in group:
                        dot_out.add(inner_map[i])

                    self.wait(0.5)
                    next_line = next_lines.pop()
                    self.play(
                        AnimationGroup(
                            slice_line.animate.put_start_and_end_on(start, pt),
                            next_line.animate.put_start_and_end_on(pt, pt + 0.001 * RIGHT),
                            dot_out.animate.set_opacity(0),
                            lag_ratio=0.0,
                            run_time=0.5
                        )
                    )
                    self.remove(next_line)
                    ear_group.remove(next_line)
                    self.remove(dot_out)

            for i in ear.remove:
                if i in ear_lines:
                    self.remove(ear_lines[i])
                    del ear_lines[i]

            ear_group.set_z_index(-1)            

            if ear.fail != None:
                # fans
                if len(fan_pnts) > 0:
                    # keep slice only when add new triangles
                    ear_lines[ear_max_key] = slice_line
                    ear_max_key += 1

                    fan_lines = VGroup()
                    for pt in fan_pnts:
                        fan = Line(start, pt, color=SCAN_COLOR, stroke_width=3, cap_style=CapStyleType.ROUND)
                        fan_lines.add(fan)
                        ear_group.add(fan)
                    self.play(*[Create(fan) for fan in fan_lines], lag_ratio=0.2, run_time=0.6)

                    self.play(
                        AnimationGroup(
                            slice_line.animate.set_color(MAIN_COLOR).set_stroke(width=2),
                            ear_group.animate.set_stroke(opacity=0),
                            lag_ratio=0.0,
                            run_time=0.6
                        )
                    )
                else:
                    self.play(slice_line.animate.set_opacity(0), run_time=0.2)
                    self.remove(slice_line)
                    for line in next_lines:
                        self.play(line.animate.set_opacity(0), run_time=0.2)
                        self.remove(line)
            else:
                ear_group.add(slice_line)
                self.play(ear_group.animate.set_opacity(0), run_time=0.2)

            self.remove(ear_group)


        ears = [
            EarData(
                0,
                [0, 1, 2, 3, 4, 5, 6, 7], #convex
                8,
                [0, 1, 2, 3, 4, 5, 6], #remove
                None
            ),
            EarData(
                7,
                [7, 8, 9], #convex
                11,
                [7, 8], #remove
                None
            ),
            EarData(
                9,
                [9, 10, 11, 12, 13, 14, 15], #convex
                16,
                [9, 10, 11, 12], #remove
                InnerData(
                    [16, 17, 18, 19],
                    [
                        [19],
                        [16, 17, 18]
                    ]
                )
            ),
            EarData(
                13,
                [13, 14, 15, 16], #convex
                17,
                [13, 14, 15], #remove
                None
            ),
            EarData(
                16,
                [16, 17], #convex
                18,
                [], #remove
                None
            ),
            EarData(
                17,
                [17, 18], #convex
                19,
                [], #remove
                None
            ),
            EarData(
                18,
                [18, 19], #convex
                20,
                [], #remove
                None
            ),
            EarData(
                19,
                [19, 20], #convex
                21,
                [], #remove
                None
            ),
            EarData(
                20,
                [20, 21, 22, 23], #convex
                24,
                [20, 21, 22], #remove
                None
            ),
            EarData(
                23,
                [23, 24], #convex
                25,
                [], #remove
                None
            ),
            EarData(
                24,
                [24, 25, 26, 27, 28, 29, 30, 31], #convex
                32,
                [24, 25, 26, 27, 28, 29, 30], #remove
                None
            ),
            EarData(
                31,
                [31, 32, 33, 0, 7, 9], #convex
                13,
                [31, 32, 33, 34, 35], #remove
                None
            ),
            EarData(
                9,
                [9, 13, 16], #convex
                17,
                [], #remove
                InnerData(
                    [17, 18],
                    [[17, 18]]
                )
            ),
            EarData(
                13,
                [13, 16, 17], #convex
                18,
                [37, 16], #remove
                None
            ),
            EarData(
                17,
                [17, 18], #convex
                19,
                [], #remove
                None
            ),
            EarData(
                18,
                [18, 19], #convex
                20,
                [], #remove
                None
            ),
            EarData(
                19,
                [19, 20], #convex
                23,
                [], #remove
                None
            ),
            EarData(
                20,
                [20, 23], #convex
                24,
                [], #remove
                None
            ),
            EarData(
                23,
                [23, 24, 31], #convex
                9,
                [39, 23], #remove
                None
            ),
            EarData(
                31,
                [31, 9, 13], #convex
                17,
                [], #remove
                InnerData(
                    [17, 18, 19, 20, 23],
                    [[17, 18, 19, 20, 23]]
                )
            ),
            EarData(
                9,
                [9, 13, 17, 18], #convex
                19,
                [17, 36, 41], #remove
                None
            ),
            EarData(
                18,
                [18, 19], #convex
                20,
                [], #remove
                None
            ),
            EarData(
                19,
                [19, 20], #convex
                23,
                [], #remove
                None
            ),
            EarData(
                20,
                [20, 23, 31, 9], #convex
                18,
                [38, 42, 40], #remove
                None
            ),
            EarData(
                9,
                [9, 18, 19], #convex
                20,
                [43, 18], #remove
                None
            ),
            EarData(
                19,
                [19, 20, 9], #convex
                None,
                [44, 45, 19], #remove
                None
            ),
        ]

        self.camera.background_color = BACKGROUND

        for ear in ears:
            animate_ear_cut(ear)

        def animate_show_triangulation():

            trio_group = VGroup()
            
            self.add(trio_group)

            for i in range(len(pnts)):
                line = Line(pnts[i], pnts[(i + 1) % len(pnts)], cap_style=CapStyleType.ROUND)
                trio_group.add(line)

            p = pnts[0]
            for i in [2, 3, 4, 5, 6, 7]:
                line = Line(p, pnts[i], cap_style=CapStyleType.ROUND)
                trio_group.add(line)

            p = pnts[7]
            for i in [9]:
                line = Line(p, pnts[i], cap_style=CapStyleType.ROUND)
                trio_group.add(line)

            p = pnts[13]
            for i in [15, 16, 17]:
                line = Line(p, pnts[i], cap_style=CapStyleType.ROUND)
                trio_group.add(line)

            p = pnts[20]
            for i in [22, 23]:
                line = Line(p, pnts[i], cap_style=CapStyleType.ROUND)
                trio_group.add(line)

            p = pnts[24]
            for i in [25, 26, 27, 28, 29, 30, 31]:
                line = Line(p, pnts[i], cap_style=CapStyleType.ROUND)
                trio_group.add(line)

            p = pnts[23]
            for i in [31]:
                line = Line(p, pnts[i], cap_style=CapStyleType.ROUND)
                trio_group.add(line)

            p = pnts[31]
            for i in [33, 0, 7, 9, 20]:
                line = Line(p, pnts[i], cap_style=CapStyleType.ROUND)
                trio_group.add(line)

            p = pnts[9]
            for i in [11, 12, 13, 18, 17, 19, 20]:
                line = Line(p, pnts[i], cap_style=CapStyleType.ROUND)
                trio_group.add(line)

            trio_group.set_opacity(0)
            trio_group.set_stroke_width(2)
            trio_group.set_color(NEON_GREEN)

            self.play(trio_group.animate.set_opacity(1), run_time=0.5)

        animate_show_triangulation()


        self.wait(1)
