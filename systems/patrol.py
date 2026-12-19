"""Short, collision-checked routes on occupied floors."""
from collections import deque
from math import atan2, degrees, dist, radians, sin, cos
from systems.collision import bounded_step, building_bounds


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


class Walker:
    def __init__(self,role,points):
        self.role,self.points=role,points
        self.pos=points[0]
        self.index=0
        self.heading=180
        self.path=[]
        self.wait=self.distracted=self.phase=0

    def investigate(self,room,point):
        self.path=route(room,self.pos,point)
        self.distracted=9

    def sees(self,room,point):
        dx,dy=point[0]-self.pos[0],point[1]-self.pos[1]
        angle=radians(self.heading)
        d=dist(self.pos,point)
        return (not self.distracted and d<145 and
                (d<24 or dx*sin(angle)+dy*cos(angle)>.48*d)
                and visible(room,self.pos,point))

    def tick(self,room,dt):
        self.distracted=max(0,self.distracted-dt)
        self.wait=max(0,self.wait-dt)
        if not self.path:
            if self.distracted or self.wait:
                return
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
        step=min(dt*(29 if self.distracted else 19),d)
        self.phase+=step*.27
        self.pos=(x+(u-x)*step/d,y+(v-y)*step/d)
        if step==d:
            self.pos=self.path.pop()
            if not self.path:
                self.wait=1.3
                self.heading=180


def population(room):
    if not room:
        return [Walker("student",[(x,-870),(x,-805)]) for x in (-16,18)]
    staff=[]
    if room.name in ("academic","faculty"):
        for side in (-1,1):
            points=([(side*x,y) for x,y in ((77,182),(118,180),(118,78))]
                    if room.name=="academic" else [(side*95,93),(side*110,100)])
            staff.append(Walker("teacher",points))
    if room.name=="exam":
        staff.append(Walker("teacher",[(0,170),(0,28),(0,165),(110,174)]))
    if room.name in ("academic","faculty","maple","cedar"):
        points=[(-40,35),(39,35)]
    elif room.name in ("library","cafe"):
        points=[(0,45),(0,108)]
    else:
        return staff
    return staff+[Walker("student",points)]
