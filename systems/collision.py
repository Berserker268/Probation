"""Resolve motion against solid footprints, lake and boundary."""
from config import (
    CLEARANCE, GATE_DEPTH, GATE_HALF, GATE_Y,
    PORCH_END, PORCH_HALF, TRUNK_RADIUS,
)
from math import ceil, hypot
from world.layout import (
    BUILDINGS, DECK_END, DECK_START, DECK_Y,
    LAKE_CENTER, WATER_EDGE,
)


def lake_contact(x,y):
    """Return the closest shoreline point when the camera would enter water."""
    if DECK_START <= x <= DECK_END-CLEARANCE and abs(y-DECK_Y) <= 31-CLEARANCE:
        return None
    if abs(x-LAKE_CENTER[0])>235 or abs(y-LAKE_CENTER[1])>135:
        return None
    inside = False
    nearest = float("inf")
    # Odd ray crossings mean inside. Check edge distance for camera clearance too.
    for i,(bx,by,_) in enumerate(WATER_EDGE):
        ax,ay,_ = WATER_EDGE[i-1]
        dx,dy = bx-ax,by-ay
        if (ay>y)!=(by>y) and x < ax+(y-ay)*dx/dy:
            inside = not inside
        t = max(0,min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)))
        px,py = ax+t*dx,ay+t*dy
        error = (x-px)**2+(y-py)**2
        if error < nearest:
            nearest,point = error,(px,py)
    if inside or nearest < CLEARANCE**2-1e-7:
        return point
    return None


def lake_step(x,y,u,v):
    contact = lake_contact(u,v)
    if contact is None:
        return u,v
    if DECK_START <= x <= DECK_END-CLEARANCE and abs(y-DECK_Y) <= 31-CLEARANCE:
        return min(u,DECK_END-CLEARANCE),v
    # Each substep is at most CLEARANCE, so the candidate can touch the
    # shore but cannot cross it from the outside. Retain tangential motion.
    nx,ny = u-contact[0],v-contact[1]
    length = hypot(nx,ny)
    if length < 1e-7:
        return x,y
    nx,ny = nx/length,ny/length
    return contact[0]+CLEARANCE*nx,contact[1]+CLEARANCE*ny


def perimeter_step(x, y, dx, dy):
    """Slide along the perimeter. Only the gate connects campus and porch."""
    inner = GATE_Y + GATE_DEPTH + CLEARANCE
    outer = GATE_Y - GATE_DEPTH - CLEARANCE
    opening = GATE_HALF - CLEARANCE
    if y >= inner:
        limit = 1282 - CLEARANCE
    elif y <= outer:
        limit = PORCH_HALF - 3 - CLEARANCE
    else:
        limit = opening
    x = max(-limit, min(limit, x+dx))
    low, high = PORCH_END + 3 + CLEARANCE, 1032 - CLEARANCE
    if abs(x) > opening:
        if y >= inner:
            low = inner
        else:
            high = outer
    return x, max(low, min(high, y+dy))


def building_bounds():
    """Solid exterior rectangles at eye level, including projecting door frames."""
    for name,b in BUILDINGS.items():
        x,front = b.entrance
        side = 17 if name in ("cedar","maple") else 4
        left,right = x-b.width/2-side, x+b.width/2+side
        base = {"library":18, "faculty":16}.get(name, 12)
        yield left, right, front-base, front+b.depth+4
        yield x-25, x+25, front-15, front
        if name != "cafe":
            for sign in (-1,1):
                u = x+sign*30
                yield u-3, u+3, front-31, front
                if name=="academic":
                    u = x+sign*66
                    yield u-6, u+6, front-32, front
                if name=="exam":
                    u = x+sign*53
                    yield u-7, u+7, front-37, front


def bounded_step(campus, x, y, dx, dy):
    """Keep short steps clear of solids, sliding along walls and round edges."""
    distance = hypot(dx,dy)
    steps = max(1,ceil(distance/CLEARANCE))
    dx,dy = dx/steps,dy/steps
    # Filter once per move. Include space for clearance and sliding.
    reach = distance + CLEARANCE
    buildings = () if campus.indoor else building_bounds()
    walls = [(l-CLEARANCE,r+CLEARANCE,f-CLEARANCE,b+CLEARANCE)
             for l,r,f,b in (*buildings, *campus.prop_boxes)
             if l-reach <= x <= r+reach and f-reach <= y <= b+reach]
    circles = [(u,v,r+CLEARANCE) for u,v,r in campus.prop_circles
               if abs(x-u)<=reach+r and abs(y-v)<=reach+r]
    circles.extend((u,v,TRUNK_RADIUS+CLEARANCE) for u,v,_ in campus.tree_sites
                   if abs(x-u)<=reach+TRUNK_RADIUS and abs(y-v)<=reach+TRUNK_RADIUS)
    seats = [arc for arc in campus.seat_arcs
             if hypot(x-arc.x,y-arc.y) <= reach+arc.length/2+9]
    for _ in range(steps):
        u,v = (x+dx,y+dy) if campus.indoor else perimeter_step(x,y,dx,dy)
        # Resolve axes separately so a blocked component cannot stop a slide.
        for left,right,front,back in walls:
            if front < y < back and left < u < right:
                u = left if x <= left else right
        for left,right,front,back in walls:
            if left < u < right and front < v < back:
                v = front if y <= front else back
        if not campus.indoor:
            u,v = lake_step(x,y,u,v)
        obstacles = circles + [(*arc.nearest(u,v),8+CLEARANCE) for arc in seats]
        for cx,cy,radius in obstacles:
            a,b = u-cx,v-cy
            if a*a+b*b < radius*radius:
                length = hypot(a,b)
                if length:
                    u,v = cx+a*radius/length,cy+b*radius/length
                else:
                    u,v = x,y
        # Check again after sliding along rocks, seats or rails.
        if not campus.indoor and lake_contact(u,v) is not None:
            break
        if any(l<u<r and f<v<b for l,r,f,b in walls):
            break
        if any((u-cx)**2+(v-cy)**2 < r*r-1e-7 for cx,cy,r in circles):
            break
        if any(hypot(u-a,v-b) < 8+CLEARANCE-1e-7
               for seat in seats for a,b in [seat.nearest(u,v)]):
            break
        x,y = u,v
    return x,y
