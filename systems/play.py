"""GLUT-facing controller for solo, host and guest sessions."""
from time import perf_counter
from ipaddress import IPv4Address
from systems.doors import interior
from systems.lan import Host,join,ERRORS
from systems.session import Session,Participant
from systems.view import snapshot


class Play:
    def __init__(self,campus):
        self.campus=campus
        self.host=self.link=self.game=self.user=self.view=None
        self.mode="creator"
        self.address=self.error=""
        self.roster=[]
        self.aim=False
        self.motion=(0,0,False)
        self.last=self.sent=0

    def close(self):
        if self.host:
            self.host.close()
        if self.link:
            self.link.sock.close()
        self.__init__(self.campus)

    def local(self,student,hosting=False):
        self.game=Session(self.campus)
        self.user=self.game.players[0]=Participant(0,student)
        if hosting:
            self.host=Host(self.game)
            self.mode="host"
        else:
            self.mode="play"
            self.view=snapshot(self.game,self.user)
        self.last=perf_counter()

    def menu(self,k,creator,camera):
        if k=="\x1b":
            self.close()
            return
        if self.mode=="join":
            if k=="\r":
                try:
                    self.link=join(str(IPv4Address(self.address)),creator.student)
                    self.mode="wait"
                except ERRORS:
                    self.error="CHECK HOST ADDRESS AND CONNECTION"
            elif k=="\x08":
                self.address=self.address[:-1]
            elif k in "0123456789." and len(self.address)<15:
                self.address+=k
        elif self.mode=="host" and k=="\r":
            self.host.started=True
            self.mode="play"
            self.last=perf_counter()
            creator.active=False
            self.view=snapshot(self.game,self.user)

    def rows(self):
        if self.mode=="join":
            return ["JOIN LAN / HOST IPV4",self.address or "TYPE ADDRESS",
                    "ENTER TO JOIN / ESC TO CANCEL",self.error]
        if self.mode in ("wait","host"):
            roster=list(self.game.players) if self.host else self.roster
            return ["PROBATION / LAN LOBBY",f"{len(roster)} OF 4 STUDENTS",
                    "    ".join(f"P{i+1}" for i in roster),
                    "ENTER TO START" if self.host else "WAITING FOR HOST","ESC TO LEAVE"]
        return [self.error,"ESC TO RETURN"] if self.error else []

    def send(self,msg):
        try:
            self.link.send(msg)
        except ERRORS:
            self.link.sock.close()
            self.link=None
            self.mode="lost"
            self.error="SESSION ENDED"

    def key(self,k):
        if self.link:
            self.send({"key":k})
        elif self.user:
            self.game.key(self.user,k)

    def receive(self,camera,creator):
        try:
            for data in self.link.read():
                if "lobby" in data:
                    self.roster=data["lobby"]
                    continue
                area=data["area"]
                x,y,h,pitch,phase,stride,strafe=data["pose"]
                if not self.view or self.view["area"]!=area:
                    room=None if area[0]=="campus" else interior(*area)
                    camera.player.place(x,y,creator.student,room)
                    camera.heading,camera.pitch=h,pitch
                p=camera.player
                if data['seated'] and not p.seated:
                    camera.heading,camera.pitch=h,pitch
                p.seated=data['seated']
                p.x,p.y,p.phase,p.stride,p.strafe=x,y,phase,stride,strafe
                self.view=data
                creator.active=False
                self.mode="play"
        except ERRORS+(IndexError,AttributeError):
            self.link.sock.close()
            self.link=None
            self.mode="lost"
            self.error="HOST LEFT OR LOBBY CLOSED"

    def update(self,camera,creator,controls,sample):
        now=perf_counter()
        dt=min(.25,now-self.last)
        self.last=now
        broadcast=now-self.sent>=1/30
        if broadcast:
            self.sent=now
        if self.host:
            self.host.poll(broadcast)
        if self.link:
            self.receive(camera,creator)
        if self.mode=="lost":
            creator.active=True
            controls.release()
        if self.mode!="play":
            return broadcast
        if sample:
            _,dx,dy,f,r=sample
            creator.prefs.look(camera,dx,dy)
            self.motion=f,r,controls.shift()
        elif controls.center is None:
            self.motion=0,0,False
        motion=self.motion
        if self.link:
            if broadcast:
                self.send({"motion":[*motion,camera.heading,camera.pitch,self.aim]})
        elif self.game:
            self.user.aim=self.aim
            self.user.motion=motion
            if self.host or controls.center is not None:
                self.game.tick(dt)
            self.view=snapshot(self.game,self.user)
        return broadcast or bool(sample and any(sample[1:]))
