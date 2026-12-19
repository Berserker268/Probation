"""Furniture dimensions include floor clearance for the first-person player."""
from config import INK
from world.geometry import box, tile, face
from world.state import solid_box
from world.rooms import BOOKS, GOLD, METAL, OAK, PAPER, TEAL, TIMBER


def table(r,x,y,w=26,d=15):
    solid_box(r,x,y,w,d)
    box(r,x,y,13,w,d,2,OAK)
    for s in (-1,1):
        box(r,x+s*(w/2-2),y,0,2,d-3,13,METAL)


def chair(r,x,y,facing=1):
    solid_box(r,x,y,12,13)
    box(r,x,y,0,7,7,8,METAL)
    box(r,x,y,8,12,12,2,r.trim)
    box(r,x,y-5*facing,9,12,2,10,r.trim)


def book(r,x,y,z=15,shade=TEAL):
    box(r,x,y,z,8,6,1,shade)
    box(r,x,y,z+.22,7.8,6.1,.53,PAPER)
    tile(r,x,y,4,1,GOLD,z+1)


def shelf(r,x,y,w=53,rows=4):
    r.block(x,y,w,10,rows*7+2,TIMBER)
    for i in range(rows):
        for side in (-1,1):
            box(r,x,y+side*5,1+i*7,w-3,1,6,INK)
            for j in range(int((w-4)/4)):
                color = BOOKS[(3*i+j*5+int(x))%len(BOOKS)]
                # A flat spine on each side avoids thousands of hidden book faces.
                u,v,z = x-w/2+4+j*4,y+side*5.6,1+i*7
                l,h = u+side*1.8,u-side*1.8
                top = z+4+(i+j)%3
                face(r,color,(l,v,z),(h,v,z),(h,v,top),(l,v,top))


def sofa(r,x,y,w=48):
    r.block(x,y,w,20,10,r.trim)
    box(r,x,y+8,10,w,5,12,r.trim)
    for s in (-1,1):
        box(r,x+s*(w/2-2),y,10,4,19,5,r.trim)
        box(r,x+s*(w/4-1),y-2,10,w/2-5,14,2,r.accent)
        box(r,x+s*(w/2-10),y+4,12,9,4,8,GOLD if s<0 else PAPER)
