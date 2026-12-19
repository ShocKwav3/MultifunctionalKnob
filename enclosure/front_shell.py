from build123d import Axis, Part, Pos, Rectangle, fillet, loft

import params as p
from geometry import block, outline_slab, prism_along_x, rod


def shell_body() -> Part:
    outer = outline_slab(0, p.FRONT_SHELL_BOTTOM_Z, p.BODY_DEPTH)
    outer = fillet(outer.edges().group_by(Axis.Z)[-1], p.EDGE_FILLET)
    hollow = outline_slab(p.WALL, p.FRONT_SHELL_BOTTOM_Z - 1, p.FRONT_INNER_Z)
    return outer - hollow


def snap_hook_on_x_edge(
    x: float, width: float, edge_y: float, toward: int, arm: float, undercut: float, catch_z: float
) -> Part:
    head_height = 1.2
    arm_inner_y = edge_y - toward * p.FIT
    arm_outer_y = arm_inner_y - toward * arm
    arm_block = block(x - width / 2, x + width / 2, arm_outer_y, arm_inner_y, catch_z - head_height, p.FRONT_INNER_Z + 0.01)
    head = prism_along_x(
        [
            (arm_inner_y, catch_z),
            (edge_y + toward * undercut, catch_z),
            (arm_inner_y, catch_z - head_height),
        ],
        x - width / 2,
        x + width / 2,
    )
    return arm_block + head


def oled_box(x_range: tuple[float, float], y_range: tuple[float, float], z0: float, z1: float, grow: float) -> Part:
    ox, oy, _ = p.OLED_OFFSET
    return block(x_range[0] + ox - grow, x_range[1] + ox + grow, y_range[0] + oy - grow, y_range[1] + oy + grow, z0, z1)


def oled_cutouts() -> Part:
    glass_recess = oled_box(
        p.OLED_GLASS_AND_RIBBON_X_IN_STEP, p.OLED_GLASS_AND_RIBBON_Y_IN_STEP, p.FRONT_INNER_Z - 0.01, p.OLED_GLASS_TOP_Z, p.FIT
    )
    window_width = p.OLED_VISIBLE_WIDTH + 2 * p.OLED_WINDOW_MARGIN
    window_height = p.OLED_VISIBLE_HEIGHT + 2 * p.OLED_WINDOW_MARGIN
    chamfer = p.BODY_DEPTH - p.OLED_GLASS_TOP_Z
    window_x, window_y = p.OLED_WINDOW_CENTER
    window = loft(
        [
            Pos(window_x, window_y, p.OLED_GLASS_TOP_Z - 0.01) * Rectangle(window_width, window_height).face(),
            Pos(window_x, window_y, p.BODY_DEPTH + 0.01)
            * Rectangle(window_width + 2 * chamfer, window_height + 2 * chamfer).face(),
        ]
    )
    board_insertion_slot = oled_box(
        p.OLED_MODULE_X_IN_STEP, p.OLED_BOARD_Y_IN_STEP, p.FRONT_SHELL_BOTTOM_Z - 0.01, p.FRONT_INNER_Z + 0.01, p.PRESS_FIT
    )
    return glass_recess + window + board_insertion_slot


def oled_hooks() -> Part:
    hooks = [
        snap_hook_on_x_edge(
            sx * hook_x, p.OLED_HOOK_WIDTH, edge_y, toward, p.OLED_HOOK_ARM, p.OLED_HOOK_UNDERCUT, p.OLED_BOARD_BACK_Z
        )
        for sx in (-1, 1)
        for edge_y, toward, hook_x in (
            (p.OLED_BOARD_TOP_Y, -1, p.OLED_HOOK_X),
            (p.OLED_BOARD_BOTTOM_Y, 1, p.OLED_BOTTOM_HOOK_X),
        )
    ]
    return sum(hooks[1:], hooks[0])


def encoder_hold_downs() -> Part:
    left, right = p.ENCODER_PCB_X
    y0 = p.ENCODER_Y - p.ENCODER_HOLD_DOWN_LENGTH / 2
    y1 = p.ENCODER_Y + p.ENCODER_HOLD_DOWN_LENGTH / 2
    z0 = p.ENCODER_PCB_FRONT_Z
    z1 = p.FRONT_INNER_Z + 0.01
    return block(left + p.PRESS_FIT, left + p.PRESS_FIT + p.ENCODER_HOLD_DOWN_WIDTH, y0, y1, z0, z1) + block(
        right - p.PRESS_FIT - p.ENCODER_HOLD_DOWN_WIDTH, right - p.PRESS_FIT, y0, y1, z0, z1
    )


def encoder_pegs() -> Part:
    diameter = p.ENCODER_MOUNTING_HOLE_DIAMETER - 2 * p.ENCODER_PEG_FIT
    z0 = p.ENCODER_PCB_BACK_Z + p.ENCODER_PEG_END_ABOVE_POCKET_FLOOR
    pegs = [
        rod(diameter, p.encoder_world_x(step_x), p.encoder_world_y(step_z), z0, p.FRONT_INNER_Z + 0.01)
        for step_x, step_z in p.ENCODER_MOUNTING_HOLES_IN_STEP
    ]
    return pegs[0] + pegs[1]


