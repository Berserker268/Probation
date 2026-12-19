"""Shared polygon construction and procedural materials."""
from config import GLASS
from dataclasses import dataclass
from graphics import visibility
from math import cos, sin, tau


def tint(color, light=1):
    return tuple(min(1, ((color >> shift) & 255)*light/255) for shift in (16,8,0))


@dataclass(frozen=True)
class Water:
    kind: str
    phase: float = 0
    direction: float = 0


@dataclass(frozen=True)
class Sway:
    x: float
    y: float
    phase: float
    base: float
    paint: object


def animated(color):
    return isinstance(color, (Water, Sway))


def face(campus, color, a, b, c, d, light=1):
    rgb = color if callable(color) or animated(color) else tint(color,light)
    poly = list(dict.fromkeys((a,b,c,d)))
    if len(poly) >= 3:
        normal = visibility.plane(poly)
        if normal:
            campus.geometry.append((normal,rgb,poly))


def tile(campus, x, y, w, d, color, z=0):
    a, b, s, n = x-w/2, x+w/2, y-d/2, y+d/2
    face(campus, color, (a,s,z), (b,s,z), (b,n,z), (a,n,z))


def box(campus, x, y, z, w, d, h, color):
    """Closed solid, with different shades for each orientation."""
    a, b, s, n, t = x-w/2, x+w/2, y-d/2, y+d/2, z+h
    face(campus, color,(a,s,z),(a,n,z),(b,n,z),(b,s,z))
    # A cooler reflected horizon at the foot of each window, brighter sky above.
    if color == GLASS:
        def glass(u,v,k):
            t = (k-z)/h
            return .16+.50*t,.28+.51*t,.38+.54*t
        color = glass
    elif h >= 22 and w >= 12 and d >= 12:
        base = color
        def wall(light):
            def surface(u,v,k):
                r,g,b = tint(base,light*(.77+.23*min(1,(k-z)/32)))
                return min(1,r*1.05),g,min(1,b+.045*(1-light))
            return surface
        face(campus, wall(.72),(b,n,z),(a,n,z),(a,n,t),(b,n,t))
        face(campus, wall(.88),(a,n,z),(a,s,z),(a,s,t),(a,n,t))
        face(campus, wall(.67),(b,s,z),(b,n,z),(b,n,t),(b,s,t))
        face(campus, wall(.99),(a,s,z),(b,s,z),(b,s,t),(a,s,t))
        tile(campus, x,y,w,d,base,t)
        return
    face(campus, color,(b,n,z),(a,n,z),(a,n,t),(b,n,t),.78)
    face(campus, color,(a,n,z),(a,s,z),(a,s,t),(a,n,t),.70)
    face(campus, color,(b,s,z),(b,n,z),(b,n,t),(b,s,t),.70)
    face(campus, color, (a,s,z), (b,s,z), (b,s,t), (a,s,t), .87)
    tile(campus, x, y, w, d, color, t)


def ring(campus, x, y, z, outer, inner, color, count=24):
    def point(i, r):
        return x+r*cos(tau*i/count), y+r*sin(tau*i/count), z
    for i in range(count):
        face(campus, color, point(i,outer), point(i+1,outer),
             point(i+1,inner), point(i,inner))


def taper(campus, x, y, z, r, top, h, color, count=10):
    """Tapered solids with a continuous directional highlight."""
    def point(i, radius, height):
        return x+radius*cos(tau*i/count), y+radius*sin(tau*i/count), height
    def curved(u,v,k):
        radius = max(.01,r+(top-r)*(k-z)/h)
        return tint(color,.81-.14*(u-x)/radius-.12*(v-y)/radius)
    side = curved if r >= 5 and not campus.distant and not animated(color) else color
    ring(campus, x,y,z,0,r,color,count)
    for i in range(count):
        face(campus, side, point(i,r,z), point(i+1,r,z), point(i+1,top,z+h),
             point(i,top,z+h), .84-.14*cos(tau*(i+.5)/count))
    if top:
        ring(campus, x, y, z+h, top, 0, color, count)


def roof(campus, x, y, z, w, d, color, rise):
    a,b,s,n = x-w/2,x+w/2,y-d/2,y+d/2
    # Close the eaves from below. Keep the ridge at its original height.
    lip = min(2,rise*.15)
    box(campus, x,y,z,w,d,lip,color)
    z += lip
    rise -= lip
    l,r = (a+d*.32,y,z+rise),(b-d*.32,y,z+rise)
    face(campus, color,(b,n,z),(a,n,z),l,r,.74)
    face(campus, color,(a,n,z),(a,s,z),l,l,.84)
    face(campus, color,(b,s,z),(b,n,z),r,r,.64)
    face(campus, color,(a,s,z),(b,s,z),r,l)
