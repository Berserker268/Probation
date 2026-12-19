"""Single authority for local and LAN gameplay."""
from math import dist, sin, cos, radians
from graphics.camera import Camera
from systems.actions import action, interact, pos, zone
from systems.collision import bounded_step
from systems.patrol import population
from systems.term import COURSES, DAY, EXAMS, DETENTION, Record, Paper
from world.layout import hall_spawn


class Participant:
    def __init__(self,pid,student):
        self.id=pid
        self.camera=Camera()
        x,y,_=hall_spawn(student.gender)
        self.camera.player.place(x+(0,18,-18,0)[pid],y-18*(pid//3),student)
        self.camera.heading=90 if x<0 else -90
        self.records=[Record() for _ in COURSES]
        self.stamina=100
        self.exhausted=self.present=self.aim=self.journal=False
        self.suspicion=self.detention=self.notice=self.noise=0
        self.item=self.message=""
        self.paper=None
        self.motion=(0,0,False)
        self.bot=False
        self.path=[]
        self.goal=None

    def stand(self):
        p=self.camera.player
        if p.seated:
            p.x,p.y=self.aisle
            p.seated=self.paper.seated=False

    def tell(self,msg):
        self.message,self.notice=msg,3

    def update(self,campus,dt,blockers=()):
        for field in ("detention","notice","noise"):
            setattr(self,field,max(0,getattr(self,field)-dt))
        self.suspicion=max(0,self.suspicion-dt*4.2)
        f,r,shift=self.motion
        p=self.camera.player
        if self.detention or self.paper and self.paper.seated:
            p.stop()
            return
        if self.stamina>=20:
            self.exhausted=False
        p.sprinting=bool(shift and (f or r) and not self.exhausted)
        self.stamina=min(100,max(0,self.stamina+dt*(-17 if p.sprinting else 9)))
        if not self.stamina:
            self.exhausted=True
        p.move(campus,dt,self.camera.heading,f,r,blockers)


class Session:
    def __init__(self,campus):
        self.campus=campus
        self.players={}
        self.day=self.slot=0
        self.finished=False
        self.crowds={}
        self.items=[]
        self.flights=[]
        self.proxies={}
        self.begin()

    def begin(self):
        self.kind,self.course,self.remaining=DAY[self.slot]
        self.proxies.clear()
        for u in self.players.values():
            u.present=False
            u.paper=None
            if self.kind=="EXAM":
                u.paper=Paper(u.records[self.course],u.id,self.day,self.course)

    def advance(self):
        for u in self.players.values():
            u.stand()
            record=u.records[self.course]
            if self.kind=="CLASS":
                record.attend(u.present or u.id in self.proxies)
            if u.paper:
                record.scores.append(u.paper.score())
        self.slot+=1
        if self.slot==len(DAY):
            self.slot=0
            if self.day+1==len(EXAMS):
                self.finished=True
                return
            self.day+=1
        self.begin()

    def people(self,p):
        if zone(p) not in self.crowds:
            self.crowds[zone(p)]=population(p.room)
        return self.crowds[zone(p)]

    def teachers(self,p):
        return [a for a in self.people(p) if a.role=="teacher"]

    def risky(self,u):
        p=u.camera.player
        if any(a.sees(p.room,pos(p)) for a in self.teachers(p)):
            u.suspicion+=72
            if u.suspicion>=100:
                u.suspicion=0
                u.detention=DETENTION
                u.item=""
                self.proxies.pop(u.id,None)
                if u.paper:
                    u.stand()
                u.tell("CAUGHT / ITEM CONFISCATED")
            else:
                u.tell("SPOTTED / DISTRACT THE TEACHER")
            return True
        return False

    def proxy(self,u):
        p=u.camera.player
        if action(self,u)[1]!="attend":
            return u.tell("USE A CLASS SEAT DURING CLASS")
        owner=next((v for v in self.players.values() if v!=u and not v.present
                    and v.id not in self.proxies),u)
        choices=[(x*(1 if self.course else -1),y) for x in (46,94,142,190) for y in (95,136)]
        chair=min(choices,key=lambda c:dist(c,pos(p)))
        if chair in self.proxies.values():
            return u.tell("CHAIR OCCUPIED")
        if not self.risky(u):
            self.proxies[owner.id]=chair
            owner.tell("PROXY PLACED / KEEP IT SAFE")
            u.tell(f"PROXY FOR PLAYER {owner.id+1}")

    def share(self,u):
        paper=u.paper
        if not paper or not paper.seated or paper.index not in paper.known:
            return u.tell("SELECT A KNOWN ANSWER AT YOUR SEAT")
        if self.risky(u):
            return
        sent=0
        for peer in self.players.values():
            if peer!=u and peer.paper.seated:
                peer.paper.known.add(paper.index)
                peer.tell(f"ANSWER RECEIVED / {paper.index+1}")
                sent+=1
        u.tell("ANSWER PASSED" if sent else "NO SEATED TEAMMATES")

    def drop(self,u,throw):
        if not u.item:
            return
        c=u.camera
        p=c.player
        angle=radians(c.heading)
        reach=max(20,105+c.pitch) if throw else 12
        point=bounded_step(p.room or self.campus,p.x,p.y,reach*sin(angle),reach*cos(angle))
        if throw:
            self.flights.append((zone(p),pos(p),point,u.item,0,u.id))
        else:
            self.land(zone(p),point,u.item)
        u.item=""

    def land(self,area,point,item):
        self.items.append((area,point,item))
        self.items=self.items[-32:]

    def projectiles(self,dt):
        active=[]
        for area,start,end,item,time,owner in self.flights:
            if time+dt<.55:
                active.append((area,start,end,item,time+dt,owner))
                continue
            self.land(area,end,item)
            u=self.players.get(owner)
            if u and zone(u.camera.player)==area:
                self.lure(u,end)
        self.flights=active

    def lure(self,u,point):
        if u.noise:
            return
        p=u.camera.player
        teachers=self.teachers(p)
        if teachers:
            teacher=min(teachers,key=lambda a:dist(a.pos,point))
            teacher.investigate(p.room,point)
            u.noise=12
            u.tell("TEACHER DISTRACTED")

    def key(self,u,k):
        if self.finished or u.detention:
            return
        if k=="e":
            interact(self,u)
        elif k=="t":
            u.journal=not u.journal
        elif k=="p":
            self.proxy(u)
        elif k=="g":
            self.share(u)
        elif k=="v":
            self.lure(u,pos(u.camera.player))
        elif k in ("f","throw"):
            self.drop(u,k=="throw")
        elif u.paper:
            u.paper.key(k)
            if u.paper.done:
                u.stand()

    def tick(self,dt):
        if self.finished:
            return
        self.projectiles(dt)
        active={}
        for u in self.players.values():
            p=u.camera.player
            active[zone(p)]=p.room
            self.people(p)
        if self.proxies:
            from systems.doors import interior
            active["academic",0]=interior("academic",0)
        for area,room in active.items():
            crowd=self.crowds[area]
            world=room or self.campus
            occupants=[u.camera.player for u in self.players.values() if zone(u.camera.player)==area]
            for actor in crowd:
                actor.tick(world,dt,crowd,occupants)
                if area==("academic",0) and actor.role=="teacher":
                    for pid,chair in list(self.proxies.items()):
                        if dist(actor.pos,chair)<48 and actor.sees(room,chair):
                            self.players[pid].tell("DUMMY FOUND")
                            del self.proxies[pid]
        from systems.bots import steer
        for u in self.players.values():
            if u.bot:
                steer(self,u)
        for u in self.players.values():
            p=u.camera.player
            blockers=tuple(actor.pos for actor in self.people(p))
            u.update(self.campus,dt,blockers)
        self.remaining-=dt
        if self.remaining<=0:
            self.advance()