def encoder_bushing_collar() -> Part:
    z0 = p.FRONT_INNER_Z - p.ENCODER_COLLAR_DEPTH
    z1 = p.FRONT_INNER_Z + 0.01
    outer = rod(p.ENCODER_COLLAR_BORE + 2 * p.ENCODER_COLLAR_WALL, 0, p.ENCODER_Y, z0, z1)
    return outer - rod(p.ENCODER_COLLAR_BORE, 0, p.ENCODER_Y, z0 - 0.01, z1 + 0.01)


def encoder_cutouts() -> Part:
    return rod(p.ENCODER_SHAFT_HOLE_DIAMETER, 0, p.ENCODER_Y, p.FRONT_INNER_Z - 0.01, p.BODY_DEPTH + 1)


def key_flap_cuts(index: int) -> Part:
    top = p.y_from_top(p.key_top_from_top(index))
    bottom = top - p.KEY_HEIGHT
    half = p.KEY_WIDTH / 2
    z0 = p.FRONT_INNER_Z - 0.01
    z1 = p.BODY_DEPTH + 0.01
    left_slot = block(-half - p.KEY_SLOT, -half, bottom - p.KEY_SLOT, top, z0, z1)
    right_slot = block(half, half + p.KEY_SLOT, bottom - p.KEY_SLOT, top, z0, z1)
    bottom_slot = block(-half - p.KEY_SLOT, half + p.KEY_SLOT, bottom - p.KEY_SLOT, bottom, z0, z1)
    hinge = block(-half, half, top - p.HINGE_WIDTH, top, z0, p.BODY_DEPTH - p.HINGE_THICKNESS)
    return left_slot + right_slot + bottom_slot + hinge


def key_nub(index: int) -> Part:
    y = p.y_from_top(p.key_nub_from_top(index))
    return rod(p.KEY_NUB_DIAMETER, p.SWITCH_PLUNGER_OFFSET, y, p.FRONT_INNER_Z - p.NUB_HEIGHT, p.FRONT_INNER_Z + 0.01)


def top_flap_cuts() -> Part:
    half = p.TOP_FLAP_WIDTH / 2
    inner_y = p.BODY_LENGTH / 2 - p.WALL - 0.01
    outer_y = p.BODY_LENGTH / 2 + 0.01
    slot_bottom_z = p.TOP_FLAP_FREE_EDGE_Z - p.KEY_SLOT
    left_slot = block(-half - p.KEY_SLOT, -half, inner_y, outer_y, slot_bottom_z, p.TOP_FLAP_HINGE_Z)
    right_slot = block(half, half + p.KEY_SLOT, inner_y, outer_y, slot_bottom_z, p.TOP_FLAP_HINGE_Z)
    free_edge_slot = block(-half - p.KEY_SLOT, half + p.KEY_SLOT, inner_y, outer_y, slot_bottom_z, p.TOP_FLAP_FREE_EDGE_Z)
    hinge_printed_from_the_face_side = block(
        -half,
        half,
        inner_y,
        p.BODY_LENGTH / 2 - p.HINGE_THICKNESS,
        p.TOP_FLAP_HINGE_Z - p.HINGE_WIDTH,
        p.TOP_FLAP_HINGE_Z,
    )
    return left_slot + right_slot + free_edge_slot + hinge_printed_from_the_face_side


def top_flap_nub() -> Part:
    inner_y = p.BODY_LENGTH / 2 - p.WALL
    half = p.KEY_NUB_DIAMETER / 2
    return block(
        p.SWITCH_PLUNGER_OFFSET - half,
        p.SWITCH_PLUNGER_OFFSET + half,
        inner_y - p.NUB_HEIGHT,
        inner_y + 0.01,
        p.TOP_NUB_Z - half,
        p.TOP_NUB_Z + half,
    )


def top_switch_pegs() -> Part:
    y = p.y_from_top(p.TOP_SWITCH_HOLE_FROM_TOP)
    pegs = []
    for side in (-1, 1):
        x = side * p.SWITCH_HOLE_CENTER_FROM_BODY_CENTER
        shoulder = rod(p.TOP_SWITCH_PEG_SHOULDER_DIAMETER, x, y, p.TOP_SWITCH_FRONT_SIDE_Z, p.FRONT_INNER_Z + 0.01)
        peg = rod(
            p.TOP_SWITCH_PEG_DIAMETER,
            x,
            y,
            p.TOP_SWITCH_BACK_SIDE_Z + p.TOP_SWITCH_PEG_END_ABOVE_BACK_SIDE,
            p.TOP_SWITCH_FRONT_SIDE_Z + 0.01,
        )
        pegs.append(shoulder + peg)
    return pegs[0] + pegs[1]


