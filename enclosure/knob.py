from build123d import Axis, Part, Pos, Rot, fillet

import params as p
from geometry import block, rod


def knob() -> Part:
    y = p.ENCODER_Y
    radius = p.KNOB_DIAMETER / 2
    body = rod(p.KNOB_DIAMETER, 0, y, p.KNOB_BOTTOM_Z, p.KNOB_TOP_Z)
    body = fillet(body.edges().group_by(Axis.Z)[-1], p.KNOB_TOP_FILLET)
    grip_groove = block(
        radius - p.KNOB_GRIP_DEPTH,
        radius + 1,
        -p.KNOB_GRIP_WIDTH / 2,
        p.KNOB_GRIP_WIDTH / 2,
        p.KNOB_BOTTOM_Z - 0.01,
        p.KNOB_TOP_Z - p.KNOB_TOP_FILLET - 0.5,
    )
    for i in range(p.KNOB_GRIP_COUNT):
        body -= Pos(0, y, 0) * Rot(0, 0, i * 360 / p.KNOB_GRIP_COUNT) * grip_groove
    tick_outer = radius - p.KNOB_TOP_FILLET - 1.0
    tick = block(
        tick_outer - p.KNOB_TICK_LENGTH,
        tick_outer,
        -p.KNOB_TICK_WIDTH / 2,
        p.KNOB_TICK_WIDTH / 2,
        p.KNOB_TOP_Z - p.KNOB_TICK_DEPTH,
        p.KNOB_TOP_Z + 0.01,
    )
    for angle in (0, 90, 180, 270):
        body -= Pos(0, y, 0) * Rot(0, 0, angle) * tick
    bore_top = p.ENCODER_SHAFT_TOP_Z + 0.3
    bore = rod(p.ENCODER_SHAFT_DIAMETER + p.KNOB_BORE_FIT, 0, y, p.KNOB_BOTTOM_Z - 0.01, bore_top)
    flat_x = p.ENCODER_SHAFT_FLAT_ACROSS - p.ENCODER_SHAFT_DIAMETER / 2 + p.KNOB_BORE_FIT
    flat = block(
        flat_x,
        p.ENCODER_SHAFT_DIAMETER,
        y - p.ENCODER_SHAFT_DIAMETER,
        y + p.ENCODER_SHAFT_DIAMETER,
        p.KNOB_BOTTOM_Z - 0.02,
        bore_top + 1,
    )
    return body - (bore - flat)
