"""Trusted LAN only. Bounded newline-delimited JSON and nonblocking polling."""
import json
import socket
from math import isfinite
from entities.student import Student
from systems.session import Participant
from systems.view import snapshot

PORT=42370
LIMIT=32768


class Link:
    def __init__(self,sock):
        self.sock=sock
        sock.setblocking(False)
        sock.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
        self.data=self.out=b""

    def send(self,obj):
        self.out+=json.dumps(obj,separators=(",",":"),allow_nan=False).encode()+b"\n"
        if len(self.out)>LIMIT*4:
            raise ValueError("Slow connection")
        self.flush()

    def flush(self):
        if self.out:
            try:
                self.out=self.out[self.sock.send(self.out):]
            except BlockingIOError:
                pass

    def read(self):
        self.flush()
        try:
            data=self.sock.recv(8192)
        except BlockingIOError:
            data=None
        if data==b"":
            raise ConnectionError
        self.data+=data or b""
        if len(self.data)>LIMIT:
            raise ValueError
        for _ in range(32):
            if b"\n" not in self.data:
                break
            line,self.data=self.data.split(b"\n",1)
            obj=json.loads(line)
            if type(obj)!=dict:
                raise ValueError
            yield obj


def appearance(data):
    s=Student(**data)
    if s.gender not in ("male","female"):
        raise ValueError
    for n,limit in zip((s.skin,s.hair,s.hair_color,s.jacket),(5,3,4,5)):
        if type(n)!=int or not 0<=n<limit:
            raise ValueError
    return s


def command(game,u,msg):
    if "motion" in msg:
        f,r,run,yaw,pitch,aim=msg["motion"]
        if not all(type(n) in (int,float) and isfinite(n) and abs(n)<=360 for n in (yaw,pitch)):
            raise ValueError
        if f not in (-1,0,1) or r not in (-1,0,1):
            raise ValueError
        u.motion=f,r,bool(run)
        u.aim=bool(aim)
        u.camera.heading=yaw%360
        u.camera.pitch=min(85,max(-89,pitch))
    if "key" in msg:
        game.key(u,str(msg["key"]))


ERRORS=(OSError,ValueError,TypeError,KeyError,OverflowError,RecursionError)


class Host:
    def __init__(self,game,port=PORT):
        self.game=game
        self.listener=socket.create_server(("",port),backlog=4)
        self.listener.setblocking(False)
        self.peers={}
        self.started=False

    def remove(self,pid):
        self.peers.pop(pid).sock.close()
        self.game.players.pop(pid,None)
        self.game.proxies.pop(pid,None)

    def poll(self,broadcast):
        try:
            sock,_=self.listener.accept()
            pid=next((i for i in range(1,4) if i not in self.peers),None)
            if self.started or pid is None:
                sock.close()
            else:
                self.peers[pid]=Link(sock)
        except BlockingIOError:
            pass
        for pid,link in list(self.peers.items()):
            try:
                for msg in link.read():
                    if pid not in self.game.players:
                        if self.started:
                            raise ValueError
                        self.game.players[pid]=Participant(pid,appearance(msg["student"]))
                    elif self.started:
                        command(self.game,self.game.players[pid],msg)
                if broadcast and pid in self.game.players:
                    if self.started:
                        link.send(snapshot(self.game,self.game.players[pid]))
                    else:
                        link.send({"lobby":list(self.game.players),"id":pid})
            except ERRORS:
                self.remove(pid)

    def close(self):
        for pid in list(self.peers):
            self.remove(pid)
        self.listener.close()


def join(ip,student,port=PORT):
    link=Link(socket.create_connection((ip,port),timeout=2))
    link.send({"student":vars(student)})
    return link
