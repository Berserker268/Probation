"""Courtyard fountain, jets and impact geometry."""
from config import BASIN_RADIUS, CREAM, FOUNTAIN_Y, STONE
from math import cos, sin, tau
from world.geometry import Water, face, ring, taper
from world.state import solid_circle


def impact(campus, angle):
    x,y = 51*cos(angle),FOUNTAIN_Y+51*sin(angle)
    ring(campus, x,y,14,6,5.35,Water("ripple",angle),12)
    ring(campus, x,y,14,2.5,0,Water("foam",angle),8)
    for i in range(4):
        a = angle+i*tau/4
        u,v = x+1.3*cos(a),y+1.3*sin(a)
        drop = Water("spray",angle,a)
        for dx,dy in ((.38,0),(0,.38)):
            bottom,top = (u,v,14),(u,v,15.4)
            l,r = (u-dx,v-dy,14.55),(u+dx,v+dy,14.55)
            face(campus, drop,bottom,r,top,l)
            face(campus, drop,bottom,l,top,r)


def fountain(campus):
    solid_circle(campus, 0,FOUNTAIN_Y,BASIN_RADIUS)
    for z,r in ((0,BASIN_RADIUS),(7,68)):
        taper(campus, 0,FOUNTAIN_Y,z,r,r,7,CREAM,16 if campus.distant else 48)
    ring(campus, 0,FOUNTAIN_Y,14,60,0,0x489ca6)
    taper(campus, 0,FOUNTAIN_Y,14,17,9,27,STONE)
    taper(campus, 0,FOUNTAIN_Y,41,11,33,11,CREAM,12 if campus.distant else 20)
    ring(campus, 0,FOUNTAIN_Y,52,29,0,0x68b2bb)
    taper(campus, 0,FOUNTAIN_Y,52,6,2,26,Water("column"),8)
    # Closed cross sections narrow as the falling water accelerates.
    segments = 6 if campus.distant else 12
    for i in range(8):
        a = tau*i/8
        if not campus.distant:
            impact(campus, a)
        jet = Water("jet",a)
        dx,dy = cos(a),sin(a)
        previous = None
        for j in range(segments+1):
            t = j/segments
            radius = 1.55/(1+((88-278*t)/100)**2)**.25
            x,y,z = 51*t*dx,FOUNTAIN_Y+51*t*dy,65+88*t-139*t*t
            section = [(x-dy*r,y+dx*r,z+h) for r,h in
                       ((radius,0),(0,radius),(-radius,0),(0,-radius))]
            if previous:
                for k in range(4):
                    face(campus, jet,previous[k-1],previous[k],section[k],section[k-1])
            previous = section
