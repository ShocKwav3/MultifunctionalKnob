from build123d import Part

import params as p
from geometry import outline_slab, ring_opening, rod


def diffuser_ring() -> Part:
    ring = outline_slab(0, p.RING_BOTTOM_Z, p.RING_TOP_Z) - ring_opening(0, p.RING_BOTTOM_Z - 1, p.RING_TOP_Z + 1)
    for x, y in p.SCREW_POSITIONS:
        ring -= rod(p.SCREW_CLEARANCE_DIAMETER, x, y, p.RING_BOTTOM_Z - 1, p.RING_TOP_Z + 1)
    return ring
