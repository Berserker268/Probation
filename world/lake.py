"""Lakeshore, park, deck and water surface."""
from config import PATH, WOOD
from functools import lru_cache
from config import INK
from math import atan2, cos, hypot, sin, tau
from world.furniture import path_bench
from world.geometry import Water, box, face, tint
from world.grounds import promenade
from world.layout import (
    BANK, DECK_END, DECK_HEIGHT, DECK_PLANKS, DECK_START,
    DECK_Y, LAKE_CENTER, WATER_EDGE,
)
from world.plants import tree
from world.state import solid_box, solid_circle


def shore_rock(campus, x,y,seed):
    """Irregular rounded stone, contained in its collision footprint."""
    solid_circle(campus, x,y,12)
    height = 8+3*sin(seed*2.3)
    angle = seed*2.4
    base = (0x968e82,0x778587,0xa19b90,0x837f7b)[seed%4]
    def stone(u,v,k):
        sun = .58+.46*k/height-.011*(u-x)-.009*(v-y)
        return tint(base,sun+.045*sin(.77*u+.34*v))
    def vertex(i,level):
        a = (i%count)*tau/count
        r,z = level
        radius = r*(10.6+cos(3*a+angle)+.35*sin(5*a-angle))
        u,v = radius*cos(a),radius*sin(a)*.82
        return (x+u*cos(angle)-v*sin(angle)+1.4*z,
                y+u*sin(angle)+v*cos(angle)-z,height*z)
    count = 6 if campus.distant else 11
    profile = [(1,0),(.8,.63),(0,1)] if campus.distant else [
        (.88,0),(1,.27),(.89,.61),(.62,.88),(.29,.98),(0,1)]
    for bottom,top in zip(profile,profile[1:]):
        for i in range(count):
            face(campus, stone,vertex(i,bottom),vertex(i+1,bottom),
                 vertex(i+1,top),vertex(i,top))


def lake_surface(campus):
    """Subdivide toward the shore, retaining the collision polygon exactly."""
    x,y = LAKE_CENTER
    for i,point in enumerate(BANK):
        face(campus, 0xb6a381,(x,y,0),BANK[i-1],point,(x,y,0))
    previous = [(x,y,0)]*len(WATER_EDGE)
    water = Water("lake")
    levels = 5 if campus.distant else 10
    for level in range(1,levels+1):
        t = level/levels
        current = [(x+t*(u-x),y+t*(v-y),0) for u,v,_ in WATER_EDGE]
        for i,point in enumerate(current):
            face(campus, water,previous[i-1],current[i-1],point,previous[i])
        previous = current
    # Broken, tapered streaks catch the light between broader wave crests.
    for i in range(0,38,3 if campus.distant else 1):
        u,v = x+(i*67)%264-132,y+(i*41)%134-67
        w = 4+(i*13)%11
        if u-w-4 < DECK_END and abs(v-DECK_Y) < 35:
            continue
        face(campus, Water("glint",i*2.4),(u-w,v,0),(u,v-.85,0),
             (u+w,v,0),(u,v+.85,0))


@lru_cache(maxsize=4096)
def lake_vertex(x,y):
    """Cache fixed distances and phases, including vertices split by the BSP."""
    u,v = x-LAKE_CENTER[0],y-LAKE_CENTER[1]
    index = int((atan2(v/.64,u/1.16)%tau)*len(WATER_EDGE)/tau)
    ax,ay,_ = WATER_EDGE[index%len(WATER_EDGE)]
    bx,by,_ = WATER_EDGE[(index+1)%len(WATER_EDGE)]
    distance = abs((x-ax)*(by-ay)-(y-ay)*(bx-ax))/hypot(bx-ax,by-ay)
    return min(1,distance/34),.054*u+.071*v,.131*v-.019*u


@lru_cache(maxsize=2048)
def lake_wave(x,y,seconds):
    depth,a,b = lake_vertex(x,y)
    wave = .64*sin(a-1.55*seconds)+.36*sin(b+2.05*seconds)
    crest = max(0,wave)**4
    return depth*wave, (.26-.15*depth+.27*crest,
                        .64-.20*depth+.22*crest+.05*wave,
                        .63-.10*depth+.23*crest+.06*wave)


def park(campus):
    lake_surface(campus)
    for i in range(DECK_PLANKS):
        box(campus, DECK_START+i*10,DECK_Y,0,9,62,DECK_HEIGHT,WOOD if i%2 else 0xd58b52)
    for u in (520,590,661):
        for v in (-69,-9):
            box(campus, u,v,0,7,7,21,INK)
    promenade(campus, [(340,-10),(428,-39),(525,-39)],48,PATH)
    for v in (-69,-9):
        solid_box(campus, 590,v,150,7)
        box(campus, 590,v,21,148,5,4,WOOD)
    for u,v in ((555,69),(526,-138),(976,98),(1002,-132)):
        tree(campus, u,v,False,1.65)
    for sample in (12,18,25,29):
        path_bench(campus, 8,sample,-1,face_away=True)
    for i in range(9):
        u,v = 657+i*28,68+13*sin(i)
        shore_rock(campus, u,v,i)
