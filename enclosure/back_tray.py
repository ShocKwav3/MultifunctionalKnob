from build123d import Align, Axis, Cone, Part, Pos, fillet

import params as p
from geometry import band, block, outline_slab, ring_opening, rod


def plate_body() -> Part:
    plate = outline_slab(0, 0, p.PLATE_THICKNESS)
    return fillet(plate.edges().group_by(Axis.Z)[0], p.PLATE_FILLET)


def led_groove() -> Part:
    z0 = p.LED_GROOVE_FLOOR
    z1 = p.PLATE_THICKNESS + 0.01
    groove = outline_slab(p.LED_GROOVE_INSET, z0, z1) - ring_opening(0, z0 - 0.01, z1 + 0.01)
    corner_wire_space = band(p.LED_GROOVE_INSET, p.CORNER_WIRE_INSET, z0, z1)
    for x, y in p.SCREW_POSITIONS:
        if y > 0:
            groove += rod(2 * (p.SCREW_POST_RADIUS + p.CORNER_WIRE_GAP), x, y, z0, z1) & corner_wire_space
    for x, y in p.SCREW_POSITIONS:
        groove -= rod(2 * p.SCREW_POST_RADIUS, x, y, z0 - 0.01, z1 + 0.01)
    channel_y = -p.BODY_LENGTH / 2 + p.LED_WIRE_CHANNEL_FROM_BOTTOM
    input_wire_channel = block(
        -(p.BODY_WIDTH / 2 - p.RING_INNER_INSET) - 0.01,
        -(p.BODY_WIDTH / 2 - p.LED_WIRE_CHANNEL_END_INSET),
        channel_y - p.LED_WIRE_CHANNEL_WIDTH / 2,
        channel_y + p.LED_WIRE_CHANNEL_WIDTH / 2,
        p.PLATE_THICKNESS - p.LED_WIRE_CHANNEL_DEPTH,
        z1,
    )
    return groove + input_wire_channel


def ring_locating_lip() -> Part:
    z0 = p.PLATE_THICKNESS - 0.01
    return ring_opening(p.SLIDE_FIT, z0, p.RING_TOP_Z) - ring_opening(p.SLIDE_FIT + p.PLATE_LIP_WIDTH, z0 - 0.01, p.RING_TOP_Z + 0.01)


def encoder_cradle() -> Part:
    x0, x1 = p.ENCODER_PCB_X
    y0, y1 = p.ENCODER_PCB_Y
    pocket = block(
        x0 - p.ENCODER_POCKET_FIT, x1 + p.ENCODER_POCKET_FIT, y0 - p.ENCODER_POCKET_FIT, y1 + p.ENCODER_POCKET_FIT, p.ENCODER_PCB_BACK_Z, p.PLATE_THICKNESS + 0.01
    )
    solder_relief = block(*p.ENCODER_SOLDER_RELIEF_X, *p.ENCODER_SOLDER_RELIEF_Y, p.ENCODER_FLOOR, p.ENCODER_PCB_BACK_Z + 0.01)
    return pocket + solder_relief


def lowered_pillar_top(contact_z: float) -> float:
    return p.PLATE_THICKNESS + (contact_z - p.PLATE_THICKNESS) * p.LOWERED_PILLAR_HEIGHT_FRACTION


def esp_supports() -> Part:
    base_z = p.PLATE_THICKNESS - 0.01
    pillar_y = p.ESP_ANTENNA_END_Y - p.ESP_BACK_PILLAR_FROM_ANTENNA_END
    half = p.ESP_BACK_PILLAR_SIZE / 2
    pillars = [
        block(
            side * p.ESP_BACK_PILLAR_X - half,
            side * p.ESP_BACK_PILLAR_X + half,
            pillar_y - half,
            pillar_y + half,
            base_z,
            lowered_pillar_top(p.ESP_BACK_Z - p.ZERO_FIT),
        )
        for side in (-1, 1)
    ]
    socket_back_y = p.ESP_USB_END_Y + p.ESP_SOCKET_BACK_FROM_USB_EDGE
    usb_end_support = block(
        -p.ESP_SOCKET_SUPPORT_WIDTH / 2,
        p.ESP_SOCKET_SUPPORT_WIDTH / 2,
        -p.BODY_LENGTH / 2 + p.RING_BOTTOM_INNER_INSET + p.SLIDE_FIT,
        socket_back_y,
        base_z,
        p.ESP_BACK_Z - p.ZERO_FIT,
    )
    return pillars[0] + pillars[1] + usb_end_support


def top_switch_finger() -> Part:
    return block(
        -p.TOP_FINGER_WIDTH / 2,
        p.TOP_FINGER_WIDTH / 2,
        p.y_from_top(p.TOP_SWITCH_PIN_SIDE_FROM_TOP - p.FIT),
        p.y_from_top(p.PLATE_LIP_INSET),
        p.PLATE_THICKNESS - 0.01,
        p.TOP_SWITCH_BACK_SIDE_Z - p.ZERO_FIT,
    )


def button_pcb_pillars() -> Part:
    half = p.BUTTON_PCB_PILLAR_SIZE / 2
    pillars = [
        block(
            sx * p.BUTTON_PCB_PILLAR_X - half,
            sx * p.BUTTON_PCB_PILLAR_X + half,
            p.y_from_top(p.key_nub_from_top(i)) - half,
            p.y_from_top(p.key_nub_from_top(i)) + half,
            p.PLATE_THICKNESS - 0.01,
            lowered_pillar_top(p.BUTTON_PCB_BACK_Z) if i == p.KEY_COUNT - 1 else p.BUTTON_PCB_BACK_Z,
        )
        for sx in (-1, 1)
        for i in range(p.KEY_COUNT)
    ]
    return sum(pillars[1:], pillars[0])


def screw_holes() -> Part:
    countersink_depth = (p.SCREW_HEAD_DIAMETER - p.SCREW_CLEARANCE_DIAMETER) / 2
    holes = []
    for x, y in p.SCREW_POSITIONS:
        holes.append(rod(p.SCREW_CLEARANCE_DIAMETER, x, y, -1, p.RING_TOP_Z + 1))
        holes.append(
            Pos(x, y, -0.01)
            * Cone(
                p.SCREW_HEAD_DIAMETER / 2 + 0.01,
                p.SCREW_CLEARANCE_DIAMETER / 2,
                countersink_depth + 0.01,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )
        )
    return sum(holes[1:], holes[0])


def back_tray() -> Part:
    tray = plate_body() - led_groove() - encoder_cradle()
    tray += ring_locating_lip() + esp_supports() + top_switch_finger() + button_pcb_pillars()
    return tray - screw_holes()
