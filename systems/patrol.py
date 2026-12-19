"""Short, collision-checked routes on occupied floors."""
from collections import deque
from math import atan2, degrees, dist, radians, sin, cos
from random import Random

from entities.student import Student
from systems.collision import bounded_step, building_bounds
from systems.crowd import DEADLOCK, SIDESTEP, blocked, near_door, sidestep, slide
from world.layout import ROUTES


def visible(room,a,b):
    """Eye-level partitions. Desks and seats are below eye height."""
    if room is None:
        boxes = building_bounds()
    elif room.name in ("faculty","academic","maple","cedar"):
        y,offset = {"academic":(62,77),"faculty":(57,76)}.get(room.name,(104,57))
        boxes = [(-2,2,y,room.depth),(-offset+19,offset-19,y-2,y+2),
                 (-room.width,-offset-19,y-2,y+2),(offset+19,room.width,y-2,y+2)]
    else:
        boxes = []
    for left,right,front,back in boxes:
        lo,hi = 0,1
        for start,end,u,v in zip(a,b,(left,front),(right,back)):
            if start==end:
                if not u<=start<=v:
                    lo=2
            else:
                t,s=(u-start)/(end-start),(v-start)/(end-start)
                lo,hi=max(lo,min(t,s)),min(hi,max(t,s))
        if lo<=hi:
            return False
    return True


def route(room,start,goal):
    # Breadth first search. A desk or thrown object may occupy the target.
    todo=deque([start])
    parents={start:None}
    best=start
    while todo:
        pos=todo.popleft()
        if dist(pos,goal)<dist(best,goal):
            best=pos
        if dist(best,goal)<9:
            break
        x,y=pos
        for dx,dy in ((8,0),(0,8),(-8,0),(0,-8)):
            nxt=x+dx,y+dy
            if nxt not in parents and bounded_step(room,x,y,dx,dy)==nxt:
                parents[nxt]=pos
                todo.append(nxt)
    result=[]
    while best!=start:
        result.append(best)
        best=parents[best]
    return result


def mixed_look(seed):
    rng = Random(seed)
    return Student(rng.choice(("female","male")), rng.randrange(5), rng.randrange(3),
                   rng.randrange(5), rng.randrange(4))


