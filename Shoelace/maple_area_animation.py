from manim import *
import numpy as np

MAPLE_POINTS = [
    [9, -14, 0],
    [8, -8, 0],
    [16, -4, 0],
    [13, -2, 0],
    [16, 2, 0],
    [12, 2, 0],
    [12, 5, 0],
    [6, 3, 0],
    [7, 11, 0],
    [4, 10, 0],
    [0, 14, 0],
    [-4, 10, 0],
    [-7, 11, 0],
    [-6, 3, 0],
    [-12, 5, 0],
    [-12, 2, 0],
    [-16, 2, 0],
    [-13, -2, 0],
    [-16, -4, 0],
    [-8, -8, 0],
    [-9, -14, 0],
    [0, -10, 0],
]


# animation of area calculation algorithm
# 1 fill the maper leaf when origin is inside
# 2 move origin outside and fill maper again

class MapleAreaAnimation(Scene):
    def construct(self):
        # Background + constants
        self.camera.background_color = WHITE

        MAPLE_POS_COLOR = "#32cd32"
        MAPLE_NEG_COLOR = "#ff0000"
        TEXT_COLOR = "#ff1493"
        AXIS_COLOR = "#4040ff"
        FILL_OPACITY = 0.4

        # --- added ---
        CAPTION_SIZE = 36
        # --------------

        # Geometry
        scale = 0.17
        offset = scale * np.array([0.15, 0.0, 0.0])
        points = [offset + scale * np.array([x, y, z]) for x, y, z in MAPLE_POINTS]

        # Timings
        STEP_RUN = 0.4
        STEP_WAIT = 0.1
        LABEL_SHOW = 1.5  # seconds to keep "(0,0)" visible

        # --- added: helper for centered captions ---
        def show_caption(msg: str):
            cap = Text(msg, font_size=CAPTION_SIZE, color=TEXT_COLOR).to_edge(UP, buff=0.65).set_z_index(10)
            self.play(FadeIn(cap, shift=DOWN * 0.35), run_time=0.6)
            return cap

        # -------------------------------------------

        # Cross product sign around center
        def signed_cross(center: np.ndarray, p0: np.ndarray, p1: np.ndarray) -> float:
            v0 = p0 - center
            v1 = p1 - center
            return float(v0[0] * v1[1] - v0[1] * v1[0])

        # Axes builder (kept visible; we will move it)
        # Return zero_label separately so we can fade it independently.
        def make_axes_at(origin: np.ndarray):
            origin_dot = Dot(origin, radius=0.01, color=GRAY_C).set_z_index(5)
            plane = NumberPlane(
                x_range=[-4, 4, 1], y_range=[-4, 4, 1],
                background_line_style={"stroke_opacity": 0.20, "stroke_width": 1, "stroke_color": GRAY_C},
            ).set_z_index(0)
            x_axis = Arrow(origin + LEFT * 4, origin + RIGHT * 4, buff=0, color=AXIS_COLOR, stroke_width=2).set_z_index(
                1)
            x_axis.set_opacity(0.4)
            y_axis = Arrow(origin + DOWN * 3.6, origin + UP * 3.6, buff=0, color=AXIS_COLOR,
                           stroke_width=2).set_z_index(1)
            y_axis.set_opacity(0.4)
            zero_label = Text("(0,0)", font_size=22, color=BLACK) \
                .next_to(origin_dot, DOWN + LEFT, buff=0.05).set_z_index(5)
            x_label = Text("x", font_size=26, color=BLACK) \
                .next_to(origin + RIGHT * 4, RIGHT, buff=0.05).set_z_index(1)
            y_label = Text("y", font_size=26, color=BLACK) \
                .next_to(origin + UP * 3.6, UP, buff=0.05).set_z_index(1)
            axes_group = VGroup(plane, x_axis, y_axis, x_label, y_label, zero_label)
            axes_group.scale(0.75)
            return axes_group, origin_dot, zero_label

        # Layered sector sweep: positive behind, negative in front (as "eraser")
        def run_sector_sweep(center: np.ndarray):
            sweep_group = VGroup()
            pos_shape = None
            neg_shape = None

            for i in range(len(points)):
                p0 = points[i]
                p1 = points[(i + 1) % len(points)]

                s = signed_cross(center, p0, p1)
                positive = s >= 0.0
                if positive:
                    fill_color = MAPLE_POS_COLOR
                    z_tri = 2
                else:
                    fill_color = MAPLE_NEG_COLOR
                    z_tri = 2

                tri = Polygon(center, p0, p1, color=fill_color,
                              fill_opacity=FILL_OPACITY, stroke_width=0
                              ).set_z_index(z_tri).set_anti_alias_width(1.0)

                # Edge sits above positive fills; will be covered by eraser triangles
                edge = Line(p0, p1, color=fill_color, stroke_width=4,
                            joint_type=LineJointType.ROUND, cap_style=CapStyleType.ROUND).set_z_index(3)

                sweep_group.add(tri, edge)

                # Animate tri and edge together with the same timing
                self.play(Create(tri), Create(edge), run_time=STEP_RUN)
                self.remove(tri)

                if positive:
                    if pos_shape is None:
                        pos_shape = tri
                    else:
                        self.remove(pos_shape)
                        pos_shape = Union(pos_shape, tri, color=MAPLE_POS_COLOR, fill_opacity=FILL_OPACITY,
                                          stroke_width=0)
                    sweep_group.add(pos_shape)
                    self.add(pos_shape)
                else:
                    if neg_shape is None:
                        neg_shape = tri
                    else:
                        self.remove(neg_shape)
                        neg_shape = Union(neg_shape, tri, color=MAPLE_NEG_COLOR, fill_opacity=FILL_OPACITY,
                                          stroke_width=0)
                    sweep_group.add(neg_shape)
                    self.add(neg_shape)

                if pos_shape is not None and neg_shape is not None:
                    itr_shape = Intersection(pos_shape, neg_shape, color=MAPLE_NEG_COLOR, fill_opacity=FILL_OPACITY,
                                             stroke_width=0)
                    sweep_group.add(itr_shape)
                    self.add(itr_shape)
                    self.play(
                        itr_shape.animate.set_fill(color=MAPLE_NEG_COLOR, opacity=1.0),
                        run_time=0.35
                    )
                    self.wait(0.08)
                    self.play(FadeOut(itr_shape), run_time=0.2)
                    self.remove(itr_shape)

                    self.remove(pos_shape)
                    pos_shape = Difference(pos_shape, itr_shape, color=MAPLE_POS_COLOR, fill_opacity=FILL_OPACITY,
                                           stroke_width=0, joint_type=LineJointType.ROUND, cap_style=CapStyleType.ROUND)
                    sweep_group.add(pos_shape)
                    self.add(pos_shape)

                    self.remove(neg_shape)
                    neg_shape = Difference(neg_shape, itr_shape, color=MAPLE_NEG_COLOR, fill_opacity=FILL_OPACITY,
                                           stroke_width=0)
                    sweep_group.add(neg_shape)
                    self.add(neg_shape)

                else:
                    self.wait(STEP_WAIT)

            self.wait(0.6)

            result = pos_shape.copy()
            result.set_z_index(10)
            self.add(result)

            self.play(
                result.animate
                .set_fill(color=TEXT_COLOR, opacity=FILL_OPACITY)
                .set_stroke(color=TEXT_COLOR, width=4),
                run_time=0.5
            )
            sweep_group.set_opacity(0),

            self.remove(sweep_group)
            self.remove(pos_shape)
            self.remove(neg_shape)

            return result

        # Gray outline of the maple
        maple_contour = Polygon(
            *points, color=GRAY, fill_opacity=0, stroke_width=4,
            joint_type=LineJointType.ROUND, cap_style=CapStyleType.ROUND
        ).set_z_index(2)

        # ----- FIRST ROUND

        cap1 = show_caption("How the area calculation works")

        # Initial axes/origin and contour
        axes_group, origin_dot, zero_label = make_axes_at(ORIGIN)
        self.play(FadeIn(axes_group), FadeIn(origin_dot))
        self.play(Create(maple_contour))

        self.play(FadeOut(zero_label), FadeOut(cap1), run_time=0.4)
        zero_label.set_opacity(1.0)

        # First sweep at (0,0)
        sweep1 = run_sector_sweep(ORIGIN)
        # Remove everything we added during the sweep (including edges), so the leaf returns to gray only.

        # ----- NEXT ROUND

        cap2 = show_caption("Now let's see how it works when the origin is outside")
        self.wait(1.0)
        self.play(FadeOut(sweep1))

        # Move the coordinate system to (-18, -18) in scaled units (no hide/show)
        new_center = scale * np.array([-18.0, -18.0, 0.0])
        delta = new_center - ORIGIN
        # Briefly show "(0,0)" again at the new origin, then hide it

        self.play(
            axes_group.animate.shift(delta),
            origin_dot.animate.shift(delta),
            zero_label.animate.shift(delta),
            run_time=0.8, rate_func=smooth
        )

        self.wait(LABEL_SHOW)
        self.play(FadeOut(zero_label), FadeOut(cap2), run_time=0.4)

        # Second sweep at new center
        run_sector_sweep(new_center)

        self.wait(1.0)
