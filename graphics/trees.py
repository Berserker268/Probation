"""Height-weighted crown sway for nearby detailed trees."""
from math import sin, cos

NEAR = 605
SWAY = 1.8


def sway_point(sway, point, seconds, eye, enabled=True):
    """Offset a crown vertex. Trunks and distant or disabled trees stay put."""
    x, y, z = point
    if not enabled or z <= sway.base:
        return point
    if (eye[0] - sway.x) ** 2 + (eye[1] - sway.y) ** 2 > NEAR ** 2:
        return point
    height = (z - sway.base) / 36
    dx = SWAY * height * sin(seconds * 1.25 + sway.phase)
    dy = SWAY * height * cos(seconds * 1.05 + sway.phase * 1.6)
    return x + dx, y + dy, z


def draw_sway(sway, colours, poly, seconds, eye, enabled=True):
    from OpenGL.GL import glColor3f, glVertex3f
    last = None
    for i, point in enumerate(poly):
        rgb = colours[i] if isinstance(colours, tuple) and colours and isinstance(colours[0], tuple) else colours
        if rgb is not last:
            glColor3f(*rgb)
            last = rgb
        glVertex3f(*sway_point(sway, point, seconds, eye, enabled))
