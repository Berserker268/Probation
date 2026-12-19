"""Solid ambient bodies, door holds and simple crowd yielding."""
from math import hypot

from config import CLEARANCE
from systems.collision import bounded_step
from systems.doors import doorway
from world.layout import BUILDINGS
from world.rooms import LIFT_X

NPC_RADIUS = CLEARANCE
CONTACT = CLEARANCE * 2
SIDESTEP = 14
DEADLOCK = 1.2


class DoorProbe:
    """Minimal stand-in so doorway() can test an NPC point."""
    def __init__(self, x, y, room):
        self.x, self.y, self.room = x, y, room


def near_door(room, point):
    probe = DoorProbe(point[0], point[1], room if getattr(room, "indoor", False) else None)
    if doorway(probe):
        return True
    if probe.room is None:
        for spec in BUILDINGS.values():
            x, y = spec.entrance
            if abs(point[0] - x) <= 23 and 0 < y - point[1] <= 52:
                return True
    elif point[1] <= 29 and (abs(point[0]) <= 21 or abs(point[0] - LIFT_X) <= 20):
        return True
    return False


def body_pos(body):
    if hasattr(body, "pos"):
        return body.pos
    if hasattr(body, "x"):
        return body.x, body.y
    return body


def blocked(point, bodies, ignore=None, gap=CONTACT):
    hits = []
    for body in bodies:
        if body is ignore:
            continue
        pos = body_pos(body)
        if hypot(point[0] - pos[0], point[1] - pos[1]) < gap:
            hits.append(body)
    return hits


def stop_at_circle(ax, ay, bx, by, cx, cy, radius):
    """Return the first contact point from A toward B against a circle."""
    dx, dy = bx - ax, by - ay
    fx, fy = ax - cx, ay - cy
    span = dx * dx + dy * dy
    if span < 1e-12:
        return ax, ay
    b = 2 * (fx * dx + fy * dy)
    c = fx * fx + fy * fy - radius * radius
    disc = b * b - 4 * span * c
    if disc < 0:
        return ax, ay
    t = (-b - disc ** 0.5) / (2 * span)
    t = max(0.0, min(1.0, t))
    return ax + dx * t, ay + dy * t


def slide(world, x, y, dx, dy, blockers=()):
    """Move against the world. NPC circles stop the player and never shove them."""
    nx, ny = bounded_step(world, x, y, dx, dy)
    for body in blockers:
        px, py = body_pos(body)
        new = hypot(nx - px, ny - py)
        if new >= CONTACT:
            continue
        old = hypot(x - px, y - py)
        if old < CONTACT - 1e-6:
            if new + 1e-6 < old:
                nx, ny = x, y
            continue
        nx, ny = stop_at_circle(x, y, nx, ny, px, py, CONTACT)
        nx, ny = bounded_step(world, x, y, nx - x, ny - y)
    return nx, ny


def sidestep(world, actor, other, blockers=()):
    dx, dy = actor.pos[0] - other.pos[0], actor.pos[1] - other.pos[1]
    length = hypot(dx, dy) or 1
    px, py = -dy / length, dx / length
    start = actor.pos
    for sign in (1, -1):
        tx = actor.pos[0] + px * SIDESTEP * sign
        ty = actor.pos[1] + py * SIDESTEP * sign
        moved = bounded_step(world, actor.pos[0], actor.pos[1], tx - actor.pos[0], ty - actor.pos[1])
        if hypot(moved[0] - actor.pos[0], moved[1] - actor.pos[1]) <= 4:
            continue
        if blocked(moved, blockers, ignore=actor):
            continue
        actor.pos = moved
        return True
    actor.pos = start
    return False
