"""Reusable Z-up rooms. Local origin is the centre of the south entrance."""
from config import CREAM, GLASS, INK
from world.geometry import box, tile, taper
from world.furniture import sign
from world.layout import BUILDINGS, PALETTES
from world.state import Campus, solid_box

HEIGHT = 42
LIFT_X = 55
FLOORS = ("GROUND", "SECOND", "THIRD")
TIMBER = 0x915d45
OAK = 0xe0aa70
PAPER = 0xfff4d7
METAL = 0x465161
GOLD = 0xf8bb54
TEAL = 0x257471
BOOKS = (0xa74447,0xf1af47,0x458780,0x466283,0xf1daab,0x805674)


class Floor(Campus):
    indoor = True

    def __init__(self, name, level):
        super().__init__()
        self.name,self.level = name,level
        spec = BUILDINGS[name]
        self.width,self.depth = spec.width,spec.depth
        self.accent,self.trim,_ = PALETTES[name]
        self.targets = {"entrance": (0,36)}
        self.shell()
        self.door(0,False)
        if spec.floors>1:
            self.door(LIFT_X,True)
            self.targets["lift"] = (LIFT_X,20)

    def block(self,x,y,w,d,h,color):
        solid_box(self,x,y,w,d)
        box(self,x,y,0,w,d,h,color)

    def rug(self,x,y,w,d,color):
        tile(self,x,y,w,d,color)
        tile(self,x,y,w-4,d-4,0xf4cd92)
        tile(self,x,y,w-6,d-6,color)

    def shell(self):
        w,d = self.width,self.depth
        # A raised ceiling and continuous perimeter with a contrasting dado.
        tile(self,0,d/2,w,d,0xd4bb97)
        for x in range(-w//2+18,w//2,18):
            tile(self,x,d/2,.34,d,0xbca17e)
        for y in range(15,d,15):
            tile(self,0,y,w,.28,0xbca17e)
        box(self,0,d/2,HEIGHT,w,d,2,0xffecd0)
        for s in (-1,1):
            for x,y,b,l in ((0,d/2+s*(d/2+2),w+8,4),
                            (s*(w/2+2),d/2,4,d)):
                self.block(x,y,b,l,HEIGHT,0xffe2bc)
                box(self,x,y,0,b+1,l+1,12,self.accent)
                box(self,x,y,12,b+2,l+2,1,self.trim)
                box(self,x,y,39,b+2,l+2,3,self.trim)
            # Recessed, sky-coloured side windows with transoms and sills.
            x = s*w/2
            for y in range(33,d-17,51):
                box(self,x,y,15,2,35,21,self.trim)
                box(self,x-s,y,16,1,32,19,GLASS)
                box(self,x-s*1.5,y,16,.6,1,19,PAPER)
                box(self,x-s*1.5,y,29,.6,32,1,PAPER)
                box(self,x-s,y,14,4,38,1.5,TIMBER)
        for x in range(-w//2+38,w//2-14,72):
            for y in range(32,d-10,58):
                box(self,x,y,40,33,9,2,METAL)
                box(self,x,y,39.6,30,7,.5,0xfffdeb)
        self.rug(0,23,43,40,self.trim)

    def door(self,x,lift):
        # Door faces north, toward the inside of the room.
        box(self,x,1,0,36,3,36,INK)
        for s in (-1,1):
            u = x+s*8
            box(self,u,2,0,15.5,2,34,0x8495a0 if lift else TIMBER)
            if not lift:
                box(self,u,3,15,11,1,16,GLASS)
                box(self,x+3*s,4,10,1,1,8,GOLD)
        box(self,x,2,36,19,2,3,GOLD if lift else 0x32c481)
        label = "LIFT" if lift else ("LOBBY" if self.level else "EXIT")
        sign(self,x,4.5,36.3,label,.72,north=True)
        if lift:
            box(self,x+20,2,16,3,2,6,INK)
            box(self,x+20,3,19,1.5,1,1.5,GOLD)

    def split_rooms(self,y,offset,labels):
        """Two rooms entered from an open cross corridor."""
        half = self.width/2
        self.block(0,(self.depth+y)/2,4,self.depth-y,HEIGHT,self.trim)
        for s,label in zip((-1,1),labels):
            # Point down the cross corridor toward the two openings.
            for i in range(5):
                for delta in ({-i,i}):
                    box(self,s*(22-i),y-3,19+delta,1.5,1,1.5,self.trim)
            box(self,s*17,y-3,19,10,1,1.5,self.trim)
            x = s*offset
            for start,end in ((0,offset-19),(offset+19,half)):
                self.block(s*(start+end)/2,y,end-start,4,HEIGHT,0xf0d4ae)
                box(self,s*(start+end)/2,y,0,end-start,5,12,self.accent)
            for edge in (-19,19):
                box(self,x+edge,y,0,2,6,34,self.trim)
            box(self,x,y,33,40,6,9,self.trim)
            sign(self,x,y-5,34,label,.99)
            self.targets[label] = (x,y+18)

    def plant(self,x,y):
        solid_box(self,x,y,11,11)
        taper(self,x,y,0,4,6,9,0xb45b43,10)
        for i in (-1,0,1):
            taper(self,x+i*2,y,9,3.2,.2,13-abs(i)*4,0x397857 if i else 0x55995a,8)


def floor_plan(room):
    """Named room rectangles in floor coordinates: label, centre x, centre y, width, depth."""
    w, d = room.width, room.depth
    name = room.name
    if name in ("academic", "faculty", "cedar", "maple"):
        split, offset, labels = {
            "academic": (62, 77, (("ART", "MATH"), ("SCIENCE", "HISTORY"), ("DESIGN", "PHYSICS"))[room.level]),
            "faculty": (57, 76, (("DEAN", "ADMIN"), ("TUTORS", "RESEARCH"), ("ADVISERS", "STAFF"))[room.level]),
            "cedar": (104, 57, ("ROOM A", "ROOM B")),
            "maple": (104, 57, ("ROOM A", "ROOM B")),
        }[name]
        rooms = [("LOBBY", 0, split / 2, w - 16, split - 8)]
        for side, label in zip((-1, 1), labels):
            rooms.append((label, side * offset, (d + split) / 2, w / 2 - 20, d - split - 12))
        if name in ("cedar", "maple"):
            rooms.append(("LOUNGE", -42, 49, 70, 40))
        return rooms
    if name == "exam":
        return [("HALL", 0, 110, w - 24, 150), ("BOOKS", 0, 198, 220, 28)]
    if name == "library":
        return [("STACKS L", -101, 110, 90, 120), ("STACKS R", 101, 110, 90, 120),
                ("READING", 0, 106, 70, 90)]
    if name == "cafe":
        return [("SEATING", 0, 70, w - 30, 90), ("COUNTER", 0, 138, 220, 28)]
    return [("FLOOR", 0, d / 2, w - 16, d - 16)]
