from build123d import Part

import params as p
from geometry import block


def button_pcb() -> Part:
    half = p.BUTTON_PCB_WIDTH / 2
    return block(
        -half,
        half,
        p.y_from_top(p.BUTTON_PCB_BOTTOM_FROM_TOP),
        p.y_from_top(p.BUTTON_PCB_TOP_FROM_TOP),
        p.BUTTON_PCB_BACK_Z,
        p.BUTTON_PCB_FRONT_Z,
    )


def pcb_report() -> str:
    button_height = p.BUTTON_PCB_BOTTOM_FROM_TOP - p.BUTTON_PCB_TOP_FROM_TOP
    keep_out = p.BUTTON_PCB_POST_DIAMETER / 2 + 0.5
    lines = [
        "Button PCB (seen from the switch side, top edge toward the knob), no holes",
        f"  size: {p.BUTTON_PCB_WIDTH:.1f} x {button_height:.1f} x {p.PCB_THICKNESS:.1f} mm",
        f"  keep {p.BUTTON_PCB_HOOK_WIDTH / 2 + 0.5:.1f} mm free of parts around the four hooks at"
        f" {p.BUTTON_PCB_HOOK_X:.1f} mm left and right of the centre line, on the top and bottom edges",
    ]
    for i in range(p.KEY_COUNT):
        plunger_from_top = p.key_nub_from_top(i) - p.BUTTON_PCB_TOP_FROM_TOP
        lines.append(
            f"  K{i + 1}: switch body centred on the centre line, {plunger_from_top:.1f} mm below the top edge;"
            f" plunger {p.SWITCH_PLUNGER_OFFSET:.2f} mm right of the centre line"
        )
    gap_centers = [p.key_top_from_top(i) - (p.KEY_SPACING - p.KEY_SLOT) / 2 for i in range(1, p.KEY_COUNT)]
    for d in gap_centers:
        lines.append(
            f"  standoff contact: {d - p.BUTTON_PCB_TOP_FROM_TOP:.1f} mm below the top edge,"
            f" {p.BUTTON_PCB_POST_X:.1f} mm left and right; keep {keep_out:.1f} mm free of parts"
        )
    lines += [
        "  on the back, keep the switch pins trimmed flush; pillars press at"
        f" {p.BUTTON_PCB_PILLAR_X:.1f} mm left and right of the centre line, level with each plunger",
    ]
    return "\n".join(lines)
