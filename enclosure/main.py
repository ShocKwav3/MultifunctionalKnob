from pathlib import Path

from build123d import export_step, export_stl

import params as p
from back_tray import back_tray
from diffuser_ring import diffuser_ring
from front_shell import front_shell
from knob import knob
from pcbs import pcb_report

BUILD_DIR = Path(__file__).parent / "build"
PRINTED_PARTS = {
    "front_shell": front_shell,
    "back_tray": back_tray,
    "diffuser_ring": diffuser_ring,
    "knob": knob,
}


def hardware_report() -> str:
    return "\n".join(
        [
            f"Body: {p.BODY_WIDTH:.1f} x {p.BODY_LENGTH:.1f} x {p.BODY_DEPTH:.1f} mm, knob {p.KNOB_DIAMETER:.0f} mm",
            f"Heat-set inserts: 4 x M3 x L{p.INSERT_LENGTH:.0f} x OD4.5",
            f"Countersunk screws: 4 x M3 x {p.SCREW_LENGTH:.0f}, in the corners from the back",
            "Mouse switches: 4 (three keys and the top button)",
            "WS2812 2020 strip, 5 mm: three lengths, the two sides and the top end",
        ]
    )


def main() -> None:
    BUILD_DIR.mkdir(exist_ok=True)
    for name, build in PRINTED_PARTS.items():
        part = build()
        export_stl(part, BUILD_DIR / f"{name}.stl")
        export_step(part, BUILD_DIR / f"{name}.step")
        print(f"wrote {name}.stl and {name}.step")
    print(hardware_report())
    print(pcb_report())


if __name__ == "__main__":
    main()
