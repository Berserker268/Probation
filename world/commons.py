"""Dining, reading and residence floor layouts."""
from config import BUILDING_NAMES, INK
from world.furniture import sign
from world.geometry import box, taper, tile
from world.room_furniture import book, chair, shelf, sofa, table
from world.rooms import GOLD, METAL, OAK, PAPER, TEAL, TIMBER


def library(r):
    sign(r,0,186,27,"QUIET STUDY" if r.level else BUILDING_NAMES[r.name].upper(),1.6)
    r.rug(0,106,54,140,r.trim)
    for s in (-1,1):
        x = s*101
        for y in (65,108,151):
            shelf(r,x,y,98,5)
        for i,y in enumerate((85,130,173)):
            r.targets[f"stacks {s} {i}"] = (x,y)
        table(r,x,30,68,17)
        for dx in (-18,18):
            chair(r,x+dx,14)
            book(r,x+dx,30)
        r.plant(s*34,170)
    if r.level:
        sofa(r,0,162,52)
        table(r,0,127,34,17)
        book(r,0,127)
    else:
        r.block(0,154,58,22,17,TIMBER)
        box(r,0,154,17,62,24,2,OAK)
        sign(r,0,140,7,"RETURNS",1.25)
        for j in range(4):
            book(r,-19,155,19+j,r.accent if j%2 else TEAL)
    r.targets["reading"] = (0,106)


def cafe(r):
    r.rug(0,78,48,91,0xad5b40)
    for x in (-97,-52,52,97):
        for y in (42,92):
            table(r,x,y,29,19)
            for s in (-1,1):
                chair(r,x,y+s*15,-s)
            taper(r,x-5,y,15,5,5,.6,PAPER,12)
            taper(r,x-5,y,15.6,3,2,1.4,GOLD,10)
            taper(r,x+6,y,15,2,2.5,5,0xb9483a,10)
    r.block(0,138,226,19,17,TIMBER)
    box(r,0,138,17,229,22,2,OAK)
    for x,label in ((-72,"SOUP"),(0,"LUNCH"),(72,"JUICE")):
        sign(r,x,162,28,label,1.5)
        r.targets[label] = (x,119)
        for j,shade in enumerate((0xc05238,0xe4bc59,0x71924a)):
            u = x+(j-1)*16
            box(r,u,138,19,15,13,2,METAL)
            tile(r,u,138,12,10,shade,21)
        box(r,x,137,35,31,5,2,r.trim)
        for dx in (-13,13):
            box(r,x+dx,137,37,1,1,5,INK)
        for j,color in enumerate((PAPER,r.accent)):
            box(r,x,127,5+j*4,50,1,2,color)


def residence(r):
    cedar = r.name=="cedar"
    fabric = 0x28736a if cedar else 0xb55261
    r.split_rooms(104,57,("ROOM A","ROOM B"))
    sign(r,0,98,23,BUILDING_NAMES[r.name].upper(),1.04)
    r.rug(0,69,81,46,fabric)
    sofa(r,-76,75,60)
    table(r,-76,43,38,15)
    book(r,-76,43)
    r.targets["lounge"] = (-42,49)
    shelf(r,85,83,48,3)
    r.plant(103,29)
    for s in (-1,1):
        x = s*60
        # Mirror the sleeping and study sides between halls.
        hand = s if cedar else -s
        u = x+hand*28
        v = x-hand*23
        y = r.depth-47
        r.block(u,y,36,78,8,TIMBER)
        box(r,u,y,8,34,76,5,PAPER)
        box(r,u,y-10,13,35,56,2,fabric)
        box(r,u,y-26,15,35,5,.4,GOLD)
        box(r,u,y+26,13,25,13,4,PAPER)
        box(r,u,y+38,8,36,3,14,TIMBER)
        table(r,v,r.depth-22,42,19)
        chair(r,v,r.depth-41)
        book(r,v,r.depth-22,shade=fabric)
        taper(r,v+13,r.depth-19,15,1,1,9,INK,8)
        taper(r,v+13,r.depth-19,24,5,3,6,GOLD,10)
        r.block(x+hand*44,140,18,38,33,TIMBER)
        for dy in (-9,9):
            box(r,x+hand*34,140+dy,16,2,2,4,GOLD)
        r.rug(x,155,50,46,r.trim)
        r.targets[f"study {s}"] = (v,r.depth-59)
        r.targets[f"bed {s}"] = (x,y)