def button_pcb_mount() -> Part:
    hooks = [
        snap_hook_on_x_edge(
            sx * p.BUTTON_PCB_HOOK_X,
            p.BUTTON_PCB_HOOK_WIDTH,
            edge_y,
            toward,
            p.BUTTON_PCB_HOOK_ARM,
            p.BUTTON_PCB_HOOK_UNDERCUT,
            p.BUTTON_PCB_BACK_Z,
        )
        for sx in (-1, 1)
        for edge_y, toward in (
            (p.y_from_top(p.BUTTON_PCB_TOP_FROM_TOP), -1),
            (p.y_from_top(p.BUTTON_PCB_BOTTOM_FROM_TOP), 1),
        )
    ]
    gap_centers = [p.key_top_from_top(i) - (p.KEY_SPACING - p.KEY_SLOT) / 2 for i in range(1, p.KEY_COUNT)]
    posts = [
        rod(p.BUTTON_PCB_POST_DIAMETER, sx * p.BUTTON_PCB_POST_X, p.y_from_top(d), p.BUTTON_PCB_FRONT_Z, p.FRONT_INNER_Z + 0.01)
        for sx in (-1, 1)
        for d in gap_centers
    ]
    return sum(posts + hooks[1:], hooks[0])


def corner_bosses() -> Part:
    bosses = [rod(p.BOSS_DIAMETER, x, y, p.FRONT_SHELL_BOTTOM_Z, p.FRONT_INNER_Z + 0.01) for x, y in p.SCREW_POSITIONS]
    return sum(bosses[1:], bosses[0])


def insert_holes() -> Part:
    z0 = p.FRONT_SHELL_BOTTOM_Z
    holes = [rod(p.INSERT_HOLE_DIAMETER, x, y, z0 - 0.01, z0 + p.INSERT_HOLE_DEPTH) for x, y in p.SCREW_POSITIONS]
    return sum(holes[1:], holes[0])


def usb_cutouts() -> Part:
    outer_y = -p.BODY_LENGTH / 2
    plug_recess = block(
        -p.USB_PLUG_WIDTH / 2,
        p.USB_PLUG_WIDTH / 2,
        outer_y - 1,
        outer_y + p.WALL - p.USB_SOCKET_LIP,
        p.USB_PLUG_RECESS_BOTTOM_Z,
        p.USB_PLUG_RECESS_BOTTOM_Z + p.USB_PLUG_HEIGHT,
    )
    socket_drop_in_slot = block(
        -p.ESP_USB_WIDTH / 2 - p.FIT,
        p.ESP_USB_WIDTH / 2 + p.FIT,
        outer_y - 1,
        outer_y + p.WALL + 0.01,
        p.FRONT_SHELL_BOTTOM_Z - 0.01,
        p.ESP_USB_CENTER_Z + p.ESP_USB_HEIGHT / 2 + p.FIT,
    )
    return plug_recess + socket_drop_in_slot


def esp_seats() -> Part:
    z0 = p.ESP_FRONT_Z + p.ZERO_FIT
    z1 = p.FRONT_INNER_Z + 0.01
    socket_back_y = p.ESP_USB_END_Y + p.ESP_SOCKET_BACK_FROM_USB_EDGE
    socket_block = block(
        -p.ESP_SOCKET_BLOCK_WIDTH / 2,
        p.ESP_SOCKET_BLOCK_WIDTH / 2,
        socket_back_y + p.ZERO_FIT,
        socket_back_y + p.ZERO_FIT + p.ESP_SOCKET_BLOCK_LENGTH,
        z0,
        z1,
    )
    post_outer_x = p.ESP_BOARD_WIDTH / 2 - p.ESP_ANTENNA_POST_EDGE_MARGIN
    post_y1 = p.ESP_ANTENNA_END_Y - p.ESP_ANTENNA_POST_EDGE_MARGIN
    antenna_posts = [
        block(
            side * (post_outer_x - p.ESP_ANTENNA_POST_WIDTH),
            side * post_outer_x,
            post_y1 - p.ESP_ANTENNA_POST_LENGTH + p.ESP_ANTENNA_POST_EDGE_MARGIN,
            post_y1,
            z0,
            z1,
        )
        for side in (-1, 1)
    ]
    return socket_block + antenna_posts[0] + antenna_posts[1]


def front_shell() -> Part:
    shell = shell_body()
    shell += corner_bosses()
    shell += top_switch_pegs()
    shell += encoder_hold_downs()
    shell += encoder_pegs()
    shell += encoder_bushing_collar()
    shell += button_pcb_mount()
    shell += esp_seats()
    shell -= oled_cutouts()
    shell -= encoder_cutouts()
    shell -= top_flap_cuts()
    for i in range(p.KEY_COUNT):
        shell -= key_flap_cuts(i)
    shell -= insert_holes()
    shell -= usb_cutouts()
    shell += oled_hooks()
    shell += top_flap_nub()
    for i in range(p.KEY_COUNT):
        shell += key_nub(i)
    return shell
