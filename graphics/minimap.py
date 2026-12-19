"""Bottom-left campus plate and next-checkpoint marker."""
from math import cos, radians, sin

from config import BUILDING_NAMES, FOUNTAIN_Y, GATE_Y, PORCH_END
from graphics.creator import GOLD, NAVY, RED, rect
from graphics.lettering import text
from graphics.palette import PAPER
from world.layout import BUILDINGS, LAKE_CENTER, ROUTES

LEFT, TOP, WIDTH, HEIGHT = 16, 538, 214, 246
WEST, EAST = -1282, 1282
SOUTH, NORTH = PORCH_END, 1032


def project(x, y, box=None):
    left, top, width, height = box or (LEFT, TOP, WIDTH, HEIGHT)
    u = (x - WEST) / (EAST - WEST)
    v = (NORTH - y) / (NORTH - SOUTH)
    return left + 10 + u * (width - 20), top + 22 + v * (height - 52)


def plot(x, y, size, colour, box=None):
    px, py = project(x, y, box)
    rect(px - size / 2, py - size / 2, size, size, colour)


def draw(view, heading):
    rect(LEFT, TOP, WIDTH, HEIGHT, NAVY)
    rect(LEFT, TOP, WIDTH, 4, GOLD)
    floor = view.get("floor")
    mark = view.get("mark")
    pose = view["pose"]
    goal = BUILDING_NAMES.get(view.get("checkpoint"), "")
    if floor:
        name, level, width, depth = floor
        box = (LEFT, TOP, WIDTH, HEIGHT)
        rect(LEFT + 18, TOP + 28, WIDTH - 36, HEIGHT - 58, 0x31425f)
        scale_x = (WIDTH - 52) / max(width, 1)
        scale_y = (HEIGHT - 80) / max(depth, 1)
        def local(x, y):
            return LEFT + 26 + (x + width / 2) * scale_x, TOP + 36 + (depth - y) * scale_y
        colours = (0x3d5a80, 0x4c6a58, 0x6b4f3a, 0x5a4668, 0x3f5d6b)
        for i, (label, x, y, w, d) in enumerate(view.get("rooms") or ()):
            x0, y0 = local(x - w / 2, y + d / 2)
            x1, y1 = local(x + w / 2, y - d / 2)
            rect(min(x0, x1), min(y0, y1), abs(x1 - x0), abs(y1 - y0), colours[i % len(colours)])
            text((x0 + x1) / 2 - 18, (y0 + y1) / 2, label[:10], PAPER, 9)
        px, py = local(pose[0], pose[1])
        rect(px - 3, py - 3, 6, 6, GOLD)
        if mark:
            mx, my = local(*mark)
            steps = max(2, int(((mx - px) ** 2 + (my - py) ** 2) ** 0.5 / 7))
            for i in range(1, steps):
                t = i / steps
                rect(px + (mx - px) * t - 1.5, py + (my - py) * t - 1.5, 3, 3, GOLD)
            rect(mx - 8, my - 8, 16, 16, GOLD)
            rect(mx - 5, my - 5, 10, 10, RED)
        floor_name = ("GROUND", "SECOND", "THIRD")[level] if level < 3 else str(level)
        text(LEFT + 12, TOP + 22, BUILDING_NAMES.get(name, name.upper()) + " / " + floor_name, GOLD, 11)
        if goal:
            text(LEFT + 12, TOP + HEIGHT - 12, "GO " + goal, GOLD, 12)
        return
    rect(LEFT + 8, TOP + 18, WIDTH - 16, HEIGHT - 42, 0x1b4a3a)
    lake_x, lake_y = project(*LAKE_CENTER)
    rect(lake_x - 18, lake_y - 10, 36, 20, 0x3d7f96)
    for route in ROUTES:
        for (x, y), (u, v) in zip(route, route[1:]):
            ax, ay = project(x, y)
            bx, by = project(u, v)
            steps = max(2, int(((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5 / 4))
            for i in range(steps + 1):
                t = i / steps
                rect(ax + (bx - ax) * t - 1, ay + (by - ay) * t - 1, 2, 2, 0xd8c3a4)
    dest = view.get("checkpoint")
    for name, spec in BUILDINGS.items():
        x, y = project(spec.x, spec.y)
        w = spec.width / (EAST - WEST) * (WIDTH - 20)
        d = spec.depth / (NORTH - SOUTH) * (HEIGHT - 52)
        rect(x - w / 2, y - d / 2, w, d, GOLD if name == dest else 0xc98462)
        ex, ey = project(*spec.entrance)
        rect(ex - 2, ey - 2, 4, 4, PAPER)
    fx, fy = project(0, FOUNTAIN_Y)
    rect(fx - 5, fy - 5, 10, 10, 0x6eb7c4)
    gx, gy = project(0, GATE_Y)
    rect(gx - 6, gy - 2, 12, 4, GOLD)
    px, py = project(pose[0], pose[1])
    rect(px - 3, py - 3, 6, 6, GOLD)
    hx = px + 8 * sin(radians(heading))
    hy = py - 8 * cos(radians(heading))
    rect(hx - 1.5, hy - 1.5, 3, 3, PAPER)
    if mark:
        mx, my = project(*mark)
        steps = max(2, int(((mx - px) ** 2 + (my - py) ** 2) ** 0.5 / 7))
        for i in range(1, steps):
            t = i / steps
            rect(px + (mx - px) * t - 1.5, py + (my - py) * t - 1.5, 3, 3, GOLD)
        rect(mx - 9, my - 9, 18, 18, GOLD)
        rect(mx - 5, my - 5, 10, 10, RED)
    if goal:
        rect(LEFT + 8, TOP + HEIGHT - 24, WIDTH - 16, 18, NAVY)
        text(LEFT + 12, TOP + HEIGHT - 10, "GO " + goal, GOLD, 12)
