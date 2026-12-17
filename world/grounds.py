"""Paths, landscaping, perimeter and sports field."""
from config import (
    CREAM, FIELD, FOUNTAIN_Y, GATE_Y,
    GRASS, PATH, PORCH_END, PORCH_HALF,
    SHADE, STONE, WOOD,
)
from config import INK
from math import cos, sin, tau
from world.furniture import bench, lamp, sign
from world.geometry import box, face, ring, roof, tile
from world.layout import BUILDINGS, ROUTES, path_sample
from world.plants import bed, lawn, tree
from world.state import solid_box


def promenade(campus, points, width, color):
    previous = None
    for step in range(8*(len(points)-1)+1):
        x,y,dx,dy,_ = path_sample(points,step/8)
        k = width/2
        left,right = (x-dy*k,y+dx*k,0),(x+dy*k,y-dx*k,0)
        if previous:
            face(campus, color,*previous,right,left)
        if previous and color == PATH and not campus.distant:
            # Narrow expansion joints across the paving.
            a,b = previous
            c = tuple(v+.018*(u-v) for u,v in zip(right,b))
            d = tuple(v+.018*(u-v) for u,v in zip(left,a))
            face(campus, 0xb4aa98,a,b,c,d)
        previous = left,right


def grounds(campus):
    tile(campus, 0,0,4500,4000,0x718e58)
    if campus.distant:
        tile(campus, 0,0,2600,2100,GRASS)
    else:
        for x in range(-1200,1300,160):
            for y in range(-960,1050,160):
                tile(campus, x,y,160,160,lawn)
    shadow_layer = len(campus.geometry)
    # Place projected ground shadows under the paving so paths stay unobstructed.
    for spec in BUILDINGS.values():
        x,y = spec.x,spec.y
        reach = 18+spec.floors*13
        tile(campus, x+reach/2,y+reach*.28,spec.width+reach,spec.depth+reach*.56,SHADE)
    # Winding routes meet at the fountain, plaza and building forecourts.
    for width,color in ((86,0xb78c79),(74,PATH)):
        for path in ROUTES:
            promenade(campus, path,width,color)
    for spec in BUILDINGS.values():
        x,y = spec.entrance
        tile(campus, x,y-48,spec.width+48,112,STONE)
        tile(campus, x,y-48,spec.width+36,104,PATH)
        tile(campus, x,y-7,spec.width+5,14,0x9e9482)
    for x,y,r in [(0,FOUNTAIN_Y,174),(0,-900,149),(0,326,123)]:
        ring(campus, x,y,0,r,0,STONE,48)
        ring(campus, x,y,0,r-9,0,PATH,48)
        ring(campus, x,y,0,r-30,r-34,0xd19a70,48)
        for i in range(32):
            a = i*tau/32
            ring(campus, x+(r-21)*cos(a),y+(r-21)*sin(a),0,5,0,0x955a49,4)
    ring(campus, 0,-900,0,86,78,0x28898c)
    for i in range(8):
        a = tau*i/8
        def tip(angle,r):
            return r*cos(angle),-900+r*sin(angle),0
        face(campus, 0xbd6246 if i%2 else 0x318d92,tip(a,72),tip(a+.39,21),
             tip(a,0),tip(a-.39,21))


    return shadow_layer


def sports_ground(campus):
    x,y = FIELD
    tile(campus, x,y,612,367,0xad6048)
    for i in range(10):
        tile(campus, x+(i-4.5)*57,y,57,332,0x56884a if i%2 else 0x609350)
    white = 0xfffdf0
    tile(campus, x,y,3,300,white)
    ring(campus, x,y,0,53,50,white)
    ring(campus, x,y,0,4,0,white)
    for side in (-1,1):
        tile(campus, x,y+side*150,526,3,white)
        u = x+side*263
        tile(campus, u,y,3,300,white)
        tile(campus, u-side*69,y,3,154,white)
        for dy in (-77,77):
            tile(campus, u-side*34,y+dy,70,3,white)
        for dy in (40,-40):
            solid_box(campus, u+side*6.5,y+dy,17,4)
            box(campus, u,y+dy,0,4,4,27,white)
            box(campus, u+side*7,y+dy,0,16,3,3,white)
        box(campus, u,y,27,4,84,4,white)


