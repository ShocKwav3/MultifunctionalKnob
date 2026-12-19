from build123d import (
    Align,
    Box,
    Cylinder,
    Face,
    Part,
    Plane,
    Polygon,
    Pos,
    RectangleRounded,
    extrude,
)

from params import BODY_LENGTH, BODY_WIDTH, CORNER_RADIUS, RING_BOTTOM_INNER_INSET, RING_INNER_INSET

MIN_CORNER_RADIUS = 0.5
ALIGN_MIN = (Align.MIN, Align.MIN, Align.MIN)
ALIGN_BASE = (Align.CENTER, Align.CENTER, Align.MIN)


def block(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> Part:
    return Pos(min(x0, x1), min(y0, y1), min(z0, z1)) * Box(
        abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), align=ALIGN_MIN
    )


def rod(diameter: float, x: float, y: float, z0: float, z1: float) -> Part:
    return Pos(x, y, min(z0, z1)) * Cylinder(diameter / 2, abs(z1 - z0), align=ALIGN_BASE)


def outline(inset: float, z: float = 0.0) -> Face:
    radius = max(CORNER_RADIUS - inset, MIN_CORNER_RADIUS)
    shape = RectangleRounded(BODY_WIDTH - 2 * inset, BODY_LENGTH - 2 * inset, radius)
    return Pos(0, 0, z) * shape.face()


def outline_slab(inset: float, z0: float, z1: float) -> Part:
    return extrude(outline(inset, z0), amount=z1 - z0)


def band(outer_inset: float, inner_inset: float, z0: float, z1: float) -> Part:
    return outline_slab(outer_inset, z0, z1) - outline_slab(inner_inset, z0, z1)


def prism_along_x(yz_points: list[tuple[float, float]], x0: float, x1: float) -> Part:
    plane = Plane(origin=(x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    return extrude(plane * Polygon(*yz_points, align=None), amount=x1 - x0, dir=(1, 0, 0))


def prism_along_y(xz_points: list[tuple[float, float]], y0: float, y1: float) -> Part:
    plane = Plane(origin=(0, y0, 0), x_dir=(-1, 0, 0), z_dir=(0, 1, 0))
    mirrored = [(-x, z) for x, z in xz_points]
    return extrude(plane * Polygon(*mirrored, align=None), amount=y1 - y0, dir=(0, 1, 0))


def ring_opening(shrink: float, z0: float, z1: float) -> Part:
    half_width = BODY_WIDTH / 2 - RING_INNER_INSET - shrink
    top = BODY_LENGTH / 2 - RING_INNER_INSET - shrink
    bottom = -BODY_LENGTH / 2 + RING_BOTTOM_INNER_INSET + shrink
    shape = RectangleRounded(2 * half_width, top - bottom, MIN_CORNER_RADIUS)
    return extrude(Pos(0, (top + bottom) / 2, z0) * shape.face(), amount=z1 - z0)
