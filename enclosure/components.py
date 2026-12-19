from functools import cache
from pathlib import Path

from build123d import Compound, Cylinder, Location, Part, Plane, Pos, Rot, import_step

import params as p
from geometry import block, rod

COMPONENT_DIR = Path(__file__).parent / "components"


@cache
def load_step(name: str) -> Compound:
    return import_step(COMPONENT_DIR / name)


def oled() -> Part:
    board_and_glass = block(-30, 30, -10, 10, p.OLED_BOARD_BACK_IN_STEP, p.OLED_GLASS_TOP_IN_STEP)
    header_pins = block(-30, p.OLED_HEADER_PINS_END_X_IN_STEP, -10, 10, p.OLED_BOARD_FRONT_IN_STEP + 0.01, 10)
    return Pos(*p.OLED_OFFSET) * (load_step("0.91in OLED.STEP") & board_and_glass - header_pins)


def encoder() -> Part:
    pcb_and_body = block(-20, 20, -1, p.ENCODER_BODY_TOP_IN_STEP, -20, 20)
    placed = Pos(*p.ENCODER_OFFSET) * Rot(90, 0, 0) * (load_step("Encoder KY-040.STEP") & pcb_and_body)
    bushing = rod(p.ENCODER_BUSHING_DIAMETER, 0, p.ENCODER_Y, p.ENCODER_BODY_TOP_Z, p.ENCODER_BUSHING_TOP_Z)
    shaft = rod(p.ENCODER_SHAFT_DIAMETER, 0, p.ENCODER_Y, p.ENCODER_BUSHING_TOP_Z, p.ENCODER_SHAFT_TOP_Z)
    flat_x = p.ENCODER_SHAFT_FLAT_ACROSS - p.ENCODER_SHAFT_DIAMETER / 2
    flat = block(
        flat_x,
        p.ENCODER_SHAFT_DIAMETER,
        p.ENCODER_Y - p.ENCODER_SHAFT_DIAMETER,
        p.ENCODER_Y + p.ENCODER_SHAFT_DIAMETER,
        p.ENCODER_SHAFT_TOP_Z - p.ENCODER_SHAFT_FLAT_LENGTH,
        p.ENCODER_SHAFT_TOP_Z + 1,
    )
    return placed + bushing + (shaft - flat)


def esp32() -> Part:
    usb_toward_bottom_components_toward_front = Location(
        Plane(origin=p.ESP_STEP_OFFSET, x_dir=(0, -1, 0), z_dir=(-1, 0, 0))
    )
    placed = usb_toward_bottom_components_toward_front * load_step("esp32c3_.STEP")
    measured_board_length = block(-20, 20, -100, p.ESP_ANTENNA_END_Y, -10, 30)
    return placed & measured_board_length


def mouse_switch() -> Part:
    body_center_x = -p.SWITCH_PLUNGER_OFFSET
    body = block(
        body_center_x - p.SWITCH_BODY_LENGTH / 2,
        body_center_x + p.SWITCH_BODY_LENGTH / 2,
        -p.SWITCH_BODY_WIDTH / 2,
        p.SWITCH_BODY_WIDTH / 2,
        -p.SWITCH_BODY_HEIGHT,
        0,
    )
    plunger = block(
        -p.SWITCH_PLUNGER_LENGTH / 2,
        p.SWITCH_PLUNGER_LENGTH / 2,
        -p.SWITCH_PLUNGER_WIDTH / 2,
        p.SWITCH_PLUNGER_WIDTH / 2,
        0,
        p.SWITCH_PLUNGER_HEIGHT,
    )
    trimmed_pin_bottom = -p.SWITCH_BODY_HEIGHT - p.PCB_THICKNESS - 0.8
    pins = [
        block(x - 0.3, x + 0.3, -0.4, 0.4, trimmed_pin_bottom, -p.SWITCH_BODY_HEIGHT)
        for x in (body_center_x - p.SWITCH_PIN_PITCH, body_center_x, body_center_x + p.SWITCH_PIN_PITCH)
    ]
    holes = [
        Pos(body_center_x + side * p.SWITCH_HOLE_CENTER_FROM_BODY_CENTER, 0, -p.SWITCH_HOLE_CENTER_BELOW_PLUNGER_FACE)
        * Rot(90, 0, 0)
        * Cylinder(p.SWITCH_HOLE_DIAMETER / 2, p.SWITCH_BODY_WIDTH + 1)
        for side in (-1, 1)
    ]
    return sum(pins, body + plunger) - holes[0] - holes[1]


def key_switches() -> list[Part]:
    return [
        Pos(p.SWITCH_PLUNGER_OFFSET, p.y_from_top(p.key_nub_from_top(i)), p.BUTTON_PCB_FRONT_Z + p.SWITCH_BODY_HEIGHT)
        * mouse_switch()
        for i in range(p.KEY_COUNT)
    ]


def top_switch() -> Part:
    plunger_toward_top = Rot(-90, 0, 0)
    return (
        Pos(p.SWITCH_PLUNGER_OFFSET, p.y_from_top(p.TOP_SWITCH_BODY_TOP_FROM_TOP), p.TOP_NUB_Z)
        * plunger_toward_top
        * mouse_switch()
    )


def led_strip() -> Part:
    z0 = p.LED_GROOVE_FLOOR
    z1 = z0 + p.LED_STRIP_THICKNESS
    half_width = p.LED_STRIP_WIDTH / 2
    center_inset = p.LED_STRIP_INSET + half_width
    side_x = p.BODY_WIDTH / 2 - center_inset
    end_y = p.BODY_LENGTH / 2 - center_inset
    side_half_length = p.BODY_LENGTH / 2 - p.LED_STRIP_END_INSET
    end_half_length = p.BODY_WIDTH / 2 - p.LED_STRIP_END_INSET
    segments = [
        block(sx * side_x - half_width, sx * side_x + half_width, -side_half_length, side_half_length, z0, z1)
        for sx in (-1, 1)
    ] + [
        block(-end_half_length, end_half_length, end_y - half_width, end_y + half_width, z0, z1)
    ]
    centers = [
        (sx * side_x, -side_half_length + p.LED_PITCH / 2 + i * p.LED_PITCH)
        for sx in (-1, 1)
        for i in range(int(2 * side_half_length // p.LED_PITCH))
    ] + [
        (-end_half_length + p.LED_PITCH / 2 + i * p.LED_PITCH, end_y)
        for i in range(int(2 * end_half_length // p.LED_PITCH))
    ]
    half = p.LED_SIZE / 2
    leds = [block(x - half, x + half, y - half, y + half, z1, z1 + p.LED_HEIGHT) for x, y in centers]
    return sum(leds + segments[1:], segments[0])