def fence(campus, x,y,length):
    solid_box(campus, x,y,length+4,5)
    for z in (5,15):
        box(campus, x,y,z,length,3,3,CREAM)
    for i in range(0,length+1,20):
        box(campus, x-length/2+i,y,0,4,5,21,WOOD)


# Five rows of three-bit strokes, drawn directly on the sign board.


def gate_porch(campus):
    depth = GATE_Y - PORCH_END
    center = PORCH_END + depth/2
    tile(campus, 0,center,2*PORCH_HALF,depth,STONE)
    for i in range(8):
        tile(campus, 0,PORCH_END+(i+.5)*depth/8,2*PORCH_HALF-12,depth/8-1,PATH)
    for side in (-1,1):
        x = side*PORCH_HALF
        box(campus, x,center,0,6,depth,12,STONE)
        box(campus, x,center,12,7,depth,3,CREAM)
        lamp(campus, side*(PORCH_HALF+14),PORCH_END+22)
    box(campus, 0,PORCH_END,0,2*PORCH_HALF,6,12,STONE)
    box(campus, 0,PORCH_END,12,2*PORCH_HALF,7,3,CREAM)


def boundary(campus):
    gate_porch(campus)
    box(campus, 0,1040,0,2600,16,29,STONE)
    box(campus, 0,1040,29,2600,19,4,CREAM)
    for side in (-1,1):
        box(campus, side*1290,0,0,16,2080,29,STONE)
        box(campus, side*1290,0,29,19,2080,4,CREAM)
        box(campus, side*685,-1040,0,1210,16,29,STONE)
        box(campus, side*685,-1040,29,1210,19,4,CREAM)
        for i in range(11):
            x = side*(80+120*i)
            box(campus, x,-1040,0,23,23,38,0xab6952)
            box(campus, x,-1040,38,27,27,5,CREAM)
        x = side*80
        box(campus, x,-1040,0,32,36,81,0x97503e)
        for z in (0,12,66,76):
            box(campus, x,-1040,z,38,42,6,CREAM)
        lamp(campus, side*121,-1077,True)
        bed(campus, side*193,-1068,110)
    box(campus, 0,-1040,74,214,36,16,INK)
    roof(campus, 0,-1040,90,230,52,0x32636b,23)
    box(campus, 0,-1060,90,218,3,4,0xf9aa61)
    for side in (-1,1):
        box(campus, side*80,-1059,7,21,3,56,INK)
        box(campus, side*80,-1061,10,16,2,50,0x288384)
        box(campus, side*80,-1063,17,4,2,36,0xffc760)
        box(campus, side*44,-1040,72,24,9,2,0xfff5d8)
    sign(campus, 0,-1061,73,"UNIVERSITY",3.7)


def rear_court(campus):
    # Open-sided study pergolas flank the junction to the exam hall and pitch.
    ring(campus, 0,326,0,72,67,0x438484)
    ring(campus, 0,326,0,58,0,GRASS)
    tree(campus, 0,326,False,1.7)
    for side in (-1,1):
        x = side*343
        y = 332
        tile(campus, x,y,177,92,PATH)
        for dx in (-73,0,73):
            for dy in (-32,32):
                solid_box(campus, x+dx,y+dy,6,6)
                box(campus, x+dx,y+dy,0,6,6,57,WOOD)
        for dy in (-32,32):
            box(campus, x,y+dy,57,172,6,6,INK)
        for i in range(11):
            box(campus, x-80+16*i,y,63,7,91,5,WOOD)
        for dx in (-37,37):
            bench(campus, x+dx,y+15,0,1,100,44)