class Walker:
    def __init__(self,role,points,ident=0):
        self.role,self.points=role,list(points)
        self.id=ident
        rng=Random(1700+ident*31+(0 if role=="student" else 97))
        self.look=mixed_look(1900+ident*13+(0 if role=="student" else 41))
        self.speed=15.5+rng.random()*7.5
        self.pause=0.75+rng.random()*1.5
        self.idle=rng.random()*17
        self.pos=self.points[0]
        self.index=0
        self.heading=180
        self.path=[]
        self.wait=self.distracted=self.phase=0
        self.jam=0
        self.act=""
        self.pose=0

    def investigate(self,room,point):
        self.path=route(room,self.pos,point)
        self.distracted=9

    def sees(self,room,point):
        dx,dy=point[0]-self.pos[0],point[1]-self.pos[1]
        angle=radians(self.heading)
        d=dist(self.pos,point)
        return (not self.distracted and d<178 and
                (d<28 or dx*sin(angle)+dy*cos(angle)>.34*d)
                and visible(room,self.pos,point))

    def tick(self,world,dt,others=(),players=()):
        self.distracted=max(0,self.distracted-dt)
        self.wait=max(0,self.wait-dt)
        self.idle+=dt
        indoor=getattr(world,"indoor",False)
        room=world if indoor else None
        if not self.path:
            if self.distracted or self.wait:
                acts=("talk","wave","look","sit")
                self.act=acts[int(self.idle/1.35+self.id)%4]
                if self.act=="look":
                    self.heading=(self.heading+38*dt)%360
                return
            self.act=""
            self.index=(self.index+1)%len(self.points)
            goal=self.points[self.index]
            self.path=route(room,self.pos,goal) if room else [goal]
            if not self.path:
                self.wait=1
                return
        x,y=self.pos
        u,v=self.path[-1]
        self.heading=degrees(atan2(u-x,v-y))
        d=dist(self.pos,(u,v))
        pace=29 if self.distracted else self.speed
        step=min(dt*pace,d)
        nx,ny=x+(u-x)*step/d,y+(v-y)*step/d
        dest=slide(world,x,y,nx-x,ny-y)
        crowd=[actor for actor in others if actor is not self]
        teachers=[actor for actor in crowd if getattr(actor,"role",None)=="teacher"]
        students=[actor for actor in crowd if getattr(actor,"role",None)=="student"]
        people=list(players)
        hold=False
        yielded=False
        bodies=crowd+people
        if blocked(dest, people) or (near_door(room, dest) and any(near_door(room, (p.x,p.y)) for p in people)):
            hold=True
        elif self.role=="student" and blocked(dest, teachers):
            other=blocked(dest, teachers)[0]
            if sidestep(world, self, other, bodies):
                yielded=True
            else:
                hold=True
        elif self.role=="student" and blocked(dest, students):
            other=blocked(dest, students)[0]
            later=self.id>getattr(other,"id",0)
            if later:
                if sidestep(world, self, other, bodies):
                    yielded=True
                else:
                    hold=True
            else:
                hold=True
        elif self.role=="teacher" and blocked(dest, students):
            hold=True
        if not hold and not yielded and dist(dest,self.pos)<0.04 and d>1.2:
            hold=True
        if hold:
            self.jam+=dt
            self.wait=max(self.wait,0.15)
            if self.jam>=DEADLOCK and self.role=="student":
                self.path=[]
                self.index=(self.index-1)%len(self.points)
                self.jam=0
            return
        self.jam=0
        if yielded:
            self.phase+=SIDESTEP*.27
            return
        moved=dist(self.pos, dest)
        self.phase+=moved*.27
        self.pos=dest
        if dist(self.pos,(u,v))<1.2 or step==d:
            self.pos=self.path.pop() if self.path else self.pos
            if not self.path:
                self.wait=self.pause
                self.heading=180


def segment(route, start, end):
    a,b=ROUTES[route][start],ROUTES[route][end]
    return [a,b]


def population(room):
    if not room:
        crowd=[Walker("student",[(x,-870),(x,-805)],i) for i,x in enumerate((-16,18))]
        extras=(
            [(-96,-345),(-96,-255)], [(96,-355),(96,-245)],
            [(-480,-860),(-360,-850)], [(420,-790),(500,-800)],
            [(-1040,-160),(-940,-160)], segment(2,0,1),
            segment(4,4,5), [(-520,500),(-400,500)],
        )
        crowd.extend(Walker("student",points,10+i) for i,points in enumerate(extras))
        return crowd
    staff=[]
    base={"academic":100,"faculty":200,"exam":300,"library":400,"cafe":500,"cedar":600,"maple":700}[room.name]
    base+=room.level*10
    if room.name in ("academic","faculty"):
        for side in (-1,1):
            points=([(side*x,y) for x,y in ((77,182),(118,180),(118,78))]
                    if room.name=="academic" else [(side*95,93),(side*110,100)])
            staff.append(Walker("teacher",points,base+(1 if side<0 else 2)))
    if room.name=="exam":
        staff.append(Walker("teacher",[(0,170),(0,28),(0,165),(110,174)],base+1))
        return staff
    if room.name in ("academic","faculty","maple","cedar"):
        first,extra=[(-40,35),(39,35)],[(-36,48),(36,48)]
    elif room.name in ("library","cafe"):
        first,extra=[(0,45),(0,108)],[(22,48),(22,100)]
    else:
        return staff
    staff.append(Walker("student",first,base+3))
    staff.append(Walker("student",extra,base+4))
    return staff
