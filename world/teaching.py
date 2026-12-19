"""Classroom wings, staff offices and exam seating."""
from config import INK
from world.geometry import box, tile
from world.furniture import sign
from world.rooms import GOLD, METAL, OAK, PAPER, TEAL, TIMBER
from world.room_furniture import book, chair, shelf, table


def board(r,x,label):
    y = r.depth-2
    box(r,x,y,15,98,3,23,TIMBER)
    box(r,x,y-1.6,16,95,1,21,0x24594f)
    box(r,x,y-3,15,99,4,1,OAK)
    sign(r,x,y-4,26,label,1.35)
    for i,w in enumerate((41,34,21)):
        box(r,x-20,y-2.3,23-i*2,w,.5,.5,PAPER)
        box(r,x+17+i*6,y-2.3,18,3,.5,2+i*2,GOLD)


def academic(r):
    labels = (("ART","MATH"),("SCIENCE","HISTORY"),("DESIGN","PHYSICS"))[r.level]
    r.split_rooms(62,77,labels)
    sign(r,0,56,23,"CLASSES",1.5)
    for s,label in zip((-1,1),labels):
        x = s*118
        board(r,x,label)
        r.rug(x,205,118,40,TEAL)
        table(r,x,207,56,19)
        book(r,x-14,207)
        r.targets[label+" board"] = (x+40,200)
        for y in (110,151):
            for offset in (-72,-24,24,72):
                u = x+offset
                table(r,u,y)
                chair(r,u,y-15)
                book(r,u,y,shade=r.accent if offset<0 else TEAL)
        r.plant(s*213,212)
        for j in range(5):
            u = s*(142+15*j)
            r.block(u,8,14,14,33,r.trim if j%2 else TEAL)
            for z in (8,27,29):
                box(r,u,15.3,z,7,1,1,PAPER)


def faculty(r):
    labels = (("DEAN","ADMIN"),("TUTORS","RESEARCH"),("ADVISERS","STAFF"))[r.level]
    r.split_rooms(57,76,labels)
    sign(r,0,51,22,"OFFICES",1.25)
    for s,label in zip((-1,1),labels):
        x = s*80
        r.rug(x,111,105,75,r.trim)
        table(r,x,125,61,22)
        chair(r,x,146,-1)
        chair(r,x-21*s,99)
        # Monitor, binder and in-tray mark future interaction sites.
        box(r,x+13,128,15,4,5,6,METAL)
        box(r,x+13,128,20,21,2,12,INK)
        box(r,x+13,126.8,21,19,.5,10,0x729db1)
        book(r,x-12,123,shade=TEAL)
        book(r,x-23,123,shade=0xb94e36)
        r.targets[label+" desk"] = (x,105)
        shelf(r,x,178,72)
        sign(r,x,177,32,label,1)
        r.block(s*133,148,28,22,28,METAL)
        for z in (2,10,18):
            box(r,s*133,136,z,25,1,7,0x85a2a8)
            box(r,s*133,135,z+4,7,1,1,GOLD)
        r.plant(s*137,79)


def exam(r):
    board(r,0,"EXAM HALL")
    # Clear central and perimeter aisles around individually spaced stations.
    for y in (63,104,145):
        for x in (-144,-94,-44,44,94,144):
            table(r,x,y,23,15)
            chair(r,x,y-14)
            tile(r,x,y,9,11,PAPER,15)
            tile(r,x,y+3,7,1,r.trim,15)
            box(r,x+7,y,15,.6,9,.6,GOLD)
    r.rug(0,186,108,39,r.trim)
    table(r,0,193,58,18)
    for x in (-16,0,16):
        book(r,x,193,shade=TEAL if r.level else r.accent)
    for s in (-1,1):
        r.targets[str(s)+" aisle"] = (s*175,177)
        r.block(s*137,205,74,18,14,TIMBER)
        for i in range(5):
            book(r,s*137+(i-2)*12,205,14)
    r.targets["invigilator"] = (0,173)
