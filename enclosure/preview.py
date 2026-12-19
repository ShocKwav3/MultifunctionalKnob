from ocp_vscode import show

from back_tray import back_tray
from components import encoder, esp32, key_switches, led_strip, oled, top_switch
from diffuser_ring import diffuser_ring
from front_shell import front_shell
from knob import knob
from pcbs import button_pcb

PRINTED = {
    "front_shell": (front_shell, "#d9dde3"),
    "back_tray": (back_tray, "#aeb6c1"),
    "diffuser_ring": (diffuser_ring, "#fff4d6"),
    "knob": (knob, "#8e98a6"),
}
REFERENCE = {
    "oled": (oled, "#1b1f24"),
    "encoder": (encoder, "#3a3f47"),
    "esp32": (esp32, "#2e7d4f"),
    "button_pcb": (button_pcb, "#2e7d4f"),
    "top_switch": (top_switch, "#1b1f24"),
    "led_strip": (led_strip, "#e8a838"),
}

if __name__ == "__main__":
    shapes, names, colors, alphas = [], [], [], []
    for name, (build, color) in PRINTED.items():
        shapes.append(build())
        names.append(name)
        colors.append(color)
        alphas.append(0.6)
    for name, (build, color) in REFERENCE.items():
        shapes.append(build())
        names.append(name)
        colors.append(color)
        alphas.append(1.0)
    for index, switch in enumerate(key_switches(), start=1):
        shapes.append(switch)
        names.append(f"switch_k{index}")
        colors.append("#1b1f24")
        alphas.append(1.0)
    show(*shapes, names=names, colors=colors, alphas=alphas)
