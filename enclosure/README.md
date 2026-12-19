# Enclosure

The 3D-printed enclosure of the MultifunctionalKnob, modelled in Python with [build123d](https://github.com/gumyr/build123d). The STEP models of the bought parts are in `components/`.

## Parts

| Part | File | Print |
|---|---|---|
| Front shell: display window, knob hole, three flexure keys, top button flap, ESP32-C3 seats, corner screw bosses | `front_shell.py` | Front face on the bed |
| Back plate: LED strip groove, encoder pocket, ESP32-C3 back supports, countersunk screw holes | `back_tray.py` | Back on the bed |
| Diffuser ring: the band that glows, between the plate and the front shell. Its edge at the USB end is narrower. | `diffuser_ring.py` | Flat on the bed, translucent filament |
| Knob: D-bore for the encoder shaft | `knob.py` | Top face on the bed |

`params.py` holds every dimension. `components.py` places the bought parts. `pcbs.py` holds the outline of the button PCB.

## Coordinates

X is the width, Y is the length with the top end at +Y, and Z is the depth with the front face at +Z. The back of the plate is at Z = 0.

## Preview

The preview shows the printed parts and the bought parts in their assembled positions, in the OCP CAD Viewer inside VS Code.

1. Install [uv](https://docs.astral.sh/uv/) and the VS Code extension **OCP CAD Viewer**.
2. In a terminal in `enclosure/`, install the Python dependencies:

```bash
uv sync
```

3. In VS Code, open the viewer: click the OCP CAD Viewer icon in the activity bar, or run **OCP CAD Viewer: Open viewer** from the command palette. Keep the viewer tab open.
4. In the same terminal, run the preview:

```bash
uv run python preview.py
```

5. In the viewer tree, show or hide each part. The printed parts are transparent, so the bought parts are visible inside them.

If the script prints `Port could not be cast to integer value as 'None'`, the viewer is not open. Open it, then run the script again.

## Export

```bash
uv run python main.py
```

The script writes an STL file and a STEP file for each printed part to `build/`. It also prints the hardware list and the PCB dimensions.

## Hardware

- 4 × M3 heat-set inserts, L6, OD 4.5 mm
- 4 × M3 × 10 mm countersunk screws, in the corners from the back
- 4 × mouse switches: three keys and the top button
- WS2812 2020 LED strip, 5 mm wide, in three lengths: the two sides and the top end, with wire bridges at the two top corners

## PCBs

Make the button PCB to the size that `main.py` prints. It carries the three key switches and is the wiring hub. It needs no holes: four hooks hold its top and bottom edges. The top switch needs no PCB.

## Assembly

1. Press the four inserts into the front-shell corner bosses with a soldering iron.
2. Remove the OLED header pins and solder the wires to the pads. Push the OLED into its pocket, glass side first, until the four hooks snap over the board.
3. Solder the signal and GND wires to the top switch. Push its two mounting holes onto the two pegs inside the top end, plunger toward the top wall, until it stops on the peg shoulders. When the case is closed, a finger on the plate holds it there.
4. Push the button PCB in until the four hooks snap over its top and bottom edges.
5. Trim the encoder pins and the switch pins flush. With the front shell face down, push the encoder bushing into the collar inside the shaft hole, and the two holes in its PCB onto the two pegs. The encoder does not use its nut and washer.
6. With the front shell face down, drop the ESP32-C3 in, components down. The USB socket goes into the slot in the bottom wall. The board rests on the block behind the socket and the two posts at the antenna end. When the case is closed, the plate presses it in place.
7. Stick the three LED strip lengths in the groove of the plate, LEDs toward the front. Bridge the two top corners with short wires around the screw posts. Feed the input wires through the channel near the ESP32-C3.
8. Put the diffuser ring on the plate, then put the front shell on the ring.
9. Install the four screws from the back. Press the knob onto the shaft.

## Test prints

Print these before the full parts:

- One key with its hinge. Change `HINGE_THICKNESS` if the key is too stiff or too weak.
- The encoder collar. Change `ENCODER_COLLAR_BORE` if the bushing does not press in, or if it is loose.
- One insert boss. Change `INSERT_HOLE_DIAMETER` if the insert goes in without force or floods the hole.
- The OLED pocket. The hook arms are short, so the snap is stiff. Change `OLED_HOOK_UNDERCUT` if the board does not go in.
- The top switch pegs. Change `SWITCH_HOLE_CENTER_BELOW_PLUNGER_FACE` if the pegs do not line up with the switch holes.
- The ESP32-C3 seats. The board must not move when you push or pull the cable. Change `ESP_SOCKET_BACK_FROM_USB_EDGE` if the block behind the socket does not touch it, or `ESP_GAP_TO_BOTTOM_WALL` if the board edge does not touch the bottom wall.
